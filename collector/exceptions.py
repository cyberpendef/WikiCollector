"""Project-specific exceptions for WikiCollector.

This module defines the error types that WikiCollector code should raise at
public boundaries. A boundary is any place where one layer talks to another
layer, such as the CLI calling a service or a service calling storage.

Why this module exists:

- Users should see WikiCollector errors, not low-level traceback details from
  HTTP clients, filesystem calls, or database libraries.
- Tests should be able to assert clear failure categories.
- Future entry points such as a REST API or GUI should be able to translate
  errors into user-facing messages without knowing every implementation detail.

CONCEPT: Exception hierarchy.
    Python exceptions are classes. When a specific exception inherits from a
    shared base class, callers can either catch that specific error or catch the
    whole project family. For example, the CLI can catch ``WikiCollectorError``
    to handle any expected project failure, while tests can assert that invalid
    configuration raises ``ConfigurationError`` specifically.
"""


class WikiCollectorError(Exception):
    """Base class for expected WikiCollector failures.

    Parameters:
        message: Human-readable explanation of what went wrong.

    Notes:
        This class intentionally does not add custom behavior yet. The value is
        in giving all project-specific errors one common parent class.
    """


class ConfigurationError(WikiCollectorError):
    """Raised when settings or user-provided configuration are invalid.

    Examples:
        Invalid output paths, negative timeout values, unsupported export
        formats, or missing required configuration values should use this
        exception.
    """


class APIError(WikiCollectorError):
    """Raised when Wikipedia or MediaWiki API operations fail.

    Examples:
        Network timeouts, malformed API responses, rate-limit failures, and
        unexpected HTTP status codes should be translated into this exception or
        one of its future subclasses.
    """


class StorageError(WikiCollectorError):
    """Raised when local persistence operations fail.

    Examples:
        Permission errors, invalid generated paths, failed JSON writes, and
        corrupted saved article data should use this exception.
    """


class ExportError(WikiCollectorError):
    """Raised when converting collected content to an output format fails.

    Examples:
        Markdown, Obsidian, HTML, or JSON export failures belong in this error
        category so services can report export problems consistently.
    """


class ValidationError(WikiCollectorError):
    """Raised when domain data fails WikiCollector validation rules.

    Examples:
        Empty article titles, missing page identifiers, missing content, or
        invalid source URLs should be rejected with this exception.
    """


class IndexingError(WikiCollectorError):
    """Raised when local indexing or search operations fail.

    Examples:
        SQLite schema errors, full-text index update failures, and invalid
        search query handling should use this exception category.
    """


__all__ = [
    "APIError",
    "ConfigurationError",
    "ExportError",
    "IndexingError",
    "StorageError",
    "ValidationError",
    "WikiCollectorError",
]
