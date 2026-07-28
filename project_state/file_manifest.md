# File Manifest

This manifest lists important project files and their current purpose. It should be updated whenever files are added, removed, renamed, or significantly repurposed.

## Root Files

| File | Purpose | Current Status |
| --- | --- | --- |
| `README.md` | Human-facing project overview, current capabilities, limitations, and basic check commands. | Baseline documentation exists. |
| `CHANGELOG.md` | Human-readable record of user-visible changes. | Baseline unreleased entry exists. |
| `AI_CONTEXT.md` | Stable context for future AI agents and maintainers. | Exists and should remain high-level. |
| `AI_HANDOFF.md` | Current task status, latest completed micro-task, next recommended action, and latest checks. | Exists and should be updated after each micro-task. |
| `main.py` | Thin application entry point that delegates to `collector.cli.main`. | Placeholder; no real CLI behavior yet. |
| `pyproject.toml` | Python package metadata, build backend, console script, Python version requirement, and optional dev tool configuration. | Exists with no runtime dependencies. |

## Package Files

| File | Purpose | Current Status |
| --- | --- | --- |
| `collector/__init__.py` | Package marker and package metadata such as `__version__`. | Placeholder. |
| `collector/api.py` | Future Wikipedia and MediaWiki API boundary. | Placeholder module docstring only. |
| `collector/cache.py` | Future cache and resume-state boundary. | Placeholder module docstring only. |
| `collector/cli.py` | Command-line interface boundary. | Placeholder `main()` returns `0`. |
| `collector/config.py` | Typed configuration defaults and validation for paths, API settings, and export settings. | Defines focused config dataclasses and `default_config()`. |
| `collector/exceptions.py` | Project-specific exception hierarchy for expected WikiCollector failures. | Defines base and layer-specific errors. |
| `collector/exporters.py` | Future Markdown, Obsidian, HTML, JSON, and other exporters. | Placeholder module docstring only. |
| `collector/indexing.py` | Future SQLite indexing and search boundary. | Placeholder module docstring only. |
| `collector/logging.py` | Future centralized logging setup. | Placeholder module docstring only. |
| `collector/models.py` | Future domain models such as `Article`, `Category`, `MediaAsset`, and `DownloadResult`. | Placeholder module docstring only. |
| `collector/services.py` | Future application service layer for collection workflows. | Placeholder module docstring only. |
| `collector/storage.py` | Future filesystem and database persistence boundary. | Placeholder module docstring only. |

## Test Files

| File | Purpose | Current Status |
| --- | --- | --- |
| `tests/__init__.py` | Marks `tests` as a package for consistent discovery. | Exists. |
| `tests/test_config.py` | Verifies configuration defaults, normalization, and validation failures. | 8 unittest tests pass. |
| `tests/test_exceptions.py` | Verifies project exception inheritance and message preservation. | 3 unittest tests pass. |
| `tests/test_imports.py` | Verifies the architecture skeleton imports safely and the placeholder CLI returns success. | 2 unittest tests pass. |

## Project State Files

| File | Purpose | Current Status |
| --- | --- | --- |
| `project_state/wiki_collector_development_plan.md` | Full mission, architecture, sprint plan, micro-task plan, testing strategy, documentation strategy, and handoff protocol. | Exists and tracks micro-task completion. |
| `project_state/current_state.md` | Snapshot of what currently works, what does not exist, latest task, and next task. | Exists and updated through Micro-task 0.3.1. |
| `project_state/decisions.md` | Architectural decisions and reasons. | Exists with initial foundation decisions. |
| `project_state/known_issues.md` | Known bugs, limitations, risks, and unresolved project issues. | Exists and updated through Micro-task 0.3.1. |
| `project_state/testing_status.md` | Latest test/check commands and results. | Exists and updated through Micro-task 0.3.1. |
| `project_state/file_manifest.md` | This file. Lists important project files and their purpose. | Created in Micro-task 0.3.1. |

## Generated Files to Exclude

These paths may be created by checks or packaging tools and should not be treated as source files:

- `__pycache__/`
- `*.pyc`
- `*.egg-info/`
- `build/`
- `dist/`
- `.pytest_cache/`
- `.mypy_cache/`
- `.ruff_cache/`
