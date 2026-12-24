"""[PROTO] Agent service on :8300.  uvicorn services.agent.app:app --port 8300

POST /v1/assist  {"question": "..."}  with header X-User  ->  {"answer", "status", "steps", "trace_id"}
Traces are appended to agent_traces.jsonl (used by evals in lab 06).
Write tools are never confirmed through this API (confirm=False): confirmation belongs in a UI.
"""
from __future__ import annotations

import json
import uuid
from pathlib import Path

from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel, Field

from services.agent.loop import run_agent
from services.agent.tools import direct_tools
from services.common.llm import OpenAICompatLLM
from services.mcp_server.backend import NorthwindBackend

TRACE_FILE = Path(__file__).resolve().parent / "agent_traces.jsonl"
app = FastAPI(title="Northwind agent (fictional)")
backend = NorthwindBackend()
llm = OpenAICompatLLM()


class AssistIn(BaseModel):
    question: str = Field(min_length=3, max_length=4000)
    max_steps: int = Field(default=8, ge=1, le=15)


@app.post("/v1/assist")
def assist(body: AssistIn, x_user: str = Header(...)):
    if x_user not in backend.users:
        raise HTTPException(401, "unknown user")
    result = run_agent(llm, direct_tools(backend, x_user), body.question, max_steps=body.max_steps)
    trace_id = uuid.uuid4().hex[:12]
    with TRACE_FILE.open("a", encoding="utf-8") as f:
        f.write(json.dumps({"trace_id": trace_id, "user": x_user, "question": body.question,
                            "status": result.status, "steps": result.steps, "usage": result.usage,
                            "trace": result.trace}) + "\n")
    return {"answer": result.answer, "status": result.status, "steps": result.steps, "trace_id": trace_id}


@app.get("/healthz")
def healthz():
    return {"ok": True}
