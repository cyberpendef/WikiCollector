"""Domain models for WikiCollector.

Domain models are typed Python objects that represent the important concepts in
the problem domain: articles, categories, media assets, and download results.

These models should stay independent from HTTP libraries, filesystem details,
database connections, and terminal output. That independence makes them easy to
test and reuse across CLI, API, GUI, and export workflows.
"""

from dataclasses import dataclass, field

# ^ The `dataclasses` module provides a decorator and functions for automatically
#   adding generated special methods such as __init__() and __repr__() to user-defined classes.
# CONCEPT: Dataclasses reduce boilerplate. Instead of writing __init__ manually to assign
#   attributes, we just declare the fields with type hints, and the decorator writes it for us.
from collector.exceptions import ValidationError

# ^ We import our custom ValidationError to raise when domain validation fails.


@dataclass
class Article:
    """Represents a downloaded Wikipedia article.
    
    Attributes:
        title: The title of the article.
        page_id: The unique Wikipedia page identifier.
        revision_id: The specific revision ID of the collected text.
        content: The text content of the article (typically wikitext or HTML).
        url: The source URL of the article.
        
    Validation Rules:
        - All strings are stripped of leading and trailing whitespace.
        - title must not be empty.
        - page_id must be a positive integer.
        - revision_id must be a positive integer.
        - content must not be empty.
        - url must be a valid HTTP or HTTPS URL.
    """
    
    title: str
    page_id: int
    revision_id: int
    content: str
    url: str
    
    def __post_init__(self) -> None:
        """Validates the article data immediately after initialization."""
        
        # We ensure that strings are stripped of leading/trailing whitespace.
        if isinstance(self.title, str):
            self.title = self.title.strip()
        if isinstance(self.content, str):
            self.content = self.content.strip()
        if isinstance(self.url, str):
            self.url = self.url.strip()
            
        if not self.title:
            raise ValidationError("Article title cannot be empty.")
            
        if self.page_id <= 0:
            raise ValidationError("Article page_id must be a positive integer.")
            
        if self.revision_id <= 0:
            raise ValidationError("Article revision_id must be a positive integer.")
            
        if not self.content:
            raise ValidationError("Article content cannot be empty.")
            
        if not self.url or not self.url.startswith("http"):
            raise ValidationError("Article url must be a valid HTTP/HTTPS URL.")


@dataclass
class Category:
    """Represents a Wikipedia category and its members.
    
    Attributes:
        title: The name of the category (e.g., 'Category:Python (programming language)').
        page_id: The unique Wikipedia page identifier for the category.
        subcategories: A list of subcategory titles.
        articles: A list of article titles belonging directly to this category.
        
    Validation Rules:
        - title is stripped of leading and trailing whitespace.
        - title must not be empty.
        - page_id must be a positive integer.
    """
    
    title: str
    page_id: int
    subcategories: list[str] = field(default_factory=list)
    articles: list[str] = field(default_factory=list)
    
    def __post_init__(self) -> None:
        """Validates the category data."""
        
        if isinstance(self.title, str):
            self.title = self.title.strip()
            
        if not self.title:
            raise ValidationError("Category title cannot be empty.")
            
        if self.page_id < 0:
            raise ValidationError("Category page_id must not be negative.")


@dataclass
class MediaAsset:
    """Represents a media file (like an image) used in an article.
    
    Attributes:
        filename: The name of the file (e.g., 'Python_logo.svg').
        url: The source URL to download the asset.
        content_type: The MIME type (e.g., 'image/svg+xml'), if known.
        
    Validation Rules:
        - filename and url are stripped of leading and trailing whitespace.
        - filename must not be empty.
        - url must be a valid HTTP or HTTPS URL.
    """
    
    filename: str
    url: str
    content_type: str | None = None
    
    def __post_init__(self) -> None:
        """Validates the media asset data."""
        
        if isinstance(self.filename, str):
            self.filename = self.filename.strip()
        if isinstance(self.url, str):
            self.url = self.url.strip()
            
        if not self.filename:
            raise ValidationError("MediaAsset filename cannot be empty.")
            
        if not self.url or not self.url.startswith("http"):
            raise ValidationError("MediaAsset url must be a valid HTTP/HTTPS URL.")


@dataclass
class DownloadResult:
    """Represents the outcome of an attempt to collect an article or asset.
    
    Attributes:
        success: True if the download and storage succeeded.
        title: The title of the article or asset that was processed.
        error_message: Explanatory text if the download failed.
        file_path: The local path where it was saved, if successful.
        
    Validation Rules:
        - title is stripped of leading and trailing whitespace.
        - title must not be empty.
        - If success is False, error_message must be provided.
        - If success is True, file_path must be provided.
    """
    
    success: bool
    title: str
    error_message: str | None = None
    file_path: str | None = None
    
    def __post_init__(self) -> None:
        """Validates the result structure."""
        
        if isinstance(self.title, str):
            self.title = self.title.strip()
            
        if not self.title:
            raise ValidationError("DownloadResult title cannot be empty.")
            
        if not self.success and not self.error_message:
            raise ValidationError("Failed DownloadResult must include an error_message.")
            
        if self.success and not self.file_path:
            raise ValidationError("Successful DownloadResult must include a file_path.")


@dataclass
class ExportResult:
    """Represents the outcome of an attempt to export an article to a specific format.
    
    Attributes:
        success: True if the export and file write succeeded.
        title: The title of the article that was processed.
        error_message: Explanatory text if the export failed.
        file_path: The local path where the export was saved, if successful.
        
    Validation Rules:
        - title is stripped of leading and trailing whitespace.
        - title must not be empty.
        - If success is False, error_message must be provided.
        - If success is True, file_path must be provided.
    """
    
    success: bool
    title: str
    error_message: str | None = None
    file_path: str | None = None
    
    def __post_init__(self) -> None:
        """Validates the result structure."""
        
        if isinstance(self.title, str):
            self.title = self.title.strip()
            
        if not self.title:
            raise ValidationError("ExportResult title cannot be empty.")
            
        if not self.success and not self.error_message:
            raise ValidationError("Failed ExportResult must include an error_message.")
            
        if self.success and not self.file_path:
            raise ValidationError("Successful ExportResult must include a file_path.")


@dataclass
class SearchResult:
    """Represents a match from an index search.
    
    Attributes:
        page_id: The unique Wikipedia page identifier of the matched article.
        title: The title of the matched article.
        snippet: An optional preview snippet containing the match.
        
    Validation Rules:
        - title is stripped of leading and trailing whitespace.
        - title must not be empty.
        - page_id must be a positive integer.
    """
    
    page_id: int
    title: str
    snippet: str | None = None
    
    def __post_init__(self) -> None:
        """Validates the search result structure."""
        
        if isinstance(self.title, str):
            self.title = self.title.strip()
            
        if not self.title:
            raise ValidationError("SearchResult title cannot be empty.")
            
        if self.page_id <= 0:
            raise ValidationError("SearchResult page_id must be a positive integer.")


