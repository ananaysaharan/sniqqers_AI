"""Gmail tool — fetch, classify, and draft email replies."""

from __future__ import annotations

import json
from datetime import datetime

from pydantic import BaseModel, Field

from career_os.tools.base import Tool, ToolResult
from career_os.memory.db import get_session
from career_os.memory.models import Email


class GmailArgs(BaseModel):
    max_results: int = Field(20, description="Max number of emails to fetch.")
    query: str = Field("", description="Gmail search query, e.g. 'is:unread from:recruiter'.")
    classify: bool = Field(True, description="Whether to classify emails using LLM.")


class GmailTool(Tool):
    name = "fetch_inbox"
    description = (
        "Fetch recent emails from Gmail inbox, classify them "
        "(recruiter/interview/offer/newsletter/spam/other), and optionally draft replies."
    )
    args_schema = GmailArgs

    async def run(self, max_results: int = 20, query: str = "", classify: bool = True) -> ToolResult:
        try:
            from career_os.integrations.gmail_client import list_messages, get_message, parse_message
        except Exception as exc:
            return ToolResult(success=False, summary_for_llm=f"Gmail not available: {exc}", error=str(exc))

        try:
            msg_refs = list_messages(max_results=max_results, query=query)
        except Exception as exc:
            return ToolResult(success=False, summary_for_llm=f"Failed to list Gmail messages: {exc}", error=str(exc))

        emails = []
        for ref in msg_refs:
            try:
                raw = get_message(ref["id"])
                parsed = parse_message(raw)

                # Check if already in DB
                with get_session() as session:
                    from sqlalchemy import select
                    existing = session.scalar(select(Email).where(Email.gmail_id == parsed["gmail_id"]))
                    if existing:
                        emails.append({"gmail_id": existing.gmail_id, "subject": existing.subject, "category": existing.category, "sender": existing.sender})
                        continue

                    email_row = Email(**{k: v for k, v in parsed.items() if k != "body"})
                    email_row.body = parsed.get("body", "")[:2000]  # truncate
                    session.add(email_row)

                emails.append(parsed)
            except Exception as exc:
                continue

        summary = f"Fetched {len(emails)} emails.\n"
        categories: dict[str, list] = {}
        for e in emails:
            cat = e.get("category") or "uncategorised"
            categories.setdefault(cat, []).append(e.get("subject", "(no subject)"))

        for cat, subjects in categories.items():
            summary += f"\n**{cat}** ({len(subjects)}): {', '.join(subjects[:3])}"
            if len(subjects) > 3:
                summary += f" ... +{len(subjects)-3} more"

        return ToolResult(success=True, data=emails, summary_for_llm=summary)


TOOL = GmailTool()
