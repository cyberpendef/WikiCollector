"""Storage boundaries for WikiCollector.

This module will define how collected data is saved and loaded. Early versions
will focus on filesystem storage, while later versions may add database-backed
storage or richer collection manifests.

Keeping storage behind a boundary prevents application services from depending
on fragile path-building or serialization details.
"""

