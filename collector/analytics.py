"""Data Science Analytics module for WikiCollector.

This module consumes the Graph representation and metadata from the collector,
using pandas to generate statistics, identify anomalies, and prepare 
data-driven summaries before large-scale downloading occurs.
"""

import pandas as pd
import networkx as nx
from typing import Any, Dict


class KnowledgeGraphAnalytics:
    """Analyzes a networkx Wikipedia Category graph using pandas DataFrames.
    
    This helps the user understand the size, scale, and structure of the 
    domain they are about to download, enabling better pruning and filtering.
    """
    
    def __init__(self, graph: nx.DiGraph, metadata: Dict[str, Dict[str, Any]]) -> None:
        """Initializes the analytics engine.
        
        Args:
            graph: A networkx Directed Acyclic Graph of the domain.
            metadata: A dictionary mapping article titles to their metadata 
                      (e.g. {'Python': {'length': 12000, 'last_edit': '...'}}).
        """
        self.graph = graph
        self.metadata = metadata
        
        # 🏛️ CONCEPT: We convert our graph and metadata into a pandas DataFrame.
        # DataFrames are highly optimized 2D tables (like Excel spreadsheets) 
        # that make filtering, grouping, and statistical operations extremely fast.
        self.df = self._build_dataframe()
        
    def _build_dataframe(self) -> pd.DataFrame:
        """Converts graph nodes and metadata into a centralized pandas DataFrame."""
        
        rows = []
        for node, data in self.graph.nodes(data=True):
            node_type = data.get("type", "unknown")
            # Only focus on articles for sizing metrics
            if node_type == "article":
                meta = self.metadata.get(node, {})
                
                # In-degree represents how many parent categories link to this article
                in_degree = self.graph.in_degree(node) if node in self.graph else 0
                
                rows.append({
                    "title": node,
                    "type": node_type,
                    "length": meta.get("length", 0),
                    "last_edit": meta.get("last_edit", ""),
                    "in_degree": in_degree
                })
                
        # Create a DataFrame from the collected rows
        return pd.DataFrame(rows)
        
    def get_summary_statistics(self) -> Dict[str, Any]:
        """Generates a high-level summary of the dataset.
        
        Returns:
            A dictionary containing key metrics like total size, count, etc.
        """
        if self.df.empty:
            return {
                "total_articles": 0,
                "total_size_bytes": 0,
                "average_size_bytes": 0
            }
            
        return {
            "total_articles": len(self.df),
            "total_size_bytes": int(self.df["length"].sum()),
            "average_size_bytes": int(self.df["length"].mean()),
        }
        
    def get_top_largest_articles(self, n: int = 5) -> pd.DataFrame:
        """Finds the N largest articles in the dataset.
        
        Args:
            n: Number of articles to return.
            
        Returns:
            A DataFrame containing the largest articles.
        """
        if self.df.empty:
            return pd.DataFrame()
            
        # 🏛️ BEST PRACTICE: pandas 'nlargest' is much faster than sorting the entire DataFrame.
        return self.df.nlargest(n, "length")[["title", "length", "in_degree"]]
        
    def get_most_linked_articles(self, n: int = 5) -> pd.DataFrame:
        """Finds the articles belonging to the most categories (highest in-degree).
        
        Args:
            n: Number of articles to return.
            
        Returns:
            A DataFrame containing the most linked articles.
        """
        if self.df.empty:
            return pd.DataFrame()
            
        return self.df.nlargest(n, "in_degree")[["title", "length", "in_degree"]]
