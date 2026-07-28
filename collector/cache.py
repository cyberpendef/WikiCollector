"""Caching boundaries for WikiCollector.

Caching will help WikiCollector avoid repeated network calls and will support
future resumable and incremental synchronization workflows.

This module will define cache interfaces first, then concrete implementations
such as filesystem-backed caches. Services should depend on those interfaces
instead of reading cache files directly.
"""

