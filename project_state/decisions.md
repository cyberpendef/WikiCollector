# Architectural Decisions

## Decision 0001: Use Layered Architecture

Status: Accepted

WikiCollector will use a layered architecture:

- `main.py` delegates to `collector.cli`.
- `collector.cli` handles command-line parsing and user-facing output.
- `collector.services` orchestrates workflows.
- `collector.models` defines domain objects.
- `collector.api`, `collector.storage`, `collector.cache`, `collector.exporters`, and `collector.indexing` provide boundary implementations.

Reason:

This keeps business logic separate from HTTP, filesystem, database, and terminal concerns. It also makes the project easier to test and easier for beginners to understand.

## Decision 0002: Preserve AI-Readable Project State

Status: Accepted

WikiCollector will maintain durable state files under the repository root and `project_state/`.

Reason:

The project is expected to continue across AI sessions. Important state should live in files, not only in chat history.

## Decision 0003: Require Micro-task Consent Gates

Status: Accepted

After each micro-task, work stops and asks for user consent before continuing unless the user grants advance consent for a larger scope.

Reason:

The project is long-lived and educational. Small consent gates keep scope controlled and make progress easier to review.

## Decision 0004: Delay Runtime Dependencies

Status: Accepted

The project will begin with Python standard-library modules where practical. External dependencies will be added only when they provide clear value.

Reason:

Early dependency restraint keeps the foundation understandable, portable, and easy to run.

## Decision 0005: Use `pyproject.toml` as the Project Metadata Source

Status: Accepted

WikiCollector will use `pyproject.toml` for package metadata, Python version requirements, console script registration, and tool configuration.

Reason:

`pyproject.toml` is the modern standard entry point for Python build metadata. Keeping package and tool configuration in one predictable file makes the project easier for humans, packaging tools, and future AI agents to understand.

## Decision 0006: Keep Runtime Dependencies Empty at Foundation Stage

Status: Accepted

The initial `pyproject.toml` declares no runtime dependencies. Development tools such as `pytest`, `ruff`, and `mypy` are listed as optional extras only.

Reason:

The skeleton should run without installing third-party packages. Optional extras document the intended quality tools without forcing them onto users before the first real workflow exists.
