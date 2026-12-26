# Chapter 3 — Backend and Enterprise Integration for AI

> **Roles and depth:** AIE B · SYS U · FDE B · PO – (skim "Why it matters" and 3.6)
> **Hours:** AIE 12 · SYS 6 · FDE 12 · PO 1
> **Labs:** Lab 03 tracehub API (AIE, FDE build; SYS runs and reads it)

## Why it matters for the roles

An AI assistant that cannot reach the systems where work happens is a demo. Almost every real AI project is 20 % model and 80 % integration: APIs, data, identity, error handling, and the boring discipline that keeps them correct. FDE interviews in particular test this: "integrate with this API, it paginates and rate-limits, the token expires, make it reliable."

This chapter assumes you write Python. It does not teach syntax; it teaches the backend and integration patterns that AI systems sit on, using the service you build in Lab 03 (`tracehub`) as the running example.

| Role | What you are expected to do with this chapter |
|---|---|
| **AIE** | Build typed APIs and tools, query data correctly, call enterprise APIs reliably |
| **SYS** | Read and operate these services; decide identity and service-account policy; review connectors for risk |
| **FDE** | Integrate with whatever the customer has, in their environment, fast and without breaking it |
| **PO** | Know that "connect it to Jira" is a project with identity, rate-limit and data-ownership questions, not a checkbox |

## Core

### 3.1 Where the backend sits in an AI system

```mermaid
flowchart LR
    UI[Chat front end / IDE] --> H[Agent harness]
    H -->|tool calls| T[Tool layer: your APIs / MCP servers]
    T --> A1[tracehub API<br/>requirements, tests, links]
    T --> A2[Issue tracker adapter]
    T --> A3[Git / code search adapter]
    A1 --> DB[(Database)]
    A2 --> EXT1[Tracker REST API]
    A3 --> EXT2[Git server API]
    H --> LLM[Model API / gateway]
```

The model never touches a database or an external system directly. It asks for a **tool call**; your code executes it with your rules (Chapter 4). So the quality of the AI system is bounded by the quality of these APIs: if `get_coverage` returns wrong numbers, the best model in the world will explain wrong numbers fluently.

Three principles drive everything below:

1. **Contracts first.** Typed inputs and outputs. They become tool schemas for the model.
2. **Access control in the data path.** Filter in the query, by the identity of the person the work is done for.
3. **Assume every external call fails sometimes.** Timeouts, retries, idempotency, pagination, rate limits.

### 3.2 HTTP and REST, as an AI-tool designer sees them

REST maps operations onto resources (`/v1/requirements/{id}`) and HTTP methods. The details matter because both humans and models will call these endpoints.

| Concern | Rule | Why it matters for AI |
|---|---|---|
| **Methods** | GET reads (safe, cacheable), POST creates, PUT/PATCH updates, DELETE removes | You can allow an agent all GETs and require human approval for anything else (Chapter 4) |
| **Status codes** | 200/201 success; 400/422 bad input; 401 not authenticated; 403 not allowed; 404 not found; 409 conflict; 429 rate-limited; 5xx server fault | The agent loop decides retry vs report vs stop based on these. Return meaningful codes and short error messages the model can act on |
| **Idempotency** | Repeating a request has the same effect as doing it once. GET/PUT/DELETE are idempotent by design; POST is not unless you add an **idempotency key** | Agents and retry logic repeat calls. A non-idempotent "create ticket" retried after a timeout creates duplicates |
| **Pagination** | Cursor (`?after=<id>`) or page/offset; always a limit | Models and tools must not pull 50,000 rows into context |
| **Filtering and search** | Query parameters, documented | Narrow tools are better tools: `?project=&status=` instead of "dump everything" |
| **Versioning** | `/v1/` in the path or a header; additive changes only within a version | Tool definitions break silently when a field is renamed |
| **Errors** | Consistent JSON: `{"detail": "..."}` | Short, actionable messages: "requirement not found", not stack traces |

**404 vs 403 as a design decision.** `tracehub` returns 404 when `alice` (PRJ-A) asks for `PRJ-B-SWR-001`, not 403. A 403 would confirm that the ID exists in a project she cannot see. Small choice, real confidentiality impact.

### 3.3 The request path inside FastAPI

