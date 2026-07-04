"""SQLAlchemy ORM models — matches the schema in the build plan §3."""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import (
    Boolean,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    LargeBinary,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


# ── User preferences ──────────────────────────────────────────────────────────

class UserPreference(Base):
    __tablename__ = "user_preferences"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    key: Mapped[str] = mapped_column(Text, unique=True, nullable=False)
    value: Mapped[str | None] = mapped_column(Text)  # JSON blob
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=func.now(), onupdate=func.now()
    )


# ── Emails ────────────────────────────────────────────────────────────────────

class Email(Base):
    __tablename__ = "emails"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    gmail_id: Mapped[str] = mapped_column(Text, unique=True, nullable=False)
    thread_id: Mapped[str | None] = mapped_column(Text)
    sender: Mapped[str | None] = mapped_column(Text)
    subject: Mapped[str | None] = mapped_column(Text)
    snippet: Mapped[str | None] = mapped_column(Text)
    body: Mapped[str | None] = mapped_column(Text)
    category: Mapped[str | None] = mapped_column(Text)  # recruiter/interview/offer/newsletter/spam
    received_at: Mapped[datetime | None] = mapped_column(DateTime)
    handled: Mapped[bool] = mapped_column(Boolean, default=False)
    suggested_reply: Mapped[str | None] = mapped_column(Text)


# ── Calendar events ───────────────────────────────────────────────────────────

class CalendarEvent(Base):
    __tablename__ = "calendar_events"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    gcal_id: Mapped[str] = mapped_column(Text, unique=True, nullable=False)
    title: Mapped[str | None] = mapped_column(Text)
    start_time: Mapped[datetime | None] = mapped_column(DateTime)
    end_time: Mapped[datetime | None] = mapped_column(DateTime)
    source: Mapped[str | None] = mapped_column(Text)  # manual / email_detected
    related_email_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("emails.id")
    )
    prep_notes: Mapped[str | None] = mapped_column(Text)


# ── Companies ────────────────────────────────────────────────────────────────

class Company(Base):
    __tablename__ = "companies"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(Text, unique=True, nullable=False)
    overview: Mapped[str | None] = mapped_column(Text)
    problem_solved: Mapped[str | None] = mapped_column(Text)
    product: Mapped[str | None] = mapped_column(Text)
    yc_batch: Mapped[str | None] = mapped_column(Text)
    funding: Mapped[str | None] = mapped_column(Text)
    team_size: Mapped[str | None] = mapped_column(Text)
    hiring_status: Mapped[str | None] = mapped_column(Text)
    eng_culture: Mapped[str | None] = mapped_column(Text)
    tech_stack: Mapped[str | None] = mapped_column(Text)
    open_source_projects: Mapped[str | None] = mapped_column(Text)  # JSON list
    eng_blog_url: Mapped[str | None] = mapped_column(Text)
    recent_announcements: Mapped[str | None] = mapped_column(Text)
    founders: Mapped[str | None] = mapped_column(Text)  # JSON list
    careers_url: Mapped[str | None] = mapped_column(Text)
    linkedin_url: Mapped[str | None] = mapped_column(Text)
    twitter_url: Mapped[str | None] = mapped_column(Text)
    website_url: Mapped[str | None] = mapped_column(Text)
    fit_reasoning: Mapped[str | None] = mapped_column(Text)
    resume_fit_score: Mapped[float | None] = mapped_column(Float)
    recommendation: Mapped[str | None] = mapped_column(Text)
    researched_at: Mapped[datetime | None] = mapped_column(DateTime)


# ── Job listings ─────────────────────────────────────────────────────────────

class JobListing(Base):
    __tablename__ = "job_listings"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    title: Mapped[str | None] = mapped_column(Text)
    company: Mapped[str | None] = mapped_column(Text)
    url: Mapped[str] = mapped_column(Text, unique=True, nullable=False)
    source: Mapped[str | None] = mapped_column(Text)  # linkedin/yc/unstop/etc
    tags: Mapped[str | None] = mapped_column(Text)  # JSON list
    relevance_score: Mapped[float | None] = mapped_column(Float)
    discovered_at: Mapped[datetime] = mapped_column(DateTime, default=func.now())
    status: Mapped[str] = mapped_column(Text, default="new")  # new/applied/ignored


# ── Papers ───────────────────────────────────────────────────────────────────

