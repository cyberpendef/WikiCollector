# WikiCollector: AI-Powered Category Expansion Proposal

## 1. Overview and Problem Statement
The current WikiCollector is a solid foundation for fetching individual Wikipedia articles and exporting them to Markdown. However, to fulfill the vision of creating highly targeted, offline knowledge bases (e.g., for "Cybersecurity" or "Digital Forensics"), the system needs the ability to intelligently navigate Wikipedia's massive category trees. 

Downloading an entire category naively often results in downloading thousands of irrelevant articles due to loose categorization on Wikipedia. This proposal outlines a system design, technology stack, and development plan to add AI/ML-driven semantic filtering, data science analytics, interactive user consent, and Obsidian-optimized organized storage.

## 2. Technology Stack Additions
To remain modular, production-ready, and efficient within a `.venv` virtual environment, we will introduce specific, high-quality libraries for the new features:

### Data Science & Graph Analysis
* **`pandas`**: For fast, tabular statistical analysis of fetched Wikipedia metadata (e.g., page size, link count, last edit).
* **`networkx`**: To build and analyze the Category-Subcategory-Article graph, resolving circular dependencies and calculating node centrality (finding the most important articles).

### AI / ML (Intelligent Filtering)
* **`sentence-transformers`**: A lightweight, offline NLP library to generate text embeddings. It will be used to compute the semantic similarity between an article's summary and the target domain (e.g., checking if an article under a "Linux" subcategory is actually about computing rather than a completely unrelated topic sharing the same name).
* **`scikit-learn`**: For clustering articles and identifying outliers before downloading.

### Terminal UI & User Interaction
* **`rich`**: To display beautiful, readable analytics reports, tables, and progress bars in the terminal.
* **`questionary` (or `InquirerPy`)**: To build interactive CLI prompts, allowing the user to select/deselect subcategories and grant consent after viewing the analysis.

### Concurrency
* **`httpx` & `asyncio`**: To rapidly fetch metadata for thousands of articles in a category concurrently without blocking the main thread.

---

## 3. System Design Architecture

The architecture will introduce new layers while respecting the existing `collector.services` and `collector.api` boundaries.

```mermaid
flowchart TD
    User[User] --> CLI[CLI Interface (rich/questionary)]
    CLI --> Analyzer[Analytics & AI Engine (collector.analytics)]
    Analyzer --> API[MediaWiki Async API]
    API --> Analyzer
    Analyzer --> Embeddings[Local NLP Model (sentence-transformers)]
    Analyzer --> CLI: Displays Data Science Report
    CLI --> Consent{User Consent & Customization}
    Consent -- Approves --> Services[Intelligent Collection Service]
    Services --> API: Fetch Full Content
    Services --> Storage[Hierarchical Filesystem]
    Services --> Exporter[Obsidian Markdown Exporter]
    Services --> Indexer[SQLite Vector/FTS Index]
```

### Key Components

1. **Category Analyzer (`collector.analytics`)**:
   - Recursively traverses Wikipedia categories (handling loops).
   - Fetches lightweight metadata (title, summary, pageviews) asynchronously.
   - Computes statistical insights using `pandas`.
2. **AI Semantic Filter (`collector.ai`)**:
   - Converts the root category (e.g., "Cybersecurity") and article summaries into vector embeddings.
   - Filters out articles that fall below a relevance threshold (eliminating Wikipedia category noise).
3. **Interactive Consent Interface (`collector.cli.interactive`)**:
   - Presents the analyzed manifest to the user.
   - E.g., "Found 5,000 articles. 1,200 identified as highly relevant. Estimated size: 45MB. Do you want to download? [Y/n/customize]"
4. **Hierarchical Storage (`collector.storage.organized`)**:
   - Maps Wikipedia's graph to a logical folder structure (e.g., `Cybersecurity/Cryptography/Public_key_infrastructure.md`).
5. **Obsidian-Optimized Exporter (`collector.exporters.obsidian`)**:
   - Isolates the core article body (`.mw-parser-output`) from navigation/edit noise.
   - Converts `.infobox` tables into structured Obsidian YAML frontmatter and DataView fields.
   - Translates Wikipedia internal links to Obsidian `[[WikiLinks]]`.
   - Generates YAML frontmatter with AI-generated tags and metadata suitable for future RAG pipelines.

---

## 4. Project Development Plan (Sprint Additions)

We will append the following sprints to `project_state/wiki_collector_development_plan.md`:

### Sprint 9: Advanced Category Traversal & Graph Analysis
**Goal:** Safely navigate Wikipedia categories and build a structural map of the knowledge domain.
* **Micro-task 9.1:** Implement recursive category fetching in `collector.api` using `httpx` for asynchronous concurrency, strictly distinguishing between Subcategories (Namespace 14) and Articles (Namespace 0).
* **Micro-task 9.2:** Use `networkx` to build a Directed Acyclic Graph (DAG) of the category tree, breaking circular references.
* **Micro-task 9.3:** Fetch basic metadata (page size, edit date) for all discovered articles.

### Sprint 10: Data Science Analytics & Interactive Consent
**Goal:** Analyze the knowledge graph and ask the user before downloading massive amounts of data.
* **Micro-task 10.1:** Implement `collector.analytics` using `pandas` to generate statistics (e.g., most linked articles, largest subcategories).
* **Micro-task 10.2:** Integrate `rich` to render the analytics report as a terminal dashboard.
* **Micro-task 10.3:** Implement interactive prompts (`questionary`) to allow the user to review the manifest, customize filters (e.g., exclude "Fictional hackers"), and approve the download.

### Sprint 11: AI/ML Semantic Filtering
**Goal:** Use NLP to ensure downloaded content is strictly relevant to the domain.
* **Micro-task 11.1:** Integrate `sentence-transformers` to run a local embedding model (e.g., `all-MiniLM-L6-v2`).
* **Micro-task 11.2:** Compute cosine similarity between article excerpts and the target domain concept.
* **Micro-task 11.3:** Surface the AI relevance scores in the interactive CLI, allowing the user to set a relevance cutoff threshold.

### Sprint 12: Organized Storage & RAG-Ready Obsidian Export
**Goal:** Save the curated data in a highly structured, RAG-compatible format.
* **Micro-task 12.1:** Implement a dynamic folder creator that maps the `networkx` graph to a local filesystem hierarchy.
* **Micro-task 12.2:** Enhance the `ObsidianExporter` to parse MediaWiki HTML extracts, cleanly extracting `.mw-parser-output`, stripping UI elements (e.g., `.mw-editsection`), converting `.infobox` data to YAML properties, and converting inline links to `[[Obsidian format]]`.
* **Micro-task 12.3:** Update the `SQLiteIndex` to include a path mapping for the new hierarchical storage structure.

---

## 5. Execution Protocol
To maintain the educational and modular standards of WikiCollector:
1. **Virtual Environment**: All execution and library installations (`httpx`, `pandas`, `networkx`, `sentence-transformers`, `rich`) will strictly occur within the project's `.venv`.
2. **Step-by-Step Implementation**: We will execute one sprint at a time, updating `AI_HANDOFF.md` and `project_state/` files after each micro-task.
3. **Heavy Documentation**: Every new AI and Data Science module will include heavy, textbook-style line-by-line comments explaining the mathematics, the NLP concepts, and the rationale behind library choices, adhering to the `AGENTS.md` rules.