FastAPI is a thin layer over an ASGI server (uvicorn) with two powerful features: request validation from type hints, and dependency injection. You should be able to draw this:

```mermaid
sequenceDiagram
    participant C as Client (UI, agent, MCP server)
    participant U as Uvicorn (ASGI server)
    participant M as Middleware (logging, CORS, request id)
    participant R as Router
    participant D as Dependencies (get_caller, get_conn)
    participant V as Validation (pydantic)
    participant H as Handler
    participant DB as Database
    C->>U: HTTP request
    U->>M: ASGI scope + body
    M->>R: match path + method
    R->>D: resolve dependencies (X-User → Caller; open DB connection)
    D-->>R: 401 if no/unknown user (handler never runs)
    R->>V: parse query/path/body into typed models
    V-->>C: 422 with field errors if invalid
    R->>H: call handler with typed arguments
    H->>DB: parameterized query, filtered by allowed projects
    DB-->>H: rows
    H->>V: response_model validation/serialization
    V->>C: JSON + status code
    Note over D: dependency cleanup runs after the response (close connection)
```

Points that trip people up:

- **Dependencies run before your handler.** Authentication as a dependency means no handler can forget it.
- **Validation is free and strict.** A body with `req_id: "X"` never reaches your code; the client gets a 422 listing the broken field. Agents can often fix their own call from that message.
- **`response_model` filters output.** Fields not in the response model are not returned, which prevents accidental leaks of internal columns.
- **`def` vs `async def`.** FastAPI runs plain `def` handlers in a thread pool, so blocking calls (sqlite3, requests) are fine there. In `async def` handlers, a blocking call stalls the whole event loop. Rule: use `async def` only if everything inside is awaitable (httpx.AsyncClient, async DB drivers). AI backends are I/O-bound (waiting on models and APIs), so async pays off at scale, but correctness comes first.

### 3.4 Contracts: one schema, three uses

A pydantic model is the contract. The same definition gives you runtime validation, OpenAPI documentation and, in Chapter 4, the JSON Schema of a tool the model can call.

```python
# [PROTO] from labkit/services/tracehub/api.py
from typing import Literal
from pydantic import BaseModel, Field

class TestDraftIn(BaseModel):
    req_id: str = Field(pattern=r"^PRJ-[A-Z]-SWR-\d{3}$",
                        description="Requirement ID, e.g. PRJ-A-SWR-006")
    content: str = Field(min_length=10, max_length=20_000,
                         description="Draft test code; will be stored with status needs_review")

class Coverage(BaseModel):
    project: str
    total: int
    covered: int
    uncovered: list[str]
    failing: list[str]

print(TestDraftIn.model_json_schema())   # -> the same schema an LLM tool definition uses
```

Write `description` fields for the model as the reader, not for a human who already knows the system: what the field is, its format, an example. In Chapter 4 these descriptions are most of the "prompt" for tool use.

Keep three kinds of models apart: **API contracts** (what clients see), **domain objects** (what your logic uses), **storage rows** (what the DB holds). In a small service they look alike; keeping them separate is what lets you change the database without breaking every agent that calls you.

### 3.5 Data: the relational model behind traceability

Traceability is a graph stored in tables:

```mermaid
erDiagram
    REQUIREMENTS ||--o{ TRACE_LINKS : "verified by"
    TEST_CASES ||--o{ TRACE_LINKS : "verifies"
    REQUIREMENTS { text id PK
                   text project
                   text asil
                   text status
                   int version }
    TEST_CASES { text id PK
                 text project
                 text last_result }
    TRACE_LINKS { text req_id FK
                  text test_id FK
                  text kind }
    ISSUES { text id PK
             text project
             text linked_reqs }
```

The questions an AI assistant will be asked are **joins**, not text search. "Which ASIL C requirements have a failing test?" is:

```sql
SELECT DISTINCT r.id, r.title
FROM requirements r
JOIN trace_links l ON l.req_id = r.id
JOIN test_cases  t ON t.id = l.test_id
WHERE r.project IN (?, ?)            -- allowed projects of the caller
  AND r.asil = 'C'
  AND t.last_result = 'fail';
```

