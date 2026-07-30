"""Tests for the resume manifest."""

import pathlib
import tempfile
import unittest

from collector.resume import JSONResumeManifest


class TestJSONResumeManifest(unittest.TestCase):
    """Test suite for the JSONResumeManifest implementation."""
    
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.file_path = pathlib.Path(self.temp_dir.name) / "resume.json"
        self.manifest = JSONResumeManifest(self.file_path)
        
    def tearDown(self) -> None:
        self.temp_dir.cleanup()
        
    def test_initial_state(self) -> None:
        """Verifies that a new manifest is empty."""
        self.assertFalse(self.manifest.is_completed("Test"))
        self.assertEqual(len(self.manifest.started), 0)
        self.assertEqual(len(self.manifest.completed), 0)
        self.assertEqual(len(self.manifest.failed), 0)
        self.assertEqual(len(self.manifest.skipped), 0)
        
    def test_mark_started_and_completed(self) -> None:
        """Verifies state transitions from started to completed."""
        self.manifest.mark_started("Test")
        self.assertIn("Test", self.manifest.started)
        
        self.manifest.mark_completed("Test")
        self.assertNotIn("Test", self.manifest.started)
        self.assertIn("Test", self.manifest.completed)
        self.assertTrue(self.manifest.is_completed("Test"))
        
    def test_mark_failed(self) -> None:
        """Verifies state transitions for failures."""
        self.manifest.mark_started("Fail")
        self.manifest.mark_failed("Fail", "Timeout")
        
        self.assertNotIn("Fail", self.manifest.started)
        self.assertEqual(self.manifest.failed["Fail"], "Timeout")
        self.assertFalse(self.manifest.is_completed("Fail"))
        
    def test_mark_skipped(self) -> None:
        """Verifies state transitions for skips."""
        self.manifest.mark_started("Skip")
        self.manifest.mark_skipped("Skip", "Cached")
        
        self.assertNotIn("Skip", self.manifest.started)
        self.assertEqual(self.manifest.skipped["Skip"], "Cached")
        self.assertFalse(self.manifest.is_completed("Skip"))
        
    def test_save_and_load(self) -> None:
        """Verifies that the manifest can be saved and loaded accurately."""
        self.manifest.mark_completed("Done")
        self.manifest.mark_failed("Fail", "Error")
        self.manifest.mark_skipped("Skip", "Cache")
        self.manifest.mark_started("Running")
        
        self.manifest.save()
        self.assertTrue(self.file_path.exists())
        
        # Create a new instance and load from the same file
        new_manifest = JSONResumeManifest(self.file_path)
        new_manifest.load()
        
        self.assertTrue(new_manifest.is_completed("Done"))
        self.assertEqual(new_manifest.failed["Fail"], "Error")
        self.assertEqual(new_manifest.skipped["Skip"], "Cache")
        self.assertIn("Running", new_manifest.started)
        
    def test_load_nonexistent_file(self) -> None:
        """Verifies that loading a missing file does not crash."""
        self.manifest.load()
        self.assertEqual(len(self.manifest.completed), 0)
        
    def test_load_corrupted_file(self) -> None:
        """Verifies that a corrupted resume file starts fresh instead of crashing."""
        with open(self.file_path, "w", encoding="utf-8") as f:
            f.write("{ bad json ")
            
        self.manifest.load()
        self.assertEqual(len(self.manifest.completed), 0)
