"""Configuration objects and defaults for WikiCollector.

This module defines typed settings for paths, API behavior, and export behavior.
Configuration belongs in its own module because many layers need settings, but
no layer should invent its own hardcoded paths, timeouts, or magic values.

CONCEPT: Typed configuration.
    A configuration object gives the application one clear place to validate
    settings. That is safer than scattering hardcoded paths or magic numbers
    across API clients, services, and exporters.
"""

from dataclasses import dataclass, field

# ^ ``dataclasses`` is part of Python's standard library.
#   A dataclass is a concise way to define classes that mainly store data.
# CONCEPT: Dataclass configuration objects.
#   Dataclasses generate useful methods such as ``__init__`` automatically, so
#   configuration code can focus on defaults and validation instead of boilerplate.
from pathlib import Path

# ^ ``pathlib`` is part of Python's standard library.
#   ``Path`` represents filesystem paths as objects instead of plain strings.
# BEST PRACTICE: Prefer ``Path`` for new Python code because it works across
#   Linux, macOS, and Windows and makes path operations explicit.
from collector.exceptions import ConfigurationError

DEFAULT_OUTPUT_DIRECTORY = Path("wiki_collection")
DEFAULT_CACHE_DIRECTORY = Path(".wikicollector_cache")
DEFAULT_API_TIMEOUT_SECONDS = 15.0
DEFAULT_API_RETRY_COUNT = 2
DEFAULT_EXPORT_FORMAT = "markdown"
SUPPORTED_EXPORT_FORMATS = frozenset({"markdown", "obsidian", "html", "json"})


def _coerce_path(value: str | Path, setting_name: str) -> Path:
    """Convert a path-like setting to ``Path`` and reject empty values.

    Parameters:
        value: User-provided path value as a string or ``Path``.
        setting_name: Name used in error messages.

    Returns:
        A ``Path`` object representing the setting.

    Raises:
        ConfigurationError: If the path is empty or not path-like.
    """

    if isinstance(value, str) and value.strip() == "":
        raise ConfigurationError(f"{setting_name} cannot be empty.")

    try:
        # ``Path`` accepts strings and path-like objects. Centralizing this
        # conversion keeps the dataclasses below small and consistent.
        path = Path(value)
    except TypeError as exc:
        raise ConfigurationError(f"{setting_name} must be a filesystem path.") from exc

    if str(path).strip() == "":
        raise ConfigurationError(f"{setting_name} cannot be empty.")

    return path


def _validate_positive_number(value: float, setting_name: str) -> None:
    """Ensure a numeric setting is greater than zero.

    Parameters:
        value: Numeric value to validate.
        setting_name: Name used in error messages.

    Raises:
        ConfigurationError: If the value is zero or negative.
    """

    if value <= 0:
        raise ConfigurationError(f"{setting_name} must be greater than zero.")


@dataclass(frozen=True)
class PathConfig:
    """Filesystem paths used by WikiCollector.

    Parameters:
        output_directory: Folder where collected article data and exports will
            be written.
        cache_directory: Folder where cache files and future resume state will
            be written.

    Raises:
        ConfigurationError: If either path is empty or not path-like.
    """

    output_directory: Path = DEFAULT_OUTPUT_DIRECTORY
    cache_directory: Path = DEFAULT_CACHE_DIRECTORY

    def __post_init__(self) -> None:
        # Frozen dataclasses block normal assignment. ``object.__setattr__`` is
        # the supported way to normalize values during construction while still
        # keeping the finished object immutable.
        object.__setattr__(
            self,
            "output_directory",
            _coerce_path(self.output_directory, "output_directory"),
        )
        object.__setattr__(
            self,
            "cache_directory",
            _coerce_path(self.cache_directory, "cache_directory"),
        )


@dataclass(frozen=True)
class APIConfig:
    """Wikipedia API behavior settings.

    Parameters:
        timeout_seconds: Maximum time a single API operation should wait before
            failing.
        retry_count: Number of retries after the first failed API attempt.

    Raises:
        ConfigurationError: If timeout is not positive or retry count is
        negative.
    """

    timeout_seconds: float = DEFAULT_API_TIMEOUT_SECONDS
    retry_count: int = DEFAULT_API_RETRY_COUNT

    def __post_init__(self) -> None:
        _validate_positive_number(self.timeout_seconds, "timeout_seconds")

        if self.retry_count < 0:
            raise ConfigurationError("retry_count cannot be negative.")


@dataclass(frozen=True)
class ExportConfig:
    """Export behavior settings.

    Parameters:
        default_format: Export format used when the user does not choose one.
        include_metadata: Whether exported files should include source metadata.

    Raises:
        ConfigurationError: If the default export format is unsupported.
    """

    default_format: str = DEFAULT_EXPORT_FORMAT
    include_metadata: bool = True

    def __post_init__(self) -> None:
        normalized_format = self.default_format.lower().strip()

        if normalized_format not in SUPPORTED_EXPORT_FORMATS:
            supported = ", ".join(sorted(SUPPORTED_EXPORT_FORMATS))
            raise ConfigurationError(
                f"default_format must be one of: {supported}."
            )

        object.__setattr__(self, "default_format", normalized_format)


@dataclass(frozen=True)
class WikiCollectorConfig:
    """Top-level configuration for application services.

    Parameters:
        paths: Filesystem path settings.
        api: Wikipedia API behavior settings.
        export: Export behavior settings.

    Notes:
        The top-level object groups focused config sections. This avoids one
        large class with unrelated fields while still giving services a single
        object they can receive through dependency injection.
    """

    paths: PathConfig = field(default_factory=PathConfig)
    api: APIConfig = field(default_factory=APIConfig)
    export: ExportConfig = field(default_factory=ExportConfig)


def default_config() -> WikiCollectorConfig:
    """Create a new configuration object with project defaults.

    Returns:
        A fresh ``WikiCollectorConfig`` instance.

    Notes:
        This helper is intentionally tiny, but it gives CLI and tests one clear
        function to call when they want default settings.
    """

    return WikiCollectorConfig()


__all__ = [
    "APIConfig",
    "DEFAULT_API_RETRY_COUNT",
    "DEFAULT_API_TIMEOUT_SECONDS",
    "DEFAULT_CACHE_DIRECTORY",
    "DEFAULT_EXPORT_FORMAT",
    "DEFAULT_OUTPUT_DIRECTORY",
    "ExportConfig",
    "PathConfig",
    "SUPPORTED_EXPORT_FORMATS",
    "WikiCollectorConfig",
    "default_config",
]