A model answering this from retrieved text chunks will be wrong or incomplete; a tool that runs this query is exact. This is the most common design mistake in enterprise assistants: **using RAG for questions that are really structured queries.** Rule of thumb: counts, lists, "which ones", "how many", "is X linked to Y" → a typed tool over structured data. Explanations, rationale, "what does the spec say about" → retrieval (Chapter 5).

Data basics you need at Build level:

- **Joins and aggregation** (`GROUP BY`, `COUNT`, `NOT EXISTS` for "requirements without tests").
- **Indexes** on columns you filter and join by (`project`, `req_id`). Without them, a coverage query over 100,000 links scans everything.
- **Transactions.** A write that touches two tables (create a draft and an audit row) commits both or neither.
- **Parameterized queries, always.** User text and model-generated text never go into SQL by string formatting. A model can be manipulated into producing `'; DROP TABLE ...` just like a user can.
- **SQLite vs PostgreSQL.** SQLite is perfect for labs, single-process tools and tests. PostgreSQL for multi-user services, concurrent writes, roles and row-level security. The SQL you write transfers.

### 3.6 Identity: who is this call for?

This is the part with the most consequences and the least attention in AI projects.

| Term | Meaning |
|---|---|
| **Authentication (authN)** | Proving who the caller is (password + MFA, SSO token, API key, client certificate) |
| **Authorization (authZ)** | Deciding what that caller may do (roles, project membership, row-level filters) |
| **Accounting / audit** | Recording who did what, when |
| **Service account** | A non-human identity for a system (the agent harness, a connector) |
| **Identity propagation** | Passing the end user's identity through each hop so downstream systems can authorize per user |

In an AI system there are at least three hops: user → front end → agent harness → tool API → enterprise system. At each hop you decide whose identity is used:

```mermaid
flowchart LR
    U[alice<br/>PRJ-A engineer] -->|SSO session| FE[Chat front end]
    FE -->|API key of the front end<br/>+ forwarded user id?| HA[Agent harness]
    HA -->|tool call<br/>+ X-User: alice?| API[tracehub]
    API -->|service account<br/>sees everything| EXT[Requirements tool]
```

Two patterns:

| Pattern | How | Pros | Cons |
|---|---|---|---|
| **Service account + filtering** | The connector uses one powerful account; your service filters results by the end user's allowed projects | Simple; works with any target API | Your filter is the only barrier; the service account is a high-value secret; target-system audit shows "service account", not the user |
| **Delegated user identity** (OAuth on-behalf-of, per-user tokens) | The call is made with the user's own permissions | Target system enforces its own rules; audit shows the real user | Needs OAuth support in the target; token handling and refresh per user; more moving parts |

The labs use the first pattern with a trusted `X-User` header, which is acceptable only inside a closed lab network. Chapter 8 replaces it with verified tokens. Whichever pattern you use, the rule from Lab 03 holds: **authorization is enforced by code in the data path, never by instructions in a prompt.** "Only show PRJ-A data" in a system prompt is a request to the model, not a control.

> **Lab harness (Hermes):** Agent harnesses that expose an OpenAI-compatible API often receive all users' requests under one API key from the chat front end. Unless the front end forwards user information and the harness passes it into tool calls, every tool call looks like the same caller. Check what your front end forwards (some can add user headers) and what the harness passes to tools and MCP servers before you rely on per-user filtering [VERIFY for your versions]. Track 4 Section 12 calls this the multi-user identity problem.

### 3.7 Connecting to enterprise systems

FDEs spend much of their time here. Typical targets: an issue tracker (Jira-like), a requirements tool (DOORS/Codebeamer/Polarion-like), Git servers (GitHub/GitLab), wikis, test management, CI. The APIs differ; the problems repeat.

**Adapter (anti-corruption layer).** Never let a vendor's data model leak through your whole code base. Write an adapter per system that translates its responses into your domain types. When the customer upgrades the tool or you switch vendors, one module changes.

```mermaid
flowchart LR
    Tool[get_issue tool] --> Port[IssueSource interface]
    Port --> J[TrackerAdapter<br/>REST v2, pagination, auth]
    Port --> F[FakeIssueSource<br/>for tests]
    J --> EXT[(Tracker API)]
```

**The reliability checklist for every connector:**

