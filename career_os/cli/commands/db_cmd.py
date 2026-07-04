"""Database management CLI commands."""

from __future__ import annotations

import typer

from career_os.cli.render import print_success, print_error, print_info
from career_os.memory.db import init_db

app = typer.Typer(help="Database management.")


@app.command("init")
def db_init():
    """Initialise (or migrate) the SQLite database."""
    print_info("Initialising database...")
    try:
        init_db()
        print_success("Database ready at data/career_os.db")
    except Exception as exc:
        print_error(f"Failed to initialise DB: {exc}")
        raise typer.Exit(1)
