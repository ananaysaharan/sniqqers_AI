"""Unstop tool — scrapes hackathons and competitions."""

from __future__ import annotations

from datetime import datetime

import httpx
from bs4 import BeautifulSoup
from pydantic import BaseModel, Field

from career_os.tools.base import Tool, ToolResult
from career_os.config import get_settings


class UnstopArgs(BaseModel):
    max_results: int = Field(20, description="Max listings to return.")
    category: str = Field("hackathon", description="Event type: hackathon, competition, or quiz.")


class UnstopTool(Tool):
    name = "fetch_unstop_events"
    description = "Scrape hackathons, competitions, and contests from Unstop."
    args_schema = UnstopArgs

    async def run(self, max_results: int = 20, category: str = "hackathon") -> ToolResult:
        try:
            from playwright.async_api import async_playwright
            async with async_playwright() as p:
                browser = await p.chromium.launch(headless=True)
                page = await browser.new_page()
                await page.goto("https://unstop.com/hackathons", timeout=20000)
                await page.wait_for_timeout(3000)
                
                scraped_data = await page.evaluate("""() => {
                    const cards = document.querySelectorAll('a');
                    return Array.from(cards).map(c => ({
                        title: c.innerText.replace(/\\n/g, " ").trim(),
                        href: c.href
                    })).filter(c => c.href.includes('/hackathons/') || c.href.includes('/competitions/'))
                      .filter(c => c.title.length > 5);
                }""")
                await browser.close()
            
            events = []
            seen = set()
            for item in scraped_data:
                url = item["href"]
                if url in seen: continue
                seen.add(url)
                events.append({"title": item["title"][:80], "url": url, "type": category})
                if len(events) >= max_results: break
        except Exception as exc:
            return ToolResult(
                success=False,
                summary_for_llm=f"Failed to fetch Unstop: {exc}",
                error=str(exc),
            )

        # Save to DB
        from career_os.memory.db import get_session
        from career_os.memory.models import Event
        from sqlalchemy import select

        saved = 0
        with get_session() as session:
            for ev in events:
                if not ev.get("url"):
                    continue
                existing = session.scalar(select(Event).where(Event.url == ev["url"]))
                if existing:
                    continue
                session.add(Event(title=ev["title"], type=ev["type"], url=ev["url"]))
                saved += 1

        summary = f"Found {len(events)} events on Unstop ({saved} new).\n"
        for ev in events[:5]:
            summary += f"\n• {ev['title']}"

        return ToolResult(success=True, data=events, summary_for_llm=summary)


TOOL = UnstopTool()
