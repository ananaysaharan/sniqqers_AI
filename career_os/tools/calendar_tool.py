"""Google Calendar tool."""

from __future__ import annotations

from datetime import datetime, timezone, timedelta

from pydantic import BaseModel, Field

from career_os.tools.base import Tool, ToolResult


class CalendarArgs(BaseModel):
    days_ahead: int = Field(7, description="How many days ahead to fetch events for.")


class CalendarTool(Tool):
    name = "fetch_calendar"
    description = "Fetch upcoming Google Calendar events and show today's schedule plus the week ahead."
    args_schema = CalendarArgs

    async def run(self, days_ahead: int = 7) -> ToolResult:
        try:
            from career_os.integrations.gcal_client import list_events, parse_event
        except Exception as exc:
            return ToolResult(success=False, summary_for_llm=f"Calendar not available: {exc}", error=str(exc))

        try:
            now = datetime.now(timezone.utc)
            time_max = now + timedelta(days=days_ahead)
            raw_events = list_events(max_results=20, time_min=now, time_max=time_max)
        except Exception as exc:
            return ToolResult(success=False, summary_for_llm=f"Failed to fetch calendar: {exc}", error=str(exc))

        events = [parse_event(e) for e in raw_events]

        if not events:
            return ToolResult(success=True, data=[], summary_for_llm="No upcoming events found.")

        lines = [f"Found {len(events)} upcoming events:"]
        for ev in events:
            start = ev["start_time"]
            time_str = start.strftime("%a %b %d, %I:%M %p") if start else "?"
            lines.append(f"• {time_str} — {ev['title'] or 'Untitled'}")

        return ToolResult(success=True, data=events, summary_for_llm="\n".join(lines))


TOOL = CalendarTool()
