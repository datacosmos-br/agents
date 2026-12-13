# Modifications Copyright (c) 2026 Datacosmos. All rights reserved.
# SPDX-License-Identifier: Apache-2.0
"""Lightweight connection handling for MCP servers."""

from __future__ import annotations

from abc import ABC, abstractmethod
from contextlib import AsyncExitStack
from typing import TYPE_CHECKING, Self, TypedDict, Unpack

import httpx2
from mcp import ClientSession, StdioServerParameters
from mcp.client import Transport
from mcp.client.session_group import StreamableHttpParameters
from mcp.client.sse import sse_client
from mcp.client.stdio import stdio_client
from mcp.client.streamable_http import streamable_http_client
from mcp.types import CallToolResult, ContentBlock

if TYPE_CHECKING:
    from types import TracebackType

    from anthropic.types import ToolParam


class MCPConnection(ABC):
    """Base class for MCP server connections."""

    def __init__(self) -> None:
        """Start without an active transport or session."""
        self.session: ClientSession | None = None
        self._stack: AsyncExitStack | None = None

    @abstractmethod
    async def _create_context(self, stack: AsyncExitStack) -> Transport:
        """Create the transport, entering every resource it borrows on ``stack``."""

    async def __aenter__(self) -> Self:
        """Initialize the MCP server connection.

        Returns:
            This connection with its active client session.

        """
        self._stack = AsyncExitStack()
        await self._stack.__aenter__()

        try:
            ctx = await self._create_context(self._stack)
            read, write = await self._stack.enter_async_context(ctx)

            session_ctx = ClientSession(read, write)
            self.session = await self._stack.enter_async_context(session_ctx)
            await self.session.initialize()
        except BaseException:
            await self.__aexit__(None, None, None)
            raise
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: TracebackType | None,
    ) -> None:
        """Clean up MCP server connection resources."""
        if self._stack:
            await self._stack.__aexit__(exc_type, exc_val, exc_tb)
        self.session = None
        self._stack = None

    async def list_tools(self) -> list[ToolParam]:
        """Preserve supplied descriptions, omitting the optional field when absent.

        Returns:
            Tool schemas for the evaluation client.

        Raises:
            RuntimeError: The connection has no active session.

        """
        if self.session is None:
            msg = "MCP connection must be entered before listing tools"
            raise RuntimeError(msg)
        response = await self.session.list_tools()
        tools: list[ToolParam] = []
        for tool in response.tools:
            metadata: ToolParam = {
                "name": tool.name,
                "input_schema": tool.input_schema,
            }
            if tool.description is not None:
                metadata["description"] = tool.description
            tools.append(metadata)
        return tools

    async def call_tool(
        self, tool_name: str, arguments: dict[str, object]
    ) -> list[ContentBlock]:
        """Call a tool on the MCP server with provided arguments.

        Returns:
            The tool's native MCP content blocks.

        Raises:
            RuntimeError: The connection has no active session.
            TypeError: The server did not provide a completed tool result.

        """
        if self.session is None:
            msg = "MCP connection must be entered before calling tools"
            raise RuntimeError(msg)
        result = await self.session.call_tool(tool_name, arguments=arguments)
        if not isinstance(result, CallToolResult):
            msg = f"MCP tool {tool_name!r} did not return a completed result"
            raise TypeError(msg)
        return result.content


class MCPConnectionStdio(MCPConnection):
    """MCP connection using standard input/output."""

    def __init__(
        self,
        command: str,
        args: list[str] | None = None,
        env: dict[str, str] | None = None,
    ) -> None:
        """Configure the local server command, arguments and environment."""
        super().__init__()
        self.command = command
        self.args = args or []
        self.env = env

    async def _create_context(self, stack: AsyncExitStack) -> Transport:
        del stack
        return stdio_client(
            StdioServerParameters(command=self.command, args=self.args, env=self.env)
        )


class MCPConnectionSSE(MCPConnection):
    """MCP connection using Server-Sent Events."""

    def __init__(self, url: str, headers: dict[str, str] | None = None) -> None:
        """Configure the SSE endpoint and request headers."""
        super().__init__()
        self.url = url
        self.headers = headers or {}

    async def _create_context(self, stack: AsyncExitStack) -> Transport:
        del stack
        return sse_client(url=self.url, headers=self.headers)


class MCPConnectionHTTP(MCPConnection):
    """MCP connection using Streamable HTTP."""

    def __init__(self, url: str, headers: dict[str, str] | None = None) -> None:
        """Configure the streamable HTTP endpoint and request headers."""
        super().__init__()
        self.url = url
        self.headers = headers or {}

    async def _create_context(self, stack: AsyncExitStack) -> Transport:
        # The SDK configures headers through a caller-owned client; its timeouts
        # come from the SDK's own streamable HTTP parameter defaults.
        params = StreamableHttpParameters(url=self.url, headers=self.headers)
        client = await stack.enter_async_context(
            httpx2.AsyncClient(
                headers=params.headers,
                timeout=httpx2.Timeout(params.timeout, read=params.sse_read_timeout),
            )
        )
        return streamable_http_client(params.url, http_client=client)


class _RequestOptions(TypedDict, total=False):
    headers: dict[str, str] | None


def create_connection(
    transport: str,
    command: str | None = None,
    args: list[str] | None = None,
    env: dict[str, str] | None = None,
    url: str | None = None,
    *positional_headers: dict[str, str] | None,
    **request: Unpack[_RequestOptions],
) -> MCPConnection:
    """Factory function to create the appropriate MCP connection.

    Args:
        transport: Connection type ("stdio", "sse", or "http")
        command: Command to run (stdio only)
        args: Command arguments (stdio only)
        env: Environment variables (stdio only)
        url: Server URL (sse and http only)
        *positional_headers: The optional sixth positional argument.
        **request: HTTP headers supplied by keyword (sse and http only).

    Returns:
        MCPConnection instance

    Raises:
        TypeError: Headers were repeated or an unknown option was supplied.
        ValueError: The transport is unsupported or its command or URL is absent.

    """
    if (
        len(positional_headers) > 1
        or (positional_headers and request)
        or request.keys() - {"headers"}
    ):
        msg = "Expected at most one headers argument, positional or by keyword"
        raise TypeError(msg)
    headers = positional_headers[0] if positional_headers else request.get("headers")
    transport = transport.lower()

    if transport == "stdio":
        if not command:
            msg = "Command is required for stdio transport"
            raise ValueError(msg)
        return MCPConnectionStdio(command=command, args=args, env=env)

    if transport == "sse":
        if not url:
            msg = "URL is required for sse transport"
            raise ValueError(msg)
        return MCPConnectionSSE(url=url, headers=headers)

    if transport in {"http", "streamable_http", "streamable-http"}:
        if not url:
            msg = "URL is required for http transport"
            raise ValueError(msg)
        return MCPConnectionHTTP(url=url, headers=headers)

    msg = f"Unsupported transport type: {transport}. Use 'stdio', 'sse', or 'http'"
    raise ValueError(msg)
