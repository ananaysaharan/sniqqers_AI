"""Startup research tool — deep-dives a company using web scraping + LLM synthesis."""

from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field

from career_os.tools.base import Tool, ToolResult
from career_os.memory.store import find_company, upsert_company


class StartupResearchArgs(BaseModel):
    company_name: str = Field(..., description="Name of the company to research.")
    force_refresh: bool = Field(False, description="Re-research even if already in DB.")


class StartupResearchTool(Tool):
    name = "research_company"
    description = (
        "Deep-dive research on a startup or company: product, founders, funding, "
        "tech stack, eng culture, open roles, and fit assessment."
    )
    args_schema = StartupResearchArgs

    async def run(self, company_name: str, force_refresh: bool = False) -> ToolResult:
        # Check cache
        existing = find_company(company_name)
        if existing and not force_refresh:
            age_days = (datetime.utcnow() - existing.researched_at).days if existing.researched_at else 999
            if age_days < 14:
                summary = (
                    f"Found cached research for {company_name} ({age_days} days old):\n"
                    f"Overview: {existing.overview or 'N/A'}\n"
                    f"Product: {existing.product or 'N/A'}\n"
                    f"Funding: {existing.funding or 'N/A'}\n"
                    f"Fit score: {existing.resume_fit_score or 'N/A'}\n"
                    f"Recommendation: {existing.recommendation or 'N/A'}"
                )
                return ToolResult(success=True, data=existing.__dict__, summary_for_llm=summary)

        # Use browser tool to scrape basic info
        from career_os.tools.browser_tool import BrowserTool
        browser = BrowserTool()

        search_url = f"https://www.google.com/search?q={company_name.replace(' ', '+')}+startup+company+overview"
        browser_result = await browser.run(url=search_url, selector="body", timeout_ms=15000)

        scraped_text = browser_result.data.get("content", "") if browser_result.success else ""

        # Save stub to DB for now — full LLM synthesis happens in the planner
        company_data = {
            "name": company_name,
            "overview": scraped_text[:500] if scraped_text else f"Research needed for {company_name}",
            "researched_at": datetime.utcnow(),
        }

        try:
            upsert_company(company_data)
        except Exception:
            pass

        summary = (
            f"Researched {company_name}. Scraped {len(scraped_text)} chars of data.\n"
            f"Snippet: {scraped_text[:400]}\n\n"
            "Please synthesise this into a structured company profile covering: "
            "product, founders, funding, tech stack, engineering culture, open roles, and fit for the user."
        )

        return ToolResult(success=True, data=company_data, summary_for_llm=summary)


TOOL = StartupResearchTool()
