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

### Changed

- Marked Sprint 0 planning, handoff, package skeleton, metadata, and baseline documentation micro-tasks as complete in project-state documentation.

### Fixed

- Removed the superseded MIT license classifier from `pyproject.toml` after modern setuptools rejected combining it with the SPDX-style `license = "MIT"` expression.

### Known Limitations

- WikiCollector does not fetch, store, export, index, or search Wikipedia content yet.
- The CLI currently returns success without doing collection work.
- No configuration objects, domain models, project exceptions, API client, storage layer, cache, exporter, or index implementation exists yet.
- No domain models, API client, storage layer, cache, exporter, or index implementation exists yet.
- The workspace is not currently detected as a Git repository.
