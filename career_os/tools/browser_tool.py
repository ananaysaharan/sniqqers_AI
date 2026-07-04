"""Playwright-based browser tool for JS-heavy scraping."""

from __future__ import annotations

from pydantic import BaseModel, Field

from career_os.tools.base import Tool, ToolResult


class BrowserArgs(BaseModel):
    url: str = Field(..., description="URL to navigate to.")
    selector: str = Field("body", description="CSS selector to extract text from.")
    wait_for: str = Field("", description="CSS selector to wait for before extracting (optional).")
    timeout_ms: int = Field(15000, description="Timeout in milliseconds.")


class BrowserTool(Tool):
    name = "browse_url"
    description = (
        "Navigate to a URL with a real browser (Playwright) and extract text content. "
        "Use for JS-heavy sites that require JavaScript to render content."
    )
    args_schema = BrowserArgs

    async def run(
        self,
        url: str,
        selector: str = "body",
        wait_for: str = "",
        timeout_ms: int = 15000,
    ) -> ToolResult:
        try:
            from playwright.async_api import async_playwright
        except ImportError:
            return ToolResult(
                success=False,
                summary_for_llm="Playwright not installed. Run: playwright install chromium",
                error="playwright not installed",
            )

        try:
            async with async_playwright() as p:
                browser = await p.chromium.launch(headless=True)
                page = await browser.new_page()
                await page.goto(url, timeout=timeout_ms)

                if wait_for:
                    await page.wait_for_selector(wait_for, timeout=timeout_ms)

                content = await page.inner_text(selector)
                await browser.close()

            content = content[:5000]  # Truncate for LLM
            return ToolResult(
                success=True,
                data={"url": url, "content": content},
                summary_for_llm=f"Fetched {url} — {len(content)} chars of content:\n\n{content[:1000]}",
            )
        except Exception as exc:
            return ToolResult(
                success=False,
                summary_for_llm=f"Browser fetch failed for {url}: {exc}",
                error=str(exc),
            )


TOOL = BrowserTool()
