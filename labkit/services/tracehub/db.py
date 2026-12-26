"""[PROTO] Data access for tracehub. Every query takes the caller's allowed projects and filters
IN THE SQL, so a bug in the caller cannot widen access. Parameterized queries only."""
from __future__ import annotations

import json
import os
import sqlite3
from pathlib import Path

LABKIT = Path(__file__).resolve().parents[2]
DEFAULT_DB = LABKIT / "data" / "northwind.db"
DEFAULT_USERS = LABKIT / "data" / "users.json"


def db_path() -> Path:
    return Path(os.environ.get("NW_DB", DEFAULT_DB))


def users_path() -> Path:
    return Path(os.environ.get("NW_USERS", DEFAULT_USERS))


def connect() -> sqlite3.Connection:
    con = sqlite3.connect(db_path())
    con.row_factory = sqlite3.Row
    return con


def load_users() -> dict:
    return json.loads(users_path().read_text(encoding="utf-8"))


def _in(projects: list[str]) -> tuple[str, list[str]]:
    """SQL fragment 'IN (?,?)' for the allowed projects. Empty list matches nothing."""
    if not projects:
        return "IN (NULL)", []
    return "IN (" + ",".join("?" * len(projects)) + ")", list(projects)


def list_requirements(con, allowed: list[str], project=None, q=None, status=None, asil=None, limit=100):
    frag, args = _in(allowed)
    sql = f"SELECT * FROM requirements WHERE project {frag}"
    if project:
        sql += " AND project = ?"; args.append(project)
    if q:
        sql += " AND (title LIKE ? OR text LIKE ? OR id LIKE ?)"; args += [f"%{q}%"] * 3
    if status:
        sql += " AND status = ?"; args.append(status)
    if asil:
        sql += " AND asil = ?"; args.append(asil)
    sql += " ORDER BY id LIMIT ?"; args.append(limit)
    return [dict(r) for r in con.execute(sql, args)]


def get_requirement(con, allowed: list[str], req_id: str):
    frag, args = _in(allowed)
    row = con.execute(f"SELECT * FROM requirements WHERE id = ? AND project {frag}", [req_id, *args]).fetchone()
    return dict(row) if row else None


def list_tests(con, allowed: list[str], req_id=None, project=None):
    frag, args = _in(allowed)
    if req_id:
        sql = (f"SELECT t.*, l.req_id FROM test_cases t JOIN trace_links l ON l.test_id = t.id "
               f"WHERE l.req_id = ? AND t.project {frag} ORDER BY t.id")
        return [dict(r) for r in con.execute(sql, [req_id, *args])]
    sql = f"SELECT * FROM test_cases WHERE project {frag}"
    if project:
        sql += " AND project = ?"; args.append(project)
    return [dict(r) for r in con.execute(sql + " ORDER BY id", args)]


def coverage(con, project: str) -> dict:
    """Covered = has at least one link to an EXISTING test. Failing = a linked test last failed.
    Dangling links (to deleted requirements) do not count as coverage of anything."""
    reqs = [r["id"] for r in con.execute("SELECT id FROM requirements WHERE project = ? ORDER BY id", [project])]
    covered = {r["req_id"] for r in con.execute(
        "SELECT DISTINCT l.req_id FROM trace_links l JOIN test_cases t ON t.id = l.test_id "
        "JOIN requirements r ON r.id = l.req_id WHERE r.project = ?", [project])}
    failing = sorted({r["req_id"] for r in con.execute(
        "SELECT DISTINCT l.req_id FROM trace_links l JOIN test_cases t ON t.id = l.test_id "
        "JOIN requirements r ON r.id = l.req_id WHERE r.project = ? AND t.last_result = 'fail'", [project])})
    return {"project": project, "total": len(reqs), "covered": len(covered),
            "uncovered": [r for r in reqs if r not in covered], "failing": failing}


def list_issues(con, allowed: list[str], project=None, status=None):
    frag, args = _in(allowed)
    sql = f"SELECT * FROM issues WHERE project {frag}"
    if project:
        sql += " AND project = ?"; args.append(project)
    if status:
        sql += " AND status = ?"; args.append(status)
    rows = []
    for r in con.execute(sql + " ORDER BY id", args):
        d = dict(r)
        # Linked requirements of OTHER projects are hidden: an issue must not leak foreign IDs.
        d["linked_reqs"] = [x for x in json.loads(d["linked_reqs"]) if x.split("-SWR-")[0] in allowed]
        rows.append(d)
    return rows


def insert_test_draft(con, req: dict, content: str, user: str) -> int:
    cur = con.execute("INSERT INTO test_drafts(req_id, project, content, status, created_by) "
                      "VALUES (?, ?, ?, 'needs_review', ?)", [req["id"], req["project"], content, user])
    con.commit()
    return cur.lastrowid
