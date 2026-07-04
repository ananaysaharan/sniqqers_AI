"""X (Twitter) tool — scrapes notable AI posts via Playwright."""

from __future__ import annotations

from pydantic import BaseModel, Field

from career_os.tools.base import Tool, ToolResult
from career_os.config import get_settings


class XArgs(BaseModel):
    keywords: list[str] = Field(
        default_factory=list,
        description="Keywords to search for on X (e.g. LLM, AI agents)."
    )
    accounts: list[str] = Field(
        default_factory=list,
        description="X account handles to pull posts from (no @ prefix)."
    )
    max_results: int = Field(20, description="Max posts to return.")


class XTool(Tool):
    name = "x_search_ai_posts"
    description = (
        "Fetch recent notable AI-related posts from X (Twitter), scored by relevance to user interests. "
        "Uses Playwright for JS-rendered content."
    )
    args_schema = XArgs

    async def run(
        self,
        keywords: list[str] | None = None,
        accounts: list[str] | None = None,
        max_results: int = 20,
    ) -> ToolResult:
        settings = get_settings()
        watch_accounts = accounts or settings.x_accounts_list
        search_keywords = keywords or settings.interests_list[:3]

        posts = []

        try:
            from playwright.async_api import async_playwright
        except ImportError:
            return ToolResult(
                success=False,
                summary_for_llm="Playwright not installed. Run: uv run playwright install chromium",
                error="playwright not installed",
            )

        try:
            async with async_playwright() as p:
                browser = await p.chromium.launch(headless=True)
                context = await browser.new_context(
                    user_agent="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"
                )

                for account in watch_accounts[:5]:
                    try:
                        page = await context.new_page()
                        await page.goto(f"https://nitter.net/{account}", timeout=15000)
                        await page.wait_for_selector(".timeline-item", timeout=8000)
                        items = await page.query_selector_all(".timeline-item")
                        for item in items[:5]:
                            text_el = await item.query_selector(".tweet-content")
                            link_el = await item.query_selector("a.tweet-link")
                            text = await text_el.inner_text() if text_el else ""
                            href = await link_el.get_attribute("href") if link_el else ""

                            if text:
                                posts.append({
                                    "author_handle": account,
                                    "content_snippet": text[:280],
                                    "post_url": f"https://x.com{href}" if href else f"https://x.com/{account}",
                                    "topic_tags": search_keywords,
                                })
                        await page.close()
                    except Exception:
                        continue

                await browser.close()
        except Exception as exc:
            return ToolResult(
                success=False,
                summary_for_llm=f"X scraping failed (this is expected sometimes — anti-bot measures): {exc}",
                error=str(exc),
            )

        # Save to DB
        from career_os.memory.db import get_session
        from career_os.memory.models import XPost
        from sqlalchemy import select
        import json

        saved = 0
        with get_session() as session:
            for post in posts:
                if not post.get("post_url"):
                    continue
                existing = session.scalar(select(XPost).where(XPost.post_url == post["post_url"]))
                if existing:
                    continue
                session.add(XPost(
                    post_url=post["post_url"],
                    author_handle=post["author_handle"],
                    content_snippet=post["content_snippet"],
                    topic_tags=json.dumps(post["topic_tags"]),
                ))
                saved += 1

        summary = f"Fetched {len(posts)} posts from X ({saved} new).\n"
        for p in posts[:6]:
            summary += f"\n• @{p['author_handle']}: {p['content_snippet'][:120]}"

        return ToolResult(success=True, data=posts, summary_for_llm=summary)


TOOL = XTool()
