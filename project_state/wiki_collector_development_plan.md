# WikiCollector Development Plan

## System Architecture

WikiCollector uses a layered architecture. Each layer has a focused responsibility and points inward toward domain concepts instead of outward toward tools.

```mermaid
flowchart TD
    User[User] --> CLI[collector.cli]
    CLI --> Services[collector.services]
    Services --> Models[collector.models]
    Services --> APIBoundary[collector.api abstractions]
    Services --> StorageBoundary[collector.storage abstractions]
    Services --> CacheBoundary[collector.cache abstractions]
    Services --> ExporterBoundary[collector.exporters abstractions]
    Services --> IndexBoundary[collector.indexing abstractions]
    APIBoundary --> Wikipedia[Wikipedia / MediaWiki API]
    StorageBoundary --> Filesystem[Local filesystem]
    CacheBoundary --> CacheFiles[Local cache]
    ExporterBoundary --> Markdown[Markdown / Obsidian / HTML / JSON]
    IndexBoundary --> SQLite[SQLite / FTS]
    Services --> Logging[collector.logging]
    Services --> Exceptions[collector.exceptions]
```

## Module Map

| Path | Responsibility |
| --- | --- |
| `main.py` | Thin application entry point that delegates to `collector.cli`. |
| `collector/__init__.py` | Package marker and public package metadata. |
| `collector/cli.py` | Parses command-line input and calls services. CLI argument parsing, user-facing command dispatch, intentional terminal output. |
| `collector/config.py` | Typed configuration objects, defaults, and path settings. |
| `collector/api.py` | Wikipedia/MediaWiki API client interfaces and concrete transport code. |
| `collector/models.py` | Domain models such as `Article`, `Category`, `MediaAsset`, and `DownloadResult`. |
| `collector/services.py` | Orchestrates application workflows such as collecting articles and coordinating storage/export and depends on interfaces plus domain models. |
| `collector/storage.py` | Filesystem and future database persistence boundaries. |
| `collector/cache.py` | Cache interfaces and implementations for responses, resume state, and incremental sync. |
| `collector/exporters.py` | Markdown, Obsidian, HTML, JSON, and future export implementations. |
| `collector/indexing.py` | SQLite indexing, full-text search, and search result models. |
| `collector/logging.py` | Central logging setup and logging conventions. |
| `collector/exceptions.py` | Project-specific exception hierarchy. |
| `tests/` | Focused automated tests for behavior, edge cases, and failure paths. |
| `docs/` | Human-facing guides and reference documentation. |
| `project_state/` | Durable project memory for humans and future AI agents. |

## Data Flow

### Minimal Article Collection Flow

```mermaid
sequenceDiagram
    participant U as User
    participant CLI as collector.cli
    participant S as collector.services
    participant C as collector.config
    participant A as collector.api
    participant ST as collector.storage
    participant E as collector.exporters
    participant L as collector.logging

    U->>CLI: wiki-collector collect "Python (programming language)"
    CLI->>C: Load defaults and CLI overrides
    CLI->>S: collect_articles(titles, config)
    S->>A: fetch_article(title)
    A-->>S: Article metadata and content
    S->>ST: save_article(article)
    S->>E: export_article(article)
    S->>L: Log progress and outcomes
    S-->>CLI: DownloadResult
    CLI-->>U: Summary output
```

### Future Resume and Cache Flow

