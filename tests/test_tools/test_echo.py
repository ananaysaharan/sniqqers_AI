"""Tests for the echo tool."""

import asyncio
import pytest
from career_os.tools.echo_tool import EchoTool


@pytest.mark.asyncio
async def test_echo_tool():
    tool = EchoTool()
    result = await tool.run(message="hello world")
    assert result.success
    assert result.data["echo"] == "hello world"
    assert "hello world" in result.summary_for_llm


def test_echo_tool_schema():
    tool = EchoTool()
    schema = tool.to_openai_schema()
    assert schema["type"] == "function"
    assert schema["function"]["name"] == "echo"
    assert "message" in schema["function"]["parameters"]["properties"]