| Problem | Pattern |
|---|---|
| Slow or hanging calls | Explicit timeouts on every request (connect and read) |
| Transient failures (502/503/504, connection reset) | Retry with exponential backoff and jitter, small max attempts |
| Rate limits (429) | Respect `Retry-After`; global concurrency limit per target; cache reads |
| Large result sets | Follow pagination to a limit you set; never "fetch all" for a model |
| Duplicate writes after retries | Idempotency keys, or check-then-create with a natural key |
| Auth expiry | Refresh tokens before expiry; on 401, refresh once, then fail clearly |
| Partial failures | Return what you have with a clear "incomplete" flag rather than silently dropping |
| Vendor schema drift | Validate responses into your types; fail loudly on unexpected shapes |
| Secrets | From environment/secret store, never in code, logs or prompts |

```python
# [PROTO] A tracker adapter with timeouts, retries, Retry-After and pagination.
import random, time
from dataclasses import dataclass
import httpx

RETRYABLE = {429, 502, 503, 504}

@dataclass
class Issue:
    key: str
    title: str
    status: str

class TrackerAdapter:
    def __init__(self, base_url: str, token: str, max_attempts: int = 4,
                 transport: httpx.BaseTransport | None = None):
        self.http = httpx.Client(base_url=base_url, transport=transport,
                                 headers={"Authorization": f"Bearer {token}"},
                                 timeout=httpx.Timeout(10.0, connect=3.0))
        self.max_attempts = max_attempts

    def _get(self, path: str, params: dict) -> dict:
        for attempt in range(1, self.max_attempts + 1):
            try:
                r = self.http.get(path, params=params)
            except httpx.TransportError:
                if attempt == self.max_attempts:
                    raise
                r = None
            if r is not None and r.status_code not in RETRYABLE:
                r.raise_for_status()               # 4xx other than 429: do not retry
                return r.json()
            if attempt == self.max_attempts:
                r.raise_for_status()
            retry_after = r.headers.get("Retry-After") if r is not None else None
            delay = float(retry_after) if retry_after else min(8.0, 0.5 * 2 ** (attempt - 1))
            time.sleep(delay + random.uniform(0, 0.25))   # jitter avoids synchronized retries
        raise RuntimeError("unreachable")

    def search(self, project: str, status: str | None = None, limit: int = 200) -> list[Issue]:
        """Cursor pagination with a hard cap: never return unbounded data to an agent."""
        out, cursor = [], None
        while len(out) < limit:
            params = {"project": project, "pageSize": min(50, limit - len(out))}
            if status: params["status"] = status
            if cursor: params["cursor"] = cursor
            page = self._get("/api/issues", params)
            out += [Issue(i["key"], i["fields"]["summary"], i["fields"]["status"]) for i in page["items"]]
            cursor = page.get("nextCursor")
            if not cursor:
                break
        return out
```

Test it **without the real system** using `httpx.MockTransport`: script a 429 with `Retry-After: 0`, then two pages, and assert you get all items once. Every FDE should have this pattern in muscle memory; it is a common live-coding exercise.

**Sync or live query?** Two ways to give an assistant enterprise data:

| | Live query (tool calls the API at question time) | Sync (copy into your store periodically, or via webhooks) |
|---|---|---|
| Freshness | Current | As fresh as the last sync |
| Access control | Can use the user's own permissions | You must copy permissions too and keep them current |
| Load on source | Per question; rate limits bite | Batched; predictable |
| Needed for | Exact current status, small lookups | Search over large text (RAG index, Chapter 5), analytics |

Most real systems use both: live tools for "what is the status of NW-112 now", a synced index for "find specs that discuss contactor welding".

**Webhooks** let the source system push changes to you (issue updated, requirement approved) instead of you polling. Rules: verify the signature (shared secret, HMAC), respond fast (queue the work), expect duplicates and out-of-order delivery (store event IDs, process idempotently), and have a periodic reconciliation job because webhooks get lost.

### 3.8 Background work and long tasks

LLM calls take seconds; agent runs can take minutes. Do not hold an HTTP request open for a five-minute job. Patterns: return `202 Accepted` with a job ID and let the client poll or subscribe; run work in a task queue (a simple worker process, or a queue like Redis-backed workers in production); stream partial results where the user waits (Chapter 7 covers streaming between front end and harness). Whatever the pattern, make jobs cancellable: a user pressing Stop should stop the work and the spending, not just the display.