class Paper(Base):
    __tablename__ = "papers"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    arxiv_id: Mapped[str] = mapped_column(Text, unique=True, nullable=False)
    title: Mapped[str | None] = mapped_column(Text)
    summary: Mapped[str | None] = mapped_column(Text)
    why_it_matters: Mapped[str | None] = mapped_column(Text)
    difficulty: Mapped[str | None] = mapped_column(Text)
    relevance_score: Mapped[float | None] = mapped_column(Float)
    recommendation: Mapped[str | None] = mapped_column(Text)  # read/skip
    discovered_at: Mapped[datetime] = mapped_column(DateTime, default=func.now())


# ── News items ───────────────────────────────────────────────────────────────

class NewsItem(Base):
    __tablename__ = "news_items"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    source: Mapped[str | None] = mapped_column(Text)
    title: Mapped[str | None] = mapped_column(Text)
    url: Mapped[str] = mapped_column(Text, unique=True, nullable=False)
    summary: Mapped[str | None] = mapped_column(Text)
    published_at: Mapped[datetime | None] = mapped_column(DateTime)
    surfaced_at: Mapped[datetime] = mapped_column(DateTime, default=func.now())


# ── X posts ──────────────────────────────────────────────────────────────────

class XPost(Base):
    __tablename__ = "x_posts"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    post_url: Mapped[str] = mapped_column(Text, unique=True, nullable=False)
    author_handle: Mapped[str | None] = mapped_column(Text)
    author_name: Mapped[str | None] = mapped_column(Text)
    content_snippet: Mapped[str | None] = mapped_column(Text)
    engagement_score: Mapped[int | None] = mapped_column(Integer)
    topic_tags: Mapped[str | None] = mapped_column(Text)  # JSON list
    why_interesting: Mapped[str | None] = mapped_column(Text)
    posted_at: Mapped[datetime | None] = mapped_column(DateTime)
    surfaced_at: Mapped[datetime] = mapped_column(DateTime, default=func.now())


# ── Events (Unstop / competitions) ───────────────────────────────────────────

class Event(Base):
    __tablename__ = "events"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    title: Mapped[str | None] = mapped_column(Text)
    type: Mapped[str | None] = mapped_column(Text)  # hackathon/competition/conference
    url: Mapped[str] = mapped_column(Text, unique=True, nullable=False)
    deadline: Mapped[datetime | None] = mapped_column(DateTime)
    relevance_score: Mapped[float | None] = mapped_column(Float)
    discovered_at: Mapped[datetime] = mapped_column(DateTime, default=func.now())


# ── Applications ──────────────────────────────────────────────────────────────

class ResumeVersion(Base):
    __tablename__ = "resume_versions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    filepath: Mapped[str | None] = mapped_column(Text)
    label: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=func.now())


class Application(Base):
    __tablename__ = "applications"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    company_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("companies.id")
    )
    role_title: Mapped[str | None] = mapped_column(Text)
    status: Mapped[str | None] = mapped_column(Text)  # applied/interviewing/offer/rejected
    applied_at: Mapped[datetime | None] = mapped_column(DateTime)
    resume_version_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("resume_versions.id")
    )
    notes: Mapped[str | None] = mapped_column(Text)


# ── Conversation memory ───────────────────────────────────────────────────────

class Conversation(Base):
    __tablename__ = "conversations"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    session_id: Mapped[str] = mapped_column(Text, nullable=False)
    role: Mapped[str] = mapped_column(Text, nullable=False)  # user/assistant/tool
    content: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=func.now())


# ── Semantic memory ───────────────────────────────────────────────────────────

class MemoryEntry(Base):
    __tablename__ = "memory_entries"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    kind: Mapped[str | None] = mapped_column(Text)  # paper/company/note/preference
    content: Mapped[str | None] = mapped_column(Text)
    embedding: Mapped[bytes | None] = mapped_column(LargeBinary)
    source_ref: Mapped[str | None] = mapped_column(Text)  # e.g. 'companies:14'
    created_at: Mapped[datetime] = mapped_column(DateTime, default=func.now())


# ── Scheduler state ───────────────────────────────────────────────────────────

class SchedulerState(Base):
    __tablename__ = "scheduler_state"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    job_name: Mapped[str] = mapped_column(Text, unique=True, nullable=False)
    last_run_at: Mapped[datetime | None] = mapped_column(DateTime)
