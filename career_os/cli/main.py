"""Main Typer app — registers all sniqqers commands."""

from __future__ import annotations

from typing import Optional

import typer
from rich import print as rprint

from career_os.cli.render import console, print_panel
from career_os.cli.commands.chat import chat_command
from career_os.cli.commands.search import search_command
from career_os.cli.commands import config_cmd, db_cmd
from loguru import logger
import litellm

# Suppress console logging to keep chat clean
logger.remove()
# Optionally, log to file if needed: logger.add("data/sniqqers.log", level="DEBUG")

# Stop litellm from spamming the provider list
litellm.suppress_debug_info = True


app = typer.Typer(
    name="sniqqers",
    help="🚀 Your Personal Agent — jobs, inbox, research, briefings.",
    no_args_is_help=False,
    rich_markup_mode="rich",
    add_completion=True,
)

# ── Sub-apps ─────────────────────────────────────────────────────────────────
app.add_typer(config_cmd.app, name="config", help="Config and LLM mode commands.")
app.add_typer(db_cmd.app, name="db", help="Database management commands.")


# ── Top-level commands ────────────────────────────────────────────────────────

@app.callback(invoke_without_command=True)
def main(ctx: typer.Context):
    """
    sniqqers — Personal AI Career OS.
    Run without a command to start the interactive chat.
    """
    if ctx.invoked_subcommand is None:
        chat_command()


@app.command("search")
def search(query: str = typer.Argument(..., help="Semantic search query.")):
    """🔍 Semantic search over everything sniqqers has researched."""
    search_command(query)


@app.command("morning")
def morning():
    """☀️  Full morning briefing (news + papers + jobs + inbox + calendar)."""
    import asyncio, uuid
    from career_os.planner.loop import run_planner
    from career_os.tools.registry import registry
    from career_os.cli.render import print_md, print_info

    registry.auto_discover()
    session_id = str(uuid.uuid4())
    print_info("Running morning briefing...")
    with console.status("[primary]Generating briefing...[/primary]", spinner="dots"):
        result = asyncio.run(
            run_planner(
                "Generate my full morning briefing: top AI news (focusing extensively on new AI architectures and startup applications), "
                "interesting papers, relevant job listings (including founder contact info for YC companies), "
                "inbox summary, and today's calendar.",
                session_id,
            )
        )
    print_md(result)


@app.command("jobs")
def jobs():
    """💼 Fetch and score latest job/internship listings."""
    import asyncio, uuid
    from career_os.planner.loop import run_planner
    from career_os.tools.registry import registry
    from career_os.cli.render import print_md, print_info

    registry.auto_discover()
    session_id = str(uuid.uuid4())
    print_info("Fetching jobs...")
    with console.status("[primary]Searching...[/primary]", spinner="dots"):
        result = asyncio.run(run_planner("Find the latest relevant job and internship listings for me. For the YC listings, make sure to also use your research/browser tools to find and include the contact info (email/LinkedIn/X) of the founders.", session_id))
    print_md(result)


@app.command("papers")
def papers():
    """📄 Latest arXiv paper recommendations."""
    import asyncio, uuid
    from career_os.planner.loop import run_planner
    from career_os.tools.registry import registry
    from career_os.cli.render import print_md, print_info

    registry.auto_discover()
    session_id = str(uuid.uuid4())
    print_info("Fetching papers...")
    with console.status("[primary]Fetching arXiv...[/primary]", spinner="dots"):
        result = asyncio.run(run_planner("Fetch and score the latest arXiv papers relevant to my interests.", session_id))
    print_md(result)


@app.command("news")
def news():
    """📰 Latest AI news digest."""
    import asyncio, uuid
    from career_os.planner.loop import run_planner
    from career_os.tools.registry import registry
    from career_os.cli.render import print_md, print_info

    registry.auto_discover()
    session_id = str(uuid.uuid4())
    print_info("Fetching news...")
    with console.status("[primary]Fetching news...[/primary]", spinner="dots"):
        result = asyncio.run(run_planner("Fetch the latest AI and tech news. Give me an extensive and interesting digest focusing specifically on two perspectives: 1) new AI architectures/models, and 2) new ways AI is being applied in startups.", session_id))
    print_md(result)


