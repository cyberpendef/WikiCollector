"""Command-line interface layer for WikiCollector.

This module will parse terminal arguments and call application services. It is
allowed to produce intentional user-facing terminal output, but it should not
contain business logic such as article validation, API parsing, or filesystem
storage rules.

CONCEPT: Command-line interface boundary.
    A CLI boundary translates human input from the terminal into structured
    service calls. Keeping this boundary small makes the same service logic
    reusable from tests, APIs, and graphical interfaces later.
"""

import argparse
import pathlib
import sys
import questionary
from collections.abc import Sequence

from collector.api import MediaWikiClient
from collector.config import default_config
from collector.exporters import MarkdownExporter, ObsidianExporter
from collector.indexing import SQLiteIndex
from collector.logging import setup_logging
from collector.resume import JSONResumeManifest
from collector.services import ArticleCollectionService
from collector.storage import FilesystemArticleStorage


def create_parser() -> argparse.ArgumentParser:
    """Create the command-line argument parser for WikiCollector."""
    parser = argparse.ArgumentParser(
        prog="wikicollector",
        description="A robust Wikipedia offline collection framework.",
    )
    
    # We use subparsers because WikiCollector may have different modes in the future
    subparsers = parser.add_subparsers(dest="command", help="Available commands")
    
    # The 'collect' subcommand
    collect_parser = subparsers.add_parser(
        "collect", 
        help="Collect one or more Wikipedia articles."
    )
    
    collect_parser.add_argument(
        "titles",
        nargs="+",
        help="One or more Wikipedia article titles to collect."
    )
    
    collect_parser.add_argument(
        "--output-dir",
        "-o",
        type=str,
        help="Directory to save the collected articles and data."
    )
    
    collect_parser.add_argument(
        "--export-format",
        "-f",
        type=str,
        choices=["markdown", "obsidian", "json", "html"],
        help="Format to export the articles in."
    )
    
    # The 'search' subcommand
    search_parser = subparsers.add_parser(
        "search",
        help="Search the local offline index."
    )
    
    search_parser.add_argument(
        "query",
        type=str,
        help="The search query."
    )
    
    search_parser.add_argument(
        "--output-dir",
        "-o",
        type=str,
        help="Directory where the collected articles and index are saved."
    )
    
    # Global options
    parser.add_argument(
        "--verbose",
        "-v",
        action="store_true",
        help="Enable verbose debug logging."
    )
    
    return parser


def main(args: Sequence[str] | None = None) -> int:
    """Run the WikiCollector command-line interface."""
    if args is None:
        args = sys.argv[1:]
        
    parser = create_parser()
    
    if not args:
        parser.print_help()
        return 1
        
    parsed_args = parser.parse_args(args)
    
    # 🏛️ CONCEPT: Setup central logging early so all subsystems use the same configuration.
    setup_logging(verbose=getattr(parsed_args, "verbose", False))
    
    config = default_config()
    # Determine output directory (shared by multiple commands)
    output_dir = pathlib.Path(parsed_args.output_dir) if getattr(parsed_args, "output_dir", None) else config.paths.output_directory
    
    if parsed_args.command == "collect":
        # Determine export format
        export_format = parsed_args.export_format if parsed_args.export_format else config.export.default_format
        
        from collector.exporters import Exporter
        exporter: Exporter
        
        if export_format == "obsidian":
            exporter = ObsidianExporter()
        elif export_format == "markdown":
            exporter = MarkdownExporter()
        else:
            # Fallback for formats not yet implemented (json, html)
            print(f"Export format '{export_format}' is not fully implemented yet. Using markdown.")
            exporter = MarkdownExporter()
            
        # Instantiate dependencies
        api_client = MediaWikiClient(config)
        storage = FilesystemArticleStorage(output_dir)
        resume_manifest = JSONResumeManifest(output_dir / ".wikicollector_resume.json")
        index_provider = SQLiteIndex(output_dir / "index.db")
        
        # Instantiate the service
        service = ArticleCollectionService(
            api_client=api_client,
            storage=storage,
            resume_manifest=resume_manifest,
            exporters=[exporter],
            index_provider=index_provider
        )
        
        # Determine final list of articles to collect
        final_titles = []
        for title in parsed_args.titles:
            is_category = title.lower().startswith("category:")
            
            # If the user didn't specify Category: but might have meant to
            if not is_category:
                answer = questionary.select(
                    f"'{title}' does not have a 'Category:' prefix. What would you like to collect?",
                    choices=[
                        f"The entire category 'Category:{title}'",
                        f"Only the single article '{title}'"
                    ]
                ).ask()
                
                if answer and answer.startswith("The entire category"):
                    title = f"Category:{title}"
                    is_category = True

            if is_category:
                # 🏛️ CONCEPT: Use the interactive dashboard for Categories
                from collector.interactive import run_category_interactive_workflow
                expanded_titles = run_category_interactive_workflow(api_client, title)
                final_titles.extend(expanded_titles)
            else:
                final_titles.append(title)
                
        if not final_titles:
            print("No articles to collect. Exiting.")
            return 0
        
        print(f"Starting collection of {len(final_titles)} article(s) into {output_dir}...")
        try:
            results = service.collect_articles(final_titles)
        finally:
            index_provider.close()
            
        # Print a concise summary
        success_count = sum(1 for r in results if r.success)
        print(f"\nCollection Summary: {success_count}/{len(results)} succeeded.")
        
        for result in results:
            if result.success:
                print(f"  [✓] {result.title} -> {result.file_path}")
            else:
                print(f"  [✗] {result.title}: {result.error_message}")
                
        # Return non-zero if any failed
        if success_count < len(results):
            return 1
            
    elif parsed_args.command == "search":
        index_provider = SQLiteIndex(output_dir / "index.db")
        try:
            search_results = index_provider.search(parsed_args.query)
            if not search_results:
                print(f"No results found for '{parsed_args.query}'.")
            else:
                print(f"Found {len(search_results)} result(s):")
                for r in search_results:
                    print(f"  - [{r.page_id}] {r.title}")
        finally:
            index_provider.close()
            
    else:
        parser.print_help()
        return 1
        
    return 0
