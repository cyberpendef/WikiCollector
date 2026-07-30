# Current State

## Snapshot

WikiCollector has completed Sprint 0 foundation work and has started Sprint 1. The project currently has planning documentation, AI handoff documentation, baseline user-facing documentation, project metadata, an import-safe Python package skeleton, a project exception hierarchy, and typed configuration objects.

## What Works

- The development plan exists at `project_state/wiki_collector_development_plan.md`.
- Stable AI context exists at `AI_CONTEXT.md`.
- Current handoff state exists at `AI_HANDOFF.md`.
- Initial project-state files exist for current state, decisions, known issues, and testing status.
- `main.py` exists as a thin entry point.
- `collector/` exists with placeholder modules for each planned architecture layer.
- `tests/` exists with import-safety tests.
- `pyproject.toml` exists with package metadata, Python 3.12+ requirement, console script metadata, and optional development tool extras.
- `README.md` exists and includes installation, usage, output folder structure, and known limitations.
- `CHANGELOG.md` exists and records foundation work and Sprint 1 features.
- `project_state/release_checklist.md` exists to track release readiness.
- `project_state/file_manifest.md` exists and lists important files and purposes.
- `collector.exceptions` defines `WikiCollectorError`, `ConfigurationError`, `APIError`, `StorageError`, `ExportError`, `ValidationError`, and `IndexingError`.
- `collector.config` defines `PathConfig`, `APIConfig`, `ExportConfig`, `WikiCollectorConfig`, and `default_config()`.
- `tests/test_config.py` verifies defaults, path normalization, export format normalization, and validation failures.
- `tests/test_exceptions.py` verifies exception inheritance and message preservation.
- `collector.logging` defines `setup_logging()`.
- `tests/test_logging.py` verifies default and verbose logging levels.
- `collector.models` defines `Article`, `Category`, `MediaAsset`, and `DownloadResult`.
- `tests/test_models.py` verifies core domain models and validation rules.
- `collector.api` defines `APIClient` protocol and `MediaWikiClient` implementation.
- `collector.storage` defines `ArticleStorage` protocol.
- `tests/test_api.py` verifies fake client implements protocol.
- `tests/test_mediawiki_client.py` verifies MediaWikiClient behavior using mock responses.
- `tests/test_storage.py` verifies fake storage implements protocol and behaves correctly.
- `collector.services` defines `ArticleCollectionService`.
- `tests/test_storage.py` verifies fake storage implements protocol and behaves correctly.
- `collector.services` defines `ArticleCollectionService` with resume capabilities.
- `tests/test_services.py` verifies article collection service.
- `collector.resume` defines `ResumeManifest` protocol and `JSONResumeManifest`.
- `tests/test_resume.py` verifies resume manifest tracking and saving.
- `collector.exporters` defines `Exporter` protocol, `MarkdownExporter`, and `ObsidianExporter`.
- `tests/test_exporters.py` verifies exporters.
- `collector.cache` defines `Cache` protocol, `InMemoryCache`, and `FilesystemCache`.
- `tests/test_cache.py` verifies cache interfaces.
- `collector.models` contains domain models that fail early upon invalid data creation.
- `python -m compileall main.py collector tests` passes.
- `python -m unittest discover tests` and `python -m pytest tests/` pass with 104 tests.
- Codestyle matches PEP 8 via `ruff` and type hints are consistent throughout via `mypy`.

## What Does Not Exist Yet

- Any indexing or search implementation
- Using Cache in the API client or service orchestrator

## Latest Completed Micro-task

Micro-task 8.1.1: Expand Automated Tests.

## Next Micro-task

Micro-task 8.1.2: Add Lint and Type Checks Where Useful.

## Assumptions

- This workspace is being treated as a fresh start because no existing project files were present before the plan was created.
- Runtime implementation should continue with standard-library Python unless a dependency provides clear value.
- Optional development tools are documented in `pyproject.toml` but are not required to run the current skeleton.
- The next task should Add Lint and Type Checks Where Useful.
- The micro-task consent workflow remains active.
