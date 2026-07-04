"""Dummy echo tool — used for testing the planner loop."""

from __future__ import annotations

from pydantic import BaseModel, Field

from career_os.tools.base import Tool, ToolResult


class EchoArgs(BaseModel):
    message: str = Field(..., description="The message to echo back.")


class EchoTool(Tool):
    name = "echo"
    description = "Echo a message back. Useful for testing the planner."
    args_schema = EchoArgs

    async def run(self, message: str) -> ToolResult:
        return ToolResult(
            success=True,
            data={"echo": message},
            summary_for_llm=f"Echoed: {message}",
        )


TOOL = EchoTool()
