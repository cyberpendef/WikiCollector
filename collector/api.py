"""Wikipedia API boundary for WikiCollector.

This module will contain interfaces and concrete clients for the MediaWiki API.
Keeping API code here prevents HTTP details from leaking into services,
exporters, storage, or command-line parsing.

Future responsibilities:

- Build timeout-aware and retry-aware requests.
- Convert external HTTP failures into project-specific exceptions.
- Parse Wikipedia responses into domain models from ``collector.models``.
"""

