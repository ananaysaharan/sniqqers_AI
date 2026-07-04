"""Tool registry — auto-discovers and instantiates all Tool subclasses."""

from __future__ import annotations

import importlib
import pkgutil
from pathlib import Path

from loguru import logger

from career_os.tools.base import Tool, ToolResult


class ToolRegistry:
    def __init__(self) -> None:
        self._tools: dict[str, Tool] = {}

    def register(self, tool: Tool) -> None:
        self._tools[tool.name] = tool
        logger.debug(f"Registered tool: {tool.name}")

    def auto_discover(self) -> None:
        """Import all modules in career_os/tools/ — each registers its tool on import."""
        tools_pkg = Path(__file__).parent
        for _, module_name, _ in pkgutil.iter_modules([str(tools_pkg)]):
            if module_name in ("base", "registry"):
                continue
            try:
                mod = importlib.import_module(f"career_os.tools.{module_name}")
                # Each tool module should call registry.register() or expose a TOOL instance
                if hasattr(mod, "TOOL"):
                    self.register(mod.TOOL)
            except Exception as exc:
                logger.warning(f"Could not load tool module '{module_name}': {exc}")

    def tool_schemas(self) -> list[dict]:
        return [t.to_openai_schema() for t in self._tools.values()]

    async def execute(self, name: str, args: dict) -> ToolResult:
        tool = self._tools.get(name)
        if tool is None:
            return ToolResult(
                success=False,
                summary_for_llm=f"Tool '{name}' not found.",
                error=f"Unknown tool: {name}",
            )
        try:
            # Validate args against the schema
            validated = tool.args_schema(**args)
            result = await tool.run(**validated.model_dump())
            return result
        except Exception as exc:
            logger.exception(f"Tool '{name}' raised an exception")
            return ToolResult(
                success=False,
                summary_for_llm=f"Tool '{name}' failed: {exc}",
                error=str(exc),
            )

    def list_tools(self) -> list[str]:
        return list(self._tools.keys())


# Singleton registry
registry = ToolRegistry()
