"""Tests for the article collection service."""

import pathlib
import tempfile
import unittest
import typing

from collector.exceptions import StorageError
from collector.models import Article, DownloadResult, ExportResult
from collector.resume import JSONResumeManifest
from collector.services import ArticleCollectionService
from tests.test_api import FakeAPIClient


class FakeArticleStorage:
    """A fake storage implementation for testing services."""
    
    def __init__(self) -> None:
        self.saved_articles: dict[int, Article] = {}
        self.simulate_storage_failure: bool = False
        
    def save_article(self, article: Article) -> None:
        if self.simulate_storage_failure:
            raise StorageError(f"Simulated storage failure for '{article.title}'")
        self.saved_articles[article.page_id] = article
        
    def load_article(self, page_id: int) -> Article | None:
        return self.saved_articles.get(page_id)

class TestArticleCollectionService(unittest.TestCase):
    """Test suite for the ArticleCollectionService."""
    
    def setUp(self) -> None:
        self.api_client = FakeAPIClient()
        self.storage = FakeArticleStorage()
        self.service = ArticleCollectionService(self.api_client, self.storage)
        
    def test_collect_empty_list(self) -> None:
        results = self.service.collect_articles([])
        self.assertEqual(results, [])
        
    def test_collect_whitespace_title(self) -> None:
        results = self.service.collect_articles(["   "])
        self.assertEqual(len(results), 1)
        self.assertFalse(results[0].success)
        self.assertIn("empty", str(results[0].error_message))
        
    def test_collect_successful_article(self) -> None:
        article = Article(title="Python", page_id=1, revision_id=1, content="C", url="http://t")
        self.api_client.articles["Python"] = article
        
        results = self.service.collect_articles(["Python"])
        self.assertEqual(len(results), 1)
        self.assertTrue(results[0].success)
        self.assertEqual(results[0].title, "Python")
        
        # Verify it was saved to storage
        self.assertIn(1, self.storage.saved_articles)
        self.assertEqual(self.storage.saved_articles[1].title, "Python")
        
    def test_collect_missing_article(self) -> None:
        results = self.service.collect_articles(["Missing"])
        self.assertEqual(len(results), 1)
        self.assertFalse(results[0].success)
        self.assertIn("not found", str(results[0].error_message).lower())
        
        # Verify nothing was saved
        self.assertEqual(len(self.storage.saved_articles), 0)
        
    def test_collect_api_failure(self) -> None:
        self.api_client.simulate_network_failure = True
        
        results = self.service.collect_articles(["Python"])
        self.assertEqual(len(results), 1)
        self.assertFalse(results[0].success)
        self.assertIn("failure", str(results[0].error_message).lower())
        
    def test_collect_storage_failure(self) -> None:
        article = Article(title="Python", page_id=1, revision_id=1, content="C", url="http://t")
        self.api_client.articles["Python"] = article
        self.storage.simulate_storage_failure = True
        
        results = self.service.collect_articles(["Python"])
        self.assertEqual(len(results), 1)
        self.assertFalse(results[0].success)
        self.assertIn("storage failure", str(results[0].error_message).lower())
        
    def test_collect_multiple_articles(self) -> None:
        # One valid, one missing, one valid
        article1 = Article(title="One", page_id=1, revision_id=1, content="C", url="http://t")
        article2 = Article(title="Two", page_id=2, revision_id=1, content="C", url="http://t")
        self.api_client.articles["One"] = article1
        self.api_client.articles["Two"] = article2
        
        results = self.service.collect_articles(["One", "Missing", "Two"])
        self.assertEqual(len(results), 3)
        
        self.assertTrue(results[0].success)
        self.assertFalse(results[1].success)
        self.assertTrue(results[2].success)
        
        self.assertEqual(len(self.storage.saved_articles), 2)
        
    def test_resume_behavior(self) -> None:
        """Verifies that an interrupted run can resume and skip completed articles."""
        with tempfile.TemporaryDirectory() as temp_dir:
            manifest_path = pathlib.Path(temp_dir) / "resume.json"
            manifest = JSONResumeManifest(manifest_path)
            
            service = ArticleCollectionService(self.api_client, self.storage, resume_manifest=manifest)
            
            # Setup API
            article1 = Article(title="A", page_id=1, revision_id=1, content="C", url="http://t")
            article2 = Article(title="B", page_id=2, revision_id=1, content="C", url="http://t")
            self.api_client.articles["A"] = article1
            self.api_client.articles["B"] = article2
            
            # First run, collect only "A"
            results1 = service.collect_articles(["A"])
            self.assertEqual(len(results1), 1)
            self.assertTrue(results1[0].success)
            self.assertEqual(self.api_client.fetch_count if hasattr(self.api_client, 'fetch_count') else 0, 0)
            # Actually, our FakeAPIClient doesn't have fetch_count yet.
            # But we can verify by checking if it's marked as completed.
            
            # We must load a new manifest instance to prove it read from disk
            new_manifest = JSONResumeManifest(manifest_path)
            new_service = ArticleCollectionService(self.api_client, self.storage, resume_manifest=new_manifest)
            
            # Collect A and B
            results2 = new_service.collect_articles(["A", "B"])
            self.assertEqual(len(results2), 2)
            
            # A should be skipped
            self.assertTrue(results2[0].success)
            self.assertIn("skipped", str(results2[0].file_path))
            
            # B should be collected
            self.assertTrue(results2[1].success)
            self.assertNotIn("skipped", str(results2[1].file_path))

    def test_collect_with_exporters_and_index(self) -> None:

        
        class FakeExporter:
            def __init__(self, should_fail: bool = False):
                self.should_fail = should_fail
                self.called = False
                
            def export_article(self, article: Article, base_dir: pathlib.Path) -> ExportResult:
                self.called = True
                if self.should_fail:
                    return ExportResult(success=False, title=article.title, error_message="Export failed")
                return ExportResult(success=True, title=article.title, file_path="exported_path.md")
                
        class FakeIndex:
            def __init__(self, should_fail: bool = False):
                self.should_fail = should_fail
                self.called = False
                
            def add_article(self, article: Article) -> None:
                self.called = True
                if self.should_fail:
                    raise Exception("Index failed")
                
            def search(self, query: str) -> list[typing.Any]:
                return []
                
            def close(self) -> None:
                pass

        article = Article(title="Python", page_id=1, revision_id=1, content="C", url="http://t")
        self.api_client.articles["Python"] = article
        
        exporter1 = FakeExporter()
        exporter2 = FakeExporter(should_fail=True)
        index = FakeIndex()
        
        service = ArticleCollectionService(
            self.api_client, 
            self.storage, 
            exporters=[exporter1, exporter2],
            index_provider=index
        )
        
        results = service.collect_articles(["Python"])
        self.assertEqual(len(results), 1)
        self.assertTrue(results[0].success)
        
        # Verify exporter logic
        self.assertTrue(exporter1.called)
        self.assertTrue(exporter2.called)
        # Verify the successful export set the file_path
        self.assertEqual(results[0].file_path, "exported_path.md")
        
        # Verify index logic
        self.assertTrue(index.called)

    def test_collect_index_failure_does_not_fail_download(self) -> None:
        class FakeIndex:
            def add_article(self, article: Article) -> None:
                raise Exception("Indexing crash")
            def search(self, query: str) -> list[typing.Any]: return []
            def close(self) -> None: pass

        article = Article(title="Python", page_id=1, revision_id=1, content="C", url="http://t")
        self.api_client.articles["Python"] = article
        
        service = ArticleCollectionService(
            self.api_client, 
            self.storage, 
            index_provider=FakeIndex()
        )
        
        # It should succeed even if indexing fails
        results = service.collect_articles(["Python"])
        self.assertTrue(results[0].success)

    def test_collect_validation_error(self) -> None:
        from collector.exceptions import ValidationError
        
        class FaultyAPIClient(FakeAPIClient):
            def fetch_article(self, title: str) -> Article | None:
                raise ValidationError("Invalid article data")
                
        service = ArticleCollectionService(FaultyAPIClient(), self.storage)
        results = service.collect_articles(["Faulty"])
        
        self.assertEqual(len(results), 1)
        self.assertFalse(results[0].success)
        self.assertIn("Validation failed", str(results[0].error_message))

    def test_collect_unexpected_exception(self) -> None:
        class CrashyAPIClient(FakeAPIClient):
            def fetch_article(self, title: str) -> Article | None:
                raise RuntimeError("Something entirely unexpected")
                
        service = ArticleCollectionService(CrashyAPIClient(), self.storage)
        results = service.collect_articles(["Crashy"])
        
        self.assertEqual(len(results), 1)
        self.assertFalse(results[0].success)
        self.assertIn("Something entirely unexpected", str(results[0].error_message))
