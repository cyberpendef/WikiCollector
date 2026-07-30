"""Storage boundaries for WikiCollector.

This module will define how collected data is saved and loaded. Early versions
will focus on filesystem storage, while later versions may add database-backed
storage or richer collection manifests.

Keeping storage behind a boundary prevents application services from depending
on fragile path-building or serialization details.
"""
import dataclasses
import json
import pathlib
from typing import Protocol

from collector.exceptions import StorageError
from collector.models import Article


class ArticleStorage(Protocol):
    """Protocol defining how articles are saved and loaded.
    
    This abstraction allows the core collection logic to remain completely
    unaware of whether articles are being saved to a flat filesystem, an SQLite
    database, or cloud storage.
    """
    
    def save_article(self, article: Article) -> None:
        """Saves an article to the underlying storage mechanism.
        
        Args:
            article: The domain model containing the article data to save.
            
        Raises:
            StorageError: If the underlying storage operation fails.
        """
        ...
        
    def load_article(self, page_id: int) -> Article | None:
        """Loads an article from storage by its page ID.
        
        Args:
            page_id: The unique Wikipedia page identifier.
            
        Returns:
            The reconstructed Article model, or None if it was not found.
            
        Raises:
            StorageError: If the underlying storage read operation fails or data is corrupted.
        """
        ...


class FilesystemArticleStorage:
    """Saves and loads articles to/from a local directory as JSON files.
    
    This implementation persists domain models directly to the filesystem.
    Using JSON ensures the data remains human-readable and accessible to other tools.
    """
    
    def __init__(self, base_directory: pathlib.Path) -> None:
        """Initializes the storage with a base directory.
        
        Args:
            base_directory: The folder where article JSON files will be written.
        """
        self.base_directory = base_directory
        
    def _get_file_path(self, page_id: int) -> pathlib.Path:
        """Generates a safe, predictable filename for a given page ID."""
        return self.base_directory / f"article_{page_id}.json"
        
    def save_article(self, article: Article) -> None:
        """Saves an article to the filesystem.
        
        Args:
            article: The domain model to save.
            
        Raises:
            StorageError: If the directory cannot be created or the file cannot be written.
        """
        try:
            # We create the directory if it doesn't exist.
            self.base_directory.mkdir(parents=True, exist_ok=True)
            
            file_path = self._get_file_path(article.page_id)
            
            # Convert the dataclass to a dictionary for JSON serialization.
            data = dataclasses.asdict(article)
            
            with open(file_path, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
                
        except (OSError, TypeError, ValueError) as e:
            # We catch common filesystem and serialization errors and wrap them
            # in our project-specific exception so callers don't need to know
            # about low-level I/O issues.
            raise StorageError(f"Failed to save article {article.title}: {e}") from e
            
    def load_article(self, page_id: int) -> Article | None:
        """Loads an article from the filesystem.
        
        Args:
            page_id: The unique Wikipedia page identifier.
            
        Returns:
            The Article model if found, or None if the file does not exist.
            
        Raises:
            StorageError: If the file exists but cannot be read or parsed.
        """
        file_path = self._get_file_path(page_id)
        
        if not file_path.exists():
            return None
            
        try:
            with open(file_path, encoding="utf-8") as f:
                data = json.load(f)
                
            return Article(**data)
            
        except (OSError, json.JSONDecodeError, TypeError, ValueError) as e:
            raise StorageError(f"Failed to load article {page_id}: {e}") from e
