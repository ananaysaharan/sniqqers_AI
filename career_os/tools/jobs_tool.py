"""Jobs tool — searches for jobs/internships from YC jobs and other sources."""

from __future__ import annotations

import httpx
from bs4 import BeautifulSoup
from pydantic import BaseModel, Field

from career_os.tools.base import Tool, ToolResult
from career_os.config import get_settings


class JobsArgs(BaseModel):
    keywords: list[str] = Field(
        default_factory=list,
        description="Keywords to search for (e.g. ML engineer, AI intern). Defaults to user interests."
    )
    max_results: int = Field(20, description="Max number of listings to return.")


class JobsTool(Tool):
    name = "search_jobs"
    description = "Search for relevant job and internship listings from YC jobs and other sources."
    args_schema = JobsArgs

    async def run(self, keywords: list[str] | None = None, max_results: int = 20) -> ToolResult:
        settings = get_settings()
        search_terms = keywords or settings.interests_list[:3]

        jobs = []
        seen = set()

        # YC Work at a Startup using Playwright
        try:
            from playwright.async_api import async_playwright
            async with async_playwright() as p:
                browser = await p.chromium.launch(headless=True)
                page = await browser.new_page()
                for term in search_terms[:2]:
                    url = f"https://www.workatastartup.com/companies?query={term.replace(' ', '+')}"
                    await page.goto(url, timeout=20000)
                    await page.wait_for_timeout(3000)
                    
                    scraped_data = await page.evaluate("""() => {
                        const cards = document.querySelectorAll('a');
                        return Array.from(cards).map(c => ({
                            title: c.innerText.replace(/\\n/g, " ").trim(),
                            href: c.href
                        })).filter(c => c.href.includes('/companies/') && c.title.length > 2);
                    }""")
                    
                    for item in scraped_data:
                        href = item["href"]
                        if href in seen: continue
                        seen.add(href)
                        jobs.append({
                            "title": item["title"][:80],
                            "company": "YC Startup",
                            "url": href,
                            "source": "workatastartup",
                            "tags": [term],
                        })
                        if len(jobs) >= max_results: break
                    if len(jobs) >= max_results: break
                await browser.close()
        except Exception as exc:
            pass

        # Save new listings to DB
        from career_os.memory.db import get_session
        from career_os.memory.models import JobListing
        from sqlalchemy import select

        saved = 0
        with get_session() as session:
            for job in jobs:
                if not job.get("url"):
                    continue
                existing = session.scalar(select(JobListing).where(JobListing.url == job["url"]))
                if existing:
                    continue
                import json
                session.add(JobListing(
                    title=job["title"],
                    company=job["company"],
                    url=job["url"],
                    source=job["source"],
                    tags=json.dumps(job.get("tags", [])),
                ))
                saved += 1

        summary = f"Found {len(jobs)} job listings ({saved} new).\n"
        for j in jobs[:8]:
            summary += f"\n• {j['title']} @ {j['company']} [{j['source']}]"

        return ToolResult(success=True, data=jobs, summary_for_llm=summary)


TOOL = JobsTool()
