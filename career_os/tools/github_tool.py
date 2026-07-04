"""GitHub trending repos tool."""

from __future__ import annotations

import httpx
from pydantic import BaseModel, Field
from bs4 import BeautifulSoup

from career_os.tools.base import Tool, ToolResult
from career_os.config import get_settings


class GitHubArgs(BaseModel):
    topics: list[str] = Field(
        default_factory=list,
        description="GitHub topics to search (e.g. llm, ai-agents). Defaults to user config."
    )
    since: str = Field("daily", description="Trending period: daily, weekly, or monthly.")


class GitHubTool(Tool):
    name = "fetch_github_trending"
    description = "Fetch trending GitHub repositories for AI/ML topics."
    args_schema = GitHubArgs

    async def run(self, topics: list[str] | None = None, since: str = "daily") -> ToolResult:
        settings = get_settings()
        watch_topics = topics or settings.github_topics_list

        repos = []
        async with httpx.AsyncClient(timeout=15, headers={"Accept": "application/json"}) as client:
            for topic in watch_topics:
                try:
                    url = f"https://github.com/trending?q={topic}&since={since}"
                    resp = await client.get(url)
                    soup = BeautifulSoup(resp.text, "html.parser")
                    articles = soup.select("article.Box-row")[:5]
                    for art in articles:
                        name_el = art.select_one("h2 a")
                        desc_el = art.select_one("p")
                        stars_el = art.select_one("a[href$='/stargazers']")
                        if name_el:
                            path = name_el.get("href", "").strip("/")
                            repos.append({
                                "full_name": path,
                                "url": f"https://github.com/{path}",
                                "description": desc_el.get_text(strip=True) if desc_el else "",
                                "stars": stars_el.get_text(strip=True) if stars_el else "?",
                                "topic": topic,
                            })
                except Exception:
                    continue

        # Deduplicate
        seen = set()
        unique = []
        for r in repos:
            if r["full_name"] not in seen:
                seen.add(r["full_name"])
                unique.append(r)

        summary = f"Found {len(unique)} trending repos across topics: {', '.join(watch_topics)}\n"
        for r in unique[:8]:
            summary += f"\n• {r['full_name']} ⭐{r['stars']} — {r['description'][:80]}"

        return ToolResult(success=True, data=unique, summary_for_llm=summary)


TOOL = GitHubTool()
