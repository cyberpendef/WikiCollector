"""Integration tests for the entire WikiCollector pipeline.

These tests simulate a full run of the application from the CLI boundary,
through the graph analysis, interactive confirmation, and down to the
exporters and storage. Network calls are mocked to ensure tests run
quickly and reliably without hitting Wikipedia.
"""

import json
import pathlib
import tempfile
import unittest
from unittest.mock import patch, MagicMock

import httpx

from collector.cli import main


class TestFullPipelineIntegration(unittest.TestCase):
    """End-to-end tests for WikiCollector."""
    
    @patch("collector.interactive.questionary.confirm")
    @patch("httpx.AsyncClient.get")
    @patch("urllib.request.urlopen")
    def test_collect_category_pipeline(
        self, mock_urlopen: MagicMock, mock_async_get: MagicMock, mock_confirm: MagicMock
    ) -> None:
        """Verifies that the entire pipeline works for a Category.
        
        This tests:
        1. CLI argument parsing
        2. Graph Builder (async category fetching)
        3. Analytics (pandas data frames)
        4. Interactive Dashboard (bypassed via mocked confirm)
        5. Article Collection Service
        6. Obsidian Exporter (YAML + Wikitext conversion)
        7. SQLite Indexing
        """
        
        # 1. Mock the interactive prompt:
        # First question is "apply AI filtering?" -> False
        # Second question is "proceed with downloading?" -> True
        mock_ask = MagicMock()
        mock_ask.ask.side_effect = [False, True]
        mock_confirm.return_value = mock_ask
        
        # 2. Mock the async httpx calls for graph building and metadata
        async def fake_async_get(url: str, params: dict, **kwargs) -> MagicMock:
            mock_resp = MagicMock()
            mock_resp.raise_for_status = MagicMock()
            
            # If it's a category members request
            if params.get("list") == "categorymembers":
                title = params.get("cmtitle", "")
                if "Root" in title:
                    # Return 1 subcategory and 1 article
                    mock_resp.json.return_value = {
                        "query": {
                            "categorymembers": [
                                {"title": "Category:Mock_Sub", "ns": 14, "pageid": 10},
                                {"title": "Mock_Article_1", "ns": 0, "pageid": 11}
                            ]
                        }
                    }
                elif "Sub" in title:
                    # Return 1 article
                    mock_resp.json.return_value = {
                        "query": {
                            "categorymembers": [
                                {"title": "Mock_Article_2", "ns": 0, "pageid": 12}
                            ]
                        }
                    }
                else:
                    mock_resp.json.return_value = {"query": {"categorymembers": []}}
                    
            # If it's a metadata query
            elif params.get("prop") == "info|revisions":
                mock_resp.json.return_value = {
                    "query": {
                        "pages": {
                            "11": {"pageid": 11, "title": "Mock_Article_1", "length": 500, "revisions": [{"timestamp": "2023"}], "fullurl": "http://a1"},
                            "12": {"pageid": 12, "title": "Mock_Article_2", "length": 600, "revisions": [{"timestamp": "2023"}], "fullurl": "http://a2"}
                        }
                    }
                }
            # If it's a redirect check
            elif params.get("redirects") == "1":
                title = params.get("titles", "")
                mock_resp.json.return_value = {
                    "query": {
                        "pages": {
                            "1": {"title": title}
                        }
                    }
                }
            return mock_resp
            
        mock_async_get.side_effect = fake_async_get
        
        # 3. Mock the sync urllib calls for actual article fetching
        def fake_urlopen(req, *args, **kwargs) -> MagicMock:
            url = req.full_url
            mock_resp = MagicMock()
            mock_resp.status = 200
            
            if "Mock_Article_1" in url:
                data = {
                    "query": {
                        "pages": {
                            "11": {
                                "pageid": 11,
                                "title": "Mock_Article_1",
                                "revisions": [{"revid": 101, "slots": {"main": {"*": "== Title ==\n[[Category:Test]]"}}}]
                            }
                        }
                    }
                }
            elif "Mock_Article_2" in url:
                data = {
                    "query": {
                        "pages": {
                            "12": {
                                "pageid": 12,
                                "title": "Mock_Article_2",
                                "revisions": [{"revid": 102, "slots": {"main": {"*": "Hello '''World'''!"}}}]
                            }
                        }
                    }
                }
            else:
                data = {"query": {"pages": {"-1": {"missing": ""}}}}
                
            mock_resp.read.return_value = json.dumps(data).encode("utf-8")
            
            # Support context manager "with urlopen() as resp:"
            mock_context = MagicMock()
            mock_context.__enter__.return_value = mock_resp
            return mock_context
            
        mock_urlopen.side_effect = fake_urlopen
        
        # 4. Run the pipeline in a temporary directory
        with tempfile.TemporaryDirectory() as temp_dir:
            out_path = pathlib.Path(temp_dir)
            
            # Execute CLI
            exit_code = main(["collect", "Category:Mock_Root", "-o", temp_dir, "-f", "obsidian"])
            
            # Assert successful exit
            self.assertEqual(exit_code, 0)
            
            # 5. Verify outputs
            # Check files were created
            article1_path = out_path / "Mock_Article_1.md"
            article2_path = out_path / "Mock_Article_2.md"
            self.assertTrue(article1_path.exists())
            self.assertTrue(article2_path.exists())
            
            # Verify Obsidian Exporter Markdown conversion
            with open(article1_path, "r", encoding="utf-8") as f:
                content = f.read()
                self.assertIn("## Title", content)  # Header conversion
                self.assertIn("#category/Test", content)  # Category conversion
                self.assertIn("tags: [wikicollector]", content)  # YAML Frontmatter
                
            with open(article2_path, "r", encoding="utf-8") as f:
                content = f.read()
                self.assertIn("**World**", content)  # Bold conversion
                
            # Verify SQLite Index
            import sqlite3
            conn = sqlite3.connect(out_path / "index.db")
            cursor = conn.cursor()
            cursor.execute("SELECT title, page_id FROM articles ORDER BY title")
            rows = cursor.fetchall()
            self.assertEqual(len(rows), 2)
            self.assertEqual(rows[0][0], "Mock_Article_1")
            self.assertEqual(rows[0][1], 11)
            conn.close()
            
            # Verify Resume Manifest
            resume_path = out_path / ".wikicollector_resume.json"
            self.assertTrue(resume_path.exists())
            with open(resume_path, "r", encoding="utf-8") as f:
                resume_data = json.load(f)
                self.assertIn("Mock_Article_1", resume_data["completed"])
                self.assertIn("Mock_Article_2", resume_data["completed"])
