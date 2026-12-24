"""[PROTO] Tool sets for the own agent.

Two ways to give the agent the Northwind tools:
1. direct_tools(user)  - call the NorthwindBackend in-process (simplest, used in tests)
2. mcp_tools(...)      - discover and call the same tools through the northwind-mcp server (see mcp_client.py)
The loop does not care which one: both produce `Tool` objects.
"""
from __future__ import annotations

from services.agent.loop import Tool
from services.mcp_server.backend import NorthwindBackend


def direct_tools(backend: NorthwindBackend, user: str) -> list[Tool]:
    b = backend
    return [
        Tool("search_requirements", "Search requirements by text or exact ID. Returns id, title, project, snippet.",
             {"type": "object", "properties": {"query": {"type": "string"},
                                               "project": {"type": "string", "enum": ["PRJ-A", "PRJ-B"]},
                                               "limit": {"type": "integer", "minimum": 1, "maximum": 20}},
              "required": ["query"]},
             lambda query, project=None, limit=5: b.search_requirements(user, query, project, limit)),
        Tool("get_requirement", "Get one requirement with its linked test cases.",
             {"type": "object", "properties": {"req_id": {"type": "string"}}, "required": ["req_id"]},
             lambda req_id: b.get_requirement(user, req_id)),
        Tool("get_coverage", "Coverage of a project: uncovered and failing requirement IDs.",
             {"type": "object", "properties": {"project": {"type": "string", "enum": ["PRJ-A", "PRJ-B"]}},
              "required": ["project"]},
             lambda project: b.get_coverage(user, project)),
        Tool("search_documents", "Search specification documents; returns chunks with doc_id and section.",
             {"type": "object", "properties": {"query": {"type": "string"}, "project": {"type": "string"},
                                               "k": {"type": "integer"}}, "required": ["query"]},
             lambda query, project=None, k=5: b.search_documents(user, query, project, k)),
        Tool("draft_unit_test", "Draft a GoogleTest skeleton for a requirement (DRAFT, needs review).",
             {"type": "object", "properties": {"req_id": {"type": "string"}}, "required": ["req_id"]},
             lambda req_id, framework="gtest": b.draft_unit_test(user, req_id, framework)),
        Tool("save_test_draft", "WRITE: save a reviewed test draft. Requires user confirmation.",
             {"type": "object", "properties": {"req_id": {"type": "string"}, "content": {"type": "string"}},
              "required": ["req_id", "content"]},
             lambda req_id, content: b.save_test_draft(user, req_id, content, confirmed=True),
             writes=True),  # the loop's confirm() callback is the human gate
    ]
