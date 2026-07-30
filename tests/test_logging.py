"""Tests for the central logging setup in WikiCollector."""

import logging

# ^ The `logging` module is part of Python's standard library.
import unittest

# ^ The `unittest` module is Python's built-in testing framework.
from collector.logging import setup_logging

# ^ Imports the function we want to test.

class TestLogging(unittest.TestCase):
    """Test suite for the logging configuration."""
    
    def test_setup_logging_default(self) -> None:
        """Verifies that default logging setup configures INFO level."""
        
        setup_logging(verbose=False)
        # ^ Calls the setup function with verbose=False.
        
        root_logger = logging.getLogger()
        # ^ Retrieves the root logger to check its configuration.
        
        self.assertEqual(root_logger.level, logging.INFO)
        # ^ Asserts that the root logger's level is set to INFO.
        
    def test_setup_logging_verbose(self) -> None:
        """Verifies that verbose logging setup configures DEBUG level."""
        
        setup_logging(verbose=True)
        # ^ Calls the setup function with verbose=True.
        
        root_logger = logging.getLogger()
        # ^ Retrieves the root logger.
        
        self.assertEqual(root_logger.level, logging.DEBUG)
        # ^ Asserts that the root logger's level is set to DEBUG.
