# Roadmap

WikiCollector is developed in small milestones. Each milestone must leave the
repository runnable and documented.

## Milestone 0: Foundation

Status: In progress

- Establish project documentation.
- Establish AI handoff state.
- Keep the starter application runnable.
- Add a repeatable file-manifest generator.

## Milestone 1: Core API Client

- Move constants into `collector/constants.py`.
- Add configuration dataclasses in `collector/config.py`.
- Wrap `requests` exceptions in custom project exceptions.
- Add retry policy abstractions.
- Add unit tests with mocked HTTP responses.

## Milestone 2: Article Downloading

- Add article models.
- Add summary and page-content download workflows.
- Add filesystem storage with safe path handling.
- Add JSON export.

## Milestone 3: Categories

- Download category members.
- Traverse categories recursively with depth limits.
- Track visited categories and pages.
- Persist resumable traversal state.

## Milestone 4: Exports and Indexing

- Markdown export.
- HTML export.
- SQLite metadata indexing.
- Offline search.

## Milestone 5: User Interfaces

- CLI.
- Flask web interface.
- Progress reporting.
- Download inspection views.

## Milestone 6: Distribution

- PyPI packaging.
- Generated documentation site.
- Plugin API.
- Integration tests and release automation.

