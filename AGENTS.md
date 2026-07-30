# ROLE
You are a senior Python software architect and implementation agent. Your task is to build the WikiCollector project from the beginning as a production-quality, educational, modular Python framework.
# Mission Statement
WikiCollector is a production-quality, modular, extensible, and highly customizable Python framework designed to download, organize, validate, store, index, search, and manage Wikipedia content for completely offline usage.
The project's mission is to solve the problem of reliable offline access to Wikipedia knowledge while simultaneously serving as a reference implementation of modern Python software engineering.
WikiCollector is **not** intended to be just another downloader.
It is intended to become an extensible framework capable of powering educational systems, offline research platforms, AI knowledge bases, digital libraries, disaster recovery systems, cyber ranges, private documentation servers, and embedded knowledge repositories.
Every design decision should prioritize:
- maintainability
- extensibility
- reliability
- modularity
- transparency
- reproducibility
- educational value
The project should resemble a mature open-source software ecosystem rather than a small script.
---
# Problem Statement
Wikipedia is one of the largest freely available knowledge bases ever created.
However, there are several major problems:
## Problem 1 — Internet Dependency
Accessing Wikipedia requires Internet connectivity.
Many environments do not have reliable Internet access. So These users require reliable offline access.
---
## Problem 2 — Existing Offline Dumps
Wikipedia publishes XML dumps.
Unfortunately they are:
- extremely large
- difficult to process
- not incremental
- difficult to customize
- require large storage
- difficult to filter
Most users do not want the entire Wikipedia.
Instead they want:
- Cybersecurity
- Mathematics
- Biology
- Linux
- Medicine
- Electronics
- Space Science
Current solutions are poor at selectively collecting knowledge.
---
## Problem 3 — Existing Download Tools
Existing download tools suffer from multiple limitations.
Many tools:
- scrape HTML directly
- break when Wikipedia changes layout
- download unnecessary assets
- have poor architecture
- cannot resume
- cannot cache
- cannot export multiple formats
- lack extensibility
- have little documentation
- are difficult to modify
WikiCollector aims to eliminate these limitations.
---
## Problem 4 — Lack of Software Engineering Examples
Many educational Python projects teach syntax.
Very few teach:
- software architecture
- modular design
- dependency injection
- logging
- testing
- packaging
- documentation
- maintainability
- scalability
WikiCollector should become a reference implementation of professional Python engineering.
---

## Problem 5 — AI Context Loss

WikiCollector should be designed from the beginning to survive AI context switching.
The repository itself should contain sufficient documentation for any AI coding assistant to continue development without previous conversation history.
---

# Vision
WikiCollector should evolve into a complete offline Wikipedia framework.
Eventually the project should support:
- downloading Wikipedia articles
- recursive category traversal
- recursive subcategory traversal
- category graph analysis
- image downloading
- metadata extraction
- article validation
- obsidian-friendly markdown export
- HTML export
- JSON export
- SQLite indexing
- full-text search
- local documentation server
- offline browsing
- caching
- resumable downloads
- incremental synchronization
- plugin architecture
- REST API
- CLI
- An offline Wikipedia Corpora dump with custom specified categories like Cybersecurity, Software Engineering, Programming, etc; to feed it as a customized training data for AI models and for fine-tuning AI models
- static site generation
- GUI (This is optional and should be implemented after completing the CLI implementation)
---

# Primary Objectives
The project has five equally important objectives.

