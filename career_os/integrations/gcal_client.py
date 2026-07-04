"""Raw Google Calendar API wrapper."""

from __future__ import annotations

from datetime import datetime, timezone

from googleapiclient.discovery import build
from loguru import logger

from career_os.integrations.google_auth import get_credentials


def _service():
    creds = get_credentials()
    return build("calendar", "v3", credentials=creds)


def list_events(
    calendar_id: str = "primary",
    max_results: int = 20,
    time_min: datetime | None = None,
    time_max: datetime | None = None,
) -> list[dict]:
    """List upcoming events."""
    svc = _service()
    if time_min is None:
        time_min = datetime.now(timezone.utc)
    params = dict(
        calendarId=calendar_id,
        maxResults=max_results,
        singleEvents=True,
        orderBy="startTime",
        timeMin=time_min.isoformat(),
    )
    if time_max:
        params["timeMax"] = time_max.isoformat()
    response = svc.events().list(**params).execute()
    return response.get("items", [])


def parse_event(raw: dict) -> dict:
    """Parse a raw Calendar event to a clean dict."""
    start = raw.get("start", {})
    end = raw.get("end", {})
    start_time = start.get("dateTime") or start.get("date")
    end_time = end.get("dateTime") or end.get("date")

    def _parse_dt(s: str | None) -> datetime | None:
        if not s:
            return None
        try:
            return datetime.fromisoformat(s)
        except ValueError:
            return None

    return {
        "gcal_id": raw["id"],
        "title": raw.get("summary"),
        "start_time": _parse_dt(start_time),
        "end_time": _parse_dt(end_time),
        "description": raw.get("description"),
        "location": raw.get("location"),
        "attendees": [a.get("email") for a in raw.get("attendees", [])],
        "html_link": raw.get("htmlLink"),
    }


def create_event(
    title: str,
    start: datetime,
    end: datetime,
    description: str = "",
    calendar_id: str = "primary",
) -> dict:
    """Create a calendar event."""
    svc = _service()
    body = {
        "summary": title,
        "description": description,
        "start": {"dateTime": start.isoformat(), "timeZone": "UTC"},
        "end": {"dateTime": end.isoformat(), "timeZone": "UTC"},
    }
    return svc.events().insert(calendarId=calendar_id, body=body).execute()
