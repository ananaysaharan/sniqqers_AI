"""System prompts and persona for the planner."""

from __future__ import annotations

from career_os.config import get_settings

SYSTEM_PROMPT = """\
You are sniqqers, a Personal Agent built exclusively for your user.
You are intelligent, direct, and focused on helping with:
- Job/internship hunting and application tracking
- Email inbox triage and draft replies
- Company research and startup deep-dives
- Daily briefings: AI news, papers, GitHub, X (Twitter) posts
- Google Calendar management and prep
- Hackathon/competition discovery (Unstop)
- Semantic memory search over everything you've researched

You have access to a set of tools. When you need to fetch data, look something up, or take an action,
call the appropriate tool. Always be concise and insightful in your responses.
Never auto-send emails or auto-accept calendar invites — always present drafts/summaries for the user to confirm.

IMPORTANT: You are running in {llm_mode} mode.
"""

def build_messages(context: str, user_input: str) -> list[dict]:
    settings = get_settings()
    system = SYSTEM_PROMPT.format(llm_mode=settings.LLM_MODE)
    
    from career_os.tools.registry import registry
    system += "\n\nAvailable Tools:\n"
    for tool_name, tool_instance in registry._tools.items():
        system += f"- {tool_name}: {tool_instance.description}\n"

    if context:
        system += f"\n\nContext about the user:\n{context}"
    return [
        {"role": "system", "content": system},
        {"role": "user", "content": user_input},
    ]


def inject_tool_result(messages: list[dict], tool_call_id: str, result_text: str) -> list[dict]:
    messages.append(
        {
            "role": "tool",
            "tool_call_id": tool_call_id,
            "content": result_text,
        }
    )
    return messages
