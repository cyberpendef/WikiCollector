"""Tests for the API boundary interfaces and fakes in WikiCollector."""

import unittest

from collector.api import APIClient
from collector.exceptions import APIError
from collector.models import Article


class FakeAPIClient:
    """A fake implementation of APIClient for testing.
    
    This client avoids network calls by returning pre-configured data.
    """
    
    def __init__(self) -> None:
        # A dictionary mapping titles to Article objects.
        self.articles: dict[str, Article] = {}
        # A flag to simulate network failures.
        self.simulate_network_failure: bool = False
        
    def fetch_article(self, title: str) -> Article | None:
        """Returns the pre-configured article, None, or raises APIError."""
        if self.simulate_network_failure:
            raise APIError(f"Simulated network failure while fetching '{title}'")
            
        return self.articles.get(title)


class TestAPIProtocol(unittest.TestCase):
    """Test suite for the APIClient protocol and fakes."""
    
    def test_fake_client_implements_protocol(self) -> None:
        """Verifies that FakeAPIClient is a valid APIClient."""
        
        client: APIClient = FakeAPIClient()
        # ^ Static type checkers (like mypy) will complain if FakeAPIClient
        #   does not correctly implement the APIClient protocol.
        self.assertIsInstance(client, FakeAPIClient)
        
    def test_fake_client_fetch_existing_article(self) -> None:
        """Verifies fetching an existing article."""
        
        client = FakeAPIClient()
        article = Article(title="Python", page_id=1, revision_id=1, content="C", url="http://t")
        client.articles["Python"] = article
        
        result = client.fetch_article("Python")
        self.assertEqual(result, article)
        
    def test_fake_client_fetch_missing_article(self) -> None:
        """Verifies fetching a missing article returns None."""
        
        client = FakeAPIClient()
        result = client.fetch_article("Missing")
        self.assertIsNone(result)
        
    def test_fake_client_simulates_failure(self) -> None:
        """Verifies that the fake can simulate API errors."""
        
        client = FakeAPIClient()
        client.simulate_network_failure = True
        
        with self.assertRaises(APIError):
            client.fetch_article("Python")
