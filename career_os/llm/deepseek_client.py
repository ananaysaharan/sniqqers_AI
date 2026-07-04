"""DeepSeek V4 Flash client — used when LLM_MODE=paid."""

from __future__ import annotations

import litellm
from tenacity import retry, stop_after_attempt, wait_exponential
from loguru import logger

from career_os.config import get_settings
from career_os.llm.client import LLMResponse


class DeepSeekClient:
    MODEL = "deepseek/deepseek-chat"

    def __init__(self) -> None:
        settings = get_settings()
        if not settings.DEEPSEEK_API_KEY:
            raise ValueError(
                "DEEPSEEK_API_KEY is not set. "
                "Add it to .env or switch to LLM_MODE=free."
            )
        self._api_key = settings.DEEPSEEK_API_KEY

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=20),
        reraise=True,
    )
    async def call(
        self,
        messages: list[dict],
        tools: list[dict] | None = None,
        tool_choice: str | None = None,
    ) -> LLMResponse:
        kwargs: dict = dict(
            model=self.MODEL,
            messages=messages,
            api_key=self._api_key,
        )
        if tools:
            kwargs["tools"] = tools
        if tool_choice:
            kwargs["tool_choice"] = tool_choice

        logger.debug(f"[DeepSeek] calling {self.MODEL} | {len(messages)} messages")
        resp = await litellm.acompletion(**kwargs)
        choice = resp.choices[0].message
        tool_calls = []
        if choice.tool_calls:
            import json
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
