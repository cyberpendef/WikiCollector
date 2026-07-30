"""Resume state tracking for WikiCollector.

This module provides ways to track the progress of long-running collection
jobs, allowing them to be paused and resumed without losing progress or
redownloading completed articles.

CONCEPT: Resume manifest.
    A resume manifest acts like a save-game file. By recording which titles
    have been successfully collected, which failed, and which were skipped,
    we can safely restart an interrupted collection process.
"""

import json
import logging
import pathlib
from typing import Protocol

from collector.exceptions import StorageError

logger = logging.getLogger(__name__)

class ResumeManifest(Protocol):
    """Interface for tracking the state of collection jobs."""
    
    def mark_started(self, title: str) -> None:
        """Records that an article collection has started."""
        ...
        
    def mark_completed(self, title: str) -> None:
        """Records that an article was successfully collected."""
        ...
        
    def mark_failed(self, title: str, reason: str) -> None:
        """Records that an article collection failed."""
        ...
        
    def mark_skipped(self, title: str, reason: str) -> None:
        """Records that an article collection was skipped (e.g. already cached)."""
        ...
        
    def is_completed(self, title: str) -> bool:
        """Checks if an article has already been successfully collected."""
        ...
        
    def load(self) -> None:
        """Loads previous state from disk."""
        ...
        
    def save(self) -> None:
        """Saves current state to disk."""
        ...


class JSONResumeManifest:
    """A human-readable JSON implementation of the ResumeManifest protocol."""
    
    def __init__(self, file_path: pathlib.Path) -> None:
        """Initializes the manifest with a file path.
        
        Args:
            file_path: Where the resume JSON file should be stored.
        """
        self.file_path = file_path
        # State containers
        self.completed: set[str] = set()
        self.started: set[str] = set()
        self.skipped: dict[str, str] = {}
        self.failed: dict[str, str] = {}
        
    def mark_started(self, title: str) -> None:
        self.started.add(title)
        
    def mark_completed(self, title: str) -> None:
        if title in self.started:
            self.started.remove(title)
        self.completed.add(title)
        # Remove from failed if it previously failed but now succeeded
        if title in self.failed:
            del self.failed[title]
            
    def mark_failed(self, title: str, reason: str) -> None:
        if title in self.started:
            self.started.remove(title)
        self.failed[title] = reason
        
    def mark_skipped(self, title: str, reason: str) -> None:
        if title in self.started:
            self.started.remove(title)
        self.skipped[title] = reason
        
    def is_completed(self, title: str) -> bool:
        return title in self.completed
        
    def load(self) -> None:
        """Loads state from the JSON file if it exists."""
        if not self.file_path.exists():
            return
            
        try:
            with open(self.file_path, encoding="utf-8") as f:
                data = json.load(f)
                
            self.completed = set(data.get("completed", []))
            self.started = set(data.get("started", []))
            self.skipped = data.get("skipped", {})
            self.failed = data.get("failed", {})
            
        except (json.JSONDecodeError, OSError, TypeError) as e:
            logger.warning(f"Failed to load resume manifest from {self.file_path}: {e}")
            # If the file is corrupted, we start fresh to be safe.
            self.completed = set()
            self.started = set()
            self.skipped = {}
            self.failed = {}
            
    def save(self) -> None:
        """Saves current state to the JSON file."""
        data = {
            "completed": sorted(list(self.completed)),
            "started": sorted(list(self.started)),
            "skipped": self.skipped,
            "failed": self.failed
        }
        
        try:
            # Ensure the directory exists
            self.file_path.parent.mkdir(parents=True, exist_ok=True)
            
            with open(self.file_path, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
                
        except OSError as e:
            logger.error(f"Failed to save resume manifest to {self.file_path}: {e}")
            raise StorageError(f"Cannot save resume manifest: {e}") from e
