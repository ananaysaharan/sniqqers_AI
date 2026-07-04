"""Global configuration loaded from .env via pydantic-settings."""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # ── LLM ──────────────────────────────────────────────────────────────────
    LLM_MODE: Literal["free", "paid"] = "free"
    OPENROUTER_API_KEY: str | None = None
    DEEPSEEK_API_KEY: str | None = None

    # ── Google ────────────────────────────────────────────────────────────────
    GOOGLE_CREDENTIALS_FILE: Path = Path("data/tokens/google_credentials.json")

    # ── User Profile ─────────────────────────────────────────────────────────
    USER_INTERESTS: str = "AI,machine learning,startups,LLMs"
    ARXIV_CATEGORIES: str = "cs.AI,cs.LG,cs.CL"
    GITHUB_TOPICS: str = "llm,machine-learning,ai-agents"
    X_ACCOUNTS: str = "karpathy,ylecun,sama"

    # ── Database ──────────────────────────────────────────────────────────────
    DB_PATH: Path = Path("data/career_os.db")

    # ── Scheduler ─────────────────────────────────────────────────────────────
    SCHEDULER_TZ: str = "Asia/Kolkata"

    # ── Planner ───────────────────────────────────────────────────────────────
    PLANNER_MAX_STEPS: int = 8

    @field_validator("OPENROUTER_API_KEY", mode="before")
    @classmethod
    def _check_openrouter(cls, v: str | None) -> str | None:
        return v or None

    @field_validator("DEEPSEEK_API_KEY", mode="before")
    @classmethod
    def _check_deepseek(cls, v: str | None) -> str | None:
        return v or None

    # ── Convenience helpers ───────────────────────────────────────────────────
    @property
    def interests_list(self) -> list[str]:
        return [i.strip() for i in self.USER_INTERESTS.split(",") if i.strip()]

    @property
    def arxiv_categories_list(self) -> list[str]:
        return [c.strip() for c in self.ARXIV_CATEGORIES.split(",") if c.strip()]

    @property
    def github_topics_list(self) -> list[str]:
        return [t.strip() for t in self.GITHUB_TOPICS.split(",") if t.strip()]

    @property
    def x_accounts_list(self) -> list[str]:
        return [a.strip() for a in self.X_ACCOUNTS.split(",") if a.strip()]


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
