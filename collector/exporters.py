"""Export boundaries for WikiCollector.

Exporters turn collected domain models into external formats such as Markdown,
Obsidian-compatible notes, HTML, and JSON.

Keeping exporters separate from services allows the same collected article to
be saved once and rendered into many output formats later.
"""

import pathlib
import re
from typing import Protocol

from collector.models import Article, ExportResult


class Exporter(Protocol):
    """Protocol defining how articles are exported to specific formats.
    
    This abstraction allows the core services to trigger exports without knowing
    the serialization details or the filesystem paths used by specific exporters.
    """
    
    def export_article(self, article: Article, output_dir: pathlib.Path) -> ExportResult:
        """Exports a single article to the given directory.
        
        Args:
            article: The domain model containing the article data.
            output_dir: The directory where the exported file should be saved.
            
        Returns:
            An ExportResult indicating success or failure.
        """
        ...


class MarkdownExporter:
    """Exports articles to plain Markdown format.
    
    This exporter creates a simple Markdown file containing the article's
    title, metadata (like the source URL and revision ID), and the raw content.
    """
    
    def _sanitize_filename(self, title: str) -> str:
        """Converts an article title into a safe filename.
        
        Args:
            title: The original article title.
            
        Returns:
            A string safe for use as a filename on most filesystems.
        """
        # Replace spaces with underscores.
        safe_title = title.replace(" ", "_")
        # Remove any characters that aren't alphanumeric, dashes, or underscores.
        # This prevents directory traversal attacks and filesystem errors.
        safe_title = re.sub(r"[^\w\-]", "", safe_title)
        
        if not safe_title:
            # Fallback if the title was entirely special characters.
            safe_title = "article"
            
        return f"{safe_title}.md"
        
    def _wikitext_to_markdown(self, wikitext: str) -> str:
        """Converts basic MediaWiki wikitext to standard Markdown."""
        # Convert Headers
        wikitext = re.sub(r'^=====\s*(.+?)\s*=====$', r'##### \1', wikitext, flags=re.MULTILINE)
        wikitext = re.sub(r'^====\s*(.+?)\s*====$', r'#### \1', wikitext, flags=re.MULTILINE)
        wikitext = re.sub(r'^===\s*(.+?)\s*===$', r'### \1', wikitext, flags=re.MULTILINE)
        wikitext = re.sub(r'^==\s*(.+?)\s*==$', r'## \1', wikitext, flags=re.MULTILINE)
        
        # Convert Bold and Italic
        wikitext = re.sub(r"'''(.*?)'''", r'**\1**', wikitext)
        wikitext = re.sub(r"''(.*?)''", r'*\1*', wikitext)
        
        # Convert External Links: [http://example.com Link Text] -> [Link Text](http://example.com)
        wikitext = re.sub(r'\[(http[s]?://[^\s\]]+)\s+([^\]]+)\]', r'[\2](\1)', wikitext)
        
        return wikitext
        
    def export_article(self, article: Article, output_dir: pathlib.Path) -> ExportResult:
        """Exports a single article to a Markdown file.
        
        Args:
            article: The domain model containing the article data.
            output_dir: The directory where the Markdown file should be saved.
            
        Returns:
            An ExportResult indicating success or failure.
        """
        try:
            # Ensure the output directory exists.
            output_dir.mkdir(parents=True, exist_ok=True)
            
            filename = self._sanitize_filename(article.title)
            file_path = output_dir / filename
            
            # Construct the Markdown content.
            # We use f-strings for clean, readable string formatting.
            markdown_content = (
                f"# {article.title}\n\n"
                f"**Source:** {article.url}\n"
                f"**Revision ID:** {article.revision_id}\n\n"
                f"---\n\n"
                f"{self._wikitext_to_markdown(article.content)}\n"
            )
            
            with open(file_path, "w", encoding="utf-8") as f:
                f.write(markdown_content)
                
            return ExportResult(
                success=True,
                title=article.title,
                file_path=str(file_path)
            )
            
        except OSError as e:
            # Catch filesystem-level errors and return a failed result.
            return ExportResult(
                success=False,
                title=article.title,
                error_message=f"Failed to write Markdown file: {e}"
            )


class ObsidianExporter(MarkdownExporter):
    """Exports articles to Obsidian-compatible Markdown format.
    
    This exporter creates a Markdown file with YAML frontmatter containing
    metadata (like source URL and revision ID). This structured data is
    automatically parsed by Obsidian and other knowledge management tools.
    """
    
    def _wikitext_to_markdown(self, wikitext: str) -> str:
        """Extends standard markdown conversion with Obsidian-specific features."""
        # First, apply the base conversions
        md_text = super()._wikitext_to_markdown(wikitext)
        
        # Convert MediaWiki Categories into Obsidian tags: [[Category:Foo Bar]] -> #category/Foo_Bar
        def category_replacer(match: re.Match) -> str:
            cat_name = match.group(1).strip().replace(' ', '_')
            return f"#category/{cat_name}"
            
        md_text = re.sub(r'\[\[Category:(.+?)\]\]', category_replacer, md_text, flags=re.IGNORECASE)
        return md_text
        
    def export_article(self, article: Article, output_dir: pathlib.Path) -> ExportResult:
        """Exports a single article to an Obsidian-compatible Markdown file.
        
        Args:
            article: The domain model containing the article data.
            output_dir: The directory where the file should be saved.
            
        Returns:
            An ExportResult indicating success or failure.
        """
        try:
            # Ensure the output directory exists.
            output_dir.mkdir(parents=True, exist_ok=True)
            
            filename = self._sanitize_filename(article.title)
            file_path = output_dir / filename
            
            # Construct the YAML frontmatter and Markdown content.
            # We escape quotes in the title to prevent invalid YAML.
            safe_yaml_title = article.title.replace('"', '\\"')
            frontmatter = (
                "---\n"
                f"title: \"{safe_yaml_title}\"\n"
                f"source: \"{article.url}\"\n"
                f"revision_id: {article.revision_id}\n"
                "tags: [wikicollector]\n"
                "---\n\n"
            )
            
            markdown_content = frontmatter + f"# {article.title}\n\n{self._wikitext_to_markdown(article.content)}\n"
            
            with open(file_path, "w", encoding="utf-8") as f:
                f.write(markdown_content)
                
            return ExportResult(
                success=True,
                title=article.title,
                file_path=str(file_path)
            )
            
        except OSError as e:
            return ExportResult(
                success=False,
                title=article.title,
                error_message=f"Failed to write Obsidian note: {e}"
            )

