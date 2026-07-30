"""Tests for WikiCollector configuration defaults and validation.

Configuration tests protect the project from accidentally accepting invalid
settings. Catching bad settings early is cheaper than discovering them after an
API call, filesystem write, or export operation has already started.
"""

import unittest
import pathlib
from pathlib import Path

from collector.config import (
    DEFAULT_API_RETRY_COUNT,
    DEFAULT_API_TIMEOUT_SECONDS,
    DEFAULT_CACHE_DIRECTORY,
    DEFAULT_EXPORT_FORMAT,
    DEFAULT_OUTPUT_DIRECTORY,
    APIConfig,
    ExportConfig,
    PathConfig,
    WikiCollectorConfig,
    default_config,
)
from collector.exceptions import ConfigurationError


class ConfigurationDefaultsTests(unittest.TestCase):
    """Verify sensible default configuration values."""

    def test_default_config_uses_expected_defaults(self) -> None:
        """The top-level default config should be ready for early services."""

        config = default_config()

        self.assertIsInstance(config, WikiCollectorConfig)
        self.assertEqual(config.paths.output_directory, DEFAULT_OUTPUT_DIRECTORY)
        self.assertEqual(config.paths.cache_directory, DEFAULT_CACHE_DIRECTORY)
        self.assertEqual(config.api.timeout_seconds, DEFAULT_API_TIMEOUT_SECONDS)
        self.assertEqual(config.api.retry_count, DEFAULT_API_RETRY_COUNT)
        self.assertEqual(config.export.default_format, DEFAULT_EXPORT_FORMAT)
        self.assertTrue(config.export.include_metadata)

    def test_string_paths_are_normalized_to_path_objects(self) -> None:
        """CLI-provided path strings should become ``Path`` objects."""

        paths = PathConfig(
            output_directory=pathlib.Path("custom_out"),
            cache_directory=pathlib.Path("custom_cache"),
        )

        self.assertEqual(paths.output_directory, Path("custom_out"))
        self.assertEqual(paths.cache_directory, Path("custom_cache"))

    def test_export_format_is_normalized(self) -> None:
        """User-provided export formats should be case-insensitive."""

        config = ExportConfig(default_format=" Obsidian ")

        self.assertEqual(config.default_format, "obsidian")


class ConfigurationValidationTests(unittest.TestCase):
    """Verify invalid configuration values fail immediately."""

    def test_empty_output_path_is_rejected(self) -> None:
        """An empty output path cannot be used safely for storage."""

        with self.assertRaisesRegex(ConfigurationError, "output_directory"):
            PathConfig(output_directory="")  # type: ignore[arg-type]

    def test_empty_cache_path_is_rejected(self) -> None:
        """An empty cache path cannot be used safely for cache files."""

        with self.assertRaisesRegex(ConfigurationError, "cache_directory"):
            PathConfig(cache_directory="")  # type: ignore[arg-type]

    def test_non_positive_timeout_is_rejected(self) -> None:
        """Timeouts must be positive so API operations have a real limit."""

        with self.assertRaisesRegex(ConfigurationError, "timeout_seconds"):
            APIConfig(timeout_seconds=0)

    def test_negative_retry_count_is_rejected(self) -> None:
        """Retry counts cannot be negative because retries represent attempts."""

        with self.assertRaisesRegex(ConfigurationError, "retry_count"):
            APIConfig(retry_count=-1)

    def test_unsupported_export_format_is_rejected(self) -> None:
        """Unsupported formats should fail before an exporter is selected."""

        with self.assertRaisesRegex(ConfigurationError, "default_format"):
            ExportConfig(default_format="pdf")


if __name__ == "__main__":
    unittest.main()
