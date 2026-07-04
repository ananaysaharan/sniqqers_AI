"""arXiv papers tool — fetches and scores recent papers by user interests."""

from __future__ import annotations

import re
from datetime import datetime, timezone

import httpx
import feedparser
from pydantic import BaseModel, Field

from career_os.tools.base import Tool, ToolResult
from career_os.config import get_settings

ARXIV_API = "https://export.arxiv.org/api/query"


class PapersArgs(BaseModel):
    max_results: int = Field(20, description="Max papers to fetch per category.")
    categories: list[str] = Field(
        default_factory=list,
        description="arXiv categories to search (e.g. cs.AI, cs.LG). Defaults to user config."
    )


class PapersTool(Tool):
    name = "fetch_papers"
    description = "Fetch and score the latest arXiv papers relevant to the user's interests."
    args_schema = PapersArgs

    async def run(self, max_results: int = 20, categories: list[str] | None = None) -> ToolResult:
        settings = get_settings()
        cats = categories or settings.arxiv_categories_list
        interests = settings.interests_list
        interests_lower = [i.lower() for i in interests]

        papers = []
        for cat in cats:
            try:
                url = (
                    f"{ARXIV_API}?search_query=cat:{cat}"
                    f"&sortBy=submittedDate&sortOrder=descending&max_results={max_results}"
                )
                async with httpx.AsyncClient(timeout=15) as client:
                    resp = await client.get(url)
                feed = feedparser.parse(resp.text)

                for entry in feed.entries:
                    arxiv_id = entry.id.split("/abs/")[-1] if entry.id else ""
                    title = entry.get("title", "").replace("\n", " ").strip()
                    summary = entry.get("summary", "").replace("\n", " ").strip()

                    # Simple interest scoring
                    combined = (title + " " + summary).lower()
                    score = sum(1 for kw in interests_lower if kw in combined) / max(len(interests_lower), 1)

                    papers.append({
                        "arxiv_id": arxiv_id,
                        "title": title,
                        "summary": summary[:600],
                        "relevance_score": round(score, 2),
                        "url": entry.get("link", ""),
                        "category": cat,
                        "published": entry.get("published", ""),
                    })
            except Exception:
                continue

        # Sort by score
        papers.sort(key=lambda p: p["relevance_score"], reverse=True)

        # Save to DB
        from career_os.memory.db import get_session
        from career_os.memory.models import Paper
        from sqlalchemy import select

        saved = 0
        with get_session() as session:
            for p in papers:
                existing = session.scalar(select(Paper).where(Paper.arxiv_id == p["arxiv_id"]))
                if existing:
                    continue
                session.add(Paper(
                    arxiv_id=p["arxiv_id"],
                    title=p["title"],
                    summary=p["summary"],
                    relevance_score=p["relevance_score"],
                    recommendation="read" if p["relevance_score"] > 0.3 else "skip",
                ))
                saved += 1

        top = papers[:6]
        summary_text = f"Fetched {len(papers)} papers ({saved} new). Top picks:\n"
        for p in top:
            summary_text += f"\n• [{p['relevance_score']:.0%}] {p['title']}"

        return ToolResult(success=True, data=top, summary_for_llm=summary_text)


TOOL = PapersTool()
