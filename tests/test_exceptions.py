"""Tests for the WikiCollector exception hierarchy.

These tests are intentionally small because the exception module is a foundation
piece. The important behavior is that every public project error shares the
same base class while remaining specific enough for focused error handling.
"""

import unittest

from collector.exceptions import (
    APIError,
    ConfigurationError,
    ExportError,
    IndexingError,
    StorageError,
    ValidationError,
    WikiCollectorError,
)


class ExceptionHierarchyTests(unittest.TestCase):
    """Verify that public exception classes form one project family."""

    def test_specific_errors_inherit_from_project_base(self) -> None:
        """Every focused error should be catchable as ``WikiCollectorError``."""

        exception_classes = [
            ConfigurationError,
            APIError,
            StorageError,
            ExportError,
            ValidationError,
            IndexingError,
        ]

        for exception_class in exception_classes:
            with self.subTest(exception_class=exception_class.__name__):
                # ``issubclass`` checks class inheritance without needing to
                # raise and catch a real exception.
                self.assertTrue(issubclass(exception_class, WikiCollectorError))

    def test_project_errors_are_standard_exceptions(self) -> None:
        """Project errors should still work with normal Python error handling."""

        self.assertTrue(issubclass(WikiCollectorError, Exception))

    def test_error_message_is_preserved(self) -> None:
        """A helpful message passed to an exception should remain visible."""

        error = StorageError("Could not write article metadata.")

        self.assertEqual(str(error), "Could not write article metadata.")


if __name__ == "__main__":
    unittest.main()
