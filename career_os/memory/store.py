"""CRUD helpers and semantic search for memory."""

from __future__ import annotations

import json
from datetime import datetime
from typing import Any

from sqlalchemy import select, desc

from career_os.memory.db import get_session
from career_os.memory.models import (
    Conversation,
    MemoryEntry,
    UserPreference,
    Company,
)


# ── Preferences ───────────────────────────────────────────────────────────────

def get_preference(key: str, default: Any = None) -> Any:
    with get_session() as session:
        row = session.scalar(select(UserPreference).where(UserPreference.key == key))
        if row is None:
            return default
        try:
            return json.loads(row.value)
        except (json.JSONDecodeError, TypeError):
            return row.value


def set_preference(key: str, value: Any) -> None:
    with get_session() as session:
        row = session.scalar(select(UserPreference).where(UserPreference.key == key))
        serialized = json.dumps(value) if not isinstance(value, str) else value
        if row is None:
            session.add(UserPreference(key=key, value=serialized))
        else:
            row.value = serialized


# ── Conversations ─────────────────────────────────────────────────────────────

def save_message(session_id: str, role: str, content: str) -> None:
    with get_session() as session:
        session.add(Conversation(session_id=session_id, role=role, content=content))


def get_recent_messages(session_id: str, n: int = 20) -> list[dict]:
    with get_session() as session:
        rows = session.scalars(
            select(Conversation)
            .where(Conversation.session_id == session_id)
            .order_by(desc(Conversation.created_at))
            .limit(n)
        ).all()
        # Return oldest-first
        return [{"role": r.role, "content": r.content} for r in reversed(rows)]


# ── Semantic memory ───────────────────────────────────────────────────────────

def save_memory(kind: str, content: str, source_ref: str | None = None) -> None:
    """Save a piece of text to semantic memory (embedding handled separately)."""
    with get_session() as session:
        session.add(MemoryEntry(kind=kind, content=content, source_ref=source_ref))


def get_all_memory_entries(limit: int = 200) -> list[MemoryEntry]:
    with get_session() as session:
        return list(
            session.scalars(
                select(MemoryEntry).order_by(desc(MemoryEntry.created_at)).limit(limit)
            ).all()
        )


# ── Companies ────────────────────────────────────────────────────────────────

def find_company(name: str) -> Company | None:
    """Find a company by exact name (case-insensitive)."""
    with get_session() as session:
        return session.scalar(
            select(Company).where(Company.name.ilike(name))
        )


def upsert_company(data: dict) -> Company:
    """Insert or update a company record."""
    with get_session() as session:
        existing = session.scalar(
            select(Company).where(Company.name.ilike(data.get("name", "")))
        )
        if existing is None:
            company = Company(**data)
            session.add(company)
        else:
            for k, v in data.items():
                setattr(existing, k, v)
            company = existing
        session.flush()
        session.refresh(company)
        return company


# ── Context builder for planner ───────────────────────────────────────────────

def build_context(user_input: str, session_id: str) -> str:
    """Build a context string injected into the planner's system prompt."""
    from career_os.config import get_settings
    settings = get_settings()

    parts: list[str] = []

    # User interests
    interests = get_preference("interests", settings.interests_list)
    parts.append(f"User interests: {', '.join(interests)}")

    # Recent conversation
    history = get_recent_messages(session_id, n=10)
    if history:
        convo = "\n".join(f"{m['role'].upper()}: {m['content']}" for m in history)
        parts.append(f"Recent conversation:\n{convo}")

    return "\n\n".join(parts)
