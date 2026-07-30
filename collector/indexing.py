"""Indexing and search boundaries for WikiCollector.

This module will hold interfaces and implementations for local indexes,
including SQLite metadata tables and future full-text search.

Indexing is separate from storage because storing an article and searching over
articles are related but different responsibilities.
"""

from typing import Protocol

from collector.models import Article, SearchResult


class IndexProvider(Protocol):
    """Protocol defining how articles are indexed and searched.
    
    This abstraction allows the core system to use different indexing backends
    (like SQLite, Elasticsearch, or a simple in-memory list) without changing
    the business logic.
    """
    
    def add_article(self, article: Article) -> None:
        """Adds or updates an article in the index.
        
        Args:
            article: The domain model containing the article data to index.
        """
        ...
        
    def search(self, query: str) -> list[SearchResult]:
        """Searches the index for articles matching the query.
        
        Args:
            query: The search term or phrase.
            
        Returns:
            A list of SearchResult models matching the query.
        """
        ...
        
    def close(self) -> None:
        """Closes the index and releases any underlying resources (like database connections)."""
        ...


import logging
import pathlib
import sqlite3

logger = logging.getLogger(__name__)

class SQLiteIndex:
    """An SQLite-backed implementation of the IndexProvider protocol.
    
    This index stores article metadata in a local SQLite database, allowing
    fast queries without loading every JSON file from the filesystem.
    """
    
    def __init__(self, db_path: pathlib.Path) -> None:
        """Initializes the SQLite index.
        
        Args:
            db_path: The path to the SQLite database file.
        """
        self.db_path = db_path
        # We ensure the parent directory exists before creating the DB
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        
        # 🏛️ CONCEPT: SQLite is built into Python. We connect to a local file.
        # check_same_thread=False allows us to pass the connection across threads if needed,
        # but we must be careful with concurrent writes.
        self.conn = sqlite3.connect(self.db_path, check_same_thread=False)
        self._initialize_schema()
        
    def _initialize_schema(self) -> None:
        """Creates the necessary tables if they do not already exist."""
        cursor = self.conn.cursor()
        
        # We create a simple table for metadata. 
        # FTS (Full Text Search) might be added in a future iteration.
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS articles (
                page_id INTEGER PRIMARY KEY,
                title TEXT NOT NULL,
                url TEXT NOT NULL
            )
        ''')
        self.conn.commit()
        
    def add_article(self, article: Article) -> None:
        """Adds or updates an article in the SQLite database.
        
        Args:
            article: The article to index.
        """
        cursor = self.conn.cursor()
        
        # ⚠️ BEST PRACTICE: Always use parameterized queries (?) to prevent SQL injection,
        # even when trusting the data source.
        cursor.execute('''
            INSERT OR REPLACE INTO articles (page_id, title, url)
            VALUES (?, ?, ?)
        ''', (article.page_id, article.title, article.url))
        
        self.conn.commit()
        logger.debug(f"Indexed article: {article.title}")
        
    def search(self, query: str) -> list[SearchResult]:
        """Searches the SQLite database for articles matching the query.
        
        Args:
            query: The search term or phrase.
            
        Returns:
            A list of SearchResult models matching the query in their title.
        """
        if not query.strip():
            return []
            
        cursor = self.conn.cursor()
        
        # Simple LIKE search. The % signs act as wildcards.
        like_query = f"%{query}%"
        
        cursor.execute('''
            SELECT page_id, title FROM articles
            WHERE title LIKE ?
            LIMIT 50
        ''', (like_query,))
        
        results = []
        for row in cursor.fetchall():
            page_id, title = row
            results.append(SearchResult(
                page_id=page_id,
                title=title,
                snippet=None # Basic SQLite LIKE doesn't easily provide snippets
            ))
            
        return results
        
    def close(self) -> None:
        """Closes the SQLite database connection."""
        self.conn.close()

