"""Interactive CLI workflows for WikiCollector using rich and questionary.

This module provides the terminal UI for category analysis and confirmation.
"""

import asyncio
from typing import List

import questionary
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.progress import Progress, SpinnerColumn, TextColumn

from collector.api import MediaWikiClient
from collector.graph import CategoryGraphBuilder
from collector.analytics import KnowledgeGraphAnalytics
try:
    from collector.ai import SemanticFilter
except ImportError:
    SemanticFilter = None


def run_category_interactive_workflow(api_client: MediaWikiClient, category_title: str) -> List[str]:
    """Runs the interactive analysis and confirmation workflow for a category.
    
    Args:
        api_client: The MediaWikiClient.
        category_title: The root category title to analyze.
        
    Returns:
        A list of article titles the user consented to download, or an empty list.
    """
    console = Console()
    
    # 1. Build Graph and Fetch Metadata asynchronously
    async def analyze():
        builder = CategoryGraphBuilder(api_client)
        
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console,
            transient=True,
        ) as progress:
            progress.add_task(description=f"Traversing {category_title}...", total=None)
            graph = await builder.build_graph(category_title, max_depth=2)
            
            # Extract article nodes
            articles = [n for n, d in graph.nodes(data=True) if d.get("type") == "article"]
            
            progress.add_task(description=f"Fetching metadata for {len(articles)} articles...", total=None)
            metadata = await api_client.fetch_articles_metadata_async(articles)
            
            return graph, metadata

    console.print(f"[bold blue]Analyzing {category_title}...[/bold blue]")
    try:
        graph, metadata = asyncio.run(analyze())
    except Exception as e:
        console.print(f"[bold red]Failed during analysis: {e}[/bold red]")
        return []

    # 2. Run Analytics
    analytics = KnowledgeGraphAnalytics(graph, metadata)
    stats = analytics.get_summary_statistics()
    
    # 3. Render Dashboard with Rich
    # Overall Stats
    stats_table = Table(title="Category Summary", show_header=False)
    stats_table.add_row("Total Articles", str(stats["total_articles"]))
    stats_table.add_row("Estimated Download Size", f"{stats['total_size_bytes'] / (1024*1024):.2f} MB")
    
    # Top Articles
    top_articles_table = Table(title="Largest Articles")
    top_articles_table.add_column("Title")
    top_articles_table.add_column("Size (KB)", justify="right")
    
    top_articles = analytics.get_top_largest_articles(5)
    for _, row in top_articles.iterrows():
        top_articles_table.add_row(row["title"], f"{row['length'] / 1024:.1f}")

    console.print(Panel(stats_table, border_style="cyan"))
    console.print(top_articles_table)
    
    if stats["total_articles"] == 0:
        console.print("[yellow]No articles found to collect.[/yellow]")
        return []

    # 4. Interactive Consent with Questionary
    articles = [n for n, d in graph.nodes(data=True) if d.get("type") == "article"]
    
    if SemanticFilter is not None:
        apply_ai = questionary.confirm(
            "Do you want to apply AI semantic filtering to remove irrelevant articles?"
        ).ask()
        
        if apply_ai:
            threshold_str = questionary.text(
                "Enter relevance threshold (0.0 to 1.0, higher is stricter):",
                default="0.3"
            ).ask()
            
            try:
                threshold = float(threshold_str)
            except ValueError:
                threshold = 0.3
                
            with console.status("[bold green]Loading AI Model and Computing Embeddings...[/bold green]"):
                ai_filter = SemanticFilter()
                # target concept is the category title without 'Category:' prefix
                target_concept = category_title.replace("Category:", "").replace("_", " ")
                
                filtered_articles = ai_filter.filter_articles(target_concept, articles, metadata, threshold)
                
            console.print(f"[bold green]AI Filtering Complete![/bold green]")
            console.print(f"Kept [cyan]{len(filtered_articles)}[/cyan] out of [yellow]{len(articles)}[/yellow] articles.")
            
            # Re-run analytics on filtered graph for accurate sizes
            # We just create a new subgraph with the filtered articles
            graph_nodes_to_keep = set(filtered_articles)
            for n, d in graph.nodes(data=True):
                if d.get("type") == "category":
                    graph_nodes_to_keep.add(n)
            
            filtered_graph = graph.subgraph(graph_nodes_to_keep)
            
            filtered_analytics = KnowledgeGraphAnalytics(filtered_graph, metadata)
            new_stats = filtered_analytics.get_summary_statistics()
            
            console.print(f"New Estimated Download Size: [cyan]{new_stats['total_size_bytes'] / (1024*1024):.2f} MB[/cyan]")
            
            articles = filtered_articles
    else:
        console.print("[yellow]AI Filtering is not available. Install sentence-transformers and scikit-learn.[/yellow]")

    if not articles:
        console.print("[yellow]No articles left after filtering.[/yellow]")
        return []

    proceed = questionary.confirm(
        f"Do you want to proceed with downloading {len(articles)} articles?"
    ).ask()
    
    if proceed:
        return articles
    return []
