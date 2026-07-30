"""Wikipedia API boundary for WikiCollector.

This module contains interfaces for the MediaWiki API.
Keeping API code here prevents HTTP details from leaking into services,
exporters, storage, or command-line parsing.
"""

import asyncio
import httpx
import json
import socket
import urllib.error
import urllib.parse
import urllib.request
import typing
from typing import Protocol

from collector.config import WikiCollectorConfig
from collector.exceptions import APIError

# ^ The `urllib` package is part of Python's standard library. We use it
#   to make HTTP requests without adding third-party dependencies like 'requests'.
from collector.models import Article, Category


class APIClient(Protocol):
    """Interface for Wikipedia/MediaWiki API clients.
    
    Any class that implements these methods can be used by the services layer
    without the services layer knowing whether the client is a real HTTP client
    or a fake used for testing.
    """
    
    def fetch_article(self, title: str) -> Article | None:
        """Fetches a single article by its exact title.
        
        Args:
            title: The exact title of the article on Wikipedia.
            
        Returns:
            An Article domain model if the page exists and is successfully parsed.
            None if the page does not exist on Wikipedia.
            
        Raises:
            APIError: If a network error, timeout, or unexpected response occurs.
        """
        ...
        # ^ The `...` (Ellipsis) means this method is just a signature, not an implementation.

    async def fetch_category_recursive(self, category_title: str, max_depth: int = 3, visited: set[str] | None = None) -> Category:
        """Fetches a category and all its members, recursively traversing subcategories up to max_depth.
        
        Args:
            category_title: The title of the category (e.g., 'Category:Computer_security').
            max_depth: Maximum depth to recurse into subcategories.
            visited: A set of already visited category titles to prevent circular references.
            
        Returns:
            A Category domain model containing all distinct articles and subcategories found.
        """
        ...


