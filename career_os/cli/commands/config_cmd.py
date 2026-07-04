"""Config-related CLI commands."""

from __future__ import annotations

import typer

from career_os.cli.render import console, print_panel, print_info
from career_os.config import get_settings

app = typer.Typer(help="Config and status commands.")


@app.command("mode")
def show_mode():
    """Show which LLM mode is currently active."""
    settings = get_settings()
    mode = settings.LLM_MODE
    color = "bright_green" if mode == "paid" else "bright_yellow"
    print_panel(
        f"LLM Mode: [{color}]{mode.upper()}[/{color}]\n\n"
        + (
            "Using DeepSeek V4 Flash (direct API). Full reliability, function-calling optimised."
            if mode == "paid"
            else "Using OpenRouter free-tier chain (multiple fallback models). "
            "Great for building & testing — flip LLM_MODE=paid once you fund DeepSeek."
        ),
        title="Config",
    )
    if mode == "free":
        key_set = bool(settings.OPENROUTER_API_KEY)
        print_info(f"OPENROUTER_API_KEY set: {key_set}")
    else:
        key_set = bool(settings.DEEPSEEK_API_KEY)
        print_info(f"DEEPSEEK_API_KEY set: {key_set}")
