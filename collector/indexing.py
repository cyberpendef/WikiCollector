"""Indexing and search boundaries for WikiCollector.

This module will hold interfaces and implementations for local indexes,
including SQLite metadata tables and future full-text search.

Indexing is separate from storage because storing an article and searching over
articles are related but different responsibilities.
"""

