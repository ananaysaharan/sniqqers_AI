# Sniqqers — Your Personal AI Agent

Sniqqers is a local-first, personal AI agent designed to automate and simplify your daily workflows. Rather than a complex operating system, it is a lightweight, reliable assistant equipped with a specific set of tools to handle your daily tasks—from fetching the news and summarizing emails to finding jobs and managing your calendar.

## Quick Start

```bash
# 1. Install uv (fast Python package manager)
curl -LsSf https://astral.sh/uv/install.sh | sh

# 2. Install dependencies
uv sync

# 3. Copy and fill in your config
cp .env.example .env

# 4. Set up the database
uv run sniqqers db init

# 5. Authenticate with Google (Gmail + Calendar)
uv run sniqqers auth google

# 6. Start chatting
uv run sniqqers
```

## Daily Tools & Commands

Sniqqers operates through a set of focused tools you can call anytime:

| Command | Description |
|---|---|
| `sniqqers` | Interactive chat mode to talk directly to your agent |
| `sniqqers morning` | Full morning briefing (news, calendar, inbox, and jobs) |
| `sniqqers jobs` | Searches for the latest job/internship listings (with founder contact info) |
| `sniqqers news` | Fetches an extensive AI news digest focusing on new architectures and startups |
| `sniqqers papers` | Discovers and recommends arXiv papers |
| `sniqqers x` | Summarizes notable AI posts from X (Twitter) |
| `sniqqers company <name>` | Deep-dive research on any company |
| `sniqqers calendar` | Prepares today's schedule |
| `sniqqers inbox` | Classifies and summarizes your email inbox |
| `sniqqers weekly` | Generates a weekly rollup report of your activity |
| `sniqqers search "<query>"` | Semantic search over everything the agent has researched |

## LLM Engines

- **Free Mode** (`LLM_MODE=free`): Uses OpenRouter's free tier. Set `OPENROUTER_API_KEY` in `.env`.
- **Paid Mode** (`LLM_MODE=paid`): Uses DeepSeek V4 Flash directly for higher quality reasoning. Set `DEEPSEEK_API_KEY` in `.env`.

Flip `LLM_MODE` in `.env` to switch — nothing else changes.

## Architecture

Python 3.11+, Typer, Rich, litellm, SQLAlchemy (SQLite), ChromaDB, APScheduler, Playwright, Google APIs.

All local data lives securely in `data/career_os.db` (SQLite).
