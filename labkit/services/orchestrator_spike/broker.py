"""[PROTO] Agent broker and hub guard (book chapter 11). Deterministic code, no model calls.

The orchestrator (a model) may ask for any agent and any namespace; these classes decide.
Agents are role *instances*: a dedicated instance serves one project, a pooled instance serves a
list of logical-isolation projects. Agent callables stand in for HTTP calls to the harness.
"""
from __future__ import annotations

import time
from collections import defaultdict
from dataclasses import dataclass, field
from typing import Callable

from .run_token import Claims, TokenError, verify

AgentFn = Callable[[str, dict], str]


@dataclass
class AgentInstance:
    name: str
    role: str
    isolation: str                      # "dedicated" | "pooled"
    projects: tuple[str, ...]           # dedicated: exactly one project
    call: AgentFn


@dataclass
class Broker:
    key: bytes
    agents: dict[str, AgentInstance]
    log: list[dict] = field(default_factory=list)
    _delegations: dict[str, int] = field(default_factory=lambda: defaultdict(int))

    def _audit(self, claims: Claims | None, agent: str, decision: str, reason: str = "") -> None:
        self.log.append({"ts": time.time(), "run_id": claims.run_id if claims else None,
                         "project": claims.project if claims else None,
                         "user": claims.user if claims else None,
                         "agent": agent, "decision": decision, "reason": reason})

    def call_agent(self, agent: str, task: str, context_slice: dict, run_token: str,
                   *, now: float | None = None) -> str:
        try:
            claims = verify(run_token, self.key, now=now)
        except TokenError as exc:
            self._audit(None, agent, "refused", str(exc))
            raise
        inst = self.agents.get(agent)
        if inst is None:
            self._audit(claims, agent, "refused", "unknown agent")
            raise PermissionError("unknown agent")
        if inst.role not in claims.allowed_roles:
            self._audit(claims, agent, "refused", "role not allowed for project")
            raise PermissionError("role not allowed for this project")
        if claims.project not in inst.projects:
            self._audit(claims, agent, "refused", "instance does not serve project")
            raise PermissionError("agent instance does not serve this project")
        if self._delegations[claims.run_id] >= claims.max_delegations:
            self._audit(claims, agent, "refused", "delegation limit")
            raise PermissionError("delegation limit reached")
        self._delegations[claims.run_id] += 1
        self._audit(claims, agent, "allowed")
        # The project passed to the agent comes from the verified claims, never from the task text.
        return inst.call(task, {**context_slice, "project": claims.project})


@dataclass
class HubGuard:
    key: bytes
    documents: dict[str, list[str]]     # namespace -> passages

    def search(self, query: str, namespace: str, run_token: str, *, now: float | None = None) -> list[str]:
        claims = verify(run_token, self.key, now=now)
        if namespace not in claims.hub_namespaces:
            raise PermissionError(f"namespace not allowed: {namespace}")
        words = query.lower().split()
        return [p for p in self.documents.get(namespace, []) if any(w in p.lower() for w in words)]

    def propose(self, candidate: str, run_token: str, queue: list[dict]) -> None:
        """Agents may only append to the review queue; they never write shared or project knowledge."""
        claims = verify(run_token, self.key)
        queue.append({"origin_project": claims.project, "by": claims.user, "text": candidate,
                      "status": "proposed"})
