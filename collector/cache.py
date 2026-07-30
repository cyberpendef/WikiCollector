"""Cache boundaries for WikiCollector.

This module defines how downloaded articles are temporarily stored and retrieved
to reduce API calls and enable resumable workflows.
"""

import dataclasses
import json
import logging
import urllib.parse
from datetime import UTC, datetime
from pathlib import Path
from typing import Protocol

from collector.models import Article

logger = logging.getLogger(__name__)


@dataclasses.dataclass
class CacheEntry:
    """Represents an item stored in the cache.
    
    Attributes:
        article: The domain model that was cached.
        cached_at: The timestamp when this entry was saved.
    """
    article: Article
    cached_at: datetime


class Cache(Protocol):
    """Protocol defining how API responses are cached.
    
    This abstraction allows the core services to use in-memory caches for testing
    or filesystem caches for real runs without changing the orchestration logic.
    """
    
    def get(self, title: str) -> CacheEntry | None:
        """Retrieves an article from the cache by its title.
        
        Args:
            title: The title of the article.
            
        Returns:
            The CacheEntry if found, otherwise None.
        """
        ...
        
    def set(self, article: Article) -> None:
        """Saves an article to the cache.
        
        Args:
            article: The article domain model to cache.
        """
        ...
        
    def is_stale(self, title: str, max_age_seconds: int) -> bool:
        """Determines if a cached entry is older than a specified maximum age.
        
        Args:
            title: The title of the article.
            max_age_seconds: The maximum allowed age in seconds.
            
        Returns:
            True if the entry does not exist or is older than max_age_seconds.
            False if the entry exists and is fresh.
        """
        ...
        
    def invalidate(self, title: str) -> None:
        """Removes a specific article from the cache.
        
        Args:
            title: The title of the article to remove.
        """
        ...


class FilesystemCache:
    """A cache implementation that stores articles as JSON files on the filesystem.
    
    This class satisfies the Cache protocol and persists data between runs.
    """
    
    def __init__(self, cache_dir: Path) -> None:
        """Initializes the cache and ensures the directory exists.
        
        Args:
            cache_dir: The directory to store cache files in.
        """
        self.cache_dir = cache_dir
        # ^ CONCEPT: We store the directory path.
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        # ^ Ensures the cache directory exists, creating parents if needed.
        
    def _get_cache_path(self, title: str) -> Path:
        """Generates a safe filename for the given title.
        
        Args:
            title: The article title.
            
        Returns:
            The Path where this article's cache should be stored.
        """
        safe_title = urllib.parse.quote_plus(title)
        # ^ CONCEPT: URL encoding safely handles characters like spaces or slashes.
        return self.cache_dir / f"{safe_title}.json"
        
    def get(self, title: str) -> CacheEntry | None:
        """Retrieves an article from the filesystem cache.
        
        Args:
            title: The title of the article.
            
        Returns:
            The CacheEntry if found and valid, otherwise None.
        """
        path = self._get_cache_path(title)
        if not path.exists():
            return None
            
        try:
            with open(path, encoding='utf-8') as f:
                data = json.load(f)
                
            article = Article(**data['article'])
            cached_at = datetime.fromisoformat(data['cached_at'])
            
            return CacheEntry(article=article, cached_at=cached_at)
        except (json.JSONDecodeError, KeyError, TypeError, ValueError) as e:
            # ^ Catching specific parsing or key errors in case the cache file is corrupted.
            logger.warning(f"Corrupted cache file for '{title}': {e}")
            return None
            
    def set(self, article: Article) -> None:
        """Saves an article to the filesystem cache as JSON.
        
        Args:
            article: The article domain model to cache.
        """
        path = self._get_cache_path(article.title)
        cached_at = datetime.now(UTC)
        
        data = {
            'article': dataclasses.asdict(article),
            'cached_at': cached_at.isoformat()
        }
        
        try:
            with open(path, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
                # ^ CONCEPT: dump serializes the dictionary to a JSON file.
        except OSError as e:
            logger.error(f"Failed to write cache for '{article.title}': {e}")
            
    def is_stale(self, title: str, max_age_seconds: int) -> bool:
        """Determines if a cached file is older than max_age_seconds.
        
        Args:
            title: The title of the article.
            max_age_seconds: The maximum allowed age in seconds.
            
        Returns:
            True if the entry does not exist or is older than max_age_seconds.
            False if it exists and is fresh.
        """
        entry = self.get(title)
        if not entry:
            return True
            
        age = (datetime.now(UTC) - entry.cached_at).total_seconds()
        return age > max_age_seconds
        
    def invalidate(self, title: str) -> None:
        """Removes a cache file from the filesystem.
        
        Args:
            title: The title of the article to remove.
        """
        path = self._get_cache_path(title)
        if path.exists():
            try:
                path.unlink()
                # ^ CONCEPT: unlink deletes a file using pathlib.
            except OSError as e:
                logger.error(f"Failed to invalidate cache for '{title}': {e}")
