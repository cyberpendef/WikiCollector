"""Tests for the MediaWikiClient implementation in WikiCollector."""

import json
import unittest
import urllib.error
from unittest.mock import MagicMock, patch

from collector.api import APIClient, MediaWikiClient
from collector.config import default_config
from collector.exceptions import APIError


class TestMediaWikiClient(unittest.TestCase):
    """Test suite for the MediaWikiClient."""
    
    def setUp(self) -> None:
        """Sets up the test environment."""
        self.config = default_config()
        self.client = MediaWikiClient(self.config)
        
    def test_implements_protocol(self) -> None:
        """Verifies that MediaWikiClient implements the APIClient protocol."""
        client: APIClient = self.client
        self.assertIsInstance(client, MediaWikiClient)
        
    @patch("urllib.request.urlopen")
    # ^ The @patch decorator replaces the real urlopen function with a MagicMock
    #   for the duration of this test. This prevents actual network calls.
    def test_fetch_existing_article_success(self, mock_urlopen: MagicMock) -> None:
        """Verifies parsing a successful API response for an existing article."""
        
        # We create a mock response object that behaves like an HTTP response.
        mock_response = MagicMock()
        mock_response.status = 200
        
        # This simulates the JSON returned by MediaWiki when an article exists.
        mock_data = {
            "query": {
                "pages": {
                    "123": {
                        "pageid": 123,
                        "title": "Python (programming language)",
                        "revisions": [
                            {
                                "revid": 456,
                                "slots": {
                                    "main": {
                                        "*": "Python is a programming language."
                                    }
                                }
                            }
                        ]
                    }
                }
            }
        }
        mock_response.read.return_value = json.dumps(mock_data).encode("utf-8")
        # We configure the mock context manager to return our mock response.
        mock_urlopen.return_value.__enter__.return_value = mock_response
        
        article = self.client.fetch_article("Python")
        
        self.assertIsNotNone(article)
        if article:  # For type checking
            self.assertEqual(article.title, "Python (programming language)")
            self.assertEqual(article.page_id, 123)
            self.assertEqual(article.revision_id, 456)
            self.assertEqual(article.content, "Python is a programming language.")
            self.assertTrue(article.url.startswith("http"))
            
    @patch("urllib.request.urlopen")
    def test_fetch_missing_article(self, mock_urlopen: MagicMock) -> None:
        """Verifies behavior when the API reports the article does not exist."""
        
        mock_response = MagicMock()
        mock_response.status = 200
        
        # This simulates the JSON returned by MediaWiki when an article is missing.
        mock_data = {
            "query": {
                "pages": {
                    "-1": {
                        "ns": 0,
                        "title": "Missing_Article",
                        "missing": ""
                    }
                }
            }
        }
        mock_response.read.return_value = json.dumps(mock_data).encode("utf-8")
        mock_urlopen.return_value.__enter__.return_value = mock_response
        
        article = self.client.fetch_article("Missing_Article")
        self.assertIsNone(article)
        
    @patch("urllib.request.urlopen")
    def test_fetch_network_timeout(self, mock_urlopen: MagicMock) -> None:
        """Verifies that timeouts are wrapped in APIError."""
        
        # We configure the mock to raise a timeout exception when called.
        mock_urlopen.side_effect = urllib.error.URLError(TimeoutError("timed out"))
        
        with self.assertRaisesRegex(APIError, "timed out"):
            self.client.fetch_article("Python")
            
    @patch("urllib.request.urlopen")
    def test_fetch_malformed_json(self, mock_urlopen: MagicMock) -> None:
        """Verifies that invalid JSON responses are wrapped in APIError."""
        
        mock_response = MagicMock()
        mock_response.status = 200
        mock_response.read.return_value = b"<!DOCTYPE html><html>Not JSON</html>"
        mock_urlopen.return_value.__enter__.return_value = mock_response
        
        with self.assertRaisesRegex(APIError, "Failed to parse API response"):
            self.client.fetch_article("Python")
            
    @patch("urllib.request.urlopen")
    def test_fetch_missing_expected_key(self, mock_urlopen: MagicMock) -> None:
        """Verifies that unexpected JSON structures are wrapped in APIError."""
        
        mock_response = MagicMock()
        mock_response.status = 200
        # This JSON is valid but missing the "query" key entirely.
        mock_response.read.return_value = b'{"error": "something went wrong"}'
        mock_urlopen.return_value.__enter__.return_value = mock_response
        
        with self.assertRaisesRegex(APIError, "Malformed API response"):
            self.client.fetch_article("Python")
            
    @patch("urllib.request.urlopen")
    def test_fetch_non_200_status(self, mock_urlopen: MagicMock) -> None:
        """Verifies that non-200 HTTP status codes raise APIError."""
        
        mock_response = MagicMock()
        mock_response.status = 500
        mock_urlopen.return_value.__enter__.return_value = mock_response
        
        with self.assertRaisesRegex(APIError, "Unexpected HTTP status code: 500"):
            self.client.fetch_article("Python")
            
    @patch("urllib.request.urlopen")
    def test_fetch_retries_and_succeeds(self, mock_urlopen: MagicMock) -> None:
        """Verifies that the client retries on network errors and eventually succeeds."""
        
        # We simulate a timeout on the first two calls, then success on the third.
        mock_success_response = MagicMock()
        mock_success_response.status = 200
        
        mock_data = {
            "query": {
                "pages": {
                    "1": {
                        "pageid": 1,
                        "title": "Retry",
                        "revisions": [{"revid": 1, "slots": {"main": {"*": "Success"}}}]
                    }
                }
            }
        }
        mock_success_response.read.return_value = json.dumps(mock_data).encode("utf-8")
        
        # side_effect can take an iterable: the first two raise exceptions, the third returns the mock context manager
        mock_urlopen.side_effect = [
            urllib.error.URLError(TimeoutError("timed out 1")),
            urllib.error.URLError(TimeoutError("timed out 2")),
            MagicMock(__enter__=MagicMock(return_value=mock_success_response))
        ]
        
        article = self.client.fetch_article("Retry")
        
        self.assertIsNotNone(article)
        if article:
            self.assertEqual(article.content, "Success")
            
        # Verify that urlopen was called exactly 3 times (2 retries)
        self.assertEqual(mock_urlopen.call_count, 3)
