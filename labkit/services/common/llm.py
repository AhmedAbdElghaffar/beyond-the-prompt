"""[PROTO] Provider-neutral LLM interface shared by all lab services.

- `LLM` protocol: one method, `chat(messages, tools=None, **opts) -> LLMReply`.
- `OpenAICompatLLM`: talks to any OpenAI-compatible endpoint (the lab gateway on :4000, Ollama's /v1,
  the Hermes API server, or a hosted provider's compatible endpoint). [VERIFY] field names per server.
- `FakeLLM`: deterministic scripted replies so every test runs offline.
"""
from __future__ import annotations

import json
import os
from dataclasses import dataclass, field
from typing import Any, Protocol

import httpx


@dataclass
class ToolCall:
    id: str
    name: str
    arguments: dict[str, Any]


@dataclass
class LLMReply:
    content: str | None
    tool_calls: list[ToolCall] = field(default_factory=list)
    usage: dict[str, int] = field(default_factory=dict)
    model: str = ""


class LLM(Protocol):
    def chat(self, messages: list[dict], tools: list[dict] | None = None, **opts: Any) -> LLMReply: ...


class OpenAICompatLLM:
    """Minimal client for POST {base_url}/chat/completions (non-streaming)."""

    def __init__(self, base_url: str | None = None, api_key: str | None = None,
                 model: str | None = None, timeout: float = 60.0):
        self.base_url = (base_url or os.environ.get("NW_LLM_BASE_URL", "http://localhost:4000/v1")).rstrip("/")
        self.api_key = api_key or os.environ.get("NW_LLM_API_KEY", "dev-key")
        self.model = model or os.environ.get("NW_LLM_MODEL", "nw-default")
        self.client = httpx.Client(timeout=timeout)

    def chat(self, messages: list[dict], tools: list[dict] | None = None, **opts: Any) -> LLMReply:
        body: dict[str, Any] = {"model": opts.pop("model", self.model), "messages": messages, **opts}
        if tools:
            body["tools"] = tools
        r = self.client.post(f"{self.base_url}/chat/completions", json=body,
                             headers={"Authorization": f"Bearer {self.api_key}"})
        r.raise_for_status()
        data = r.json()
        msg = data["choices"][0]["message"]
        calls = [ToolCall(id=c["id"], name=c["function"]["name"],
                          arguments=json.loads(c["function"].get("arguments") or "{}"))
                 for c in (msg.get("tool_calls") or [])]
        return LLMReply(content=msg.get("content"), tool_calls=calls,
                        usage=data.get("usage", {}), model=data.get("model", body["model"]))


class FakeLLM:
    """Returns scripted replies in order; records every request for assertions in tests."""

    def __init__(self, script: list[LLMReply]):
        self.script = list(script)
        self.requests: list[dict] = []

    def chat(self, messages: list[dict], tools: list[dict] | None = None, **opts: Any) -> LLMReply:
        self.requests.append({"messages": [dict(m) for m in messages], "tools": tools, "opts": opts})
        if not self.script:
            return LLMReply(content="(fake) no more scripted replies")
        return self.script.pop(0)
