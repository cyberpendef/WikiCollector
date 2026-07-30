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

- [x] Implement `collector.logging`.
- [x] Provide one setup function used by CLI entry points.
- [x] Avoid global mutable logging behavior outside explicit setup.
- [x] Add tests where practical.

Acceptance criteria:

- [x] CLI code can configure logging consistently.
- [x] Library modules can request loggers without configuring handlers.
- [x] Logging behavior is documented.

#### Micro-task 1.2.2: Add Core Domain Models

- [x] Implement `collector.models`.
- [x] Add `Article`, `Category`, `MediaAsset`, and `DownloadResult`.
- [x] Add validation for required fields where appropriate.
- [x] Add tests for model creation and edge cases.

Acceptance criteria:

- [x] Models are typed and serializable-friendly.
- [x] Invalid article titles or missing content are handled intentionally.
- [x] Tests cover successful and invalid model creation.

## Sprint 2: Wikipedia API Client and Transport Abstraction

### Sprint Goal

Create a documented API boundary for fetching Wikipedia article data without leaking raw HTTP concerns into business logic.

### Phase 2.1: API Interfaces

#### Micro-task 2.1.1: Define API Client Protocol

- [x] Define an interface for article lookup and article fetch operations.
- [x] Represent missing pages and API failures with project exceptions or result types.
- [x] Add fake client tests for service compatibility.

Acceptance criteria:

- [x] Services can depend on an abstraction instead of a concrete HTTP client.
- [x] Missing page behavior is documented.
- [x] Tests can run without network access.

#### Micro-task 2.1.2: Implement MediaWiki API Client

- [x] Add timeout-aware HTTP calls.
- [x] Add retry-aware behavior where practical.
- [x] Parse article metadata and extract content.
- [x] Add unit tests using mocked responses.

Acceptance criteria:

- [x] Fetching one article returns a domain `Article`.
- [x] Network failures become project-specific errors.
- [x] Tests cover success, missing page, timeout, and malformed response paths.

## Sprint 3: Article Collection Service and Filesystem Storage

### Sprint Goal

Coordinate article fetching and local persistence through testable orchestration logic.

### Phase 3.1: Storage Boundary

#### Micro-task 3.1.1: Define Storage Interface

- [x] Define save and load responsibilities.
- [x] Keep filesystem details out of service logic.
- [x] Add tests with temporary directories.

Acceptance criteria:

- [x] Services can save articles through an abstraction.
- [x] Storage errors are project-specific.
- [x] Tests do not write outside temporary directories.

#### Micro-task 3.1.2: Implement Filesystem Article Storage

- [x] Save raw article JSON or structured metadata.
- [x] Use safe filenames.
- [x] Preserve article provenance.
- [x] Add tests for normal and invalid filenames.

Acceptance criteria:

- [x] Article data is saved in a predictable folder structure.
- [x] Unsafe titles do not create unsafe paths.
- [x] Filesystem failures are handled intentionally.

### Phase 3.2: Collection Service

#### Micro-task 3.2.1: Implement Article Collection Service

- [x] Accept one or more article titles.
- [x] Validate input.
- [x] Use injected API client and storage implementation.
- [x] Return `DownloadResult` records.

Acceptance criteria:

- [x] A fake API client can drive the service in tests.
- [x] Missing pages and failures produce clear result states.
- [x] The service does not print directly to the terminal.

## Sprint 4: Markdown and Obsidian Export

### Sprint Goal

Export collected articles into beginner-readable Markdown suitable for Obsidian vaults.

### Phase 4.1: Export Boundary

#### Micro-task 4.1.1: Define Exporter Interface

- [x] Create a common exporter interface.
- [x] Define export result metadata.
- [x] Add tests using a fake article.

Acceptance criteria:

- [x] Services can call exporters without knowing file details.
- [x] Exporters report output paths and failures clearly.

#### Micro-task 4.1.2: Implement Markdown Exporter

- [x] Write Markdown with title, source URL, metadata, and article content.
- [x] Escape or normalize unsafe file names.
- [x] Add tests for Markdown output.

Acceptance criteria:

- [x] Markdown files are readable in a normal editor.
- [x] Metadata is preserved.
- [x] Tests verify output content and path behavior.

#### Micro-task 4.1.3: Implement Obsidian Export Option

- [x] Add frontmatter suitable for Obsidian.
- [x] Preserve source and collection metadata.
- [x] Add tests for frontmatter structure.

Acceptance criteria:

- [x] Exported notes work as plain Markdown.
- [x] Obsidian metadata is optional and documented.

## Sprint 5: Caching, Resume Support, and Validation

### Sprint Goal

Reduce unnecessary API calls and prepare the framework for resumable and incremental workflows.

### Phase 5.1: Cache Boundary

#### Micro-task 5.1.1: Define Cache Interface

- [x] Define get, set, stale, and invalidate concepts.
- [x] Keep cache decisions outside the API client where possible.
- [x] Add tests with an in-memory cache.

Acceptance criteria:

- [x] Services can use cache without knowing storage format.
- [x] Cache misses, hits, and stale entries are testable.

#### Micro-task 5.1.2: Implement Filesystem Cache

- [x] Store cached API responses or normalized articles.
- [x] Include timestamps and source metadata.
- [x] Add tests for cache hit, miss, and stale states.

Acceptance criteria:

- [x] Cache files stay out of source control.
- [x] Cache behavior is deterministic in tests.

### Phase 5.2: Validation and Resume State

#### Micro-task 5.2.1: Add Article Validation

- [x] Validate article title, page ID, revision ID, content, and source URL.
- [x] Distinguish missing pages from invalid stored data.
- [x] Add tests for invalid article data.

Acceptance criteria:

- [x] Bad data fails early with useful errors.
- [x] Validation rules are documented.

#### Micro-task 5.2.2: Add Basic Resume Manifest

- [x] Track started, completed, skipped, and failed titles.
- [x] Save state in a human-readable format.
- [x] Add tests for interrupted and resumed runs.

Acceptance criteria:

- [x] A run can resume without repeating completed titles.
- [x] Resume state is understandable to a human.

## Sprint 6: CLI User Workflows

### Sprint Goal

Expose a complete beginner-friendly command-line workflow.

### Phase 6.1: CLI Foundation

#### Micro-task 6.1.1: Implement CLI Argument Parsing

- [x] Accept one or more article titles.
- [x] Accept output directory and export format options.
- [x] Validate empty input.
- [x] Add CLI tests.

Acceptance criteria:

- [x] `python main.py collect "Article Title"` works.
- [x] Invalid input exits with a useful message.

#### Micro-task 6.1.2: Connect CLI to Service

- [x] Wire config, logging, API client, storage, and exporter.
- [x] Print a concise result summary.
- [x] Add tests using fakes or monkeypatching.

Acceptance criteria:

- [x] A user can collect an article from the CLI.
- [x] CLI output is human-readable.
- [x] Business logic remains outside CLI parsing.

## Sprint 7: SQLite Indexing and Search

### Sprint Goal

Add persistent indexing and search foundations.

### Phase 7.1: Indexing Boundary

#### Micro-task 7.1.1: Define Index Interface

- [x] Create `collector/indexing.py` (if not already properly scaffolded).
- [x] Define `IndexProvider` Protocol with `add_article(article)`, `search(query) -> list[SearchResult]`, and `close()`.
- [x] Add `SearchResult` model to `models.py`.
- [x] Write tests ensuring interface compliance (e.g. dummy implementation).

Acceptance criteria:

- [x] Abstraction exists.
- [x] Models for search results exist.
- [x] Search results have stable typed fields.

#### Micro-task 7.1.2: Implement SQLite Index

- [x] Create `SQLiteIndex(IndexProvider)` in `collector/indexing.py`.
- [x] Use `sqlite3` to create a simple table `articles (page_id INTEGER PRIMARY KEY, title TEXT, url TEXT)`.
- [x] Implement `add_article(article)` to `INSERT OR REPLACE` into the table.
- [x] Implement `search(query)` using `LIKE '%query%'` on the title.
- [x] Add tests verifying SQLite storage.

Acceptance criteria:

- [x] `sqlite3` is used safely without SQL injection (use parameterized queries).
- [x] Database file is created in the output directory.
- [x] Tests cover insert, update, and search.

#### Micro-task 7.1.3: Connect Index to Service

- [x] Update `ArticleCollectionService` to optionally accept an `IndexProvider`.
- [x] Call `index.add_article()` upon successful storage.
- [x] Wire `SQLiteIndex` into the `main()` instantiation in `cli.py`.
- [x] Add `search` command to `cli.py`.

Acceptance criteria:

- [x] Articles downloaded via CLI are queryable via SQLite.
- [x] Separation of concerns is maintained.

## Sprint 8: Testing Hardening, Docs, Packaging, and Release Readiness

### Sprint Goal

Harden the first useful release for repeatable use and future contribution.

