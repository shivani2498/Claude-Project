from __future__ import annotations

import json
import os
import sys
from abc import ABC, abstractmethod
from typing import Any

from anthropic import AsyncAnthropic
from anthropic.types import (
    CacheControlEphemeralParam,
    MessageParam,
    TextBlockParam,
    ToolParam,
    ToolResultBlockParam,
    ToolUseBlock,
)
from mcp import ClientSession, StdioServerParameters, stdio_client
import mcp.types as mcp_types

from config import settings


class BaseAgent(ABC):
    MAX_ITERATIONS = 10

    @property
    @abstractmethod
    def server_script_path(self) -> str:
        ...

    @property
    @abstractmethod
    def system_prompt(self) -> str:
        ...

    @abstractmethod
    def parse_result(self, final_text: str) -> Any:
        ...

    def _build_tools(self, mcp_tools: list[mcp_types.Tool]) -> list[ToolParam]:
        return [
            ToolParam(
                name=t.name,
                description=t.description or "",
                input_schema=t.inputSchema,
            )
            for t in mcp_tools
        ]

    def _make_system_block(self) -> list[TextBlockParam]:
        return [
            TextBlockParam(
                type="text",
                text=self.system_prompt,
                cache_control=CacheControlEphemeralParam(type="ephemeral"),
            )
        ]

    async def run(self, user_message: str) -> Any:
        client = AsyncAnthropic(api_key=settings.anthropic_api_key)

        server_params = StdioServerParameters(
            command=sys.executable,
            args=[self.server_script_path],
            env={**os.environ},
        )

        async with stdio_client(server_params) as (read, write):
            async with ClientSession(read, write) as session:
                await session.initialize()
                tools_result = await session.list_tools()
                anthropic_tools = self._build_tools(tools_result.tools)

                messages: list[MessageParam] = [
                    MessageParam(role="user", content=user_message)
                ]

                for _ in range(self.MAX_ITERATIONS):
                    response = await client.messages.create(
                        model=settings.model_name,
                        max_tokens=settings.max_tokens,
                        system=self._make_system_block(),
                        tools=anthropic_tools,
                        messages=messages,
                    )

                    assistant_content = [
                        block.model_dump() for block in response.content
                    ]
                    messages.append(
                        MessageParam(role="assistant", content=assistant_content)
                    )

                    if response.stop_reason == "end_turn":
                        final_text = next(
                            (b.text for b in response.content if hasattr(b, "text")),
                            "",
                        )
                        return self.parse_result(final_text)

                    if response.stop_reason == "tool_use":
                        tool_results: list[ToolResultBlockParam] = []
                        tool_blocks = [
                            b for b in response.content if isinstance(b, ToolUseBlock)
                        ]
                        for block in tool_blocks:
                            try:
                                call_result = await session.call_tool(
                                    block.name,
                                    dict(block.input),
                                )
                                result_text = self._extract_tool_result_text(
                                    call_result.content
                                )
                                is_error = call_result.isError
                            except Exception as exc:
                                result_text = f"Tool error: {exc}"
                                is_error = True

                            tool_results.append(
                                ToolResultBlockParam(
                                    type="tool_result",
                                    tool_use_id=block.id,
                                    content=result_text,
                                    is_error=is_error,
                                )
                            )
                        messages.append(
                            MessageParam(role="user", content=tool_results)
                        )
                    else:
                        final_text = next(
                            (b.text for b in response.content if hasattr(b, "text")),
                            "",
                        )
                        return self.parse_result(final_text)

                return self.parse_result(
                    "Analysis could not be completed within iteration limit."
                )

    @staticmethod
    def _extract_tool_result_text(content: list[mcp_types.ContentBlock]) -> str:
        parts = []
        for block in content:
            if hasattr(block, "text"):
                parts.append(block.text)
            else:
                parts.append(json.dumps(block.model_dump()))
        return "\n".join(parts) if parts else ""