```mermaid
flowchart LR
    Title[Article Title] --> CacheCheck{Cached and fresh?}
    CacheCheck -- Yes --> CachedArticle[Use cached article]
    CacheCheck -- No --> Fetch[Fetch from Wikipedia API]
    Fetch --> Validate[Validate response]
    Validate --> SaveCache[Update cache]
    CachedArticle --> Store[Persist structured data]
    SaveCache --> Store
    Store --> Export[Export formats]
    Store --> Index[Index for search]
```
## Run Current Checks and Recommended commands as the project grows:
From the repository root:
```bash
python -m compileall main.py collector tests
python -m pytest
python -m unittest discover tests
python -m ruff check .
python -m mypy collector
```
Early phases may not run every command if the related tool or path does not exist yet. Each micro-task must record what was actually run in `project_state/testing_status.md` once that file exists.
## AI Handoff Protocol or Development Workflow
WikiCollector is being built one micro-task at a time. At the end of every micro-task, update the relevant state files after they exist:
1. Record the completed micro-task.
2. Record files changed.
3. Record tests/checks run and their results.
4. Record known issues, assumptions and unresolved questions.
5. Record the exact next actions and recommended micro-task.
2. Update project-state documentation.This workflow is intentional because the project is expected to survive context loss across multiple AI-assisted sessions.
6. Stop and ask for consent before continuing, unless the user has explicitly granted advance consent for the current sprint.


## Sprint Plan

## Sprint 0: Project Foundation, Documentation, Packaging, Repo Layout

### Sprint Goal

Create a durable, runnable project foundation that future humans and AI agents can safely extend.

### Phase 0.1: Planning and State Files

#### Micro-task 0.1.1: Create Development Plan

- [x] Create `project_state/wiki_collector_development_plan.md`.
- [x] Define mission, architecture, sprint plan, testing strategy, documentation strategy, and handoff protocol.
- [x] Record the current status before runtime code exists.

Acceptance criteria:

- [x] The plan exists in Obsidian-friendly Markdown.
- [x] The plan includes Mermaid diagrams.
- [x] The plan defines sprints, phases, micro-tasks, and acceptance criteria.
- [x] No runtime Python code is created before this plan.

#### Micro-task 0.1.2: Create AI Context and Handoff Files

- [x] Create `AGENTS.md`.
- [x] Create `AI_HANDOFF.md`.
- [x] Create `project_state/current_state.md`.
- [x] Create `project_state/decisions.md`.
- [x] Create `project_state/known_issues.md`.
- [x] Create `project_state/testing_status.md`.

Acceptance criteria:

- [x] A future AI agent can understand the project without chat history.
- [x] The files identify the latest completed micro-task and next action.
- [x] Known limitations are explicit rather than implicit.

### Phase 0.2: Repository Layout

#### Micro-task 0.2.1: Create Package and Test Skeleton

- [x] Create `collector/`.
- [x] Create `tests/`.
- [x] Create placeholder package modules with educational module docstrings.
- [x] Create `main.py` as a thin entry point placeholder.

Acceptance criteria:

- [x] The repository has the agreed package structure.
- [x] `python -m compileall main.py collector tests` succeeds.
- [x] No module performs network or filesystem side effects at import time.

#### Micro-task 0.2.2: Create Project Metadata

- [x] Create `pyproject.toml`.
- [x] Define Python version requirement.
- [x] Add initial development tooling configuration only where useful.

Acceptance criteria:

- [x] Project metadata can be read by standard Python packaging tools.
- [x] Tool choices are documented.
- [x] No unnecessary dependency is introduced.

### Phase 0.3: Baseline Documentation

#### Micro-task 0.3.1: Create README, CHANGELOG, and File Manifest

- [x] Create `README.md`.
- [x] Create `CHANGELOG.md`.
- [x] Create `project_state/file_manifest.md`.

Acceptance criteria:

- [x] README explains current capabilities honestly.
- [x] CHANGELOG records the foundation work.
- [x] File manifest lists important files and their purpose.

## Sprint 1: Core Domain Models, Configuration, Logging, and Exceptions

### Sprint Goal

Define the stable core language of the application: configuration, domain objects, logging, and errors.

### Phase 1.1: Exceptions and Configuration

#### Micro-task 1.1.1: Add Project Exception Hierarchy

- [x] Implement `collector.exceptions`.
- [x] Add base `WikiCollectorError`.
- [x] Add specific errors for configuration, API, storage, export, validation, and indexing.
- [x] Add tests for exception inheritance.

Acceptance criteria:

