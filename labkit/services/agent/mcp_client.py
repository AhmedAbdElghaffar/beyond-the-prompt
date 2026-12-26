"""[PROTO] Use the northwind-mcp server's tools from the own agent (the agent becomes an MCP host).

    python -m services.agent.mcp_client "Which PRJ-A requirements have no test?"

Starts the MCP server over stdio as a subprocess, lists its tools, converts them to the loop's Tool
objects, and runs the agent. The loop itself is synchronous, so each tool call is bridged into the
async MCP session with a small helper.

[VERIFY 2026-12] The client API differs between SDK major versions. This uses the v1-style
`stdio_client` + `ClientSession`, which v2 still ships in `mcp.client.stdio` / `mcp.client.session`;
check the SDK's migration guide if imports fail.
"""
from __future__ import annotations

import asyncio
import json
import os
import sys
import threading

from services.agent.loop import Tool, run_agent
from services.common.llm import OpenAICompatLLM

WRITE_TOOLS = {"save_test_draft"}


class _AsyncBridge:
    """Runs an event loop in a background thread so sync code can await MCP calls."""

    def __init__(self) -> None:
        self.loop = asyncio.new_event_loop()
        threading.Thread(target=self.loop.run_forever, daemon=True).start()

    def run(self, coro):
        return asyncio.run_coroutine_threadsafe(coro, self.loop).result(timeout=60)


async def _open_session(user: str):
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client

    params = StdioServerParameters(command=sys.executable, args=["-m", "services.mcp_server.server"],
                                   env={**os.environ, "NW_USER": user})
    stdio_cm = stdio_client(params)
    read, write = await stdio_cm.__aenter__()
    session_cm = ClientSession(read, write)
    session = await session_cm.__aenter__()
    await session.initialize()
    return session, (session_cm, stdio_cm)


def mcp_tools(bridge: _AsyncBridge, session) -> list[Tool]:
    listed = bridge.run(session.list_tools())
    tools = []
    for t in listed.tools:
        def call(_name=t.name, **args):
            if _name in WRITE_TOOLS:      # the loop only reaches here after the human confirmed
                args["confirmed"] = True
            res = bridge.run(session.call_tool(_name, args))
            parts = [getattr(c, "text", "") for c in res.content]
            structured = getattr(res, "structured_content", None) or getattr(res, "structuredContent", None)
            return "\n".join(parts) if any(parts) else json.dumps(structured or {})
        schema = getattr(t, "input_schema", None) or getattr(t, "inputSchema", None)  # v2 / v1 names
        tools.append(Tool(t.name, t.description or "", schema or {"type": "object"}, call,
                          writes=t.name in WRITE_TOOLS))
    return tools


def main() -> None:
    question = " ".join(sys.argv[1:]) or "Which PRJ-A requirements have no test?"
    user = os.environ.get("NW_USER", "alice")
    bridge = _AsyncBridge()
    session, _cms = bridge.run(_open_session(user))
    result = run_agent(OpenAICompatLLM(), mcp_tools(bridge, session), question,
                       confirm=lambda name, args: input(f"Allow {name}({args})? [y/N] ").lower() == "y")
    print(result.answer)
    print(json.dumps(result.trace, indent=2)[:3000], file=sys.stderr)


if __name__ == "__main__":
    main()