### 3.9 Logging and the audit trail

Log for two different readers:

- **Operations logs** (debugging): request id, route, status, latency, upstream errors. Structured (JSON), no secrets, no full document contents.
- **Audit trail** (accountability): who did what to which record, when, with which outcome. Append-only, retained per policy. In `tracehub`, every test-draft creation and every denied access writes an audit entry.

When an agent acts, the audit entry must show both: the **human** it acted for and the **agent/tool** that executed (Chapter 8).

## Worked example

**Northwind Mobility (fictional): "Can the assistant tell us which requirements a change request affects, and whether they are tested?"**

The FDE breaks the question down before writing code:

1. **Is this retrieval or a query?** It is mostly a query: change request → linked requirements → linked tests → last results. Retrieval is only needed if the CR text mentions behaviour without IDs.
2. **Data sources:** issues (tracker), requirements and trace links (requirements tool export → `tracehub`), test results (CI).
3. **Contract** of the tool the agent will call:
   ```python
   class ImpactReport(BaseModel):
       issue_id: str
       linked_requirements: list[str]          # only those the caller may see
       untested: list[str]
       failing: list[str]
       notes: list[str] = []                   # e.g. "1 linked requirement hidden: no access"
   ```
4. **Identity:** the tool receives the end user; the planted issue `NW-120` links a PRJ-B requirement. For `alice`, the PRJ-B link is removed and a note says one link is hidden. (Saying *that* something is hidden can itself leak information; for strict customers, omit the note. That is a decision to record, Chapter 9.)
5. **Reliability:** the tracker call uses the adapter above; if it fails, the tool returns an error message the agent can report ("issue tracker unavailable, try again later") instead of inventing an answer.
6. **Audit:** each impact report logs user, issue, returned IDs.

The model's job is then small and safe: turn a correct `ImpactReport` into a clear answer. That division of labour (**exact data from code, language from the model**) is the pattern for most enterprise assistants.

## Regulated engineering

> **Regulated engineering:** In regulated development, trace links are not documentation; they are **evidence**. Treat them as data with integrity rules: every link has an owner, a version or baseline it belongs to, and a history. An AI assistant may *suggest* links or test drafts, but writes go into a review state (`needs_review`, as in `tracehub`) and become valid only after a named person accepts them. Keep an append-only audit trail of who created, changed and approved each item, including when a tool proposed it. Version requirements explicitly (`version` field) so a test can state which version it verifies; a test that verified version 2 does not automatically verify version 3. Keep customer programs separated at the data layer, not by naming conventions. And remember that queries over the source of truth must come from the authoritative tool export or API, not from a copy someone pasted into a chat.

## Lab

**`labkit/labs/lab-03-tracehub-api.md`**

- Find the planted defects with SQL first (4 untested requirements, a dangling link, a failing ASIL C test).
- Build the typed FastAPI service: requirements, tests, coverage, issues, test drafts; identity via `X-User`; project filtering inside every SQL query; 404 for foreign IDs; audit log for writes and denials.
- Run the offline tests (`tests/test_tracehub.py`) and explore `/docs`.
- **Apply it in a real organisation:** read the API docs of one real engineering system (tracker, requirements tool, test management) and write the 3-5 endpoint contract your assistant would need, plus the identity decision (service account vs user token).

Expected result: all tests pass; `alice` cannot reach PRJ-B data through any endpoint.

## Wider view

- **GraphQL** lets clients ask for exactly the fields they need in one request; common in some developer tools. Powerful for UIs, harder to secure and rate-limit per field.
- **gRPC** uses binary protocol buffers over HTTP/2; fast and strongly typed, popular between internal services, less common for tools exposed to models.
- **Message queues and event streams** (e.g. RabbitMQ, Kafka) decouple producers from consumers; used for ingestion pipelines and webhooks at scale.
- **ORMs and migrations** (SQLAlchemy, Alembic) map tables to classes and version schema changes. Use them in larger services; understand the SQL they generate.
- **Caching** (in-process, Redis) for slow, read-heavy enterprise APIs; mind staleness and per-user permissions in cache keys.
- **Frontend (TypeScript/React)** matters for FDEs who build custom UIs. Many AI projects avoid it by using an existing chat front end (Chapter 7).
- **OAuth 2.0 / OpenID Connect in depth** (authorization code flow, PKCE, client credentials, token exchange) is in Chapter 8 and Track 10 Section 10.4-10.6.