- [x] Public project errors inherit from `WikiCollectorError`.
- [x] Tests verify the hierarchy.
- [x] Module comments explain why project-specific exceptions matter.

#### Micro-task 1.1.2: Add Typed Configuration

- [x] Implement `collector.config`.
- [x] Define default output, cache, API timeout, retry count, and export settings.
- [x] Validate invalid values early.
- [x] Add tests for defaults and validation failures.

Acceptance criteria:

- [x] A config object can be created with sensible defaults.
- [x] Invalid timeout, retry count, and path values fail with useful errors.
- [x] Tests cover default and invalid configurations.

### Phase 1.2: Logging and Models

#### Micro-task 1.2.1: Add Central Logging Setup

- [ ] Implement `collector.logging`.
- [ ] Provide one setup function used by CLI entry points.
- [ ] Avoid global mutable logging behavior outside explicit setup.
- [ ] Add tests where practical.

Acceptance criteria:

- [ ] CLI code can configure logging consistently.
- [ ] Library modules can request loggers without configuring handlers.
- [ ] Logging behavior is documented.

#### Micro-task 1.2.2: Add Core Domain Models

- [ ] Implement `collector.models`.
- [ ] Add `Article`, `Category`, `MediaAsset`, and `DownloadResult`.
- [ ] Add validation for required fields where appropriate.
- [ ] Add tests for model creation and edge cases.

Acceptance criteria:

- [ ] Models are typed and serializable-friendly.
- [ ] Invalid article titles or missing content are handled intentionally.
- [ ] Tests cover successful and invalid model creation.

## Sprint 2: Wikipedia API Client and Transport Abstraction

### Sprint Goal

Create a documented API boundary for fetching Wikipedia article data without leaking raw HTTP concerns into business logic.

### Phase 2.1: API Interfaces

#### Micro-task 2.1.1: Define API Client Protocol

- [ ] Define an interface for article lookup and article fetch operations.
- [ ] Represent missing pages and API failures with project exceptions or result types.
- [ ] Add fake client tests for service compatibility.

Acceptance criteria:

- [ ] Services can depend on an abstraction instead of a concrete HTTP client.
- [ ] Missing page behavior is documented.
- [ ] Tests can run without network access.

#### Micro-task 2.1.2: Implement MediaWiki API Client

- [ ] Add timeout-aware HTTP calls.
- [ ] Add retry-aware behavior where practical.
- [ ] Parse article metadata and extract content.
- [ ] Add unit tests using mocked responses.

Acceptance criteria:

- [ ] Fetching one article returns a domain `Article`.
- [ ] Network failures become project-specific errors.
- [ ] Tests cover success, missing page, timeout, and malformed response paths.

## Sprint 3: Article Collection Service and Filesystem Storage

### Sprint Goal

Coordinate article fetching and local persistence through testable orchestration logic.

### Phase 3.1: Storage Boundary

#### Micro-task 3.1.1: Define Storage Interface

- [ ] Define save and load responsibilities.
- [ ] Keep filesystem details out of service logic.
- [ ] Add tests with temporary directories.

Acceptance criteria:

- [ ] Services can save articles through an abstraction.
- [ ] Storage errors are project-specific.
- [ ] Tests do not write outside temporary directories.

#### Micro-task 3.1.2: Implement Filesystem Article Storage

- [ ] Save raw article JSON or structured metadata.
- [ ] Use safe filenames.
- [ ] Preserve article provenance.
- [ ] Add tests for normal and invalid filenames.

Acceptance criteria:

- [ ] Article data is saved in a predictable folder structure.
- [ ] Unsafe titles do not create unsafe paths.
- [ ] Filesystem failures are handled intentionally.

### Phase 3.2: Collection Service

#### Micro-task 3.2.1: Implement Article Collection Service

- [ ] Accept one or more article titles.
- [ ] Validate input.
- [ ] Use injected API client and storage implementation.
- [ ] Return `DownloadResult` records.

Acceptance criteria:

- [ ] A fake API client can drive the service in tests.
- [ ] Missing pages and failures produce clear result states.
- [ ] The service does not print directly to the terminal.

## Sprint 4: Markdown and Obsidian Export

### Sprint Goal

Export collected articles into beginner-readable Markdown suitable for Obsidian vaults.

### Phase 4.1: Export Boundary

#### Micro-task 4.1.1: Define Exporter Interface

- [ ] Create a common exporter interface.
- [ ] Define export result metadata.
- [ ] Add tests using a fake article.

Acceptance criteria:

- [ ] Services can call exporters without knowing file details.
- [ ] Exporters report output paths and failures clearly.

#### Micro-task 4.1.2: Implement Markdown Exporter

- [ ] Write Markdown with title, source URL, metadata, and article content.
- [ ] Escape or normalize unsafe file names.
- [ ] Add tests for Markdown output.

Acceptance criteria:

- [ ] Markdown files are readable in a normal editor.
- [ ] Metadata is preserved.
- [ ] Tests verify output content and path behavior.

#### Micro-task 4.1.3: Implement Obsidian Export Option

- [ ] Add frontmatter suitable for Obsidian.
- [ ] Preserve source and collection metadata.
- [ ] Add tests for frontmatter structure.

Acceptance criteria:

- [ ] Exported notes work as plain Markdown.
- [ ] Obsidian metadata is optional and documented.

## Sprint 5: Caching, Resume Support, and Validation

### Sprint Goal

Reduce unnecessary API calls and prepare the framework for resumable and incremental workflows.

### Phase 5.1: Cache Boundary

#### Micro-task 5.1.1: Define Cache Interface

- [ ] Define get, set, stale, and invalidate concepts.
- [ ] Keep cache decisions outside the API client where possible.
- [ ] Add tests with an in-memory cache.

Acceptance criteria:

- [ ] Services can use cache without knowing storage format.
- [ ] Cache misses, hits, and stale entries are testable.

#### Micro-task 5.1.2: Implement Filesystem Cache

- [ ] Store cached API responses or normalized articles.
- [ ] Include timestamps and source metadata.
- [ ] Add tests for cache hit, miss, and stale states.

Acceptance criteria:

- [ ] Cache files stay out of source control.
- [ ] Cache behavior is deterministic in tests.

### Phase 5.2: Validation and Resume State

#### Micro-task 5.2.1: Add Article Validation

- [ ] Validate article title, page ID, revision ID, content, and source URL.
- [ ] Distinguish missing pages from invalid stored data.
- [ ] Add tests for invalid article data.

Acceptance criteria:

- [ ] Bad data fails early with useful errors.
- [ ] Validation rules are documented.

#### Micro-task 5.2.2: Add Basic Resume Manifest

- [ ] Track started, completed, skipped, and failed titles.
- [ ] Save state in a human-readable format.
- [ ] Add tests for interrupted and resumed runs.

Acceptance criteria:

- [ ] A run can resume without repeating completed titles.
- [ ] Resume state is understandable to a human.

## Sprint 6: CLI User Workflows

### Sprint Goal

Expose a complete beginner-friendly command-line workflow.

### Phase 6.1: CLI Foundation

#### Micro-task 6.1.1: Implement CLI Argument Parsing

- [ ] Accept one or more article titles.
- [ ] Accept output directory and export format options.
- [ ] Validate empty input.
- [ ] Add CLI tests.

Acceptance criteria:

- [ ] `python main.py collect "Article Title"` works.
- [ ] Invalid input exits with a useful message.

#### Micro-task 6.1.2: Connect CLI to Service

- [ ] Wire config, logging, API client, storage, and exporter.
- [ ] Print a concise result summary.
- [ ] Add tests using fakes or monkeypatching.

Acceptance criteria:

- [ ] A user can collect an article from the CLI.
- [ ] CLI output is human-readable.
- [ ] Business logic remains outside CLI parsing.

## Sprint 7: SQLite Indexing and Search

