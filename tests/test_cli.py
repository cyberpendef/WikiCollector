"""Tests for the command-line interface."""

import io
import unittest
from unittest.mock import patch, MagicMock

from collector.cli import create_parser, main


class TestCLIParser(unittest.TestCase):
    """Test suite for the CLI argument parser."""
    
    def setUp(self) -> None:
        self.parser = create_parser()
        
    def test_collect_command_with_title(self) -> None:
        args = self.parser.parse_args(["collect", "Python (programming language)"])
        self.assertEqual(args.command, "collect")
        self.assertEqual(args.titles, ["Python (programming language)"])
        
    def test_collect_command_multiple_titles(self) -> None:
        args = self.parser.parse_args(["collect", "A", "B", "C"])
        self.assertEqual(args.titles, ["A", "B", "C"])
        
    def test_collect_with_options(self) -> None:
        args = self.parser.parse_args([
            "collect", 
            "Python", 
            "--output-dir", "/tmp/out",
            "--export-format", "obsidian"
        ])
        self.assertEqual(args.titles, ["Python"])
        self.assertEqual(args.output_dir, "/tmp/out")
        self.assertEqual(args.export_format, "obsidian")
        
    def test_collect_missing_title(self) -> None:
        # SystemExit is raised by argparse when required arguments are missing
        with self.assertRaises(SystemExit):
            # Suppress stderr to keep test output clean
            with patch('sys.stderr', new_callable=io.StringIO):
                self.parser.parse_args(["collect"])


class TestCLIMain(unittest.TestCase):
    """Test suite for the CLI main entry point."""
    
    def test_main_no_args(self) -> None:
        # Should return 1 when no args provided
        with patch('sys.stdout', new_callable=io.StringIO):
            exit_code = main([])
            self.assertEqual(exit_code, 1)
            
    @patch('collector.cli.questionary.select')
    @patch('collector.cli.ArticleCollectionService')
    def test_main_collect_success(self, mock_service_cls: MagicMock, mock_select: MagicMock) -> None:
        # Arrange
        from collector.models import DownloadResult
        mock_service = mock_service_cls.return_value
        mock_service.collect_articles.return_value = [
            DownloadResult(success=True, title="Python", file_path="/tmp/Python.md")
        ]
        mock_select.return_value.ask.return_value = "Only the single article 'Python'"
        
        # Act
        with patch('sys.stdout', new_callable=io.StringIO) as mock_stdout:
            exit_code = main(["collect", "Python"])
            
            # Assert
            self.assertEqual(exit_code, 0)
            output = mock_stdout.getvalue()
            self.assertIn("Collection Summary: 1/1 succeeded", output)
            self.assertIn("[✓] Python", output)

    @patch('collector.cli.questionary.select')
    @patch('collector.cli.ArticleCollectionService')
    def test_main_collect_failure(self, mock_service_cls: MagicMock, mock_select: MagicMock) -> None:
        # Arrange
        from collector.models import DownloadResult
        mock_service = mock_service_cls.return_value
        mock_service.collect_articles.return_value = [
            DownloadResult(success=False, title="Missing", error_message="Not found")
        ]
        mock_select.return_value.ask.return_value = "Only the single article 'Missing'"
        
        # Act
        with patch('sys.stdout', new_callable=io.StringIO) as mock_stdout:
            exit_code = main(["collect", "Missing"])
            
            # Assert
            self.assertEqual(exit_code, 1) # Should return non-zero on failure
            output = mock_stdout.getvalue()
            self.assertIn("Collection Summary: 0/1 succeeded", output)
            self.assertIn("[✗] Missing", output)
    @patch('collector.cli.SQLiteIndex')
    def test_main_search_success(self, mock_index_cls: MagicMock) -> None:
        # Arrange
        from collector.models import SearchResult
        mock_index = mock_index_cls.return_value
        mock_index.search.return_value = [
            SearchResult(page_id=1, title="Python (programming language)"),
            SearchResult(page_id=2, title="Monty Python")
        ]
        
        # Act
        with patch('sys.stdout', new_callable=io.StringIO) as mock_stdout:
            exit_code = main(["search", "Python"])
            
            # Assert
            self.assertEqual(exit_code, 0)
            output = mock_stdout.getvalue()
            self.assertIn("Found 2 result(s):", output)
            self.assertIn("[1] Python (programming language)", output)
            self.assertIn("[2] Monty Python", output)
            mock_index.search.assert_called_with("Python")
            mock_index.close.assert_called_once()
            
    @patch('collector.cli.SQLiteIndex')
    def test_main_search_no_results(self, mock_index_cls: MagicMock) -> None:
        # Arrange
        mock_index = mock_index_cls.return_value
        mock_index.search.return_value = []
        
        # Act
        with patch('sys.stdout', new_callable=io.StringIO) as mock_stdout:
            exit_code = main(["search", "Nonexistent"])
            
            # Assert
            self.assertEqual(exit_code, 0)
            output = mock_stdout.getvalue()
            self.assertIn("No results found for 'Nonexistent'", output)

    @patch('collector.cli.questionary.select')
    @patch('collector.cli.ArticleCollectionService')
    @patch('collector.cli.SQLiteIndex')
    def test_main_collect_fallback_format(self, mock_index: MagicMock, mock_service_cls: MagicMock, mock_select: MagicMock) -> None:
        # Arrange
        mock_service = mock_service_cls.return_value
        mock_service.collect_articles.return_value = []
        mock_select.return_value.ask.return_value = "Only the single article 'Python'"
        
        # Act
        with patch('sys.stdout', new_callable=io.StringIO) as mock_stdout:
            exit_code = main(["collect", "Python", "--export-format", "json"])
            
            # Assert
            self.assertEqual(exit_code, 0)
            output = mock_stdout.getvalue()
            self.assertIn("is not fully implemented yet", output)

    def test_main_unknown_command(self) -> None:
        # Since argparse will actually system exit if we provide a totally unknown command
        # or if we somehow bypass it and `parsed_args.command` is None.
        # But actually argparse handles unknown commands with SystemExit.
        # So we can just test if command is not 'collect' or 'search', which is theoretically reachable if we add a command but don't implement it.
        # A simpler way to cover lines 177-178 (if parsed_args.command == something else) is to mock parsed_args.
        with patch('sys.stdout', new_callable=io.StringIO) as mock_stdout:
            with patch('collector.cli.argparse.ArgumentParser.parse_args') as mock_parse_args:
                mock_args = mock_parse_args.return_value
                mock_args.command = "unknown_future_command"
                mock_args.verbose = False
                mock_args.output_dir = None
                
                exit_code = main(["collect", "Python"]) # args passed to main don't matter due to mock
                
                self.assertEqual(exit_code, 1)
                mock_parse_args.assert_called()
