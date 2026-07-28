"""Central logging setup for WikiCollector.

Library modules should create loggers, but they should not configure global
handlers at import time. Centralizing logging setup lets the CLI decide how
verbose output should be while keeping services and API code reusable.
"""

