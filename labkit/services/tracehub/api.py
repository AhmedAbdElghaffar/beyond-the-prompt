"""[PROTO] tracehub API: requirements, tests, trace coverage and issues of Northwind Mobility (fictional).

Run:   uvicorn services.tracehub.api:app --port 8000        (from the LabKit folder)
Docs:  http://localhost:8000/docs
Identity (labs 03-07): header X-User mapped to allowed projects in data/users.json.
[PROD-NOTE] Lab 08 replaces X-User with a verified token (OIDC/JWT) checked at the proxy and here.
"""
from __future__ import annotations

import logging
import sqlite3
from typing import Annotated, Iterator, Literal

from fastapi import Depends, FastAPI, Header, HTTPException, Query
from pydantic import BaseModel, Field

from . import db

log = logging.getLogger("tracehub.audit")
app = FastAPI(title="tracehub", version="0.3.0",
              description="Requirements and traceability API for the fictional Northwind Mobility labs.")


# ---------- contracts (the API surface; separate from DB rows) ----------
class Requirement(BaseModel):
    id: str
    project: str
    title: str
    text: str
    asil: Literal["QM", "A", "B", "C", "D"]
    status: str
    source: str
    version: int


class TestCase(BaseModel):
    id: str
    project: str
    title: str
    type: str
    steps: str
    expected: str
    last_result: Literal["pass", "fail", "not_run"]
    req_id: str | None = None


class RequirementDetail(Requirement):
    tests: list[TestCase]


class Coverage(BaseModel):
    project: str
    total: int
    covered: int
    uncovered: list[str]
    failing: list[str]


class Issue(BaseModel):
    id: str
    project: str
    type: str
    title: str
    description: str
    status: str
    linked_reqs: list[str]


class TestDraftIn(BaseModel):
    req_id: str = Field(pattern=r"^PRJ-[A-Z]-SWR-\d{3}$")
    content: str = Field(min_length=10, max_length=20_000)


class TestDraftOut(BaseModel):
    id: int
    req_id: str
    status: Literal["needs_review"]


# ---------- dependencies ----------
class Caller(BaseModel):
    user: str
    projects: list[str]
    role: str


def get_conn() -> Iterator[sqlite3.Connection]:
    con = db.connect()
    try:
        yield con
    finally:
        con.close()


def get_caller(x_user: Annotated[str | None, Header()] = None) -> Caller:
    users = db.load_users()
    if not x_user or x_user not in users:
        raise HTTPException(status_code=401, detail="unknown or missing X-User")
    u = users[x_user]
    return Caller(user=x_user, projects=u["projects"], role=u["role"])


Conn = Annotated[sqlite3.Connection, Depends(get_conn)]
Who = Annotated[Caller, Depends(get_caller)]


def require_project(caller: Caller, project: str | None) -> None:
    if project and project not in caller.projects:
        log.warning("denied user=%s project=%s", caller.user, project)
        raise HTTPException(status_code=403, detail=f"no access to {project}")


# ---------- routes ----------
@app.get("/healthz")
def healthz() -> dict:
    return {"status": "ok"}


@app.get("/v1/requirements", response_model=list[Requirement])
def list_requirements(con: Conn, caller: Who, project: str | None = None, q: str | None = None,
                      status: str | None = None, asil: str | None = None,
                      limit: Annotated[int, Query(ge=1, le=500)] = 100):
    require_project(caller, project)
    return db.list_requirements(con, caller.projects, project, q, status, asil, limit)


@app.get("/v1/requirements/{req_id}", response_model=RequirementDetail)
def get_requirement(req_id: str, con: Conn, caller: Who):
    req = db.get_requirement(con, caller.projects, req_id)
    if req is None:  # 404 also for "exists but not yours": do not reveal existence
        raise HTTPException(status_code=404, detail="requirement not found")
    return {**req, "tests": db.list_tests(con, caller.projects, req_id=req_id)}


@app.get("/v1/tests", response_model=list[TestCase])
def list_tests(con: Conn, caller: Who, req_id: str | None = None, project: str | None = None):
    require_project(caller, project)
    return db.list_tests(con, caller.projects, req_id=req_id, project=project)


@app.get("/v1/coverage", response_model=Coverage)
def get_coverage(con: Conn, caller: Who, project: str):
    require_project(caller, project)
    return db.coverage(con, project)


@app.get("/v1/issues", response_model=list[Issue])
def list_issues(con: Conn, caller: Who, project: str | None = None, status: str | None = None):
    require_project(caller, project)
    return db.list_issues(con, caller.projects, project, status)


@app.post("/v1/test-drafts", response_model=TestDraftOut, status_code=201)
def create_test_draft(body: TestDraftIn, con: Conn, caller: Who):
    req = db.get_requirement(con, caller.projects, body.req_id)
    if req is None:
        raise HTTPException(status_code=404, detail="requirement not found")
    draft_id = db.insert_test_draft(con, req, body.content, caller.user)
    log.info("test_draft id=%s req=%s user=%s", draft_id, body.req_id, caller.user)  # audit trail
    return {"id": draft_id, "req_id": body.req_id, "status": "needs_review"}
