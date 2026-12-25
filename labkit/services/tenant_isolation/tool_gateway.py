"""[EDU] Tool gateway (policy enforcement point) and retrieval guard (book chapter 11).
Deterministic code, no model calls.

The supervisor (a model) may ask for any agent, tenant or index; these classes decide.
Agent callables stand in for HTTP/MCP calls to agent deployments. A deployment serves tenants
according to its tenancy model:
- pool:   shared deployment and shared index, documents tagged by tenant (ABAC filter)
- bridge: shared deployment, per-tenant storage and index
- silo:   deployment, storage and credentials for exactly one tenant
"""
from __future__ import annotations

import time
from collections import defaultdict
from dataclasses import dataclass, field
from typing import Callable

from .scoped_token import Claims, TokenError, verify

AgentFn = Callable[[str, dict], str]
TENANCY_MODELS = ("pool", "bridge", "silo")


@dataclass
class AgentDeployment:
    name: str
    agent: str                          # agent definition, e.g. "research"; scope "agent:<agent>"
    tenancy: str                        # "pool" | "bridge" | "silo"
    tenants: tuple[str, ...]            # silo: exactly one tenant
    call: AgentFn

    def __post_init__(self) -> None:
        if self.tenancy not in TENANCY_MODELS:
            raise ValueError(f"unknown tenancy model: {self.tenancy}")
        if self.tenancy == "silo" and len(self.tenants) != 1:
            raise ValueError("a silo deployment serves exactly one tenant")


@dataclass
class ToolGateway:
    key: bytes
    deployments: dict[str, AgentDeployment]
    audience: str = "tool-gateway"
    log: list[dict] = field(default_factory=list)
    _delegations: dict[str, int] = field(default_factory=lambda: defaultdict(int))

    def _audit(self, claims: Claims | None, deployment: str, decision: str, reason: str = "") -> None:
        self.log.append({"ts": time.time(), "request_id": claims.jti if claims else None,
                         "tenant": claims.tenant if claims else None,
                         "user": claims.sub if claims else None,
                         "deployment": deployment, "decision": decision, "reason": reason})

    def invoke(self, deployment: str, task: str, context_slice: dict, token: str,
               *, now: float | None = None) -> str:
        try:
            claims = verify(token, self.key, audience=self.audience, now=now)
        except TokenError as exc:
            self._audit(None, deployment, "denied", str(exc))
            raise
        dep = self.deployments.get(deployment)
        if dep is None:
            self._audit(claims, deployment, "denied", "unknown deployment")
            raise PermissionError("unknown deployment")
        if not claims.has(f"agent:{dep.agent}"):
            self._audit(claims, deployment, "denied", "scope not granted")
            raise PermissionError(f"scope agent:{dep.agent} not granted")
        if claims.tenant not in dep.tenants:
            self._audit(claims, deployment, "denied", "deployment does not serve tenant")
            raise PermissionError("deployment does not serve this tenant")
        if self._delegations[claims.jti] >= claims.max_delegations:
            self._audit(claims, deployment, "denied", "delegation limit")
            raise PermissionError("delegation limit reached")
        self._delegations[claims.jti] += 1
        self._audit(claims, deployment, "allowed")
        # The tenant passed to the agent comes from the verified claims, never from the task text.
        return dep.call(task, {**context_slice, "tenant": claims.tenant})


@dataclass
class RetrievalGuard:
    """Per-tenant indexes plus shared collections. A query needs scope retrieval:<index>
    (shared collections need retrieval:shared). Agents may only submit drafts."""
    key: bytes
    indexes: dict[str, list[str]]       # index name -> passages
    audience: str = "retrieval"

    def search(self, query: str, index: str, token: str, *, now: float | None = None) -> list[str]:
        claims = verify(token, self.key, audience=self.audience, now=now)
        if not claims.has(f"retrieval:{index}"):
            raise PermissionError(f"index not allowed: {index}")
        words = query.lower().split()
        return [p for p in self.indexes.get(index, []) if any(w in p.lower() for w in words)]

    def submit_draft(self, text: str, token: str, queue: list[dict], *, now: float | None = None) -> None:
        """Agents append to the draft queue only; publishing needs sanitizing and owner review."""
        claims = verify(token, self.key, audience=self.audience, now=now)
        queue.append({"source_tenant": claims.tenant, "by": claims.sub, "text": text,
                      "status": "draft"})
