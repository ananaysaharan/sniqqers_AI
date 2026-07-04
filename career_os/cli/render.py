"""Shared Rich rendering utilities for consistent CLI output."""

from __future__ import annotations

from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel
from rich.table import Table
from rich.theme import Theme

THEME = Theme(
    {
        "primary": "bright_cyan",
        "secondary": "bright_magenta",
        "success": "bright_green",
        "warning": "yellow",
        "error": "bright_red",
        "muted": "grey62",
        "header": "bold bright_cyan",
    }
)

console = Console(theme=THEME)


def print_panel(content: str, title: str = "", style: str = "primary") -> None:
    console.print(Panel(content, title=title, border_style=style))


def print_md(text: str) -> None:
    console.print(Markdown(text))


def print_success(msg: str) -> None:
    console.print(f"[success]✓[/success] {msg}")


def print_error(msg: str) -> None:
    console.print(f"[error]✗[/error] {msg}")


def print_warning(msg: str) -> None:
    console.print(f"[warning]⚠[/warning] {msg}")


def print_info(msg: str) -> None:
    console.print(f"[muted]ℹ[/muted] {msg}")


def make_table(title: str, columns: list[str]) -> Table:
    table = Table(title=title, border_style="primary", header_style="header")
    for col in columns:
        table.add_column(col)
    return table