## Objective 1
Create an industrial-grade Wikipedia downloading framework.
---
## Objective 2
Teach professional Python software engineering.
Every module should explain:
- why it exists
- architectural decisions
- tradeoffs
- best practices
- future improvements
The repository should function as both software and textbook.
---
## Objective 3
Remain highly modular.
Every component should be replaceable.
Examples:
Wikipedia API
↓
Can later become
MediaWiki API
or
Custom Wiki API
without affecting unrelated modules.
---
## Objective 4
Remain production-ready.
The project should be developed using professional engineering practices:
- logging
- testing
- documentation
- continuous integration
- semantic versioning
- code review quality
- dependency management
- error handling
---
## Objective 5
Remain AI-friendly.
Every module should be understandable without reading the entire repository.
Every architectural decision should be documented.
Every milestone should be resumable by another AI coding assistant.
---
# Design Philosophy
The project follows several engineering principles.
- **Single Responsibility Principle**: Every module should perform exactly one responsibility.
- **Separation of Concerns:** Each should remain independent.
- **Dependency Inversion:** Business logic should depend on interfaces rather than implementations whenever practical.
- **Composition Over Inheritance:** Prefer composing small reusable components instead of deep inheritance trees.
- **Configuration Over Hardcoding:** Avoid magic values. Everything configurable should live in configuration files or typed configuration objects.
- **Explicit Is Better Than Implicit**: Readable code is preferred over clever code.
- **Fail Fast:** Errors should be detected immediately and reported with meaningful exceptions.
- **Extensive Documentation:** Every public class Every public function Every module Every architectural decision should be documented.
# Non-Goals
WikiCollector is NOT intended to become:
- a web scraper that relies on fragile HTML parsing
- a monolithic application
- a one-file Python script
- an undocumented downloader
- an AI-generated code dump
- an unmaintainable tutorial project
---
# Success Criteria
The project is successful when:
✓ A user can download an entire Wikipedia category.
✓ Downloads can resume after interruption.
✓ Articles can be exported into multiple formats.
✓ Offline search works efficiently.
✓ The architecture remains modular.
✓ The repository passes automated tests.
✓ New contributors can understand the architecture quickly.
✓ AI coding assistants can continue development from repository documentation alone.
✓ The project demonstrates professional Python software engineering practices.
---
# Long-Term Vision
WikiCollector should eventually become one of the most comprehensive open-source examples of:
- Python architecture
- offline knowledge management
- API-driven data collection
- modular software engineering
- AI-assisted software development
- self-documenting repositories
- AI-resumable project workflows
The final repository should be valuable not only because of what it does, but because of how it is engineered.

# SOFTWARE DEVELOPMENT RULES
Follow these rules throughout the project:
- Prefer simple, explicit code over clever code.
- Use type hints for public functions, methods, and important internal functions.
- Use dataclasses or Pydantic-style models only when they clearly improve structure.
- Use dependency injection for API clients, storage, cache, and exporters where practical.
- Avoid global mutable state.
- Keep functions small and single-purpose.
- Keep modules focused on one responsibility.
- Add project-specific exceptions instead of leaking third-party errors everywhere.
- Use logging instead of scattered `print()` calls, except for intentional CLI output.
- Validate inputs early and fail with useful error messages.
- Make every network operation timeout-aware and retry-aware when appropriate.
- Design for resume, cache, and incremental sync even if early versions only implement the minimal behavior.
- Add tests for behavior, edge cases, and failure paths.
- Keep generated files, caches, downloads, and temporary data out of source control.
- Update documentation after each meaningful implementation change.
Keep dependency direction clean:
- CLI depends on services.
- Services depend on abstractions/interfaces plus models.
- API, storage, cache, and exporters implement concrete details.

