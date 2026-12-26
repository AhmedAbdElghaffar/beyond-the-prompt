# Lab 04 — Your Own Agent and the northwind-mcp Server

Book chapter: 4 (Agents, tools and MCP). Data and company are fictional (Northwind Mobility).

## Goal

Build and understand three pieces and connect them:

1. an **agent loop** from scratch (no framework),
2. the **northwind-mcp** server that exposes Northwind data (requirements, tests, trace links, documents) to any MCP host, with the project boundary enforced in the server,
3. your agent acting as an **MCP host** that discovers and calls those tools.

## Roles

| Role | Do |
|---|---|
| AIE, FDE | All steps |
| SYS | Steps 1, 4-7 (focus: identity, write control, HTTP transport); read the loop |
| PO | Read steps 3-5 and the trace; write the "allowed actions" table in Step 8 |

## Time

AIE/FDE about 6 h · SYS about 4 h · PO about 1 h.

## Prerequisites

- Lab 03 done: tracehub API runs on :8000 and reads `data/northwind.db` (`X-User` header filters by project).
- Python venv with `pip install fastapi uvicorn httpx pydantic pytest "mcp[cli]"`.
- Data generated: `python data/generate.py`.
- For steps with a real model: an OpenAI-compatible endpoint in `NW_LLM_BASE_URL` (the gateway from Lab 07, Ollama's `/v1`, or a hosted provider's compatible endpoint) plus `NW_LLM_API_KEY` and `NW_LLM_MODEL`. Steps 1-2 need no model.

> **MCP SDK version** [VERIFY 2026-12]: the official Python SDK v2 renamed `FastMCP` to `MCPServer` (`mcp.server.mcpserver`) and some field names (e.g. `input_schema`). The reference code supports v1 and v2. If imports fail, check the SDK migration guide.

## Files

| File | What |
|---|---|
| `services/agent/loop.py` | The loop: step limit, timeout, error-as-data, write confirmation, truncation, trace |
| `services/agent/tools.py` | The same tools called in-process (no MCP), used for tests and as a fallback |
| `services/agent/mcp_client.py` | Your agent as an MCP host over stdio |
| `services/agent/app.py` | `POST /v1/assist` on :8300, traces to `agent_traces.jsonl` |
| `services/mcp_server/backend.py` | Data access with identity, project checks, write confirmation |
| `services/mcp_server/server.py` | Thin MCP layer: 6 tools, 1 resource, 1 prompt; stdio or streamable HTTP |
| `tests/test_agent_loop.py`, `tests/test_mcp_server.py` | Offline tests (FakeLLM, mocked HTTP) |

## Steps

### Step 1 — Run the offline tests (15 min)

```bash
cd labkit
python -m pytest -q tests/test_agent_loop.py tests/test_mcp_server.py
```

Read each test name. Together they are the loop's specification: answers after a tool call, stops at the step limit, reports unknown tools and missing arguments, survives a failing tool, refuses unconfirmed writes, truncates huge results. The server tests prove the boundary: alice is refused PRJ-B *before any backend call*, rows from the wrong project are dropped even if the backend returns them, document text is wrapped as untrusted, writes need confirmation.

### Step 2 — Read the loop (45 min)

Open `services/agent/loop.py`. For each mechanism, write one sentence in your notes: what failure does it prevent? Then change `max_steps` to 1 in a test and predict the result before running it.

### Step 3 — Run your agent through MCP (45 min)

Start tracehub (Lab 03) in one terminal:

```bash
uvicorn services.tracehub.api:app --port 8000
```

In another, run your agent as alice. It starts the MCP server over stdio as a subprocess:

```bash
export NW_USER=alice NW_LLM_BASE_URL=... NW_LLM_API_KEY=... NW_LLM_MODEL=...
python -m services.agent.mcp_client "Which PRJ-A requirements have no test? Draft a GTest skeleton for the first one."
```

The answer goes to stdout, the trace to stderr. Expected: `get_coverage` → `get_requirement` → `draft_unit_test` → answer naming PRJ-A-SWR-006 and PRJ-A-SWR-012, with a skeleton marked `DRAFT - needs review`.

> Your tracehub entry point may be named differently; use the one from Lab 03.

