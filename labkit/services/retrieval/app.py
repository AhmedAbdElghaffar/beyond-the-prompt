"""[PROTO] Retrieval service on :8200.   uvicorn services.retrieval.app:app --port 8200

POST /v1/search {query, k, project?} with X-User -> chunks with doc_id, section, text, score, project.
The user's allowed projects come from data/users.json; an explicit `project` can only NARROW that set.

Build/evaluate from the command line:
    python -m services.retrieval.app --eval      # prints recall@k, MRR and leak count per mode
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel, Field

from services.retrieval.core import HybridIndex, evaluate

LABKIT = Path(__file__).resolve().parents[2]
DOCS = LABKIT / "data" / "documents"
USERS = json.loads((LABKIT / "data" / "users.json").read_text())
TESTSET = Path(__file__).resolve().parent / "retrieval_testset.jsonl"

app = FastAPI(title="Northwind retrieval (fictional)")
_index: HybridIndex | None = None


def index() -> HybridIndex:
    global _index
    if _index is None:
        _index = HybridIndex.from_dir(DOCS)
        _index.save(LABKIT / "index")
    return _index


class SearchIn(BaseModel):
    query: str = Field(min_length=2, max_length=2000)
    k: int = Field(default=5, ge=1, le=20)
    project: str | None = None


@app.post("/v1/search")
def search(body: SearchIn, x_user: str = Header(...)):
    if x_user not in USERS:
        raise HTTPException(401, "unknown user")
    allowed = USERS[x_user]["projects"]
    if body.project:
        if body.project not in allowed:
            raise HTTPException(403, "project not allowed")
        allowed = [body.project]
    return index().search(body.query, allowed, k=body.k)


@app.get("/healthz")
def healthz():
    return {"ok": True, "chunks": len(index().chunks)}


if __name__ == "__main__" and "--eval" in sys.argv:
    cases = [json.loads(l) for l in TESTSET.read_text().splitlines() if l.strip()]
    for mode in ("bm25", "vector", "hybrid"):
        print(evaluate(index(), cases, USERS, k=5, mode=mode))
