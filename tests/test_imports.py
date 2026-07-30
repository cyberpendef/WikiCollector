"""Import safety tests for the WikiCollector skeleton.

These tests verify that the initial package modules can be imported without
performing side effects such as network calls, filesystem writes, or command
line parsing.
"""

import importlib

# ^ ``importlib`` is part of Python's standard library.
#   It lets tests import modules by name, which is useful when checking a list
#   of architecture modules without repeating nearly identical import lines.
import unittest

# ^ ``unittest`` is Python's built-in testing framework.
#   WikiCollector may later use pytest for a richer developer experience, but
#   using ``unittest`` now keeps the earliest skeleton runnable without adding a
#   dependency before the project metadata exists.


class ImportSafetyTests(unittest.TestCase):
    """Tests that verify the package skeleton is import-safe."""

    def test_architecture_modules_import_without_side_effects(self) -> None:
        """Import every planned module in the package skeleton."""

        module_names = [
            "collector",
            "collector.api",
            "collector.cache",
            "collector.cli",
            "collector.config",
            "collector.exceptions",
            "collector.exporters",
            "collector.indexing",
            "collector.logging",
            "collector.models",
            "collector.services",
            "collector.storage",
        ]

        for module_name in module_names:
            # Importing by name exercises the same import system real users and
            # application code will rely on.
            importlib.import_module(module_name)

    @unittest.mock.patch('collector.cli.questionary.select')
    def test_cli_main_placeholder_returns_success_exit_code(self, mock_select: unittest.mock.MagicMock) -> None:
        """The temporary CLI placeholder should be callable and successful."""
        mock_select.return_value.ask.return_value = "Only the single article 'Placeholder'"

        from collector.cli import main

        self.assertEqual(main(["collect", "Placeholder"]), 0)


if __name__ == "__main__":
    # This guard lets a developer run this file directly with
    # ``python tests/test_imports.py`` while still supporting discovery.
    unittest.main()