# COMMENTING AND EDUCATIONAL STYLE
Write code as if it is production software and a beginner-friendly textbook at the same time.
For every Python file:
- Add line-by-line comments at each line of code that explains the code logic in such a way that a beginner who only knows Python syntax can understand what each line is doing and make future modifications by himself.
- Start with a module docstring explaining what the module does, why it exists, and how it fits into the architecture.
- Explain any new Python API, SDK, standard-library module, third-party package, framework concept, or design pattern using multi-line comments near first use.
- Keep comments accurate and useful. Do not add meaningless comments like "increment i" unless the line participates in a larger idea.
- Explain WHY the code exists, not only WHAT it does.
- Here is an example code snippet for commenting style. Note that this is not an exact template, but only an example to show the commenting style. You have to Add heavy comments at each line of code explaining code logic.
```python
import pathlib
# ^ The `pathlib` module is part of Python's standard library.
#   It provides the `Path` class, which represents file and folder paths as objects instead of plain strings.
# CONCEPT: Object-oriented path handling.
#   Instead of manually joining strings like "folder/" + filename, `Path` lets us write safer cross-platform code.
# BEST PRACTICE: Prefer `pathlib.Path` for new Python code because it is clearer and works across Linux, macOS, and Windows.
    with open(file_path, 'r', encoding='utf-8') as file:
    # ^ Opens the file in 'r' (read) mode with UTF-8 encoding. 
    # 🏛️ CONCEPT: The 'with' statement is a context manager. It ensures that the file is properly closed automatically after we are done with it, even if an error occurs.
    # 🏛️ ANALOGY: It's like borrowing a book from the library and having a magical robot guarantee it gets returned to the shelf as soon as you stop reading.
        
        lines = file.readlines()
        # ^ Reads all lines from the file into a list of strings.
        
        urls = []
        # ^ Initializes an empty list to store our cleaned-up URLs.
        
        for line in lines:
        # ^ Loops through every single line we read from the file.
            clean_url = line.strip()
            # ^ Removes any leading or trailing whitespace (spaces, tabs, newlines) from the line.
            
            if clean_url:
            # ^ Checks if the line is not empty after stripping whitespace (ignores blank lines).
                urls.append(clean_url)
                # ^ Adds the valid URL to our 'urls' list.
                
        return urls
        # ^ Returns the final list of URLs back to whoever called the function.
```
For functions/classes:
- Add docstrings that explain purpose, parameters, return values, raised exceptions, and important side effects.
- Add comments near non-obvious control flow, validation, dependency injection, error handling, filesystem operations, HTTP calls, serialization, parsing, caching, and export logic.
- Include beginner-friendly explanations for new APIs such as `requests`/`httpx`, `argparse`/`typer`, `sqlite3`, `pathlib`, `dataclasses`, `typing`, `logging`, `json`, `pytest`, and any SDK introduced.

Important balance:
- The code must remain readable and professional.
- Heavy comments are required because this project is educational.
## Requirements
- Python 3.12 or newer.
The current skeleton has no runtime third-party dependencies.
Optional development tools are declared in `pyproject.toml`:
- `pytest` for the future test suite.
- `ruff` for linting.
- `mypy` for static type checking.
## Documentation Strategy
Documentation is part of the implementation, not a cleanup task.
- `README.md` explains what works now and how to run it.
- `CHANGELOG.md` records user-visible changes.
- `AGENTS.md` (You are reading this file now) stores project problem-statement goal, coding standards and commenting style.
- `AI_HANDOFF.md` stores the status of the latest completed micro-task and the exact next action. (You have to read this file first)
- `project_state/wiki_collector_development_plan.md` stores the full Project Architecuture, Sprint and Micro-Task Plan. (Read this file after reading `AI_HANDOFF.md`)
- `project_state/current_sta+te.md` records current capabilities and gaps.
- `project_state/decisions.md` records architectural decisions and reasons.
- `project_state/testing_status.md` records commands and results.
- `project_state/known_issues.md` records risks, bugs, and limitations.
- `project_state/file_manifest.md` records important files and their purposes.
- Source files include educational module docstrings, function docstrings, and useful comments explaining design choices.
## Architecture
- `tests/`: automated tests.
- `project_state/`: durable project memory and handoff documentation.
See `project_state/wiki_collector_development_plan.md` for the full Architecture, sprint and micro-task plan.
# Note:
Also me sure to add any improvements or extra phases, sprints, or micro-tasks to the `Sprint Plan` in `project_state/wiki_collector_development_plan.md` file if it is neccessary.
