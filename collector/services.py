"""Application services for WikiCollector.

Services coordinate workflows such as collecting articles. They sit between
user-facing entry points and lower-level infrastructure such as API clients,
storage, caches, exporters, and indexes.

CONCEPT: Service layer.
    A service layer keeps orchestration logic in one place. For example, an
    article collection service can validate titles, ask an API client for data,
    save results through storage, and trigger exporters without any one module
    knowing every detail of the system.
"""

import logging
import pathlib
from collections.abc import Sequence

from collector.api import APIClient
from collector.exceptions import APIError, StorageError, ValidationError
from collector.exporters import Exporter
from collector.indexing import IndexProvider
from collector.models import DownloadResult
from collector.resume import ResumeManifest
from collector.storage import ArticleStorage

# Create a logger for this module.
logger = logging.getLogger(__name__)


class ArticleCollectionService:
    """Service for orchestrating the download and storage of Wikipedia articles.
    
    This service depends on abstractions (APIClient and ArticleStorage) rather than
    concrete implementations. This is known as Dependency Injection.
    """
    
    def __init__(
        self, 
        api_client: APIClient, 
        storage: ArticleStorage, 
        resume_manifest: ResumeManifest | None = None, 
        exporters: Sequence['Exporter'] | None = None,
        index_provider: IndexProvider | None = None
    ) -> None:
        """Initializes the service with required dependencies.
        
        Args:
            api_client: An object that can fetch articles from a Wiki API.
            storage: An object that can save articles to persistent storage.
            resume_manifest: Optional tracker for resume state.
            exporters: Optional list of exporters for converting the article.
            index_provider: Optional index for making the article searchable.
        """
        self.api_client = api_client
        self.storage = storage
        self.resume_manifest = resume_manifest
        self.exporters = exporters or []
        self.index_provider = index_provider
        
    def collect_articles(self, titles: Sequence[str]) -> list[DownloadResult]:
        """Collects one or more articles by title.
        
        Args:
            titles: A sequence (like a list or tuple) of article titles to collect.
            
        Returns:
            A list of DownloadResult objects indicating the outcome for each title.
        """
        if not titles:
            # We fail fast if the input is completely empty.
            logger.warning("collect_articles called with an empty list of titles.")
            return []
            
        # If we have a resume manifest, load it once before starting the loop.
        if self.resume_manifest:
            self.resume_manifest.load()
            
        results = []
        
        for title in titles:
            # Skip if already completed in a previous or current run.
            clean_title = title.strip()
            if self.resume_manifest and self.resume_manifest.is_completed(clean_title):
                logger.info(f"Skipping '{clean_title}': already completed.")
                self.resume_manifest.mark_skipped(clean_title, "Already completed")
                
                # We return a success result so the caller knows it was resolved.
                results.append(DownloadResult(
                    success=True,
                    title=clean_title,
                    file_path="<skipped: already complete>"
                ))
                continue
                
            if self.resume_manifest:
                self.resume_manifest.mark_started(clean_title)
                # Save aggressively so an interruption doesn't lose progress.
                self.resume_manifest.save()
                
            result = self._collect_single_article(title)
            results.append(result)
            
            # Update manifest based on the result.
            if self.resume_manifest:
                if result.success:
                    self.resume_manifest.mark_completed(clean_title)
                else:
                    self.resume_manifest.mark_failed(clean_title, result.error_message or "Unknown error")
                self.resume_manifest.save()
            
        return results

    def _collect_single_article(self, title: str) -> DownloadResult:
        """Helper method to collect a single article and handle its specific errors."""
        safe_title = title if title.strip() else "<empty title>"
        
        try:
            # Strip the title in case the user accidentally included leading/trailing whitespace.
            clean_title = title.strip()
            
            if not clean_title:
                return DownloadResult(
                    success=False,
                    title=safe_title,
                    error_message="Title cannot be empty or just whitespace."
                )
            
            logger.info(f"Fetching article: '{clean_title}'")
            article = self.api_client.fetch_article(clean_title)
            
            if not article:
                # The API returned None, meaning the page does not exist.
                logger.warning(f"Article not found: '{clean_title}'")
                return DownloadResult(
                    success=False,
                    title=clean_title,
                    error_message="Article not found on Wikipedia."
                )
                
            # If the article exists, we try to save it.
            logger.info(f"Saving article: '{clean_title}'")
            self.storage.save_article(article)
            
            # Export the article using all configured exporters
            output_path = f"<stored: {article.page_id}>"
            if self.exporters:
                # Determine base output dir from storage if possible, else current working directory.
                # In a real app, config handles this, but for now we look at the storage.
                base_dir = getattr(self.storage, 'base_directory', pathlib.Path("."))
                for exporter in self.exporters:
                    export_result = exporter.export_article(article, base_dir)
                    if not export_result.success:
                        logger.error(f"Export failed for '{clean_title}': {export_result.error_message}")
                    else:
                        # Update output_path for the CLI summary
                        output_path = export_result.file_path or output_path
                        
            # Add to search index if configured
            if self.index_provider:
                try:
                    logger.debug(f"Indexing article: '{clean_title}'")
                    self.index_provider.add_article(article)
                except Exception as e:
                    # Indexing failure shouldn't completely fail the collection, but we log it.
                    logger.error(f"Failed to index article '{clean_title}': {e}")
            
            return DownloadResult(
                success=True,
                title=clean_title,
                file_path=output_path
            )
            
        except APIError as e:
            logger.error(f"API Error fetching '{title}': {e}")
            return DownloadResult(
                success=False,
                title=safe_title,
                error_message=str(e)
            )
        except StorageError as e:
            logger.error(f"Storage Error saving '{title}': {e}")
            return DownloadResult(
                success=False,
                title=safe_title,
                error_message=str(e)
            )
        except ValidationError as e:
            # Catch validation errors (e.g., if the API returns malformed data that fails model validation)
            logger.error(f"Validation Error processing '{title}': {e}")
            return DownloadResult(
                success=False,
                title=safe_title,
                error_message=f"Validation failed: {e}"
            )
        except Exception as e:
            # Catch-all for unexpected crashes, so we don't crash the entire batch.
            logger.exception(f"Unexpected error processing '{title}': {e}")
            return DownloadResult(
                success=False,
                title=safe_title,
                error_message=f"Unexpected error: {e}"
            )
