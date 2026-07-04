"""Scheduler jobs — defines what runs and when."""

from __future__ import annotations

from datetime import datetime, timezone

from loguru import logger
from sqlalchemy import select

from career_os.memory.db import get_session
from career_os.memory.models import SchedulerState


def _should_run(job_name: str, interval_hours: float) -> bool:
    """Check if a job is due based on last_run_at stored in DB."""
    with get_session() as session:
        row = session.scalar(select(SchedulerState).where(SchedulerState.job_name == job_name))
        if row is None or row.last_run_at is None:
            return True
        elapsed = (datetime.now(timezone.utc) - row.last_run_at.replace(tzinfo=timezone.utc)).total_seconds() / 3600
        return elapsed >= interval_hours


def _mark_ran(job_name: str) -> None:
    with get_session() as session:
        row = session.scalar(select(SchedulerState).where(SchedulerState.job_name == job_name))
        if row is None:
            session.add(SchedulerState(job_name=job_name, last_run_at=datetime.now(timezone.utc)))
        else:
            row.last_run_at = datetime.now(timezone.utc)


async def run_due_jobs() -> list[str]:
    """
    Called by `sniqqers cron-tick`. Checks which jobs are due and runs them.
    Returns list of job names that ran.
    """
    import asyncio
    from career_os.tools.registry import registry

    registry.auto_discover()
    ran = []

    JOB_SCHEDULE = [
        ("news_poll", 4, "fetch_news"),
        ("papers_poll", 24, "fetch_papers"),
        ("github_trending", 24, "fetch_github_trending"),
        ("unstop_scan", 24, "fetch_unstop_events"),
    ]

    for job_name, interval_h, tool_name in JOB_SCHEDULE:
        if _should_run(job_name, interval_h):
            logger.info(f"[Scheduler] Running job: {job_name}")
            try:
                await registry.execute(tool_name, {})
                _mark_ran(job_name)
                ran.append(job_name)
            except Exception as exc:
                logger.error(f"[Scheduler] Job {job_name} failed: {exc}")

    return ran
