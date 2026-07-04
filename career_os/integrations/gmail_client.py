"""Raw Gmail API wrapper."""

from __future__ import annotations

import base64
import email
from datetime import datetime
from typing import Any

from googleapiclient.discovery import build
from loguru import logger

from career_os.integrations.google_auth import get_credentials


def _service():
    creds = get_credentials()
    return build("gmail", "v1", credentials=creds)


def list_messages(max_results: int = 20, query: str = "") -> list[dict]:
    """List message IDs from inbox."""
    svc = _service()
    params: dict[str, Any] = {"userId": "me", "maxResults": max_results, "labelIds": ["INBOX"]}
    if query:
        params["q"] = query
    response = svc.users().messages().list(**params).execute()
    return response.get("messages", [])


def get_message(msg_id: str) -> dict:
    """Fetch a full message by ID."""
    svc = _service()
    return svc.users().messages().get(userId="me", id=msg_id, format="full").execute()


def parse_message(raw: dict) -> dict:
    """Parse a raw Gmail message dict into a clean dict."""
    headers = {h["name"]: h["value"] for h in raw.get("payload", {}).get("headers", [])}

    # Extract body text
    body = _extract_body(raw.get("payload", {}))

    # Parse date
    date_str = headers.get("Date", "")
    received_at = None
    if date_str:
        try:
            import email.utils
            received_at = datetime(*email.utils.parsedate(date_str)[:6])
        except Exception:
            pass

    return {
        "gmail_id": raw["id"],
        "thread_id": raw.get("threadId"),
        "sender": headers.get("From"),
        "subject": headers.get("Subject"),
        "snippet": raw.get("snippet"),
        "body": body,
        "received_at": received_at,
    }


def _extract_body(payload: dict) -> str:
    """Recursively extract plain text from a Gmail payload."""
    mime_type = payload.get("mimeType", "")
    if mime_type == "text/plain":
        data = payload.get("body", {}).get("data", "")
        if data:
            return base64.urlsafe_b64decode(data + "==").decode("utf-8", errors="replace")
    elif mime_type.startswith("multipart/"):
        for part in payload.get("parts", []):
            text = _extract_body(part)
            if text:
                return text
    return ""


def create_draft(to: str, subject: str, body: str, thread_id: str | None = None) -> dict:
    """Create a Gmail draft (never auto-sends)."""
    svc = _service()
    msg_body = f"To: {to}\r\nSubject: {subject}\r\n\r\n{body}"
    encoded = base64.urlsafe_b64encode(msg_body.encode("utf-8")).decode("utf-8")
    draft: dict = {"message": {"raw": encoded}}
    if thread_id:
        draft["message"]["threadId"] = thread_id
    return svc.users().drafts().create(userId="me", body=draft).execute()


def label_message(msg_id: str, add_labels: list[str] = [], remove_labels: list[str] = []) -> None:
    """Add/remove labels on a message."""
    svc = _service()
    svc.users().messages().modify(
        userId="me",
        id=msg_id,
        body={"addLabelIds": add_labels, "removeLabelIds": remove_labels},
    ).execute()
