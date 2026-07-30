"""Tests for the cache boundary interfaces."""

import tempfile
import unittest
import urllib.parse
from datetime import UTC, datetime, timedelta
from pathlib import Path

from collector.cache import Cache, CacheEntry, FilesystemCache
from collector.models import Article


class InMemoryCache:
    """A simple in-memory implementation of the Cache protocol for testing."""
    
    def __init__(self) -> None:
        self._store: dict[str, CacheEntry] = {}
        
    def get(self, title: str) -> CacheEntry | None:
        return self._store.get(title)
        
    def set(self, article: Article) -> None:
        self._store[article.title] = CacheEntry(
            article=article,
            cached_at=datetime.now(UTC)
        )
        
    def is_stale(self, title: str, max_age_seconds: int) -> bool:
        entry = self.get(title)
        if not entry:
            return True
        age = (datetime.now(UTC) - entry.cached_at).total_seconds()
        return age > max_age_seconds
        
    def invalidate(self, title: str) -> None:
        if title in self._store:
            del self._store[title]


class TestCacheProtocol(unittest.TestCase):
    """Test suite for the Cache protocol using an in-memory fake."""
    
    def setUp(self) -> None:
        self.cache: Cache = InMemoryCache()
        self.article = Article(
            title="Python",
            page_id=1,
            revision_id=2,
            content="Content",
            url="http://test.com"
        )
        
    def test_cache_miss(self) -> None:
        """Verifies that getting a non-existent item returns None."""
        self.assertIsNone(self.cache.get("Missing"))
        
    def test_cache_hit(self) -> None:
        """Verifies that saving and retrieving an item works."""
        self.cache.set(self.article)
        entry = self.cache.get("Python")
        
        self.assertIsNotNone(entry)
        if entry:
            self.assertEqual(entry.article.title, "Python")
            self.assertIsInstance(entry.cached_at, datetime)
            
    def test_cache_stale(self) -> None:
        """Verifies stale logic correctly calculates age."""
        # Item doesn't exist, so it should be considered stale
        self.assertTrue(self.cache.is_stale("Python", max_age_seconds=60))
        
        # Add item and verify it is fresh
        self.cache.set(self.article)
        self.assertFalse(self.cache.is_stale("Python", max_age_seconds=60))
        
        # Manually alter the cached_at time to make it old
        entry = self.cache.get("Python")
        if entry:
            entry.cached_at = datetime.now(UTC) - timedelta(seconds=120)
            
        self.assertTrue(self.cache.is_stale("Python", max_age_seconds=60))
        
    def test_cache_invalidate(self) -> None:
        """Verifies that invalidating an item removes it."""
        self.cache.set(self.article)
        self.assertIsNotNone(self.cache.get("Python"))
        
        self.cache.invalidate("Python")
        self.assertIsNone(self.cache.get("Python"))


class TestFilesystemCache(unittest.TestCase):
    """Test suite for the FilesystemCache implementation."""
    
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.cache_dir = Path(self.temp_dir.name)
        self.cache = FilesystemCache(self.cache_dir)
        self.article = Article(
            title="File System Cache Test",
            page_id=5,
            revision_id=10,
            content="Testing filesystem cache.",
            url="http://test.com/fs"
        )
        
    def tearDown(self) -> None:
        self.temp_dir.cleanup()
        
    def test_cache_miss(self) -> None:
        """Verifies that missing files return None."""
        self.assertIsNone(self.cache.get("Missing"))
        
    def test_cache_hit_and_persistence(self) -> None:
        """Verifies that storing an article actually writes to disk."""
        self.cache.set(self.article)
        entry = self.cache.get("File System Cache Test")
        
        self.assertIsNotNone(entry)
        if entry:
            self.assertEqual(entry.article.title, "File System Cache Test")
            self.assertEqual(entry.article.content, "Testing filesystem cache.")
            self.assertIsInstance(entry.cached_at, datetime)
            
    def test_cache_stale(self) -> None:
        """Verifies stale tracking reads from the file properly."""
        self.assertTrue(self.cache.is_stale("File System Cache Test", max_age_seconds=60))
        
        self.cache.set(self.article)
        self.assertFalse(self.cache.is_stale("File System Cache Test", max_age_seconds=60))
        
    def test_cache_invalidate(self) -> None:
        """Verifies cache deletion removes the file."""
        self.cache.set(self.article)
        self.assertIsNotNone(self.cache.get("File System Cache Test"))
        
        self.cache.invalidate("File System Cache Test")
        self.assertIsNone(self.cache.get("File System Cache Test"))
        
    def test_corrupted_cache(self) -> None:
        """Verifies a corrupt JSON cache file is ignored and doesn't crash."""
        safe_title = urllib.parse.quote_plus("Corrupt")
        path = self.cache_dir / f"{safe_title}.json"
        path.write_text("{invalid json", encoding="utf-8")
        
        self.assertIsNone(self.cache.get("Corrupt"))
