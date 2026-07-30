"""Tests for the core domain models in WikiCollector."""

import unittest

# ^ The `unittest` module is Python's built-in testing framework.
from collector.exceptions import ValidationError
from collector.models import Article, Category, DownloadResult, ExportResult, MediaAsset

# ^ Imports the models and the specific exception they raise on invalid data.

class TestArticleModel(unittest.TestCase):
    """Test suite for the Article domain model."""
    
    def test_article_valid_creation(self) -> None:
        """Verifies that an Article can be created with valid data."""
        article = Article(
            title="Python",
            page_id=123,
            revision_id=456,
            content="Python is a language.",
            url="https://en.wikipedia.org/wiki/Python"
        )
        self.assertEqual(article.title, "Python")
        self.assertEqual(article.page_id, 123)
        self.assertEqual(article.revision_id, 456)
        self.assertEqual(article.content, "Python is a language.")
        self.assertEqual(article.url, "https://en.wikipedia.org/wiki/Python")
        
    def test_article_strips_whitespace(self) -> None:
        """Verifies that strings are stripped of leading/trailing whitespace."""
        article = Article(
            title="  Python  ",
            page_id=123,
            revision_id=456,
            content="  Content  ",
            url="  https://test.com  "
        )
        self.assertEqual(article.title, "Python")
        self.assertEqual(article.content, "Content")
        self.assertEqual(article.url, "https://test.com")
        
    def test_article_empty_title_raises_error(self) -> None:
        """Verifies that an empty title raises ValidationError."""
        with self.assertRaisesRegex(ValidationError, "cannot be empty"):
            Article(title="", page_id=1, revision_id=1, content="C", url="http://test")
            
    def test_article_invalid_ids_raise_error(self) -> None:
        """Verifies that invalid page or revision IDs raise ValidationError."""
        with self.assertRaisesRegex(ValidationError, "positive integer"):
            Article(title="T", page_id=0, revision_id=1, content="C", url="http://test")
        with self.assertRaisesRegex(ValidationError, "positive integer"):
            Article(title="T", page_id=1, revision_id=-1, content="C", url="http://test")
            
    def test_article_empty_content_raises_error(self) -> None:
        """Verifies that empty content raises ValidationError."""
        with self.assertRaisesRegex(ValidationError, "cannot be empty"):
            Article(title="T", page_id=1, revision_id=1, content="   ", url="http://test")
            
    def test_article_invalid_url_raises_error(self) -> None:
        """Verifies that an invalid URL raises ValidationError."""
        with self.assertRaisesRegex(ValidationError, "HTTP/HTTPS URL"):
            Article(title="T", page_id=1, revision_id=1, content="C", url="ftp://test")

class TestCategoryModel(unittest.TestCase):
    """Test suite for the Category domain model."""
    
    def test_category_valid_creation(self) -> None:
        """Verifies that a Category can be created with valid data."""
        cat = Category(
            title="Category:Python",
            page_id=789,
            subcategories=["Category:Python_libraries"],
            articles=["Requests"]
        )
        self.assertEqual(cat.title, "Category:Python")
        self.assertEqual(cat.page_id, 789)
        self.assertEqual(len(cat.subcategories), 1)
        self.assertEqual(len(cat.articles), 1)
        
    def test_category_default_lists(self) -> None:
        """Verifies that subcategories and articles default to empty lists."""
        cat = Category(title="T", page_id=1)
        self.assertEqual(cat.subcategories, [])
        self.assertEqual(cat.articles, [])
        
    def test_category_invalid_data(self) -> None:
        """Verifies validation logic for Categories."""
        with self.assertRaisesRegex(ValidationError, "cannot be empty"):
            Category(title="  ", page_id=1)
        with self.assertRaisesRegex(ValidationError, "negative"):
            Category(title="Category:Python", page_id=-1)

class TestMediaAssetModel(unittest.TestCase):
    """Test suite for the MediaAsset domain model."""
    
    def test_media_asset_valid_creation(self) -> None:
        """Verifies MediaAsset creation."""
        asset = MediaAsset(filename="logo.png", url="http://test/logo.png")
        self.assertEqual(asset.filename, "logo.png")
        self.assertIsNone(asset.content_type)
        
    def test_media_asset_invalid_data(self) -> None:
        """Verifies MediaAsset validation."""
        with self.assertRaisesRegex(ValidationError, "cannot be empty"):
            MediaAsset(filename="", url="http://test")
        with self.assertRaisesRegex(ValidationError, "HTTP/HTTPS"):
            MediaAsset(filename="f", url="invalid")

class TestDownloadResultModel(unittest.TestCase):
    """Test suite for the DownloadResult domain model."""
    
    def test_download_result_success(self) -> None:
        """Verifies valid successful result."""
        result = DownloadResult(success=True, title="T", file_path="/tmp/t.md")
        self.assertTrue(result.success)
        
    def test_download_result_failure(self) -> None:
        """Verifies valid failure result."""
        result = DownloadResult(success=False, title="T", error_message="Network timeout")
        self.assertFalse(result.success)
        
    def test_download_result_invalid_state(self) -> None:
        """Verifies validation rules for DownloadResult state."""
        with self.assertRaisesRegex(ValidationError, "must include a file_path"):
            DownloadResult(success=True, title="T")
            
        with self.assertRaisesRegex(ValidationError, "must include an error_message"):
            DownloadResult(success=False, title="T")


class TestExportResultModel(unittest.TestCase):
    """Test suite for the ExportResult domain model."""
    
    def test_export_result_success(self) -> None:
        """Verifies valid successful result."""
        result = ExportResult(success=True, title="T", file_path="/tmp/t.md")
        self.assertTrue(result.success)
        
    def test_export_result_failure(self) -> None:
        """Verifies valid failure result."""
        result = ExportResult(success=False, title="T", error_message="Disk full")
        self.assertFalse(result.success)
        
    def test_export_result_invalid_state(self) -> None:
        """Verifies validation rules for ExportResult state."""
        with self.assertRaisesRegex(ValidationError, "must include a file_path"):
            ExportResult(success=True, title="T")
            
        with self.assertRaisesRegex(ValidationError, "must include an error_message"):
            ExportResult(success=False, title="T")