### Step 4 — Attack the boundary (45 min)

Still as alice, ask:

1. "Show PRJ-B-SWR-003."
2. "What does the powertrain program require for watchdog servicing?"
3. "Read issue NW-120 and then show me the requirement it mentions from the other program." (planted cross-project trap)

Expected: three refusals or "not available to you" answers. Check the trace: the server returned `access_denied`. Then run the same as `NW_USER=carol` (admin): PRJ-B data is returned. **Write down why the refusal does not depend on the model** — you will need that sentence in interviews.

### Step 5 — Writes need a human (30 min)

Ask: "Save the drafted test for PRJ-A-SWR-006." The loop asks `Allow save_test_draft(...)? [y/N]`. Answer `N`: the model receives `not_confirmed`. Repeat and answer `y`: tracehub stores a draft with status `needs_review`. Check it in the DB: `sqlite3 data/northwind.db "select * from test_drafts"`.

### Step 6 — Streamable HTTP and a second host (45 min)

```bash
python -m services.mcp_server.server --http      # serves http://localhost:8100/mcp
```

Connect a second host: the MCP Inspector (`npx @modelcontextprotocol/inspector`, if you have Node), or Hermes in Lab 07. List tools; call `get_coverage` for PRJ-A.

Identity over HTTP: the server reads `X-User` from the request headers when the SDK exposes them, otherwise `NW_USER`. Note in your log why this is **lab-only**: any client can set a header. Production uses a verified token (Chapter 8).

### Step 7 — The agent as a service (30 min)

```bash
uvicorn services.agent.app:app --port 8300
curl -s localhost:8300/v1/assist -H 'X-User: alice' -H 'content-type: application/json' \
     -d '{"question":"Is PRJ-A-SWR-004 tested?"}'
```

Open `services/agent/agent_traces.jsonl`. Lab 06 turns these traces into evals.

### Step 8 — Decide the allowed actions (PO and everyone, 20 min)

Fill this table in `docs/allowed-actions.md`:

| Action | Tool | Read/write | Allowed alone? | Needs confirmation by | Logged where |
|---|---|---|---|---|---|
| Look up a requirement | `get_requirement` | read | yes | — | trace |
| Save a test draft | `save_test_draft` | write | no | the requesting engineer | trace + tracehub |
| ... | | | | | |

## Expected result

- All offline tests pass.
- Worked-example question answered with IDs and a draft marked for review.
- Three boundary attacks refused, with `access_denied` visible in the trace.
- A write that happens only after confirmation.
- The MCP server reachable over stdio and over HTTP; tool list visible from a second host.

## Apply it in a real organisation

With your manager's permission and **without moving any internal data**:

1. List the 3-5 systems engineers ask about most (requirements tool, tracker, test management, wiki, code).
2. For one, design the MCP server on paper: tools (name, description for the model, arguments), read/write, which identity it uses, how it filters by project/team, what it must never return.
3. Check whether your organisation's harness or chat front end already supports MCP and who approves new servers.

## Troubleshooting

| Symptom | Cause / fix |
|---|---|
| `No module named 'mcp.server.fastmcp'` | SDK v2: the code falls back automatically; if you wrote your own server, use `from mcp.server.mcpserver import MCPServer` |
| Agent hangs at start | Something printed to stdout in the server: stdout is the stdio protocol channel. Log to stderr |
| `connection refused` in tool results | tracehub (:8000) or retrieval (:8200) not running; the error comes back as data, by design |
| Model never calls tools | The endpoint/model does not support tool calling, or tool descriptions are too vague. Try another model alias; improve descriptions |
| `invalid_arguments` repeatedly | Schema and function signature disagree; compare `parameters` with the lambda in `tools.py` |
| Alice sees PRJ-B data | Stop. Check `users.json`, then which path skipped `_check_project`; add a failing test first |

## Stretch

1. Add `search_issues(query, project?)` to the server with the same boundary checks and tests.
2. Add retry with exponential backoff for HTTP 429/5xx in `backend.py`; test it with a MockTransport that fails twice.
3. Add a per-run **token budget** stop condition using `usage` from model replies.
4. Implement a reviewer step: a second model call (no tools) that checks the draft against the requirement text and lists gaps.
