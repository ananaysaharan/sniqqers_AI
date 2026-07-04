"""LLM client Protocol + factory."""

from __future__ import annotations

from typing import Any, Protocol, runtime_checkable

from pydantic import BaseModel


class LLMMessage(BaseModel):
    role: str
    content: str | None = None
    tool_call_id: str | None = None
    name: str | None = None


class LLMResponse(BaseModel):
    content: str | None = None
    tool_calls: list[dict[str, Any]] = []
    model: str | None = None
    usage: dict[str, Any] = {}


@runtime_checkable
class LLMClient(Protocol):
    async def call(
        self,
        messages: list[dict],
        tools: list[dict] | None = None,
        tool_choice: str | None = None,
    ) -> LLMResponse:
        ...


def get_llm_client() -> LLMClient:
    """Factory — returns the appropriate client based on LLM_MODE config."""
    from career_os.config import get_settings

    settings = get_settings()
    if settings.LLM_MODE == "paid":
        from career_os.llm.deepseek_client import DeepSeekClient
        return DeepSeekClient()
    else:
        from career_os.llm.openrouter_client import OpenRouterFreeClient
        return OpenRouterFreeClient()
