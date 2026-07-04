"""Semantic memory search command."""

from __future__ import annotations

import typer

from career_os.cli.render import console, print_error, print_info, make_table
from career_os.memory.embeddings import search_memory


def search_command(query: str = typer.Argument(..., help="Your semantic search query.")):
    """Search your memory for anything sniqqers has researched."""
    print_info(f"Searching for: {query}")
    try:
        results = search_memory(query, n_results=8)
    except Exception as exc:
        print_error(f"Search failed: {exc}")
        raise typer.Exit(1)

    if not results:
        print_info("No results found.")
        return

    table = make_table("Search Results", ["#", "Type", "Snippet", "Score"])
    for i, r in enumerate(results, 1):
        meta = r["metadata"]
        kind = meta.get("kind", "—")
        text = r["text"][:120].replace("\n", " ")
        score = f"{1 - r['distance']:.2f}"
        table.add_row(str(i), kind, text, score)
    console.print(table)
