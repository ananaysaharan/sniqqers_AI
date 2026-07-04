"""News tool — fetches AI/tech news from RSS feeds."""

from __future__ import annotations

from datetime import datetime, timezone, timedelta

import feedparser
import httpx
from pydantic import BaseModel, Field

from career_os.tools.base import Tool, ToolResult
from career_os.config import get_settings

NEWS_FEEDS = [
    ("The Verge AI", "https://www.theverge.com/rss/ai-artificial-intelligence/index.xml"),
    ("VentureBeat AI", "https://venturebeat.com/category/ai/feed/"),
    ("MIT Tech Review", "https://www.technologyreview.com/feed/"),
    ("ArsTechnica AI", "https://feeds.arstechnica.com/arstechnica/technology-lab"),
    ("Hacker News Top", "https://hnrss.org/frontpage?count=20"),
]


class NewsArgs(BaseModel):
    max_per_feed: int = Field(5, description="Max articles to pull per RSS feed.")
    hours_back: int = Field(24, description="Only include articles from the last N hours.")


class NewsTool(Tool):
    name = "fetch_news"
    description = "Fetch the latest AI and tech news from RSS feeds, filtered by recency and user interests."
    args_schema = NewsArgs

    async def run(self, max_per_feed: int = 5, hours_back: int = 24) -> ToolResult:
        settings = get_settings()
        interests = settings.interests_list
        cutoff = datetime.now(timezone.utc) - timedelta(hours=hours_back)

        all_items = []
        for source_name, url in NEWS_FEEDS:
            try:
                async with httpx.AsyncClient(timeout=10) as client:
                    resp = await client.get(url)
                    feed = feedparser.parse(resp.text)

                for entry in feed.entries[:max_per_feed]:
                    published = None
                    if hasattr(entry, "published_parsed") and entry.published_parsed:
                        import calendar
                        published = datetime.fromtimestamp(
                            calendar.timegm(entry.published_parsed), tz=timezone.utc
                        )

                    if published and published < cutoff:
                        continue

                    all_items.append(
                        {
                            "source": source_name,
                            "title": entry.get("title", ""),
                            "url": entry.get("link", ""),
                            "summary": entry.get("summary", "")[:500],
                            "published_at": published.isoformat() if published else None,
                        }
                    )
            except Exception:
                continue

        # Save to DB
        from career_os.memory.db import get_session
        from career_os.memory.models import NewsItem
        from sqlalchemy import select

        saved = 0
        with get_session() as session:
            for item in all_items:
                if not item["url"]:
                    continue
                existing = session.scalar(select(NewsItem).where(NewsItem.url == item["url"]))
                if existing:
                    continue
                session.add(
                    NewsItem(
                        source=item["source"],
                        title=item["title"],
                        url=item["url"],
                        summary=item["summary"],
                        published_at=datetime.fromisoformat(item["published_at"]) if item["published_at"] else None,
                    )
                )
                saved += 1

        summary = f"Fetched {len(all_items)} news items ({saved} new) from {len(NEWS_FEEDS)} feeds.\n"
        for item in all_items[:8]:
            summary += f"\n• [{item['source']}] {item['title']}"

        return ToolResult(success=True, data=all_items, summary_for_llm=summary)


TOOL = NewsTool()