## Common mistakes

- Answering structured questions (counts, coverage, "which ones") with RAG over text instead of a query tool.
- Enforcing access with prompt instructions ("only show PRJ-A") instead of filters in the data path.
- One powerful service account with no per-user filtering and no audit of who asked.
- No timeouts; retries without backoff; retrying non-idempotent POSTs.
- "Fetch all pages" into the model's context.
- Leaking existence of hidden records through 403 vs 404 or helpful error messages.
- Letting vendor JSON shapes spread through the code instead of an adapter.
- Logging full prompts and documents into operations logs (they become a data leak).
- Blocking calls inside `async def` handlers.

## What interviewers ask

1. **"Design an API the AI assistant will use to check test coverage."** Resource design, typed response (`total, covered, uncovered, failing`), filters, pagination, identity, 404 vs 403, audit; show the SQL.
2. **"Integrate with this paginated, rate-limited API; make it reliable."** Timeouts, retry with backoff and jitter on 429/5xx, `Retry-After`, cursor pagination with a cap, idempotency for writes, adapter + MockTransport tests.
3. **"Whose identity does the agent use when it calls Jira?"** Compare service account + filtering vs delegated user tokens; trade-offs in security, audit and complexity; what you would choose and why for this customer.
4. **"When would you use RAG and when a database query?"** Structured, exact questions → queries/tools; unstructured explanation → retrieval; often both in one answer.
5. **"What happens if the agent retries a 'create ticket' call after a timeout?"** Possible duplicate; prevent with idempotency keys or a natural-key check; design tools to be idempotent where possible.
6. **"How do you handle webhooks reliably?"** Verify signatures, ack fast and queue, dedupe by event ID, tolerate reordering, reconcile periodically.
7. **"`def` or `async def` in FastAPI?"** `async def` only with non-blocking I/O throughout; blocking calls belong in `def` handlers (thread pool) or a worker.
8. **"How would you keep two customers' data apart in one service?"** Project/tenant column on every row, filter in every query (or row-level security), tests that try to cross the boundary, separate secrets; for strict cases separate databases or deployments.

## If you are newer

If you have not built web services before, do Lab 03 slowly and read the FastAPI tutorial's first chapters alongside it. Focus on 3.2 (status codes, idempotency, pagination), 3.4 (contracts) and 3.6 (identity). The connector checklist in 3.7 is worth memorizing: it comes up in interviews and in every real integration.

## Go deeper

| Topic | Track file | Section |
|---|---|---|
| HTTP, REST design, FastAPI CRUD slice | `tracks/track-10-software-engineering-and-integration.md` | Section 7.2-7.4 |
| FastAPI lifecycle, `def` vs `async def`, dependency injection | `tracks/track-10-software-engineering-and-integration.md` | Section 7.5-7.7 |
| Auth basics | `tracks/track-10-software-engineering-and-integration.md` | Section 7.8 |
| Background jobs, webhooks | `tracks/track-10-software-engineering-and-integration.md` | Section 7.10-7.11 |
| Relational model, SQL, indexes, transactions | `tracks/track-10-software-engineering-and-integration.md` | Section 8.2-8.6 |
| SQLAlchemy, migrations (Wider view) | `tracks/track-10-software-engineering-and-integration.md` | Section 8.7-8.9 |
| Integration patterns, adapters | `tracks/track-10-software-engineering-and-integration.md` | Section 10.2-10.3 |
| OAuth2/OIDC, SSO, RBAC, service accounts | `tracks/track-10-software-engineering-and-integration.md` | Section 10.4-10.7 |
| Jira/Confluence/Git integration, retries, idempotency, integration tests | `tracks/track-10-software-engineering-and-integration.md` | Section 10.8-10.11 |
| Secure API checklist, secrets, permission boundaries, audit logging | `tracks/track-10-software-engineering-and-integration.md` | Section 11.3, Section 11.5, Section 11.7-11.8 |
| Multi-user identity in the lab harness | `tracks/track-04-hermes-and-open-webui.md` | Section 12 |
