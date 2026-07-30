"""Central logging setup for WikiCollector.

Library modules should create loggers, but they should not configure global
handlers at import time. Centralizing logging setup lets the CLI decide how
verbose output should be while keeping services and API code reusable.
"""

import logging

# ^ The `logging` module is part of Python's standard library.
#   It provides a flexible framework for emitting log messages from Python programs.
# CONCEPT: Logging is better than print() because it supports different severity levels
#   (DEBUG, INFO, WARNING, ERROR, CRITICAL) and can be easily configured to output
#   to files, network sockets, or the console without changing the code that emits the messages.

def setup_logging(verbose: bool = False) -> None:
    """Configures the root logger for the WikiCollector application.
    
    This function should only be called once by the CLI entry point.
    It configures the logging level and the output format.
    
    Args:
        verbose: If True, sets the logging level to DEBUG for more detailed output.
                 If False, sets the level to INFO for standard operational output.
    """
    
    level = logging.DEBUG if verbose else logging.INFO
    # ^ Determines the threshold for which log messages will be processed.
    #   If verbose is True, we want to see all messages, including DEBUG.
    #   Otherwise, we only want to see INFO and more severe messages (WARNING, ERROR, CRITICAL).
    
    log_format = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    # ^ Defines the string format for the log messages.
    #   - %(asctime)s: When the event occurred.
    #   - %(name)s: The name of the logger (usually the module name).
    #   - %(levelname)s: The severity level of the message.
    #   - %(message)s: The actual log message.
    
    logging.basicConfig(level=level, format=log_format, force=True)
    # ^ Configures the root logger with the specified level and format.
    #   This applies globally to all loggers in the application that don't have
    #   their own specific configuration.
    #   The 'force=True' argument (added in Python 3.8) ensures that any existing
    #   logging configuration is overridden, which is particularly useful during testing.
    
    logger = logging.getLogger(__name__)
    # ^ Creates a logger instance for this specific module.
    
    logger.debug(f"Logging initialized. Verbose mode: {verbose}")
    # ^ Emits a DEBUG level message to confirm that logging has been successfully configured.