### Phase 8.1: Test and Quality Gates

#### Micro-task 8.1.1: Expand Automated Tests

- [x] Add tests for edge cases across API, storage, exporters, and CLI.
- [x] Add failure-path tests.
- [x] Review fixtures and test readability.

Acceptance criteria:

- [x] Test suite covers the first working workflow.
- [x] Network-independent tests pass consistently.

#### Micro-task 8.1.2: Add Lint and Type Checks Where Useful

- [x] Use `ruff` or `mypy` locally to identify potential errors (if available, otherwise rely on local Python execution).
- [x] Fix any outstanding type-hint mismatches.

Acceptance criteria:

- [x] Code style matches PEP 8 generally.
- [x] Python 3 type hints are consistent throughout.

### Phase 8.2: Release Documentation

#### Micro-task 8.2.1: Complete User Documentation

- [x] Document installation.
- [x] Document first article collection.
- [x] Document output folder structure.
- [x] Document known limitations.

Acceptance criteria:

- [x] A beginner can run the first workflow from README alone.
- [x] Limitations are honest and visible.

#### Micro-task 8.2.2: Prepare Release Checklist

- [x] Add release readiness checklist.
- [x] Update changelog.
- [x] Update handoff files and manifest.

Acceptance criteria:

- [x] Project state accurately reflects the release candidate.
- [x] Future work is clearly separated from current capabilities.

## Sprint 9: Advanced Category Traversal & Graph Analysis
### Sprint Goal
Safely navigate Wikipedia categories and build a structural map of the knowledge domain.

#### Micro-task 9.1: Implement Recursive Category Fetching
- [ ] Implement recursive category fetching in `collector.api` using `httpx` for asynchronous concurrency.
- [ ] Strictly distinguish between Subcategories (Namespace 14) and Articles (Namespace 0).

#### Micro-task 9.2: Build Category Graph
- [ ] Use `networkx` to build a Directed Acyclic Graph (DAG) of the category tree.
- [ ] Handle and break circular references.

#### Micro-task 9.3: Fetch Basic Metadata
- [ ] Fetch basic metadata (page size, edit date) for all discovered articles.

## Sprint 10: Data Science Analytics & Interactive Consent
### Sprint Goal
Analyze the knowledge graph and ask the user before downloading massive amounts of data.

#### Micro-task 10.1: Implement Analytics
- [ ] Implement `collector.analytics` using `pandas` to generate statistics (e.g., most linked articles, largest subcategories).

#### Micro-task 10.2: Integrate Terminal Dashboard
- [ ] Integrate `rich` to render the analytics report as a terminal dashboard.

#### Micro-task 10.3: Implement Interactive Prompts
- [ ] Implement interactive prompts (`questionary`) to allow the user to review the manifest.
- [ ] Customize filters (e.g., exclude subcategories) and approve the download.

## Sprint 11: AI/ML Semantic Filtering
### Sprint Goal
Use NLP to ensure downloaded content is strictly relevant to the domain.

#### Micro-task 11.1: Integrate Local Embeddings
- [x] Integrate `sentence-transformers` to run a local embedding model (e.g., `all-MiniLM-L6-v2`).

#### Micro-task 11.2: Compute Relevance
- [x] Compute cosine similarity between article excerpts and the target domain concept.

#### Micro-task 11.3: Surface AI Scores in CLI
- [x] Surface the AI relevance scores in the interactive CLI.
- [x] Allow the user to set a relevance cutoff threshold.

## Sprint 12: Organized Storage & RAG-Ready Obsidian Export
### Sprint Goal
Save the curated data in a highly structured, RAG-compatible format.

#### Micro-task 12.1: Implement Dynamic Folder Creator
- [ ] Implement a dynamic folder creator that maps the `networkx` graph to a local filesystem hierarchy.

#### Micro-task 12.2: Enhance Obsidian Exporter
- [ ] Parse MediaWiki HTML extracts, cleanly extracting `.mw-parser-output`.
- [ ] Strip UI elements (e.g., `.mw-editsection`).
- [ ] Convert `.infobox` data to YAML properties.
- [ ] Convert inline links to `[[Obsidian format]]`.

#### Micro-task 12.3: Update SQLite Index
- [ ] Update the `SQLiteIndex` to include a path mapping for the new hierarchical storage structure.

## Later Sprints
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
| Latest completed micro-task | Micro-task 11.3 | Surface AI Scores in CLI. |
| Next micro-task | Micro-task 12.1 | Implement Dynamic Folder Creator. |