@app.command("x")
def x_posts():
    """🐦 Notable AI posts from X (Twitter)."""
    import asyncio, uuid
    from career_os.planner.loop import run_planner
    from career_os.tools.registry import registry
    from career_os.cli.render import print_md, print_info

    registry.auto_discover()
    session_id = str(uuid.uuid4())
    print_info("Fetching X posts...")
    with console.status("[primary]Scraping X...[/primary]", spinner="dots"):
        result = asyncio.run(run_planner("Fetch notable AI-related posts from X (Twitter) from the accounts I follow.", session_id))
    print_md(result)


@app.command("company")
def company(name: str = typer.Argument(..., help="Company name to research.")):
    """🏢 Deep-dive research on a company."""
    import asyncio, uuid
    from career_os.planner.loop import run_planner
    from career_os.tools.registry import registry
    from career_os.cli.render import print_md, print_info

    registry.auto_discover()
    session_id = str(uuid.uuid4())
    print_info(f"Researching {name}...")
    with console.status(f"[primary]Researching {name}...[/primary]", spinner="dots"):
        result = asyncio.run(run_planner(
            f"Do a thorough research deep-dive on the company '{name}'. "
            "Cover: what they do, product, founders, funding, tech stack, eng culture, open roles, fit for me.",
            session_id,
        ))
    print_md(result)


@app.command("calendar")
def calendar():
    """📅 Today's calendar schedule."""
    import asyncio, uuid
    from career_os.planner.loop import run_planner
    from career_os.tools.registry import registry
    from career_os.cli.render import print_md, print_info

    registry.auto_discover()
    session_id = str(uuid.uuid4())
    print_info("Loading calendar...")
    with console.status("[primary]Loading calendar...[/primary]", spinner="dots"):
        result = asyncio.run(run_planner("Show me my calendar for today and any upcoming events this week.", session_id))
    print_md(result)


@app.command("inbox")
def inbox():
    """📧 Classified email inbox summary."""
    import asyncio, uuid
    from career_os.planner.loop import run_planner
    from career_os.tools.registry import registry
    from career_os.cli.render import print_md, print_info

    registry.auto_discover()
    session_id = str(uuid.uuid4())
    print_info("Fetching inbox...")
    with console.status("[primary]Loading inbox...[/primary]", spinner="dots"):
        result = asyncio.run(run_planner("Summarise my recent email inbox, classify the important emails, and flag anything that needs my attention.", session_id))
    print_md(result)


@app.command("weekly")
def weekly():
    """📊 Weekly rollup report."""
    import asyncio, uuid
    from career_os.planner.loop import run_planner
    from career_os.tools.registry import registry
    from career_os.cli.render import print_md, print_info

    registry.auto_discover()
    session_id = str(uuid.uuid4())
    print_info("Generating weekly report...")
    with console.status("[primary]Generating...[/primary]", spinner="dots"):
        result = asyncio.run(run_planner("Generate my weekly rollup: applications sent, interviews, notable news, papers read, companies researched.", session_id))
    print_md(result)


@app.command("auth")
def auth(provider: str = typer.Argument(..., help="Provider to authenticate (e.g. google).")):
    """🔐 Authenticate with an external service."""
    if provider.lower() == "google":
        from career_os.integrations.google_auth import run_oauth_flow
        from career_os.cli.render import print_success, print_error
        try:
            run_oauth_flow()
            print_success("Google authentication complete!")
        except Exception as exc:
            print_error(f"Auth failed: {exc}")
            raise typer.Exit(1)
    else:
        from career_os.cli.render import print_error
        print_error(f"Unknown provider: {provider}. Supported: google")
        raise typer.Exit(1)


@app.command("cron-tick")
def cron_tick():
    """⏰ Run any scheduler jobs that are due (call this from OS cron hourly)."""
    import asyncio
    from career_os.scheduler.jobs import run_due_jobs
    from career_os.cli.render import print_success, print_info

    print_info("Checking scheduled jobs...")
    ran = asyncio.run(run_due_jobs())
    if ran:
        print_success(f"Ran {len(ran)} jobs: {', '.join(ran)}")
    else:
        print_info("No jobs were due.")


@app.command("balance")
def balance():
    """💰 Check DeepSeek credit balance (paid mode only)."""
    import asyncio
    from career_os.config import get_settings
    from career_os.cli.render import print_info, print_warning, print_panel

    settings = get_settings()
    if settings.LLM_MODE != "paid":
        print_warning("Balance check only available in paid mode (LLM_MODE=paid).")
        return
    print_info("Checking DeepSeek balance (not yet implemented — visit platform.deepseek.com).")
