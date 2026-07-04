"""Interactive chat REPL command."""

from __future__ import annotations

import asyncio
import uuid

import typer
from rich.prompt import Prompt

from career_os.cli.render import console, print_md, print_panel, print_error, print_info
from career_os.planner.loop import run_planner
from career_os.tools.registry import registry


def chat_command():
    """Start the interactive chat REPL with sniqqers."""
    registry.auto_discover()
    session_id = str(uuid.uuid4())

    print_panel(
        "[bold]Welcome to [bright_cyan]sniqqers[/bright_cyan][/bold] — your Personal Agent.\n"
        "Type your message, or [muted]exit[/muted] / [muted]quit[/muted] to leave.",
        title="sniqqers",
        style="primary",
    )
    print_info(f"Session: {session_id[:8]}...")

    while True:
        try:
            user_input = Prompt.ask("\n[bright_cyan]you[/bright_cyan]")
        except (KeyboardInterrupt, EOFError):
            console.print("\n[muted]Goodbye! 👋[/muted]")
            break

        if user_input.strip().lower() in ("exit", "quit", "bye", "q"):
            console.print("[muted]Goodbye! 👋[/muted]")
            break

        if not user_input.strip():
            continue

        with console.status("[primary]Thinking...[/primary]", spinner="dots"):
            try:
                response = asyncio.run(run_planner(user_input, session_id))
            except Exception as exc:
                print_error(f"Error: {exc}")
                continue

        console.print("\n[bright_magenta]sniqqers[/bright_magenta]:")
        print_md(response)
