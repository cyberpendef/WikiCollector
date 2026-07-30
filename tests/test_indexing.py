"""Tests for the indexing abstractions and implementations."""

import unittest

from collector.indexing import IndexProvider
from collector.models import Article, SearchResult


class DummyIndex(IndexProvider):
    """A minimal, in-memory implementation of IndexProvider for testing."""
    
    def __init__(self) -> None:
        self.articles: dict[int, Article] = {}
        self.closed = False
        
    def add_article(self, article: Article) -> None:
        if self.closed:
            raise RuntimeError("Index is closed.")
        self.articles[article.page_id] = article
        
    def search(self, query: str) -> list[SearchResult]:
        if self.closed:
            raise RuntimeError("Index is closed.")
            
        results = []
        lower_query = query.lower()
        for article in self.articles.values():
            if lower_query in article.title.lower() or lower_query in article.content.lower():
                results.append(SearchResult(
                    page_id=article.page_id,
                    title=article.title,
                    snippet=f"Match in {article.title}"
                ))
        return results
        
    def close(self) -> None:
        self.closed = True


class TestIndexingProtocol(unittest.TestCase):
    """Test suite to ensure the IndexProvider abstraction works as expected."""
    
    def setUp(self) -> None:
        self.index = DummyIndex()
        self.article1 = Article(
            title="Python (programming language)",
            page_id=123,
            revision_id=456,
            content="Python is a dynamically typed language.",
            url="https://en.wikipedia.org/wiki/Python"
        )
        self.article2 = Article(
            title="Snake",
            page_id=124,
            revision_id=457,
            content="A snake is a reptile.",
            url="https://en.wikipedia.org/wiki/Snake"
        )
        
    def test_dummy_index_adds_and_searches(self) -> None:
        self.index.add_article(self.article1)
        self.index.add_article(self.article2)
        
        # Search by title match
        results = self.index.search("Python")
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0].title, "Python (programming language)")
        self.assertEqual(results[0].page_id, 123)
        
        # Search by content match
        results2 = self.index.search("reptile")
        self.assertEqual(len(results2), 1)
        self.assertEqual(results2[0].title, "Snake")
        
        # Search with no match
        results3 = self.index.search("Ruby")
        self.assertEqual(len(results3), 0)
        
    def test_dummy_index_close(self) -> None:
        self.index.close()
        self.assertTrue(self.index.closed)
        
        with self.assertRaises(RuntimeError):
            self.index.search("test")


import pathlib
import tempfile

from collector.indexing import SQLiteIndex


class TestSQLiteIndex(unittest.TestCase):
    """Test suite for the SQLiteIndex implementation."""
    
    def setUp(self) -> None:
        # Create a temporary directory for the test DB
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = pathlib.Path(self.temp_dir.name) / "test_index.db"
        self.index = SQLiteIndex(self.db_path)
        
        self.article1 = Article(
            title="SQLite",
            page_id=1,
            revision_id=1,
            content="SQLite is a C-language library.",
            url="https://en.wikipedia.org/wiki/SQLite"
        )
        self.article2 = Article(
            title="Database",
            page_id=2,
            revision_id=1,
            content="A database is an organized collection of data.",
            url="https://en.wikipedia.org/wiki/Database"
        )
        
    def tearDown(self) -> None:
        self.index.close()
        self.temp_dir.cleanup()
        
    def test_add_and_search_article(self) -> None:
        self.index.add_article(self.article1)
        self.index.add_article(self.article2)
        
        # Search for exact word
        results = self.index.search("SQLite")
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0].title, "SQLite")
        self.assertEqual(results[0].page_id, 1)
        
        # Search case-insensitive substring
        results_lower = self.index.search("data")
        self.assertEqual(len(results_lower), 1)
        self.assertEqual(results_lower[0].title, "Database")
        
        # Empty search
        self.assertEqual(len(self.index.search("")), 0)
        
        # No match
        self.assertEqual(len(self.index.search("MySQL")), 0)
        
    def test_add_article_replaces_existing(self) -> None:
        self.index.add_article(self.article1)
        
        # Create a newer version of the same article
        updated_article = Article(
            title="SQLite Updated",
            page_id=1, # Same page_id
            revision_id=2,
            content="Updated content.",
            url="https://en.wikipedia.org/wiki/SQLite"
        )
        self.index.add_article(updated_article)
        
        # Search for "SQLite" should match the updated title
        results = self.index.search("SQLite")
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0].title, "SQLite Updated")
        
    def test_schema_created(self) -> None:
        # Verify the file was created
        self.assertTrue(self.db_path.exists())

