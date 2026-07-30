"""Tests for the Storage boundaries and implementations."""

import pathlib
import tempfile
import unittest

from collector.exceptions import StorageError, ValidationError
from collector.models import Article
from collector.storage import ArticleStorage, FilesystemArticleStorage


class FakeArticleStorage:
    """An in-memory fake implementation of ArticleStorage for testing services.
    
    This allows services to test their logic without writing to the disk.
    """
    
    def __init__(self) -> None:
        self.articles: dict[int, Article] = {}
        self.should_fail = False
        
    def save_article(self, article: Article) -> None:
        if self.should_fail:
            raise StorageError("Simulated storage failure")
        self.articles[article.page_id] = article
        
    def load_article(self, page_id: int) -> Article | None:
        if self.should_fail:
            raise StorageError("Simulated storage failure")
        return self.articles.get(page_id)


class TestStorageInterfaces(unittest.TestCase):
    """Test suite for the storage interface concepts."""
    
    def test_fake_implements_protocol(self) -> None:
        """Verifies that FakeArticleStorage matches the structural protocol."""
        storage: ArticleStorage = FakeArticleStorage()
        self.assertIsInstance(storage, FakeArticleStorage)
        
    def test_fake_storage_saves_and_loads(self) -> None:
        """Verifies the basic contract of the fake storage."""
        storage = FakeArticleStorage()
        article = Article(
            title="Test",
            page_id=1,
            revision_id=1,
            content="Content",
            url="http://test"
        )
        
        storage.save_article(article)
        loaded = storage.load_article(1)
        
        self.assertEqual(loaded, article)
        
    def test_fake_storage_returns_none_for_missing(self) -> None:
        """Verifies that loading a missing article returns None."""
        storage = FakeArticleStorage()
        loaded = storage.load_article(999)
        
        self.assertIsNone(loaded)


class TestFilesystemArticleStorage(unittest.TestCase):
    """Test suite for the FilesystemArticleStorage implementation."""
    
    def setUp(self) -> None:
        """Set up a temporary directory for each test."""
        # We use tempfile.TemporaryDirectory so the filesystem is cleaned up automatically.
        self.temp_dir = tempfile.TemporaryDirectory()
        self.base_path = pathlib.Path(self.temp_dir.name)
        self.storage = FilesystemArticleStorage(self.base_path)
        
        self.article = Article(
            title="Test File",
            page_id=42,
            revision_id=100,
            content="Hello world",
            url="http://example.com"
        )
        
    def tearDown(self) -> None:
        """Clean up the temporary directory."""
        self.temp_dir.cleanup()
        
    def test_save_and_load_article(self) -> None:
        """Verifies that an article can be saved and retrieved accurately."""
        self.storage.save_article(self.article)
        
        loaded = self.storage.load_article(42)
        self.assertIsNotNone(loaded)
        self.assertEqual(loaded, self.article)
        
    def test_load_missing_article_returns_none(self) -> None:
        """Verifies that requesting an unknown article returns None."""
        loaded = self.storage.load_article(999)
        self.assertIsNone(loaded)
        
    def test_save_creates_directory(self) -> None:
        """Verifies that save_article creates the base directory if it doesn't exist."""
        # We point to a nested non-existent directory.
        nested_path = self.base_path / "deep" / "nested"
        storage = FilesystemArticleStorage(nested_path)
        
        storage.save_article(self.article)
        self.assertTrue(nested_path.exists())
        self.assertTrue((nested_path / "article_42.json").exists())

    def test_load_corrupted_json_raises_storage_error(self) -> None:
        """Verifies that malformed JSON raises our project-specific error."""
        self.storage.save_article(self.article)
        file_path = self.base_path / "article_42.json"
        
        # Corrupt the file
        with open(file_path, "w", encoding="utf-8") as f:
            f.write("{ bad json ")
            
        with self.assertRaises(StorageError):
            self.storage.load_article(42)

    def test_load_invalid_domain_data_raises_validation_error(self) -> None:
        """Verifies that logically invalid data in storage raises ValidationError."""
        self.storage.save_article(self.article)
        file_path = self.base_path / "article_42.json"
        
        # Corrupt the data logically (empty title)
        with open(file_path, "w", encoding="utf-8") as f:
            f.write('{"title": "", "page_id": 42, "revision_id": 100, "content": "X", "url": "http://example.com"}')
            
        # This distinguishes missing pages (which return None) from bad data
        # (which raise ValidationError).
        with self.assertRaises(ValidationError):
            self.storage.load_article(42)
