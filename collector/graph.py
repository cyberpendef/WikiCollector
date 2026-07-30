"""Graph analysis module for WikiCollector.

This module is responsible for traversing Wikipedia categories and building
a mathematical graph (nodes and edges) of the category hierarchy.
By building a graph, we can detect circular dependencies, find central
articles, and map the knowledge domain intelligently before downloading.
"""

import asyncio
import httpx
import networkx as nx

from collector.api import MediaWikiClient
from collector.models import Category
from collector.config import WikiCollectorConfig


class CategoryGraphBuilder:
    """Builds a Directed Acyclic Graph (DAG) of Wikipedia categories and articles.
    
    This class uses the MediaWiki API to fetch category members and NetworkX
    to map them as nodes and edges.
    """
    
    def __init__(self, api_client: MediaWikiClient) -> None:
        """Initializes the graph builder.
        
        Args:
            api_client: An instance of MediaWikiClient configured to fetch API data.
        """
        self.api_client = api_client
        # ^ Dependency injection allows us to mock the API client in tests if needed.
        
    async def build_graph(self, root_category: str, max_depth: int = 3) -> nx.DiGraph:
        """Asynchronously builds a category graph up to the given depth.
        
        Args:
            root_category: The starting category title (e.g., 'Category:Cybersecurity').
            max_depth: How deep to recursively follow subcategories.
            
        Returns:
            A networkx Directed Graph containing category and article nodes.
        """
        
        if not root_category.startswith("Category:"):
            root_category = f"Category:{root_category}"
            
        graph = nx.DiGraph()
        # ^ networkx.DiGraph represents a graph with directed edges (A -> B).
        
        # Add the root node
        graph.add_node(root_category, type="category", depth=0)
        
        visited_categories = set()
        queue = [(root_category, 0)]
        
        # 🏛️ CONCEPT: We use httpx.AsyncClient here so we can pool connections
        # across all concurrent category member fetches.
        # We also use a semaphore to prevent sending too many concurrent requests (avoiding HTTP 429).
        semaphore = asyncio.Semaphore(5)
        
        async with httpx.AsyncClient(timeout=self.api_client.config.api.timeout_seconds, headers=self.api_client.headers) as client:
            
            while queue:
                current_batch = queue
                queue = []
                tasks = []
                
                for cat_title, current_depth in current_batch:
                    if cat_title in visited_categories:
                        continue
                    visited_categories.add(cat_title)
                    
                    # Create a dummy Category object to hold the fetched members
                    cat_obj = Category(title=cat_title, page_id=0)
                    
                    # Schedule the API fetch task
                    tasks.append(
                        self._process_category(client, cat_title, cat_obj, current_depth, graph, semaphore)
                    )
                
                if tasks:
                    # Run all API requests in the current depth layer concurrently
                    subcats_lists = await asyncio.gather(*tasks)
                    
                    # Add newly discovered subcategories to the queue for the next iteration
                    for parent_depth, subcats in subcats_lists:
                        if parent_depth < max_depth:
                            for subcat in subcats:
                                if subcat not in visited_categories:
                                    queue.append((subcat, parent_depth + 1))
                                    
        # Break cycles to ensure the graph is a Directed Acyclic Graph (DAG)
        # 🏛️ CONCEPT: Wikipedia categorizes are notoriously messy and often loop.
        # We find cycles and remove the back-edge to keep it a pure DAG.
        try:
            while True:
                cycle = nx.find_cycle(graph, orientation="original")
                # Remove the last edge in the cycle
                graph.remove_edge(cycle[-1][0], cycle[-1][1])
        except nx.NetworkXNoCycle:
            pass  # No more cycles found!
            
        return graph

    async def _process_category(
        self, 
        client: httpx.AsyncClient, 
        cat_title: str, 
        cat_obj: Category, 
        current_depth: int, 
        graph: nx.DiGraph,
        semaphore: asyncio.Semaphore
    ) -> tuple[int, list[str]]:
        """Helper to fetch members and add them to the graph."""
        
        # Call the public fetch_category_members_async on the MediaWikiClient
        await self.api_client.fetch_category_members_async(client, cat_title, cat_obj, semaphore)
        
        for article in cat_obj.articles:
            graph.add_node(article, type="article")
            graph.add_edge(cat_title, article)
            
        for subcat in cat_obj.subcategories:
            graph.add_node(subcat, type="category", depth=current_depth + 1)
            graph.add_edge(cat_title, subcat)
            
        return (current_depth, cat_obj.subcategories)
