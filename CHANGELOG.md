# Changelog

All notable user-visible changes to WikiCollector will be documented in this file.

This project follows a simple human-readable changelog during early development. Formal semantic versioning can be adopted once the first usable release exists.

## 0.0.0 - Unreleased

### Added

- Created the development plan at `project_state/wiki_collector_development_plan.md`.
- Added AI handoff documentation in `AGENTS.md` and `AI_HANDOFF.md`.
- Added project-state files for current state, decisions, known issues, and testing status.
- Added the initial package skeleton under `collector/`.
- Added `main.py` as a thin entry point.
- Added import-safety tests under `tests/`.
- Added `pyproject.toml` with Python `>=3.12` metadata, console script metadata, no runtime dependencies, and optional development extras.
- Added `README.md` with current capabilities, limitations, and check commands.
- Added this changelog.
- Added `project_state/file_manifest.md`.
- Added the project exception hierarchy in `collector.exceptions`.
- Added tests for exception inheritance and message preservation.
- Added typed configuration objects and validation in `collector.config`.
- Added tests for configuration defaults, normalization, and invalid values.
- Added central logging setup in `collector.logging`.
- Added tests for logging setup in `tests/test_logging.py`.
- Added core domain models in `collector.models`.
- Added tests for core domain models in `tests/test_models.py`.
- Added API Client Protocol and `MediaWikiClient` with retry logic in `collector.api`.
- Added fake client for tests in `tests/test_api.py` and mocked tests in `tests/test_mediawiki_client.py`.
- Added Storage Interface Protocol in `collector.storage` and fake implementation in `tests/test_storage.py`.
- Added FilesystemArticleStorage implementation in `collector.storage`.
- Added ResumeManifest and JSONResumeManifest in `collector.resume`.
- Added ArticleCollectionService in `collector.services` for orchestrating downloads.
- Added Exporter protocol, MarkdownExporter, and ObsidianExporter in `collector.exporters`.
- Added Cache protocol, InMemoryCache, and FilesystemCache in `collector.cache`.
- Added SQLite full-text search indexing placeholder/implementation in `collector.indexing`.
- Added CLI arg parsing and commands in `collector.cli`.
- Added robust type hints (mypy) and PEP8 formatting (ruff).
- Added Release Readiness Checklist at `project_state/release_checklist.md`.

### Changed

- Marked Sprint 0 planning, handoff, package skeleton, metadata, and baseline documentation micro-tasks as complete in project-state documentation.

### Fixed

- Removed the superseded MIT license classifier from `pyproject.toml` after modern setuptools rejected combining it with the SPDX-style `license = "MIT"` expression.

### Known Limitations

- Only fetches single articles. Recursive category traversal and subcategory crawling are not yet implemented.
- Images and multimedia are not downloaded.
- Markdown conversion relies on Wikipedia extracts, so rich formatting/infoboxes are excluded.