### Sprint Goal

Add persistent indexing and search foundations.

### Phase 7.1: Indexing Boundary

#### Micro-task 7.1.1: Define Index Interface

- [ ] Define article indexing and search operations.
- [ ] Add search result models.
- [ ] Add tests using fake index implementation.

Acceptance criteria:

- [ ] Services can index without depending on SQLite directly.
- [ ] Search results have stable typed fields.

#### Micro-task 7.1.2: Implement SQLite Index

- [ ] Create schema and migrations strategy.
- [ ] Store article metadata.
- [ ] Add simple full-text search where available.
- [ ] Add tests using temporary SQLite databases.

Acceptance criteria:

- [ ] Indexed articles can be searched locally.
- [ ] Schema creation is repeatable.
- [ ] Tests cover insert, update, and search.

## Sprint 8: Testing Hardening, Docs, Packaging, and Release Readiness

### Sprint Goal

Harden the first useful release for repeatable use and future contribution.

### Phase 8.1: Test and Quality Gates

#### Micro-task 8.1.1: Expand Automated Tests

- [ ] Add tests for edge cases across API, storage, exporters, and CLI.
- [ ] Add failure-path tests.
- [ ] Review fixtures and test readability.

Acceptance criteria:

- [ ] Test suite covers the first working workflow.
- [ ] Network-independent tests pass consistently.

#### Micro-task 8.1.2: Add Lint and Type Checks Where Useful

- [ ] Add `ruff` configuration if it adds immediate value.
- [ ] Add `mypy` configuration if type checking remains practical.
- [ ] Document commands and limitations.

Acceptance criteria:

- [ ] Quality commands are documented.
- [ ] Tool configuration does not create unnecessary friction.

### Phase 8.2: Release Documentation

#### Micro-task 8.2.1: Complete User Documentation

- [ ] Document installation.
- [ ] Document first article collection.
- [ ] Document output folder structure.
- [ ] Document known limitations.

Acceptance criteria:

- [ ] A beginner can run the first workflow from README alone.
- [ ] Limitations are honest and visible.

#### Micro-task 8.2.2: Prepare Release Checklist

- [ ] Add release readiness checklist.
- [ ] Update changelog.
- [ ] Update handoff files and manifest.

Acceptance criteria:

- [ ] Project state accurately reflects the release candidate.
- [ ] Future work is clearly separated from current capabilities.

## Later Sprints

- Category traversal.
- Media downloading and attribution preservation.
- HTML and JSON export refinements.
- REST API.
- GUI.
- Plugin system.
- Obsidian vault synchronization.
- Semantic search with local embeddings.
- Local browser for offline collections.
- Incremental synchronization against Wikipedia revision IDs.

## Testing Strategy

Testing starts small and expands with risk:

- Unit tests cover models, config validation, exceptions, safe path handling, exporters, and service orchestration.
- API tests use mocked responses or fake clients by default so the suite does not depend on live Wikipedia availability.
- Filesystem tests use temporary directories.
- CLI tests exercise argument parsing and workflow wiring without relying on real network calls.
- Later integration tests may opt into live Wikipedia calls behind an explicit marker or environment variable.

Required stop message:
```text
Micro-task completed: <name>. May I continue to the next micro-task?
```

## Current Status
| Area | Status | Notes |
| --- | --- | --- |
| Repository detection | Fresh/empty workspace observed | No existing files were listed in the current workspace at plan creation time. |
| Git repository | Not detected | `git status --short` reported that this directory is not inside a Git repository. |
| Runtime code | Skeleton started | Package modules and thin entry point exist, but no collection workflow exists yet. |
| Tests | Skeleton started | Import-safety tests exist. |
| Documentation | Foundation complete | Development plan, README, changelog, handoff docs, project state, and file manifest exist. |
| Latest completed micro-task | Micro-task 1.1.2 | Add typed configuration. |
| Next micro-task | Micro-task 1.2.1 | Add central logging setup. |
