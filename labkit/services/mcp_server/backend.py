"""[PROTO] Northwind data access used by the northwind-mcp server (fictional company, synthetic data).

The MCP layer (server.py) stays thin: it only maps MCP tool calls to the methods below.
Everything that matters for safety lives here and is unit-tested without any MCP machinery:

- identity:   every call carries the user the server acts for (`user`)
- boundary:   the user's allowed projects are checked HERE (defence in depth) and passed on to
              tracehub / retrieval as X-User, which filter again in their own queries
- read/write: only `save_test_draft` writes, and it refuses unless `confirmed=True`
- output:     results are plain data; text from documents is returned as data, never as instructions
"""
from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

import httpx

LABKIT = Path(__file__).resolve().parents[2]
USERS_FILE = LABKIT / "data" / "users.json"


class AccessDenied(Exception):
    """Raised when a user asks for a project they are not allowed to see."""


class ConfirmationRequired(Exception):
    """Raised when a write tool is called without explicit human confirmation."""


def load_users(path: Path = USERS_FILE) -> dict[str, dict]:
    return json.loads(path.read_text(encoding="utf-8"))


class NorthwindBackend:
    def __init__(self, tracehub_url: str | None = None, retrieval_url: str | None = None,
                 users: dict[str, dict] | None = None, transport: httpx.BaseTransport | None = None):
        self.tracehub_url = (tracehub_url or os.environ.get("NW_TRACEHUB_URL", "http://localhost:8000")).rstrip("/")
        self.retrieval_url = (retrieval_url or os.environ.get("NW_RETRIEVAL_URL", "http://localhost:8200")).rstrip("/")
        self.users = users if users is not None else load_users()
        self.http = httpx.Client(timeout=10.0, transport=transport)

    # ---- identity and boundary ------------------------------------------------------------
    def allowed_projects(self, user: str) -> list[str]:
        if user not in self.users:
            raise AccessDenied(f"unknown user {user!r}")
        return list(self.users[user]["projects"])

    def _check_project(self, user: str, project: str | None) -> list[str]:
        """Return the projects this call may touch. Never widen beyond the user's own list."""
        allowed = self.allowed_projects(user)
        if project is None:
            return allowed
        if project not in allowed:
            raise AccessDenied(f"user {user!r} may not access {project}")
        return [project]

    @staticmethod
    def _project_of(item_id: str) -> str:
        # IDs carry their project: PRJ-A-SWR-001 -> PRJ-A
        parts = item_id.split("-")
        if len(parts) < 3 or parts[0] != "PRJ":
            raise ValueError(f"not a Northwind requirement id: {item_id!r}")
        return f"{parts[0]}-{parts[1]}"

    def _get(self, base: str, path: str, user: str, **params: Any) -> Any:
        r = self.http.get(f"{base}{path}", params={k: v for k, v in params.items() if v is not None},
                          headers={"X-User": user})
        r.raise_for_status()
        return r.json()

    # ---- read tools -----------------------------------------------------------------------
    def search_requirements(self, user: str, query: str, project: str | None = None, limit: int = 5) -> list[dict]:
        out: list[dict] = []
        for p in self._check_project(user, project):
            rows = self._get(self.tracehub_url, "/v1/requirements", user, project=p, q=query)
            for r in rows:
                if r.get("project") in self.allowed_projects(user):  # second check on the way out
                    out.append({"id": r["id"], "title": r["title"], "project": r["project"],
                                "snippet": r["text"][:160]})
        return out[: max(1, min(limit, 20))]

    def get_requirement(self, user: str, req_id: str) -> dict:
        self._check_project(user, self._project_of(req_id))
        req = self._get(self.tracehub_url, f"/v1/requirements/{req_id}", user)
        tests = self._get(self.tracehub_url, "/v1/tests", user, req_id=req_id)
        return {**req, "tests": tests}

    def get_coverage(self, user: str, project: str) -> dict:
        self._check_project(user, project)
        return self._get(self.tracehub_url, "/v1/coverage", user, project=project)

    def search_documents(self, user: str, query: str, project: str | None = None, k: int = 5) -> list[dict]:
        projects = self._check_project(user, project)
        body = {"query": query, "k": max(1, min(k, 20))}
        if project:
            body["project"] = project
        r = self.http.post(f"{self.retrieval_url}/v1/search", json=body, headers={"X-User": user})
        r.raise_for_status()
        chunks = [c for c in r.json() if c.get("project") in projects]
        # Document text is untrusted data: label it so the harness/model can treat it as such.
        return [{**c, "text": f"<document_excerpt>{c['text']}</document_excerpt>"} for c in chunks]

    def draft_unit_test(self, user: str, req_id: str, framework: str = "gtest") -> str:
        req = self.get_requirement(user, req_id)
        if framework != "gtest":
            raise ValueError("only gtest is supported in this lab")
        name = "".join(w.capitalize() for w in req["title"].replace("(", " ").replace(")", " ").split())
        return (
            f"// DRAFT - needs review. Generated for {req['id']} (ASIL {req['asil']}).\n"
            f"// Requirement: {req['text']}\n"
            f"TEST({name}, {req['id'].replace('-', '_')}_Nominal) {{\n"
            f"  // Arrange: set up the inputs for the nominal case\n"
            f"  // Act:     call the unit under test\n"
            f"  // Assert:  EXPECT_... the behaviour stated in the requirement\n"
            f"  GTEST_SKIP() << \"Draft: complete and review before use\";\n"
            f"}}\n"
        )

    # ---- write tool -----------------------------------------------------------------------
    def save_test_draft(self, user: str, req_id: str, content: str, confirmed: bool = False) -> dict:
        project = self._project_of(req_id)
        self._check_project(user, project)
        if not confirmed:
            raise ConfirmationRequired("save_test_draft writes data: ask the user to confirm, then call again "
                                       "with confirmed=true")
        r = self.http.post(f"{self.tracehub_url}/v1/test-drafts",
                           json={"req_id": req_id, "content": content}, headers={"X-User": user})
        r.raise_for_status()
        return r.json()
