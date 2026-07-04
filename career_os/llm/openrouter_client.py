"""OpenRouter free-tier client — waterfall through multiple free models."""

from __future__ import annotations

import json

import litellm
from loguru import logger

from career_os.config import get_settings
from career_os.llm.client import LLMResponse


class AllProvidersExhaustedError(RuntimeError):
    """Raised when every free model in the chain fails."""


class OpenRouterFreeClient:
    # Free models currently live on OpenRouter (verified July 2026).
    # Ordered by capability: larger/better models first, smaller as fallbacks.
    MODEL_CHAIN = [
        "openrouter/nvidia/nemotron-3-ultra-550b-a55b:free",
        "openrouter/nvidia/nemotron-3-super-120b-a12b:free",
        "openrouter/openai/gpt-oss-120b:free",
        "openrouter/nousresearch/hermes-3-llama-3.1-405b:free",
        "openrouter/qwen/qwen3-coder:free",
        "openrouter/meta-llama/llama-3.3-70b-instruct:free",
        "openrouter/openai/gpt-oss-20b:free",
    ]

    def __init__(self) -> None:
        settings = get_settings()
        if not settings.OPENROUTER_API_KEY:
            raise ValueError(
                "OPENROUTER_API_KEY is not set. "
                "Get a free key at https://openrouter.ai and add it to .env."
            )
        self._api_key = settings.OPENROUTER_API_KEY

    async def call(
        self,
        messages: list[dict],
        tools: list[dict] | None = None,
        tool_choice: str | None = None,
    ) -> LLMResponse:
        last_exc: Exception | None = None
        for model in self.MODEL_CHAIN:
            try:
                logger.debug(f"[OpenRouter] trying {model} | {len(messages)} messages")
                kwargs: dict = dict(
                    model=model,
                    messages=messages,
                    api_key=self._api_key,
                )
                if tools:
                    kwargs["tools"] = tools
                if tool_choice:
                    kwargs["tool_choice"] = tool_choice

                resp = await litellm.acompletion(**kwargs)
                choice = resp.choices[0].message
                tool_calls = []
                if choice.tool_calls:
                    for tc in choice.tool_calls:
                        tool_calls.append(
                            {
                                "id": tc.id,
                                "name": tc.function.name,
                                "arguments": json.loads(tc.function.arguments or "{}"),
                            }
                        )
                return LLMResponse(
                    content=choice.content,
                    tool_calls=tool_calls,
                    model=resp.model,
                    usage=dict(resp.usage) if resp.usage else {},
                )
            except Exception as exc:
                logger.warning(f"[OpenRouter] {model} failed: {exc}")
                last_exc = exc
                continue

        raise AllProvidersExhaustedError(
            f"All free models exhausted. Last error: {last_exc}"
        )
