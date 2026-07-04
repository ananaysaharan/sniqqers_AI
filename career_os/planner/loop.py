"""The ReAct-style planner loop."""

from __future__ import annotations

import json

from loguru import logger

from career_os.config import get_settings
from career_os.llm.client import get_llm_client, LLMResponse
from career_os.memory import store
from career_os.planner import prompts
from career_os.tools.registry import registry


async def run_planner(
    user_input: str,
    session_id: str,
    *,
    extra_context: str = "",
    stream_cb=None,  # optional async callable(str) for streaming tokens to UI
) -> str:
    """
    Execute the ReAct loop:
      1. Build messages from context + user input
      2. Call LLM → if tool calls, execute them and feed results back
      3. Repeat up to MAX_STEPS
      4. Return final text response
    """
    settings = get_settings()
    llm = get_llm_client()
    max_steps = settings.PLANNER_MAX_STEPS

    context = store.build_context(user_input, session_id)
    if extra_context:
        context = f"{extra_context}\n\n{context}"

    messages = prompts.build_messages(context, user_input)
    tool_schemas = registry.tool_schemas()

    final_response = ""

    for step in range(max_steps):
        logger.debug(f"[Planner] step {step + 1}/{max_steps}")
        response: LLMResponse = await llm.call(
            messages,
            tools=tool_schemas if tool_schemas else None,
        )

        if response.tool_calls:
            # Append assistant message with tool calls
            messages.append(
                {
                    "role": "assistant",
                    "content": response.content,
                    "tool_calls": [
                        {
                            "id": tc["id"],
                            "type": "function",
                            "function": {
                                "name": tc["name"],
                                "arguments": json.dumps(tc["arguments"]),
                            },
                        }
                        for tc in response.tool_calls
                    ],
                }
            )

            # Execute each tool call and feed results
            for tc in response.tool_calls:
                logger.info(f"[Planner] → calling tool '{tc['name']}' with {tc['arguments']}")
                result = await registry.execute(tc["name"], tc["arguments"])
                messages.append(
                    {
                        "role": "tool",
                        "tool_call_id": tc["id"],
                        "content": result.summary_for_llm,
                    }
                )
        else:
            # LLM gave a plain text response — we're done
            final_response = response.content or ""
            break
    else:
        # Hit step limit
        final_response = (
            f"I reached the maximum number of steps ({max_steps}). "
            "Here's what I found so far:\n\n"
            + (response.content or "No summary available.")
        )

    # Persist to conversation memory
    store.save_message(session_id, "user", user_input)
    store.save_message(session_id, "assistant", final_response)

    return final_response
