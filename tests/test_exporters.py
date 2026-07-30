"""Tests for the exporter boundary interfaces."""

import pathlib
import tempfile
import unittest

from collector.exporters import Exporter, MarkdownExporter, ObsidianExporter
from collector.models import Article, ExportResult


class FakeExporter:
    """A fake implementation of Exporter for testing services.
    
    This avoids writing real files to disk.
    """
    
    def __init__(self) -> None:
        self.simulate_failure: bool = False
        
    def export_article(self, article: Article, output_dir: pathlib.Path) -> ExportResult:
        if self.simulate_failure:
            return ExportResult(
                success=False,
                title=article.title,
                error_message="Simulated export failure"
            )
            
        return ExportResult(
            success=True,
            title=article.title,
            file_path=str(output_dir / f"{article.page_id}.txt")
        )


class TestExporterProtocol(unittest.TestCase):
    """Test suite for the Exporter protocol and fakes."""
    
    def test_fake_exporter_implements_protocol(self) -> None:
        """Verifies that FakeExporter is a valid Exporter."""
        exporter: Exporter = FakeExporter()
        self.assertIsInstance(exporter, FakeExporter)
        
    def test_fake_exporter_success(self) -> None:
        """Verifies that the fake can simulate a successful export."""
        exporter = FakeExporter()
        article = Article(title="Test", page_id=1, revision_id=1, content="C", url="http://t")
        result = exporter.export_article(article, pathlib.Path("/tmp"))
        
        self.assertTrue(result.success)
        self.assertEqual(result.title, "Test")
        self.assertEqual(result.file_path, "/tmp/1.txt")
        
    def test_fake_exporter_failure(self) -> None:
        """Verifies that the fake can simulate an export failure."""
        exporter = FakeExporter()
        exporter.simulate_failure = True
        article = Article(title="Test", page_id=1, revision_id=1, content="C", url="http://t")
        result = exporter.export_article(article, pathlib.Path("/tmp"))
        
        self.assertFalse(result.success)
        self.assertEqual(result.error_message, "Simulated export failure")


class TestMarkdownExporter(unittest.TestCase):
    """Test suite for the MarkdownExporter."""
    
    def setUp(self) -> None:
        self.exporter = MarkdownExporter()
        self.article = Article(
            title="Python (programming language)",
            page_id=123,
            revision_id=456,
            content="Python is great.",
            url="http://test.com"
        )
        
    def test_sanitize_filename(self) -> None:
        """Verifies that titles are sanitized correctly for filesystems."""
        self.assertEqual(self.exporter._sanitize_filename("Normal Title"), "Normal_Title.md")
        self.assertEqual(self.exporter._sanitize_filename("Title / With \\ Bad : Chars"), "Title__With__Bad__Chars.md")
        self.assertEqual(self.exporter._sanitize_filename("???"), "article.md")
        
    def test_wikitext_to_markdown(self) -> None:
        """Verifies that basic Wikitext formatting is converted to Markdown."""
        wikitext = "== Header ==\n'''Bold text''' and ''Italic text''\n[http://example.com Link]"
        markdown = self.exporter._wikitext_to_markdown(wikitext)
        self.assertIn("## Header", markdown)
        self.assertIn("**Bold text**", markdown)
        self.assertIn("*Italic text*", markdown)
        self.assertIn("[Link](http://example.com)", markdown)
        
    def test_export_success(self) -> None:
        """Verifies that Markdown files are created with correct content."""
        with tempfile.TemporaryDirectory() as temp_dir:
            output_dir = pathlib.Path(temp_dir)
            result = self.exporter.export_article(self.article, output_dir)
            
            self.assertTrue(result.success)
            self.assertEqual(result.title, "Python (programming language)")
            self.assertTrue(result.file_path is not None)
            assert result.file_path is not None
            self.assertTrue(str(result.file_path).endswith("Python_programming_language.md"))
            
            assert result.file_path is not None
            with open(str(result.file_path), encoding="utf-8") as f:
                content = f.read()
                
            self.assertIn("# Python (programming language)", content)
            self.assertIn("**Source:** http://test.com", content)
            self.assertIn("**Revision ID:** 456", content)
            self.assertIn("Python is great.", content)
            
    def test_export_failure(self) -> None:
        """Verifies that filesystem errors are caught and returned as failures."""
        from unittest.mock import patch
        
        with tempfile.TemporaryDirectory() as temp_dir:
            output_dir = pathlib.Path(temp_dir)
            
            # Mock 'open' to raise an IOError to simulate permission or disk errors.
            with patch("builtins.open", side_effect=OSError("Permission denied")):
                result = self.exporter.export_article(self.article, output_dir)
                
            self.assertFalse(result.success)
            self.assertEqual(result.title, "Python (programming language)")
            self.assertIn("Failed to write Markdown file", str(result.error_message))
            self.assertIn("Permission denied", str(result.error_message))


class TestObsidianExporter(unittest.TestCase):
    """Test suite for the ObsidianExporter."""
    
    def setUp(self) -> None:
        self.exporter = ObsidianExporter()
        self.article = Article(
            title='Python "Guide"',
            page_id=123,
            revision_id=456,
            content="Python is great.",
            url="http://test.com"
        )
        
    def test_obsidian_wikitext_conversion(self) -> None:
        """Verifies that MediaWiki categories are converted to Obsidian tags."""
        wikitext = "Some text.\n[[Category:Python programming]]\n[[Category:Cybersecurity]]"
        markdown = self.exporter._wikitext_to_markdown(wikitext)
        self.assertIn("#category/Python_programming", markdown)
        self.assertIn("#category/Cybersecurity", markdown)
        
    def test_export_success_with_frontmatter(self) -> None:
        """Verifies that YAML frontmatter is correctly formatted and content is written."""
        with tempfile.TemporaryDirectory() as temp_dir:
            output_dir = pathlib.Path(temp_dir)
            result = self.exporter.export_article(self.article, output_dir)
            
            self.assertTrue(result.success)
            
            # Read the generated file
            assert result.file_path is not None
            with open(str(result.file_path), encoding="utf-8") as f:
                content = f.read()
                
            # Verify YAML frontmatter
            self.assertTrue(content.startswith("---\n"))
            self.assertIn('title: "Python \\"Guide\\""', content)
            self.assertIn('source: "http://test.com"', content)
            self.assertIn('revision_id: 456', content)
            self.assertIn('tags: [wikicollector]', content)
            
            # Verify body content
            self.assertIn('# Python "Guide"', content)
            self.assertIn("Python is great.", content)
            
    def test_export_failure(self) -> None:
        """Verifies that filesystem errors are caught and returned as failures."""
        from unittest.mock import patch
        
        with tempfile.TemporaryDirectory() as temp_dir:
            output_dir = pathlib.Path(temp_dir)
            
            # Mock 'open' to raise an IOError to simulate permission or disk errors.
            with patch("builtins.open", side_effect=OSError("Disk full")):
                result = self.exporter.export_article(self.article, output_dir)
                
            self.assertFalse(result.success)
            self.assertEqual(result.title, 'Python "Guide"')
            self.assertIn("Failed to write Obsidian note", str(result.error_message))
            self.assertIn("Disk full", str(result.error_message))
