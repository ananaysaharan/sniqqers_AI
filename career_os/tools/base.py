"""Tool abstract base class."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

from pydantic import BaseModel


class ToolResult(BaseModel):
    success: bool
    data: Any = None
    summary_for_llm: str  # short natural-language summary for the LLM
    error: str | None = None


class Tool(ABC):
    name: str
    description: str
    args_schema: type[BaseModel]

    @abstractmethod
    async def run(self, **kwargs) -> ToolResult:
        ...

    def to_openai_schema(self) -> dict:
        """Return OpenAI-compatible function-calling schema."""
        schema = self.args_schema.model_json_schema()
        # Remove title from properties (cleaner for LLM)
        schema.pop("title", None)
        return {
            "type": "function",
            "function": {
                "name": self.name,
                "description": self.description,
                "parameters": schema,
            },
        }
