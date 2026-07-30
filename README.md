# WikiCollector

**WikiCollector** is a production-quality, modular, extensible, and highly customizable Python framework designed to download, organize, validate, store, index, search, and manage Wikipedia content for completely offline usage.

*Current Status: Sprint 1 MVP (Single Article Collection & Search)*

## Mission

WikiCollector is **not** intended to be just another downloader. It is designed from the ground up as an extensible framework capable of powering educational systems, offline research platforms, AI knowledge bases, digital libraries, and embedded knowledge repositories.

## Installation

WikiCollector requires **Python 3.12 or newer**. It currently has no third-party runtime dependencies.

Clone the repository and install it in editable mode:

```bash
git clone https://github.com/yourusername/WikiCollector.git
cd WikiCollector
python -m pip install -e .
```

## Getting Started: First Article Collection

You can use the `main.py` script to collect Wikipedia articles by title.

To collect a single article and export it to Markdown:

```bash
python main.py collect "Python (programming language)" --export-format markdown
```

You can also specify multiple articles:

```bash
python main.py collect "Linux" "Cybersecurity" --export-format obsidian
```

### Searching Offline

Once articles are downloaded, they are automatically indexed into a local SQLite database. You can perform full-text searches across your downloaded collection:

```bash
python main.py search "programming"
```

## Output Folder Structure

By default, WikiCollector stores its data in the `data/` directory relative to where the command is run:

```
data/
├── cache_files/               # Temporary cache for API responses
└── collected_articles/        # Your downloaded knowledge base
    ├── index.db               # SQLite full-text search index
    ├── Python_programming_language.md
    ├── Linux.md
    └── Cybersecurity.md
```

You can override these directories using the `--output-dir` flag:
```bash
python main.py collect "Software architecture" --output-dir ./my_knowledge_base
```

## Known Limitations

This is an early release (Sprint 1 MVP). Please be aware of the following limitations:

- **Single Articles Only:** Recursive category traversal and subcategory crawling are not yet implemented.
- **Plain Text Extracts:** The current API integration uses the `prop=extracts` query with `explaintext`. It provides clean text but does not yet preserve rich media, infoboxes, or complex formatting.
- **No Images:** Media asset downloading (images, videos, audio) is not supported in this version.
- **Basic Resumption:** The manifest (`resume_manifest.json`) tracks downloaded articles, but robust, interrupt-resilient caching and multi-phase pipeline resumption will be enhanced in future sprints.

## Education and Architecture

WikiCollector is built as a reference implementation of professional Python software engineering. Every module explains why it exists, architectural decisions, and tradeoffs. Check out the source code (heavily commented) to learn more about Dependency Injection, Protocol-based interfaces, and modular design.
