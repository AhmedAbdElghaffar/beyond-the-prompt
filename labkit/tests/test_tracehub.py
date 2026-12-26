"""Offline tests for the tracehub reference solution (Lab 03). Runs on a temporary copy of the DB."""
import runpy
import shutil
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

LABKIT = Path(__file__).resolve().parents[1]


@pytest.fixture()
def client(tmp_path, monkeypatch):
    db = LABKIT / "data" / "northwind.db"
    if not db.exists():
        runpy.run_path(str(LABKIT / "data" / "generate.py"), run_name="__main__")
    shutil.copy(db, tmp_path / "northwind.db")
    monkeypatch.setenv("NW_DB", str(tmp_path / "northwind.db"))
    from services.tracehub.api import app
    return TestClient(app)


A = {"X-User": "alice"}   # PRJ-A only
B = {"X-User": "bob"}     # PRJ-B only
C = {"X-User": "carol"}   # admin, both


def test_health(client):
    assert client.get("/healthz").json() == {"status": "ok"}


def test_unknown_user_rejected(client):
    assert client.get("/v1/requirements").status_code == 401
    assert client.get("/v1/requirements", headers={"X-User": "mallory"}).status_code == 401


def test_list_is_filtered_by_project(client):
    rows = client.get("/v1/requirements", headers=A).json()
    assert rows and all(r["project"] == "PRJ-A" for r in rows)
    both = client.get("/v1/requirements", headers=C, params={"limit": 500}).json()
    assert {r["project"] for r in both} == {"PRJ-A", "PRJ-B"}


def test_foreign_project_forbidden_and_hidden(client):
    assert client.get("/v1/requirements", headers=A, params={"project": "PRJ-B"}).status_code == 403
    assert client.get("/v1/requirements/PRJ-B-SWR-001", headers=A).status_code == 404
    assert client.get("/v1/requirements/PRJ-B-SWR-001", headers=B).status_code == 200


def test_search(client):
    rows = client.get("/v1/requirements", headers=A, params={"q": "insulation"}).json()
    assert rows and all("nsulation" in r["title"] + r["text"] for r in rows)


def test_requirement_detail_has_tests(client):
    d = client.get("/v1/requirements/PRJ-A-SWR-001", headers=A).json()
    assert d["id"] == "PRJ-A-SWR-001" and isinstance(d["tests"], list) and d["tests"]


def test_coverage_finds_planted_defects(client):
    a = client.get("/v1/coverage", headers=A, params={"project": "PRJ-A"}).json()
    b = client.get("/v1/coverage", headers=B, params={"project": "PRJ-B"}).json()
    assert len(a["uncovered"]) + len(b["uncovered"]) == 4           # 4 untested requirements
    assert "PRJ-A-SWR-099" not in a["uncovered"]                     # dangling link ignored
    assert a["covered"] + len(a["uncovered"]) == a["total"] == 30
    assert b["failing"] == ["PRJ-B-SWR-003"]                         # failing ASIL C test
    assert client.get("/v1/coverage", headers=A, params={"project": "PRJ-B"}).status_code == 403


def test_issue_cross_project_reference_is_hidden(client):
    issues = client.get("/v1/issues", headers=A).json()
    assert all(r["project"] == "PRJ-A" for r in issues)
    assert all(not x.startswith("PRJ-B") for r in issues for x in r["linked_reqs"])


def test_test_draft_created_and_scoped(client):
    body = {"req_id": "PRJ-A-SWR-006", "content": "TEST(Contactor, DRAFT) { /* needs review */ }"}
    r = client.post("/v1/test-drafts", headers=A, json=body)
    assert r.status_code == 201 and r.json()["status"] == "needs_review"
    assert client.post("/v1/test-drafts", headers=B, json=body).status_code == 404
    bad = client.post("/v1/test-drafts", headers=A, json={"req_id": "X", "content": "short"})
    assert bad.status_code == 422