class MediaWikiClient:
    """A concrete implementation of the APIClient protocol using MediaWiki's Action API.
    
    This client uses Python's built-in urllib to keep runtime dependencies empty.
    It fetches JSON from the MediaWiki API and converts it into domain models.
    """
    
    def __init__(self, config: WikiCollectorConfig) -> None:
        """Initializes the client with configuration settings.
        
        Args:
            config: A typed configuration object containing timeout and retry settings.
        """
        self.config = config
        # ^ We use dependency injection. Instead of hardcoding timeouts, we take
        #   them from the config object.
        
        self.base_url = "https://en.wikipedia.org/w/api.php"
        # ^ The base endpoint for the MediaWiki Action API on English Wikipedia.
        
        self.headers = {
            "User-Agent": "WikiCollector/0.0.0 (https://github.com/placeholder/WikiCollector)"
        }
        # ^ MediaWiki requires a descriptive User-Agent header, otherwise requests
        #   might be blocked or severely rate-limited.
        
    def fetch_article(self, title: str) -> Article | None:
        """Fetches a single article from the MediaWiki API.
        
        Uses the 'query' action with 'prop=revisions' and 'rvprop=content|ids' to
        get the latest wikitext content and revision ID.
        """
        
        params = {
            "action": "query",
            "format": "json",
            "titles": title,
            "prop": "revisions",
            "rvprop": "content|ids",
            "rvslots": "main",
            "redirects": "1"
        }
        # ^ These parameters tell the MediaWiki API exactly what data we want.
        
        query_string = urllib.parse.urlencode(params)
        url = f"{self.base_url}?{query_string}"
        
        request = urllib.request.Request(url, headers=self.headers)
        
        retries = self.config.api.retry_count
        last_error = None
        
        for attempt in range(retries + 1):
            try:
                # We attempt the HTTP request with the configured timeout.
                with urllib.request.urlopen(request, timeout=self.config.api.timeout_seconds) as response:
                    if response.status != 200:
                        raise APIError(f"Unexpected HTTP status code: {response.status}")
                        
                    response_data = response.read().decode("utf-8")
                    # ^ Reads the raw bytes from the network and decodes them into a UTF-8 string.
                    
                    data = json.loads(response_data)
                    # ^ Parses the JSON string into a Python dictionary.
                    
                    # If we succeed, we can return the parsed article right away.
                    return self._parse_article_response(title, data)
                    
            except urllib.error.URLError as e:
                # ^ Catches network-level errors like connection refused or DNS failures.
                if isinstance(e.reason, socket.timeout):
                    last_error = APIError(f"Request timed out after {self.config.api.timeout_seconds}s")
                else:
                    last_error = APIError(f"Network error while fetching '{title}': {e}")
            except TimeoutError:
                # ^ Sometimes timeouts surface directly as socket.timeout.
                last_error = APIError(f"Request timed out after {self.config.api.timeout_seconds}s")
            except json.JSONDecodeError as e:
                # ^ Catches cases where the server returns HTML or malformed data instead of JSON.
                last_error = APIError(f"Failed to parse API response as JSON: {e}")
                
            # If we reach here, an exception occurred. We will loop again if we have retries left.
            
        # If the loop finishes without returning, we exhausted all retries.
        raise last_error if last_error else APIError(f"Unknown error fetching '{title}'")

    def _parse_article_response(self, requested_title: str, data: dict[str, typing.Any]) -> Article | None:
        """Parses the raw MediaWiki JSON dictionary into an Article model."""
        
        try:
            pages = data["query"]["pages"]
            # ^ The MediaWiki API returns data under 'query' -> 'pages'.
            
            # The 'pages' object is a dictionary keyed by page ID.
            # We get the first (and only) value from it.
            page = next(iter(pages.values()))
            
            # If the page doesn't exist, the API includes a "missing" key.
            if "missing" in page:
                return None
                
            page_id = page["pageid"]
            title = page["title"]
            # ^ Notice we use the title returned by the API, which might have
            #   normalized capitalization compared to 'requested_title'.
            
            revision = page["revisions"][0]
            revision_id = revision["revid"]
            content = revision["slots"]["main"]["*"]
            
            # Construct a canonical URL based on the title.
            url_title = urllib.parse.quote(title.replace(" ", "_"))
            url = f"https://en.wikipedia.org/wiki/{url_title}"
            
            return Article(
                title=title,
                page_id=page_id,
                revision_id=revision_id,
                content=content,
                url=url
            )
            
        except KeyError as e:
            # ^ If the JSON structure doesn't match our expectations, we catch the
            #   KeyError and wrap it in our project-specific APIError.
            raise APIError(f"Malformed API response, missing expected key: {e}") from e

    async def fetch_category_recursive(self, category_title: str, max_depth: int = 3, visited: set[str] | None = None, semaphore: asyncio.Semaphore | None = None) -> Category:
        """Asynchronously fetches category members and recurses into subcategories using httpx."""
        
        # 🏛️ CONCEPT: We use a 'visited' set to keep track of categories we've already processed.
        # This prevents infinite loops if Category A contains Category B, and Category B contains Category A.
        if visited is None:
            visited = set()
            
        # Ensure title starts with 'Category:'
        if not category_title.startswith("Category:"):
            category_title = f"Category:{category_title}"
            
        visited.add(category_title)
        
        # Initialize an empty Category domain model
        result_category = Category(title=category_title, page_id=0)
        
        if semaphore is None:
            # 🏛️ CONCEPT: We limit concurrent API requests to 5 to avoid overwhelming the server.
            semaphore = asyncio.Semaphore(5)
            
        # Use an asynchronous HTTP client to perform concurrent fetching if needed
        # 🏛️ BEST PRACTICE: We reuse the same httpx.AsyncClient for connection pooling and efficiency.
        async with httpx.AsyncClient(timeout=self.config.api.timeout_seconds, headers=self.headers) as client:
            
            # Resolve redirects for the category title before fetching
            category_title = await self._resolve_title_async(client, category_title, semaphore)
            result_category.title = category_title
            
            await self.fetch_category_members_async(client, category_title, result_category, semaphore)
            
            # If we haven't hit the depth limit, we concurrently fetch subcategories
            if max_depth > 0 and result_category.subcategories:
                tasks = []
                for subcat in result_category.subcategories:
                    if subcat not in visited:
                        # 🏛️ CONCEPT: We launch a recursive task for each unvisited subcategory.
                        # asyncio.create_task schedules it to run concurrently.
                        tasks.append(asyncio.create_task(
                            self.fetch_category_recursive(subcat, max_depth - 1, visited, semaphore)
                        ))
                
                if tasks:
                    # Wait for all recursive tasks to finish
                    subcat_results = await asyncio.gather(*tasks)
                    
                    # Merge the results from subcategories into our main category object
                    # This aggregates all articles from the entire tree into a single list
                    for sub_cat_obj in subcat_results:
                        result_category.articles.extend(sub_cat_obj.articles)
                        result_category.subcategories.extend(sub_cat_obj.subcategories)
                        
        # Remove duplicates by converting lists to sets, then back to lists
        result_category.articles = list(set(result_category.articles))
        result_category.subcategories = list(set(result_category.subcategories))
        
        return result_category
        
    async def _get_with_retry(self, client: httpx.AsyncClient, params: dict, semaphore: asyncio.Semaphore) -> httpx.Response:
        """Helper to make HTTP GET requests with a semaphore and exponential backoff for 429 Too Many Requests."""
        import logging
        logger = logging.getLogger(__name__)
        
        max_retries = self.config.api.retry_count
        base_delay = 1.0
        
        async with semaphore:
            for attempt in range(max_retries + 1):
                response = await client.get(self.base_url, params=params)
                
                if response.status_code == 429:
                    if attempt == max_retries:
                        response.raise_for_status()
                    
                    delay = base_delay * (2 ** attempt)
                    logger.warning(f"Rate limited (429). Retrying in {delay} seconds (attempt {attempt+1}/{max_retries})...")
                    await asyncio.sleep(delay)
                    continue
                    
                response.raise_for_status()
                return response
                
            return response
            
    async def _resolve_title_async(self, client: httpx.AsyncClient, title: str, semaphore: asyncio.Semaphore) -> str:
        """Resolves a Wikipedia title to its final redirect destination."""
        import logging
        logger = logging.getLogger(__name__)
        
        params = {
            "action": "query",
            "titles": title,
            "redirects": "1",
            "format": "json"
        }
        try:
            response = await self._get_with_retry(client, params, semaphore)
            data = response.json()
            # If Wikipedia successfully resolved it, the new title is in the 'pages' object
            pages = data.get("query", {}).get("pages", {})
            for page in pages.values():
                if "title" in page:
                    return page["title"]
        except Exception as e:
            logger.debug(f"Failed to resolve title '{title}': {e}")
            
        return title
        
    async def fetch_category_members_async(self, client: httpx.AsyncClient, title: str, category_obj: Category, semaphore: asyncio.Semaphore) -> None:
        """Helper method to fetch members of a single category, handling pagination ('cmcontinue')."""
        
        params = {
            "action": "query",
            "list": "categorymembers",
            "cmtitle": title,
            "cmlimit": "500",  # Max allowed for normal users
            "format": "json"
        }
        
        while True:
            try:
                response = await self._get_with_retry(client, params, semaphore)
                data = response.json()
                
                members = data.get("query", {}).get("categorymembers", [])
                for member in members:
                    # 🏛️ CONCEPT: Wikipedia categorizes pages by 'namespace'. 
                    # 0 = Article, 14 = Category, 6 = File, etc.
                    # We strictly distinguish between them to avoid downloading category pages as articles.
                    if member["ns"] == 0:
                        category_obj.articles.append(member["title"])
                    elif member["ns"] == 14:
                        category_obj.subcategories.append(member["title"])
                
                # Check if there are more pages (pagination)
                if "continue" in data and "cmcontinue" in data["continue"]:
                    params["cmcontinue"] = data["continue"]["cmcontinue"]
                    params["continue"] = data["continue"]["continue"]
                else:
                    break  # No more pages to fetch
                    
            except httpx.RequestError as e:
                raise APIError(f"Network error while fetching category '{title}': {e}") from e
            except json.JSONDecodeError as e:
                raise APIError(f"Failed to parse category response as JSON: {e}") from e

    async def fetch_articles_metadata_async(self, titles: list[str]) -> dict[str, typing.Any]:
        """Asynchronously fetches basic metadata (size, last edit) for a batch of articles.
        
        Args:
            titles: A list of exact Wikipedia article titles.
            
        Returns:
            A dictionary mapping article titles to their metadata dictionary.
        """
        
        if not titles:
            return {}
            
        metadata = {}
        # MediaWiki API allows up to 50 titles per request for normal users.
        chunk_size = 50
        
        async with httpx.AsyncClient(timeout=self.config.api.timeout_seconds, headers=self.headers) as client:
            for i in range(0, len(titles), chunk_size):
                chunk = titles[i:i + chunk_size]
                params = {
                    "action": "query",
                    "prop": "info|revisions|extracts",
                    "inprop": "url",
                    "rvprop": "timestamp",
                    "exintro": "1",
                    "explaintext": "1",
                    "exchars": "500",
                    "titles": "|".join(chunk),
                    "format": "json"
                }
                
                try:
                    # For metadata we don't pass the shared semaphore since it's only called directly
                    # but we can create a temporary one to use the retry logic.
                    temp_semaphore = asyncio.Semaphore(1)
                    response = await self._get_with_retry(client, params, temp_semaphore)
                    data = response.json()
                    
                    pages = data.get("query", {}).get("pages", {})
                    for page_id, page_info in pages.items():
                        if "missing" not in page_info:
                            title = page_info["title"]
                            metadata[title] = {
                                "page_id": page_info.get("pageid", 0),
                                "length": page_info.get("length", 0),
                                "last_edit": page_info.get("revisions", [{}])[0].get("timestamp", ""),
                                "url": page_info.get("fullurl", ""),
                                "extract": page_info.get("extract", "")
                            }
                except (httpx.RequestError, json.JSONDecodeError) as e:
                    # For metadata, we might just log and continue, but we'll raise an APIError here for strictness
                    raise APIError(f"Failed to fetch metadata for batch starting with {chunk[0]}: {e}") from e
                    
        return metadata

