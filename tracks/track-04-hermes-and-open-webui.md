# Track 4 — Hermes & Open WebUI Engineering

> **Fast-Track map (added 2026-12-20; see `book/`):**
> - **Roles (see `book/Appendix-A-Role-Guide.md`):** SYS O (main track for the platform admin) · AIE U · FDE U · PO A
> - **Must (book week 5, chapter 7):** Section 4 Verified Facts Sheet (4.1 Profiles, 4.2 Skills, 4.3 API server); Section 6 The Master Flow (6.1-6.4); Section 11 Capability Ownership Matrix; Section 12 The Multi-User Identity Problem (do Exercise 12.1).
> - **Should:** Section 13 Security, Permissions & Sandboxing (week 6, chapter 8); Section 14 Debugging, Tracing & Logging Playbook; Section 8 Reference Code; Section 10 Deployment Reference.
> - **Later (long-term depth):** Section 5 Syllabus Roadmap and Section 7 Subject Deep Dives (all 15 subjects); Section 15 Exercises, Assessments & Capstone; Section 2-3 identity verification and diagnostic; Section 9 pinned versions.

## Ultimate Reference Guide (AI Systems Engineering Program)

> **Audience:** engineers following the AI roles program
> **Written:** 2026-12-06 · **Track conversation:** Track 4 (one conversation per track)
> **Purpose:** One self-contained reference so the plan survives session limits. Paste this file into any new chat (or the Project files) and the instructor can resume exactly where you stopped.

---

## 0. How to Read This Document

### 0.1 Confidence tags (used on every technical claim that could be wrong)

| Tag | Meaning | What you must do |
|---|---|---|
| **[V]** | **Verified** against official docs/source pages during the 2026-12-06 research pass | Safe to rely on, but still check against *your installed version* |
| **[K]** | **Knowledge-based** — from general engineering knowledge, *not* re-verified this session | Treat as a hypothesis; verify with the exercise listed next to it |
| **[A]** | **Assumption / recommendation** — my engineering judgment, not a documented fact | Evaluate it, don't copy it |
| **[?]** | **Unknown** — depends on your platform's setup | Answer it by inspecting your system |

> **Rule of this document:** Hermes Agent and Open WebUI change fast (Hermes docs show release numbers such as v0.12 and v0.20.5 in different pages [V]). Anything version-specific must be re-checked with `hermes --version`, `hermes --help`, and the official docs index (see Section 17).

### 0.2 Reading order if you are short on time

1. Section 1 (where this track sits) → Section 2 (which Hermes) → Section 3 (architecture) — **30 min**
2. Section 6 (the one end-to-end flow) → Section 14 (debugging) — **the minimum to be useful at work**
3. Section 5 + Section 7 subjects 1–15 in order, one per sitting — **the actual course**
4. Section 15 (exercises/assessments) and Section 16 (progress record) — **keep updated**

---

## 1. Where Track 4 Sits in the Master Program

### 1.1 The nine official tracks (Tracks 8 and 9 are additions)

| # | Track | Relationship to Track 4 |
|---|---|---|
| 1 | AI, ML & LLM Fundamentals | **Prerequisite.** Tokens, context window, sampling, tool-calling at model level. Track 4 uses these ideas but does not re-teach them. |
| 2 | LLM Engineering & Deployment | Where *model serving* (Layer 4) is taught: vLLM, Ollama, OpenAI-compatible APIs. Track 4 only *consumes* those endpoints. |
| 3 | AI Agent Engineering | **Strong dependency.** Generic agent loop, planning, memory, tool design. Track 4 = *how one specific implementation (Hermes) realizes it.* |
| **4** | **Hermes & Open WebUI Engineering** | **This document.** Layers 1 and 3 in practice. |
| 5 | Advanced RAG & Enterprise Knowledge | Open WebUI has built-in RAG; Track 5 teaches the underlying retrieval engineering and when to move RAG out of the UI. |
| 6 | Model Specialization, Fine-Tuning, Evaluation | Evaluation methods reused to evaluate *profiles and skills* (Section 15). |
| 7 | Production AI & Enterprise Architecture | Deep treatment of AuthN/Z, SSO, Docker, observability, CI/CD. Track 4 Section 12–Section 13 are the *Hermes/Open WebUI-specific slice*. |
| 8 | AI Harness & Desktop App | The custom desktop app must keep Open WebUI and Hermes **replaceable**. Track 4 defines the contracts (OpenAI-compatible API, ACP, MCP) the harness will integrate. |
| 9 | Local AI Platform & Infrastructure | Replaces/augments a hosted cloud LLM with open-weight models behind a gateway. Track 4 Section 7.10 shows how Hermes points at *any* OpenAI-compatible endpoint. |

### 1.2 The five-layer reference architecture and what Track 4 owns

```mermaid
flowchart TB
    subgraph L1["Layer 1 — Employee Interface"]
        OW["Open WebUI (browser)"]
        DESK["Custom desktop app (Track 8)"]
        IDE["IDE integrations"]
    end
    subgraph L2["Layer 2 — API Gateway & Identity"]
        GW["FastAPI / gateway / SSO / RBAC / audit (Track 7)"]
    end
    subgraph L3["Layer 3 — AI Orchestration"]
        HERMES["Hermes Agent runtime<br/>profiles · skills · tools · MCP · memory"]
    end
    subgraph L4["Layer 4 — Model Serving"]
        CLOUD["Hosted LLM (cloud provider, API only)"]
        LOCAL["Open-weight models: vLLM / Ollama / NIM (Tracks 2, 9)"]
    end
    subgraph L5["Layer 5 — Enterprise Data"]
        DATA["Vector DBs · docs · repos · Jira · Confluence (Track 5)"]
    end
    OW --> GW
    DESK --> GW
    IDE --> GW
    GW --> HERMES
    HERMES --> CLOUD
    HERMES --> LOCAL
    HERMES --> DATA
    OW -. "possibly direct (see Section 1.3)" .-> HERMES

    classDef t4 fill:#fff3cd,stroke:#b58900,stroke-width:2px;
    class OW,HERMES t4;
```

*Yellow = Track 4's primary subjects.*

### 1.3 Honest status of **your** platform [?]

The architecture above is the **target**. A typical starting platform has the chat front end (e.g. Open WebUI) talking **directly** to the agent runtime (e.g. Hermes), with no Layer 2 gateway. This matters for security (Section 13) and multi-user identity (Section 12). You will confirm this in the Diagnostic (Section 3).

> **Hosted vs. local (do not blur):** A hosted cloud LLM is a **hosted** model — you call it over an API; its weights cannot be downloaded or run on own GPUs [V: premise]. Open-weight models (e.g., Llama/Qwen/Mistral families — *licenses must be checked per model*) **can** run on own GPUs (Track 9). Hermes is provider-agnostic [V], so this swap is a *configuration* change in Layer 3→4, not a rewrite.

### 1.4 Automotive ↔ AI-agent analogy table (your mental bridge)

| Your world (AUTOSAR/embedded) | Track 4 equivalent | Where the analogy **breaks** |
|---|---|---|
| ECU variant / configuration set (ARXML + calibration) | **Hermes profile** (config + persona + skills + secrets) | Profiles also hold *mutable state* (memory, sessions), not only static config |
| Diagnostic services (UDS DIDs/routines) invoked on request | **Tools** (agent-invokable functions) | The *model* decides when to call them — non-deterministic |
| Service/data dictionary loaded on demand | **Skills** (progressive disclosure) | Skills are *natural-language instructions*, not executable contracts |
| Interface contract (ara::com service interface, SWC port) | **MCP server** tool schema | MCP schemas are advisory to an LLM, not compile-time enforced |
| ComStack (PDU routing, signals) | **Gateway / API server** | Probabilistic payloads, streaming |
| OS-Application memory protection (MPU) | **Sandbox / terminal backend / permissions** | Prompt injection can bypass *intent*, not just memory |
| DLT/trace logs, TRACE32 | **Logs, session DB, tracing** (Section 14) | Must trace *reasoning + tool calls*, not only signals |
| Software release + variant management | **Profile distributions (git + manifest)** | Release must include prompts/skills as *versioned artifacts* |
| Functional-safety requirement traceability | **Evals + audit logs** (Track 6/7) | LLM behavior can't be proven by static analysis alone |

---

## 2. Which "Hermes"? (Project Identity Verification)

> **Instruction from you:** *If your platform uses Hermes, first verify which exact Hermes project/version is in use. Do not confuse similarly named projects.*

### 2.1 Disambiguation

| Name | What it is | Relevant to Track 4? |
|---|---|---|
| **Hermes Agent** (Nous Research) | Open-source AI **agent framework**; terminal, desktop app, messaging platforms, IDEs [V]; profiles, skills, MCP, cron, gateway [V] | **YES — leading hypothesis** (profiles + skill files + Open WebUI match its documented features) |
| **Hermes models** (Nous Research) | Open-weight **LLM family** | Track 2/9 — a *model you could serve*, not an agent runtime |
| **Hermes JS engine** (Meta) | JavaScript engine for React Native | No |
| Unrelated "Hermes" projects (messaging, workflow tools…) | Various | No — rule out via the commands below |

### 2.2 Verification commands (run on the machine where you edit profiles)

```bash
hermes --version                      # exact version → drives every "version-specific" decision
hermes --help                         # lists subcommands; docs say the CLI itself is a verification target [V]
hermes profile list                   # confirms profiles are a first-class concept
ls ~/.hermes/                         # base home layout
ls ~/.hermes/profiles/<name>/         # expect config/SOUL/.env/skills/... (see Section 4)
echo "$HERMES_HOME"                   # when a profile is active, docs say resolve home from this var [V]
```

**Decision tree**

```mermaid
flowchart TD
    A["Run: hermes --version"] --> B{"Command exists?"}
    B -- No --> C["Different project or not on PATH.<br/>Ask: how do colleagues start it? (repo URL / container name)"]
    B -- Yes --> D{"hermes profile list works<br/>and ~/.hermes/profiles exists?"}
    D -- No --> E["Possibly old/forked version.<br/>Compare against docs for that version; check git tag"]
    D -- Yes --> F["Hermes Agent (Nous Research) confirmed.<br/>Record version → check docs + GitHub release notes for that version"]
    F --> G["Next: how is Open WebUI connected? (Section 3.3 Diagnostic Q3)"]
```

### 2.3 Record your facts here (fill in — this is your single source of truth)

```yaml
# FILL IN after running the commands above
hermes_version: "?"
hermes_install_method: "?"        # pip / git clone / docker / internal fork?
hermes_is_company_fork: "?"       # if yes: where is the repo, what diverges from upstream?
open_webui_version: "?"           # Admin Settings → About
open_webui_deployment: "?"        # docker / pip / k8s
connection_path: "?"              # see Section 6.2 (API server / ACP / Pipelines / custom)
models_used: ["?"]                # which model IDs are configured
profiles_in_use: ["?"]
```

---

## 3. Track Kickoff: Diagnostic Assessment

Answer these in the Track 4 chat **one at a time** (the instructor asks one per turn). Also fill the self-rating table.

### 3.1 Self-rating (0 = never seen, 3 = can do alone, 5 = could teach)

| Skill | Your rating | Notes |
|---|---|---|
| Edit a Hermes profile's `SOUL.md` / config | | |
| Write a skill file | | |
| Read Hermes logs | | |
| Explain what happens between "user presses Enter" and "answer appears" | | |
| Configure an MCP server | | |
| Explain Open WebUI's backend components | | |
| Explain where secrets live and who can read them | | |

### 3.2 Diagnostic questions (ask order)

1. What exactly have you built so far (profile names, skill names, purpose)?
2. How do you test a skill today — and how do you know it was *loaded* and *followed*?
3. **How does the chat front end reach the agent runtime on your platform?** (Hermes API server? ACP? Pipelines? custom bridge?)
4. Which model ID(s) and which provider access (direct provider API / cloud marketplace / gateway)?
5. How many users, and is Hermes shared by all of them or one instance per user?
6. Where do API keys live, and who has shell access to that host?

### 3.3 Expected outcomes of Track 4

By the end you can: (a) draw and defend the architecture; (b) trace one request across Open WebUI → Hermes → LLM → tool → back; (c) author versioned profiles + skills with tests; (d) integrate MCP servers safely; (e) debug failures from logs; (f) threat-model and harden the deployment; (g) specify the contracts the Track 8 desktop app must keep compatible.

---

## 4. Verified Facts Sheet (what the official docs say — Hermes Agent)

> All **[V]** — retrieved 2026-12-06 from Hermes Agent and Open WebUI official documentation pages. Re-check against your version.

### 4.1 Profiles

- A **profile** = an independent Hermes instance with its **own config, API keys, memory, sessions, skills, and gateway state** [V].
- Profiles live at `~/.hermes/profiles/<name>/` with the same layout as the main home [V].
- Creating one: `hermes profile create <name>` → a fresh profile **with bundled skills seeded** [V].
- Cloning: `--clone-all` copies everything (full copy); `--sync-imports` keeps a clone's imported agent setups synced; after a clone, edits to the source's `config.yaml`, `SOUL.md`, or skills **do not propagate** ("independent islands") [V].
- `hermes setup --portal` inside a profile wires model + tools at once (Nous Portal; one OAuth covers a model plus four "Tool Gateway" tools: web search, image generation, TTS, browser) [V].
- Per-profile files named in the docs: `.env` (API keys), `SOUL.md` (personality), `config.yaml`, `skills/`, `cron/`, `mcp.json` (MCP servers), `auth.json` (OAuth tokens/credential pools), `state.db` (runtime DB), `logs/` [V].
- **Agents that need shared memory should use an external memory provider**, not shared profile dirs [V].
- **Profile distributions:** share an agent via git; manifest `distribution.yaml` (`name`, `version`, `description`, `hermes_requires`, `author`, `license`, required env vars); recipients run `hermes profile install <git-url> --alias` and `hermes profile update <name>`; their **memories and sessions stay put** on update [V]. The distribution carries SOUL, config, skills, cron, MCP, plugins [V]. Secrets/DBs/caches must be git-ignored (`auth.json`, `.env`, `state.db*`, caches) [V].

### 4.2 Skills

- Skills are **on-demand knowledge documents** with **progressive disclosure** (agent first sees a list, then loads a skill's full content when needed) [V].
- Stored as `skills/<category>/<name>/SKILL.md` (e.g., `skills/research/arxiv/SKILL.md`) with YAML front-matter (fields seen in bundled skills include name/description/tags/related skills/homepage) [V — exact schema: verify in your version, Section 7.5].
- Source-code responsibilities seen in the project's docs: a *skills tool* (list/view = progressive disclosure), *skill commands* (resolve skills into **slash commands**, **stacked invocations**, **session preload**), *skills sync* (bundled content → profiles; user-edited content survives updates), *skills hub* (browse/inspect/install/update), *skills guard* (security scanning of installed skills) [V — via third-party code-map of the repo].
- **Bundled vs installed skills have different update owners** [V].
- A **Curator** feature does background maintenance of **agent-created skills** (usage tracking, staleness, archival, LLM review) [V].
- Hermes can **save reusable procedures as skills** by itself ("self-improving") [V — marketing/docs language; treat as a *feature to control*, not magic].

### 4.3 API server (the Open WebUI bridge)

- Hermes exposes an **OpenAI-compatible HTTP API**; any OpenAI-format frontend (Open WebUI, LobeChat, LibreChat…) can use it as a backend [V].
- Enable via env: `API_SERVER_ENABLED=true`, `API_SERVER_KEY=<secret>`; defaults: host `127.0.0.1`, port `8642`; optional `API_SERVER_CORS_ORIGINS` (only if a **browser** calls Hermes directly), `API_SERVER_MODEL_NAME` [V].
- Start with `hermes gateway`; log line: `[API Server] API server listening on http://127.0.0.1:8642` [V].
- Endpoint: `POST /v1/chat/completions` with `model: "hermes-agent"`; streaming via SSE; Open WebUI sends **the full conversation history each request** (default mode) [V].
- Optional **Responses API mode**: Open WebUI sends `input` + `instructions`; Hermes can preserve **tool-call history across turns via `previous_response_id`** [V].
- Open WebUI side: Admin Settings → Connections → OpenAI → Add Connection; URL `http://localhost:8642/v1` (Docker: `http://host.docker.internal:8642/v1` + `--add-host=host.docker.internal:host-gateway`); API key = `API_SERVER_KEY`; or env `OPENAI_API_BASE_URL` + `OPENAI_API_KEY` [V].
- **Open WebUI persists connection settings in its own DB after first launch** — changing env vars later may not take effect; change them in the UI [V].
- Open WebUI's "verify" button tests connectivity, **not** model discovery [V].
- Alternate route: **Open Terminal → `hermes acp`** (agent interactions inside a selected terminal workspace) [V]. The API-server route and the ACP route are *separate integrations*.
- A GitHub issue (Hermes v0.20.5, Aug 2026) reported that **reasoning blocks weren't forwarded through the OpenAI-compat API to Open WebUI**; maintainers labeled it a duplicate and later notes say the gap was addressed in code (`delta.reasoning_content`) [V — *version-dependent: check yours*]. Lesson: **frontend features depend on how faithfully Hermes maps its internal events to OpenAI format.**

### 4.4 Other documented Hermes features relevant to this plan [V]

Provider-agnostic with mid-workflow model switching and credential pools; MCP servers, custom tools, plugins, webhook triggers; built-in **cron** with delivery to platforms; **gateway** for messaging platforms (Telegram/Discord/Slack…); **egress credential-injection proxy** page; **bot mode** (profiles as named bots); **git worktrees** for parallel agents; native **desktop app**; docs published in LLM-friendly form (`/docs/llms.txt`, `/docs/llms-full.txt`).

### 4.5 Open WebUI facts [K] (not re-verified except where marked [V] in Section 4.3)

- Self-hosted chat UI; web frontend (SvelteKit) + Python **FastAPI** backend [K]; relational DB (SQLite default, Postgres for production), optional Redis for websocket/session scaling [K]; built-in RAG with a pluggable vector DB [K]; multi-user with roles/groups, OAuth/OIDC/LDAP login [K].
- Connects to **Ollama** and **OpenAI-compatible** endpoints [K].
- Extension mechanisms: **Functions** (Pipes = custom "models", Filters = pre/post-processing, Actions = UI buttons), **Tools** (Python functions the model can call), **Pipelines** (separate service speaking OpenAI-compatible API), **MCP** support (native in newer versions and/or via an `mcpo` OpenAPI proxy) [K — **verify for your version in Subject 8 (Section 7.8)**].
- Key env vars (names from memory — verify): `WEBUI_SECRET_KEY`, `DATABASE_URL`, `OPENAI_API_BASE_URL(S)`, `OPENAI_API_KEY(S)`, `ENABLE_SIGNUP`, `ENABLE_OAUTH_SIGNUP` [K].

---

## 5. Syllabus Roadmap (15 Subjects, One at a Time)

Methodology for **every** subject (from the Project instructions): **Fundamentals → Internals → Architecture (5-layer) → Practical → Company application → Trade-offs → Assessment.** Do not advance if the assessment exposes a misunderstanding.

| # | Subject | Primary layer | Depends on | Session budget | Mastery gate (you can…) |
|---|---|---|---|---|---|
| 1 | Open WebUI architecture & components | L1 | Track 1 basics | 1 | draw its components and data stores from memory |
| 2 | Hermes architecture & agent runtime | L3 | Track 3 (agent loop) | 1–2 | explain the loop and where state lives |
| 3 | How WebUI talks to providers & agent runtimes | L1↔L3↔L4 | 1, 2 | 1 | trace one HTTP request/response incl. streaming |
| 4 | Profiles & configuration | L3 | 2 | 1 | create, clone, version a profile |
| 5 | System instructions & skill files | L3 | 4 | 1–2 | author a skill with tests |
| 6 | Skill discovery, loading, execution | L3 | 5 | 1 | prove (with logs) a skill loaded and was followed |
| 7 | Tools & tool execution | L3 | 2, Track 3 | 1–2 | explain tool schema → call → result → next turn |
| 8 | MCP servers & integrations | L3↔L5 | 7 | 2 | build + connect an MCP server safely |
| 9 | Agent memory & context management | L3 | 2, Track 1 context | 1–2 | separate memory types; predict context growth |
| 10 | Model-provider configuration | L3↔L4 | 3 | 1 | switch hosted ↔ local endpoint with a config change |
| 11 | Agent execution lifecycle | L3 | 2–10 | 1 | annotate a full session timeline |
| 12 | Debugging, tracing, logging | cross | 11 | 1–2 | root-cause 3 seeded faults from logs |
| 13 | Permissions, security, sandboxing | cross | 7, 8 | 2 | threat-model the deployment |
| 14 | Extending & customizing | L1/L3 | all | 2 | write a Pipe/Filter, plugin, or custom tool |
| 15 | Production deployment | cross | all (+Track 7) | 2 | produce a deployment design with trade-offs |

**Integrated capstone (after Subject 15):** "Profile-as-a-release" project — see Section 15.4.

**Suggested session-limit strategy:** one subject per chat turn-sequence; at the end of each, ask the instructor for the *progress handoff* (Section 16) and paste it into your Project notes.

---

## 6. The Master Flow: One Request End-to-End

This is the single most important diagram in Track 4. Every later subject zooms into a part of it.

### 6.1 Component view (who provides what)

```mermaid
flowchart LR
    U["Employee (browser)"] -->|HTTPS| OWUI
    subgraph OWUI["Open WebUI (L1) — PROVIDES"]
        UI["Chat UI, user accounts, chat history, prompts, RAG, model list"]
    end
    OWUI -->|"POST /v1/chat/completions (SSE)"| API
    subgraph HERMES["Hermes Agent (L3) — PROVIDES"]
        API["API server (OpenAI-compat)"]
        LOOP["Agent loop: build prompt → call LLM → run tools → repeat"]
        SK["Skills index + loader"]
        MEM["Memory + sessions (state.db)"]
        TL["Built-in tools: terminal, files, web, ..."]
        MCPC["MCP client"]
        API --> LOOP
        LOOP --> SK
        LOOP --> MEM
        LOOP --> TL
        LOOP --> MCPC
    end
    LOOP -->|"provider API"| LLM
    subgraph LLM["LLM (L4) — PROVIDES"]
        M["Next-token generation, tool-call *requests*, reasoning"]
    end
    MCPC --> EXT
    TL --> EXT
    subgraph EXT["External services (L5) — PROVIDE"]
        S1["Jira / Confluence / Git / DB / web / filesystem"]
    end
```

### 6.2 The four possible connection paths (find yours in the diagnostic)

| Path | How | Status | Notes |
|---|---|---|---|
| **A. Hermes API server** | Open WebUI → OpenAI-compatible connection → `http://host:8642/v1` | **[V] documented** | Most likely your setup. Tools run **inside Hermes**; Open WebUI shows inline tool indicators. |
| **B. Open Terminal + ACP** | Open WebUI "Open Terminal" → `hermes acp` | **[V] documented** | Agent works in a chosen terminal workspace; separate from path A. |
| **C. Open WebUI Pipelines / Pipe Function** | A Python Pipe forwards to Hermes (or to the LLM and adds logic) | **[K]** | Gives you a code hook in L1 (e.g., identity injection). |
| **D. Custom gateway (L2)** | FastAPI in front of Hermes, adds SSO/RBAC/audit | **[A] target architecture** | Needed for multi-user safety (Section 12). |

> **Critical distinction (A):** In path A Open WebUI believes it is talking to a *model*. **Hermes**, not the LLM and not Open WebUI, executes the tools. Open WebUI's own Tools/Functions/RAG are a **second, separate** capability layer — mixing both on the same chat causes duplicated or conflicting behavior (Section 11).

### 6.3 Sequence: normal chat turn with one tool call (path A)

```mermaid
sequenceDiagram
    autonumber
    actor User
    participant OW as Open WebUI (L1)
    participant HA as Hermes API server (L3)
    participant LP as Hermes agent loop (L3)
    participant SK as Skills index (L3)
    participant LLM as Hosted LLM (L4)
    participant TL as Tool / MCP server (L3/L5)

    User->>OW: types message, presses Enter
    OW->>OW: store message in chat DB, build OpenAI-format request (full history)
    OW->>HA: POST /v1/chat/completions {model:"hermes-agent", stream:true} + Bearer API_SERVER_KEY
    HA->>LP: start/continue agent run
    LP->>LP: assemble prompt = SOUL.md + system rules + skill *index* + memory + history
    LP->>LLM: messages + tool schemas
    LLM-->>LP: assistant turn: "call tool X(args)"  (a REQUEST, not execution)
    LP->>LP: check toolset enabled / permission policy
    LP->>TL: execute X(args)
    TL-->>LP: result (stdout / JSON)
    LP->>LLM: append tool result, ask again
    opt model decides it needs a skill
        LLM-->>LP: "view skill S"
        LP->>SK: load SKILL.md (full content)
        SK-->>LP: skill text
        LP->>LLM: append skill text to context
    end
    LLM-->>LP: final text (streamed tokens)
    LP-->>HA: events (text deltas, tool progress)
    HA-->>OW: SSE chunks (OpenAI delta format)
    OW-->>User: render streaming answer + tool indicators
    OW->>OW: persist assistant message
```

**Read the diagram as 4 facts:**

1. The **LLM never executes anything** — it emits structured *requests*; the runtime executes [K, universal].
2. **Each iteration re-sends the growing context** (cost + latency grow with loop count) [K].
3. **Skills are pulled on demand** (progressive disclosure), not all pasted into the prompt [V].
4. Open WebUI only sees the **final streamed output + whatever Hermes chooses to map into OpenAI-format fields** (e.g., reasoning visibility depended on that mapping [V]).

### 6.4 Flowchart: where a failure can originate

```mermaid
flowchart TD
    S["Symptom: wrong / no answer"] --> Q1{"Did Open WebUI send the request?"}
    Q1 -- No --> A1["L1: connection config, saved-in-DB settings, model list, user permission"]
    Q1 -- Yes --> Q2{"Did Hermes API server receive it?"}
    Q2 -- No --> A2["Network: host.docker.internal, bind address 127.0.0.1, port 8642, API key mismatch"]
    Q2 -- Yes --> Q3{"Did agent loop call the LLM?"}
    Q3 -- No --> A3["Profile/provider config, credentials (.env/auth.json), quota"]
    Q3 -- Yes --> Q4{"Did LLM request a tool/skill?"}
    Q4 -- No --> A4["Prompt/skill description quality, toolset disabled, context overflow"]
    Q4 -- Yes --> Q5{"Did tool execute successfully?"}
    Q5 -- No --> A5["Tool schema/permissions/sandbox/MCP server health"]
    Q5 -- Yes --> A6["Answer quality: model choice, prompt, retrieved data, eval (Track 6)"]
```

---

## 7. Subject Deep Dives

> Each subject lists: **Goal · Who provides what · Internals · Diagram/Code pointer · Company application · Trade-offs · Exercise · Assessment · Verify-in-your-version.**

---

### 7.1 Subject 1 — Open WebUI Architecture & Components  *(L1)*

**Goal:** Know exactly what Open WebUI *is* and is *not*, so you stop expecting it to do agent work.

**Problem it solves:** Employees need a polished, multi-user chat front-end without building one; teams need model switching, history, RAG, and admin control.

**Internals [K → verify]:**

```mermaid
flowchart LR
    B["Browser: SvelteKit SPA"] <-->|REST + WebSocket| BE["FastAPI backend"]
    BE --> DB[("SQL DB: users, chats, settings, models, functions<br/>SQLite default / Postgres prod")]
    BE --> VDB[("Vector DB for built-in RAG")]
    BE --> FS[["Data dir: uploads, cache"]]
    BE --> RED[("Redis (optional): sockets / multi-instance")]
    BE -->|OpenAI-compat / Ollama protocols| PROV["Model providers"]
    BE --> EXT["Functions / Tools / Pipelines"]
    BE --> AUTH["Auth: local, OAuth/OIDC, LDAP; roles & groups"]
```

| Component | What it does | Provided by |
|---|---|---|
| Chat UI, history, prompts, sharing | UX + persistence | **Open WebUI** |
| User/role/group mgmt, SSO login | Identity at the UI layer | **Open WebUI** |
| Provider "Connections" | URL + key per backend | **Open WebUI** (config stored in its **DB**, [V] persists after first launch) |
| Built-in RAG | chunk/embed/retrieve | **Open WebUI** + embedding model (external) — see Track 5 |
| Agent loop, skills, memory | — | **NOT Open WebUI** (Hermes) |
| Reasoning, answers | — | **LLM** |

**Company application:** Open WebUI is your *employee interface for browsers*. The future desktop app (Track 8) is a **sibling** at L1 — both should speak the same OpenAI-compatible/ACP/MCP contracts to L2/L3.

**Trade-offs:** fast time-to-value vs. limited control of agent UX; its own RAG/tools overlap with Hermes → decide the **single owner** of each capability (Section 11).

**Exercise 1.1:** Run Open WebUI locally (Docker) and map every file/folder in its data volume to a box in the diagram. **Exercise 1.2:** Create two users, two roles; show which models each can see.

**Assessment:** (a) Where is the OpenAI connection URL stored after first start? (b) Why can editing an env var have no effect later? (c) Which component executes a tool when Hermes is the "model"? *(Answers: its DB; settings persisted in DB [V]; Hermes.)*

**Verify:** Admin Settings → About (version); docs.openwebui.com → Architecture/Env config pages for your version.

---

### 7.2 Subject 2 — Hermes Architecture & Agent Runtime  *(L3)*

**Goal:** Describe the runtime as a state machine you could re-implement.

**Fundamentals:** An agent = LLM + loop + tools + state. (Track 3 teaches the generic theory; here you learn Hermes' realization.)

**Internals (logical, [A] built from documented behaviors — verify names in source):**

```mermaid
flowchart TB
    subgraph Entry["Entry surfaces"]
        CLI["CLI / TUI"]
        GWAPI["Gateway: API server + messaging platforms"]
        DESKTOP["Desktop app"]
        CRON["Cron / webhooks"]
        ACP["ACP (editor/terminal integration)"]
    end
    Entry --> CORE
    subgraph CORE["Agent core"]
        PB["Prompt builder: SOUL + rules + skill index + memory"]
        LOOP["Iteration loop (with caps/limits)"]
        TOOLREG["Tool registry / toolsets"]
        SKILLS["Skills subsystem"]
        MEMSYS["Memory / session store"]
        PROV["Provider layer + credential pools"]
    end
    LOOP --> PB
    LOOP --> TOOLREG
    LOOP --> SKILLS
    LOOP --> MEMSYS
    LOOP --> PROV
    TOOLREG --> BACKENDS["Terminal backends / MCP / web / browser"]
```

**Key engineering ideas:**

- **One runtime, many front-ends** → the same agent behavior from CLI, API, Slack, desktop [V: multiple surfaces documented].
- **State is on disk per profile** (`state.db`, memory files, sessions) [V]; therefore *profile = deployment unit*.
- **Iteration caps exist** in the runtime (docs mention multiple cap paths) [V] → long tasks may stop for runtime reasons, not "model decided".

**Exercise 2.1:** Clone the source (`git clone` upstream repo) and write a one-page *code map*: entry points, loop file, tool registry, skills tool, provider layer, API server file. **Exercise 2.2:** Draw the loop as pseudocode (compare with Section 8.1).

**Assessment:** State the 5 inputs to every LLM call in the loop. *(System/persona, rules, skill index, memory/context, conversation + tool results.)*

**Verify:** upstream repo tree; docs "architecture"/"developer guide" pages from `llms.txt` (Section 17).

---

### 7.3 Subject 3 — How Open WebUI Communicates with Providers & Agent Runtimes  *(L1↔L3↔L4)*

**Goal:** Read and write the wire protocol.

**Three protocols you must be able to write by hand:**

1. **Chat Completions** `POST /v1/chat/completions` — stateless; client sends the **full history** each time [V for Hermes+WebUI default].
2. **Streaming SSE** — response is `text/event-stream`, chunks `data: {...}\n\n`, terminated by `data: [DONE]` [K, OpenAI convention].
3. **Responses API mode** — `input`/`instructions` + `previous_response_id` lets Hermes keep server-side tool history across turns [V].

**Minimal wire test (works against Hermes API server) [V endpoint/model name]:**

```bash
# 1) non-streaming
curl -sS http://127.0.0.1:8642/v1/chat/completions \
  -H "Authorization: Bearer $API_SERVER_KEY" \
  -H "Content-Type: application/json" \
  -d '{"model":"hermes-agent","messages":[{"role":"user","content":"List files in the current directory"}]}'

# 2) streaming (-N disables curl buffering)
curl -N http://127.0.0.1:8642/v1/chat/completions \
  -H "Authorization: Bearer $API_SERVER_KEY" -H "Content-Type: application/json" \
  -d '{"model":"hermes-agent","stream":true,"messages":[{"role":"user","content":"Hello"}]}'
```

**Docker networking trap [V]:** from inside the Open WebUI container, `localhost` is the container itself → use `host.docker.internal:8642` with `--add-host=host.docker.internal:host-gateway`; Hermes binds `127.0.0.1` by default so a container on a *different host* cannot reach it until you change `API_SERVER_HOST` — **and then must set a strong `API_SERVER_KEY`** (Section 13).

**Provider side:** Open WebUI can *also* connect straight to OpenAI-compatible LLM endpoints (vLLM, Ollama…) [K]. Those connections give you a **plain chat model without an agent**. Keep them clearly named in the model list so users know "Hosted LLM (chat)" vs "Hermes (agent)".

**Exercise 3.1:** Run both curl tests; capture raw SSE; identify the role/delta fields. **Exercise 3.2:** Put a logging proxy (e.g., `mitmproxy` or a 30-line FastAPI) between Open WebUI and Hermes and record one full request.

**Assessment:** Why does cost per turn rise as a conversation grows even if the user's message is short? *(Full history resent each request + loop iterations.)*

---

### 7.4 Subject 4 — Profiles & Configuration  *(L3)*

**Goal:** Treat a profile as a **versioned, reproducible deployment artifact**.

**Profile layout [V names; contents of each file → verify]:**

```text
~/.hermes/profiles/<name>/
├── config.yaml        # model/provider, toolsets, behaviors            (declarative config)
├── SOUL.md            # persona / standing instructions                 (prompt artifact)
├── .env               # API keys & secrets                              (SECRET – never commit)
├── auth.json          # OAuth tokens, credential pools                  (SECRET – never commit)
├── skills/            # SKILL.md folders                                (versioned content)
├── cron/              # scheduled jobs                                  (versioned content)
├── mcp.json           # MCP servers                                     (config; may contain secrets)
├── state.db*          # runtime sessions/memory DB                      (runtime state – never commit)
└── logs/              # logs                                            (runtime)
```

**Lifecycle commands [V]:**

```bash
hermes profile create research-bot        # blank profile, bundled skills seeded
research-bot setup                        # configure model/keys (alias wrapper per docs)
hermes profile list
hermes profile install github.com/org/repo --alias   # install a distribution
hermes profile update research-bot        # pull new distribution version; memories/sessions preserved
```

**Distribution manifest [V]:**

```yaml
name: ee-code-reviewer
version: 1.0.0
description: "Reviews embedded C for MISRA/AUTOSAR concerns"
hermes_requires: ">=0.12.0"     # pin to the version you have actually tested (verify exact semantics)
author: "Your Name"
license: "Proprietary"           # internal use – choose deliberately
# env_requires: list the keys users must supply (see docs for exact field names)
```

**Config precedence & ownership (design rule [A]):**

| Item | Owner | Where it lives | In git? |
|---|---|---|---|
| Persona/behavior | Profile author | `SOUL.md` | yes |
| Skills | Skill author | `skills/` | yes |
| Model choice | Platform team | `config.yaml` | yes (no secrets) |
| Secrets | Ops/Secrets store | `.env`, `auth.json` | **never** |
| Runtime memory | The running agent | `state.db`, memory files | **never** |

**Exercise 4.1:** Create two profiles ("reviewer", "doc-writer"); prove isolation (a memory/skill added to one is absent in the other). **Exercise 4.2:** Package one as a distribution in a private git repo, install it under a different name, confirm secrets are *not* transferred.

**Assessment:** Why is cloning a profile NOT a good way to share a team standard? *(Clone = independent island; changes don't propagate [V]; use distributions.)*

---

### 7.5 Subject 5 — System Instructions & Skill Files  *(L3, your daily work)*

**Goal:** Write instructions that an LLM can follow *reliably*, and understand the difference between **always-on** instructions (SOUL) and **on-demand** knowledge (skills).

| | `SOUL.md` (system-level persona) | Skill (`SKILL.md`) |
|---|---|---|
| Loaded | every turn (part of the prompt) | **on demand** (progressive disclosure) [V] |
| Token cost | always paid | paid only when used |
| Use for | identity, tone, hard rules, safety boundaries | procedures, checklists, domain playbooks, templates |
| Failure mode | prompt bloat → ignored rules | **skill never triggered** because description is vague |

**Skill anatomy (illustrative — exact front-matter keys: verify against a bundled skill in your install):**

```markdown
---
name: misra-c-review
description: Use when the user asks to review embedded C code for MISRA C:2012 / AUTOSAR C++14 rule violations or safety issues. NOT for style-only reviews.
# optional metadata fields exist in bundled skills (tags, related skills…) – check your version
---

# MISRA C Review Procedure

## When to use
- User provides C source or a diff and asks for compliance/safety review.

## Inputs you need
1. File(s) or diff   2. Target standard + rule subset   3. ASIL level if given

## Steps
1. Ask for missing inputs (do not guess the standard).
2. Read the code with the `read_file` tool; never paste whole files into your answer.
3. For each finding output: `file:line | rule | severity | why | minimal fix`.
4. Separate *confirmed violations* from *possible* (needs tool/static-analyzer confirmation).

## Output format
Table first, then a 3-line summary. No code rewrite unless asked.

## Never
- Claim a rule number you are not certain of — say "possible violation, verify with static analysis".
```

**What makes a skill good (engineering view):**

1. **Description = trigger spec.** The model sees the *name+description* first (the "index"); the body loads only if it matches. Write the description like a requirements statement: *when to use / when NOT to use.*
2. **Deterministic steps, bounded output format.** Testable.
3. **Explicit "never" list** and escalation rule ("ask if missing X").
4. **Keep it short;** link to reference files rather than inlining 5k tokens.
5. **Version it** (git); treat edits as releases.

**Exercise 5.1:** Write 3 skills: (a) requirement-quality checker (SHALL/ambiguity), (b) Jira ticket drafter, (c) AUTOSAR ARXML explainer. **Exercise 5.2:** For each, write 5 test prompts: 3 that *should* trigger, 2 that *must not*.

**Assessment:** Give two reasons a correct skill may never run. *(Weak description; competing skills/overlap; skill not in profile/toolset; context limit; model choice too weak.)*

---

### 7.6 Subject 6 — How Skills Are Discovered, Loaded, Executed  *(L3)*

**Goal:** Know the lifecycle well enough to *prove* a skill was used.

```mermaid
flowchart LR
    D["Discovery: scan skills/ dirs<br/>(bundled + installed + user + agent-created)"] --> I["Index: name + description (+ metadata)"]
    I --> P["Prompt: index injected (cheap)"]
    P --> M{"Model decides<br/>skill is relevant?"}
    M -- no --> X["Continue without skill"]
    M -- yes --> V["Skills tool 'view': load full SKILL.md"]
    V --> C["Skill text appended to context"]
    C --> F["Model follows steps; may call tools"]
    SL["Slash command /skill-name<br/>or session preload"] --> C
    G["Skills guard: scan on install [V]"] -.-> D
```

**Three ways a skill enters context [V from repo docs]:** (1) model pulls it via the skills tool (progressive disclosure), (2) user invokes it by a **slash command** (stackable), (3) **session preload**.

**"Execution" clarified:** A skill is **text**. It has no runtime. "Executing a skill" = the LLM reads it and calls **tools** accordingly. Therefore *reliability depends on the model + prompt, not on a compiler.* A skill can reference scripts, but the **terminal/file tools** run them — under the sandbox/permission policy (Section 13).

**Update ownership [V]:** bundled skills (upstream-owned) vs installed (hub) vs your own. User edits to bundled content are preserved across updates by the sync mechanism. **Policy [A]:** never edit bundled skills in place; copy → rename → own it.

**Agent-created skills & Curator [V]:** Hermes may create skills itself. **Risk [A]:** unreviewed procedures entering production profiles. **Control:** review/curate before promoting to a distribution.

**Exercise 6.1:** Enable verbose/debug logging, run a prompt that should trigger your skill; find the log line/tool call that loaded it. **Exercise 6.2:** Break the description on purpose; observe non-trigger; fix.

**Assessment:** How do you distinguish "skill loaded but ignored" from "skill never loaded"? *(Check the load/tool-call trace; then compare output against the skill's required format.)*

---

### 7.7 Subject 7 — Tools & Tool Execution  *(L3)*

**Goal:** Master the tool-call round trip.

**Mechanics [K, universal across LLM APIs]:**

1. Runtime sends **tool schemas** (name, description, JSON-Schema parameters) with the prompt.
2. Model replies with a **structured tool-call** (name + JSON args) instead of text.
3. Runtime **validates + authorizes + executes**, captures output (truncate!), appends a **tool-result message**.
4. Loop continues until the model emits final text or a cap triggers.

```mermaid
sequenceDiagram
    participant R as Runtime
    participant M as LLM
    participant T as Tool
    R->>M: prompt + tool schemas
    M-->>R: tool_call{name:"read_file", args:{path:"src/Dcm.c"}}
    R->>R: schema-validate args → permission check → (approve?)
    R->>T: execute
    T-->>R: output (maybe huge)
    R->>R: truncate/summarize, wrap as tool_result
    R->>M: prompt + tool_result
    M-->>R: next tool_call or final text
```

**Who provides what:**

| Concern | Provider |
|---|---|
| Deciding *whether/which* tool to call | **LLM** (probabilistic) |
| Schema validation, execution, timeouts, truncation | **Hermes** |
| Real side effects (files, shell, HTTP) | **Tool implementation / OS / external service** |
| Showing "tool running…" indicators | **Open WebUI** (from events Hermes streams) [V: inline indicators documented] |

**Built-in tool families named in docs [V]:** terminal, file operations, web search/extract, browser, memory, skills, image gen, TTS; organized into **toolsets**, with **terminal backends** (where commands run) [V].

**Design rules for tools [A]:** narrow purpose; strict JSON schema; descriptive names; idempotent when possible; clear error messages *to the model*; bounded output; side-effect tools require approval.

**Exercise 7.1:** Using Section 8.1, implement a toy loop with two tools (`read_file`, `run_cmd`) and observe a multi-step task. **Exercise 7.2:** Disable the terminal toolset in a profile; confirm the agent now fails gracefully.

**Assessment:** If a tool returns 2 MB of text, what breaks and where do you fix it? *(Context window/cost → truncate in the tool wrapper.)*

---

### 7.8 Subject 8 — MCP Servers & Integrations  *(L3↔L5)*

**Goal:** Integrate Jira/Confluence/Git/DB *through a standard protocol* instead of ad-hoc glue.

**MCP essentials [K → verify against spec version]:** Model Context Protocol — JSON-RPC between an **MCP client** (inside the agent runtime) and an **MCP server** (exposes **tools**, **resources**, **prompts**). Transports: **stdio** (local subprocess) and **HTTP-based** (remote, e.g., streamable HTTP).

```mermaid
flowchart LR
    LLM["LLM"] <--> RT["Hermes (MCP client)"]
    RT <-->|"stdio (local process)"| S1["MCP server: filesystem"]
    RT <-->|"HTTP + auth"| S2["MCP server: Jira (company-hosted)"]
    S2 --> J["Jira API"]
    RT <-->|"HTTP + auth"| S3["MCP server: Confluence/RAG"]
    S3 --> V[("Vector DB")]
```

**In Hermes:** MCP servers are configured per profile (`mcp.json` appears in documented profile layout [V]); Hermes *also* can act with MCP in other roles — verify in docs (Section 17) before assuming.
**In Open WebUI:** has its own tool/MCP integration [K]; **do not register the same MCP server in both layers** for the same chat (duplicate tools, double audit) — pick one owner (Section 11).

**Security [A, important]:** an MCP server is *code you run with the agent's authority*. Review it like a third-party dependency; pin versions; least-privilege tokens; never give an MCP server broader Jira rights than the *requesting user* has (identity propagation, Section 12).

**Exercise 8.1:** Build the minimal MCP server in Section 8.4 (e.g., `requirements_lint` tool), connect it to a test profile, call it from chat. **Exercise 8.2:** Add a *read-only* Jira MCP with a scoped token; show that a write attempt is refused by the token, not just by the prompt.

**Assessment:** Why is "the prompt says don't write to Jira" insufficient? *(Prompt injection / model error; enforce with credentials/permissions.)*

---

### 7.9 Subject 9 — Agent Memory & Context Management  *(L3)*

**Goal:** Know *which* memory type you're talking about; predict and control context size.

| Memory type | What | Where (Hermes) | Lifetime | Risk |
|---|---|---|---|---|
| **Context window** | The text sent on this LLM call | RAM, rebuilt each call | one call | overflow, cost |
| **Conversation/session history** | Prior turns | session store (`state.db`) [V] | per session | stale/huge |
| **Persistent memory** | Learned facts/preferences | memory files/DB (docs mention markdown memory files from a third-party review — *verify yourself*) | cross-session | **wrong/poisoned facts persist** |
| **Skills** (procedural memory) | Reusable procedures | `skills/` [V] | permanent | unreviewed agent-written skills |
| **External memory provider** | Shared/enterprise memory | outside profile [V recommended for shared memory] | org-wide | privacy, access control |
| **RAG** | Retrieved enterprise docs | Open WebUI RAG or L5 service | per query | leakage across users |

**Context budget formula (practical):**

```text
tokens_per_call ≈ system(SOUL+rules) + skill_index + memory + history + tool_schemas + tool_results
cost_per_task  ≈ Σ over loop iterations of tokens_per_call   (it GROWS superlinearly with history)
```

**Controls:** concise SOUL; short skill descriptions; truncate tool results; summarize/compact long sessions; keep memory *curated*; start new session for new tasks.

**Exercise 9.1:** Log tokens per call across a 10-step task; plot growth. **Exercise 9.2:** Insert a false "fact" into memory; show how it contaminates a later session; then design a review process.

**Assessment:** Why must shared team knowledge NOT live in one user's profile memory? *(Isolation, access control, no sync [V]; use enterprise RAG/external memory.)*

---

### 7.10 Subject 10 — Model-Provider Configuration  *(L3↔L4)*

**Goal:** Swap models without touching skills; understand capability differences.

**Facts [V]:** Hermes is provider-agnostic; works with Nous Portal, OpenRouter, OpenAI, **or any (OpenAI-compatible) endpoint**; supports mid-workflow model switching and **credential pools** that rotate across keys. Provider selection includes the major hosted vendors [verify in your `hermes setup`].

**Configuration pattern (field names illustrative — verify in `config.yaml` docs):**

```yaml
model:
  provider: <hosted-provider>    # or: openrouter | openai | custom OpenAI-compatible
  default: <model-id>            # use an exact ID from the provider's API docs; models change often
# Local open-weight later (Track 9):
# model:
#   provider: custom
#   base_url: http://gpu-gw.company.internal:8000/v1   # vLLM / Ollama / gateway
#   default: <served-model-name>
```

**What the *LLM* must provide for agents to work [K]:** reliable **tool/function calling**, long enough context, instruction-following. Small local models often fail here → **an agent profile that works on a strong hosted model may degrade badly on a weak open model.** Re-run your skill tests (Track 6 eval) after every model swap.

**Cost/latency/privacy matrix [A]:**

| Option | Quality | Latency | Cost | Data leaves company? |
|---|---|---|---|---|
| Hosted cloud LLM (API) | high | network | per-token | **yes** (contract/DPA matters) |
| Gateway (L2) → hosted | high | +hop | per-token + infra | controlled/audited |
| Local open-weight (vLLM) | model-dependent | LAN | GPU capex/opex | **no** |
| Hybrid router | tunable | tunable | tunable | policy-based |

**Exercise 10.1:** Point a test profile at a *local Ollama* model through its OpenAI-compatible endpoint; run your skill suite; record pass-rate delta vs the hosted model. *(Needs a machine that can run a small model; hardware sizing is Track 9.)*

**Assessment:** List what can break when swapping providers other than "answer quality". *(tool-call format, streaming fields, reasoning fields, context limit, rate limits, auth.)*

---

### 7.11 Subject 11 — Agent Execution Lifecycle  *(L3)*

**Goal:** Annotate a complete session like a timing diagram.

```mermaid
stateDiagram-v2
    [*] --> Received: request arrives (CLI/API/cron/gateway)
    Received --> SessionResolve: new or existing session? (profile selects state.db)
    SessionResolve --> PromptBuild: SOUL + rules + skill index + memory + history
    PromptBuild --> LLMCall
    LLMCall --> Decide
    Decide --> ToolPending: tool_call
    Decide --> Final: text answer
    ToolPending --> PolicyCheck
    PolicyCheck --> Denied: not allowed / user rejects
    PolicyCheck --> Execute: allowed
    Execute --> ResultCapture: output/timeout/error
    ResultCapture --> LLMCall: append result (iteration++)
    Denied --> LLMCall: tell model it was denied
    LLMCall --> Capped: iteration/time/budget cap [V caps exist]
    Final --> Persist: save session, update memory/skills (maybe)
    Capped --> Persist
    Persist --> [*]
```

**Lifecycle hooks worth knowing [A/verify]:** session start preload (skills), pre-tool approval, post-run memory/skill creation, cron-triggered runs, webhook triggers [V exist].

**Exercise 11.1:** From a real log, write a table: timestamp | event | tokens | tool | outcome. **Exercise 11.2:** Force each terminal state (Denied, Capped, error) and observe the user-visible result in Open WebUI.

**Assessment:** What does Open WebUI show if Hermes hits an iteration cap mid-task? *(Verify experimentally — answer depends on version; good example of a "[?] must test" item.)*

---

### 7.12 Subject 12 — Debugging, Tracing, Logging  *(cross-layer)*  → see full playbook in Section 14

### 7.13 Subject 13 — Permissions, Security, Sandboxing  *(cross-layer)*  → see Section 13

### 7.14 Subject 14 — Extending & Customizing  *(L1/L3)*

**Extension points (by layer):**

| Layer | Mechanism | Status | Use for |
|---|---|---|---|
| L1 Open WebUI | **Pipe** Function (custom model endpoint), **Filter** (inlet/outlet hooks), **Action** (UI button), Tools, Pipelines server | **[K] verify** | identity injection, redaction, logging, routing |
| L2 | FastAPI gateway in front of Hermes API | **[A]** | SSO, RBAC, rate-limit, audit (Track 7) |
| L3 Hermes | skills, **plugins**, custom tools, MCP servers, cron, webhooks, profile distributions | **[V] exist** | domain capabilities |
| L3 Hermes | fork/upstream contribution | [A] | only when config/plugin cannot do it; weigh maintenance cost |

**Decision rule [A]:** extend at the **highest-level stable interface** that works: skill → MCP server → plugin → gateway → fork. Each step down raises maintenance cost and upgrade risk.

**Exercise 14.1:** Write an Open WebUI **Filter** that redacts patterns (e.g., VINs, internal hostnames) before the request goes to Hermes (skeleton in Section 8.5). **Exercise 14.2:** Write an MCP server (Section 8.4) that wraps an internal REST API with read-only scopes.

---

### 7.15 Subject 15 — Production Deployment Considerations  *(cross-layer)* → see Section 10 and Track 7

Summary checklist is in Section 10.3; deep treatment of Docker/K8s, SSO, observability and CI/CD belongs to Track 7 and is referenced, not repeated.

---

## 8. Reference Code (Educational — NOT Production)

> **Educational vs. production:** these snippets expose the *mechanism*. Hermes/Open WebUI implement the same ideas with far more handling (retries, streaming events, approvals, caps, persistence, security). Code marked **[K]** uses library APIs from memory — pin versions and run the exercise to confirm.

### 8.1 Minimal agent loop (what Hermes' runtime does, reduced to ~70 lines)

```python
# pip install openai
# Works with ANY OpenAI-compatible endpoint (Ollama, vLLM, a gateway, ...).
# Purpose: understand loop = prompt -> LLM -> tool_call -> execute -> append -> repeat.
import json, os, shlex, subprocess, pathlib
from openai import OpenAI

client = OpenAI(
    base_url=os.environ.get("LLM_BASE_URL", "http://localhost:11434/v1"),
    api_key=os.environ.get("LLM_API_KEY", "not-needed"),
)
MODEL = os.environ.get("LLM_MODEL", "<served-model-name>")
WORKDIR = pathlib.Path(".").resolve()          # sandbox root for file access
MAX_ITERS = 8                                   # iteration cap (runtimes have caps too)
MAX_TOOL_CHARS = 4000                           # truncate tool output -> protect context

# ---- 1. Tools: plain functions + JSON-Schema descriptions the LLM can see ----------
def read_file(path: str) -> str:
    p = (WORKDIR / path).resolve()
    if WORKDIR not in p.parents and p != WORKDIR:          # path-traversal guard
        return "ERROR: path outside workspace"
    return p.read_text(errors="replace")

ALLOWED = {"ls", "cat", "grep", "wc"}                       # allowlist, NOT arbitrary shell
def run_cmd(cmd: str) -> str:
    argv = shlex.split(cmd)
    if not argv or argv[0] not in ALLOWED:
        return f"ERROR: command not allowed: {argv[:1]}"
    r = subprocess.run(argv, cwd=WORKDIR, capture_output=True, text=True, timeout=10)  # no shell=True
    return (r.stdout + r.stderr)

DISPATCH = {"read_file": read_file, "run_cmd": run_cmd}
TOOLS = [
    {"type": "function", "function": {
        "name": "read_file", "description": "Read a UTF-8 text file inside the workspace.",
        "parameters": {"type": "object", "properties": {"path": {"type": "string"}}, "required": ["path"]}}},
    {"type": "function", "function": {
        "name": "run_cmd", "description": "Run an allowlisted read-only command (ls, cat, grep, wc).",
        "parameters": {"type": "object", "properties": {"cmd": {"type": "string"}}, "required": ["cmd"]}}},
]

# ---- 2. The loop ---------------------------------------------------------------------
def run_agent(user_msg: str, soul: str = "You are a careful engineering assistant.") -> str:
    messages = [{"role": "system", "content": soul},        # = SOUL.md analogue (always-on)
                {"role": "user", "content": user_msg}]
    for i in range(MAX_ITERS):
        resp = client.chat.completions.create(model=MODEL, messages=messages, tools=TOOLS)
        msg = resp.choices[0].message
        if not msg.tool_calls:                               # final answer -> stop
            return msg.content or ""
        messages.append(msg.model_dump(exclude_none=True))   # keep the assistant's tool request in history
        for tc in msg.tool_calls:                            # the LLM only REQUESTED these
            try:
                args = json.loads(tc.function.arguments)     # model output can be malformed -> validate
                out = DISPATCH[tc.function.name](**args)     # runtime EXECUTES (policy check belongs here)
            except Exception as e:
                out = f"ERROR: {e}"                          # errors go BACK to the model, not crash
            messages.append({"role": "tool", "tool_call_id": tc.id,
                             "content": out[:MAX_TOOL_CHARS]})
    return "STOPPED: iteration cap reached"                  # cap = safety net against infinite loops

if __name__ == "__main__":
    print(run_agent("Count the lines in every .md file in this folder."))
```

**What this omits that real runtimes add:** streaming, approval prompts, parallel tool calls, retries/backoff, token accounting, context compaction, skills/progressive disclosure, persistent sessions, MCP, audit trail, sandbox backends.

### 8.2 Talk to Hermes' API server from Python (streaming) — endpoint/model name [V]

```python
# pip install openai
import os
from openai import OpenAI

hermes = OpenAI(base_url="http://127.0.0.1:8642/v1",
                api_key=os.environ["API_SERVER_KEY"])        # same value as Hermes' API_SERVER_KEY

stream = hermes.chat.completions.create(
    model="hermes-agent",                                    # model name advertised by Hermes [V]
    messages=[{"role": "user", "content": "Summarize README.md in 3 bullets"}],
    stream=True,
)
for chunk in stream:
    delta = chunk.choices[0].delta
    if delta.content:                                        # text tokens
        print(delta.content, end="", flush=True)
    # Reasoning/tool-progress may arrive in extra delta fields depending on Hermes version [V: version-dependent]
```

### 8.3 Skill regression tests (trigger / non-trigger) — pytest

```python
# pip install pytest openai
# Idea: skills are probabilistic -> test them like flaky systems: run N times, assert pass-rate >= threshold.
import os, re, pytest
from openai import OpenAI

hermes = OpenAI(base_url=os.getenv("HERMES_URL", "http://127.0.0.1:8642/v1"),
                api_key=os.environ["API_SERVER_KEY"])

def ask(prompt: str) -> str:
    r = hermes.chat.completions.create(model="hermes-agent",
                                       messages=[{"role": "user", "content": prompt}])
    return r.choices[0].message.content or ""

CASES = [
  # (prompt, regex the answer MUST match, regex it MUST NOT match)
  ("Review this C snippet for MISRA issues: int f(void){int a; return a;}", r"\|", r"^```c"),
  ("What's the capital of France?",                                         r"Paris", r"MISRA"),  # must NOT trigger skill
]

@pytest.mark.parametrize("prompt,must,must_not", CASES)
def test_skill_behavior(prompt, must, must_not):
    N, ok = 5, 0
    for _ in range(N):
        a = ask(prompt)
        if re.search(must, a, re.S) and not re.search(must_not, a, re.M):
            ok += 1
    assert ok / N >= 0.8, f"pass-rate {ok}/{N}"
```
> **Important limit:** output matching proves *behavior*, not that the skill was *loaded*. For load-proof, inspect the session/log trace (Section 14).

### 8.4 Minimal MCP server (Python) **[K — verify SDK version & API]**

```python
# pip install "mcp[cli]"      (official Python SDK; check current docs for the exact import path)
# Run via stdio:  python req_lint_server.py   -> register it in the profile's MCP config (see Hermes docs)
from mcp.server.fastmcp import FastMCP
import re

mcp = FastMCP("requirements-lint")

AMBIGUOUS = ["as appropriate", "if possible", "etc.", "fast", "user-friendly", "and/or", "adequate"]

@mcp.tool()
def lint_requirement(text: str) -> dict:
    """Check ONE requirement sentence for ambiguity and missing 'shall'.
    Returns findings; read-only, no side effects."""      # docstring becomes the tool description the LLM sees
    findings = []
    if not re.search(r"\bshall\b", text, re.I):
        findings.append("Missing normative 'shall'")
    findings += [f"Ambiguous term: '{w}'" for w in AMBIGUOUS if w in text.lower()]
    return {"requirement": text, "findings": findings, "ok": not findings}

if __name__ == "__main__":
    mcp.run()          # default transport: stdio. Remote/HTTP transports need auth design (Track 7).
```

### 8.5 Open WebUI Filter Function skeleton (redaction + identity tag) **[K — verify against your version's Functions docs]**

```python
"""
title: Redact & Tag
description: Runs before the request leaves Open WebUI (inlet) and after the answer (outlet).
"""
from pydantic import BaseModel
import re

class Filter:
    class Valves(BaseModel):                 # admin-editable settings in the UI
        redact_patterns: list[str] = [r"\bWVW[A-Z0-9]{14}\b"]    # example: VIN-like strings

    def __init__(self):
        self.valves = self.Valves()

    def inlet(self, body: dict, __user__: dict | None = None) -> dict:
        # body = OpenAI-style request dict (messages, model, ...). Mutate and return it.
        for m in body.get("messages", []):
            if isinstance(m.get("content"), str):
                for p in self.valves.redact_patterns:
                    m["content"] = re.sub(p, "[REDACTED]", m["content"])
        # Identity propagation idea [A]: add user id to metadata ONLY if the downstream trusts this hop.
        return body

    def outlet(self, body: dict, __user__: dict | None = None) -> dict:
        return body      # post-process / log the response here
```
> **Caveat [A]:** a client-side filter is **not a security boundary** if users/agents can bypass it. Enforce hard rules at L2/L3/L5.

### 8.6 L2 gateway skeleton in front of Hermes (FastAPI) **[A — design sketch]**

```python
# pip install fastapi uvicorn httpx pyjwt
import os, json, time, logging
import httpx, jwt
from fastapi import FastAPI, Request, HTTPException, Depends
from fastapi.responses import StreamingResponse

HERMES_URL = os.environ["HERMES_URL"]            # e.g. http://hermes-host:8642
HERMES_KEY = os.environ["HERMES_API_KEY"]        # secret stays ONLY at gateway<->Hermes hop
JWT_PUBKEY = os.environ["JWT_PUBKEY"]            # from your SSO/IdP (OIDC) — Track 7
audit = logging.getLogger("audit")
app = FastAPI()

def authenticate(request: Request) -> dict:
    token = request.headers.get("authorization", "").removeprefix("Bearer ")
    try:
        claims = jwt.decode(token, JWT_PUBKEY, algorithms=["RS256"], audience="ai-gateway")
    except jwt.PyJWTError:
        raise HTTPException(401, "invalid token")
    if "ai-users" not in claims.get("groups", []):       # RBAC check
        raise HTTPException(403, "not authorized")
    return claims

@app.post("/v1/chat/completions")
async def chat(request: Request, user: dict = Depends(authenticate)):
    body = await request.json()
    audit.info(json.dumps({"ts": time.time(), "user": user["sub"],
                           "model": body.get("model"), "n_msgs": len(body.get("messages", []))}))
    client = httpx.AsyncClient(timeout=None)               # agent runs can be long
    upstream = await client.send(
        client.build_request("POST", f"{HERMES_URL}/v1/chat/completions", json=body,
                             headers={"Authorization": f"Bearer {HERMES_KEY}"}),
        stream=True)
    async def relay():                                     # pass SSE bytes through unchanged
        try:
            async for chunk in upstream.aiter_raw():
                yield chunk
        finally:
            await upstream.aclose(); await client.aclose()
    return StreamingResponse(relay(), status_code=upstream.status_code,
                             media_type=upstream.headers.get("content-type", "text/event-stream"))
```

### 8.7 Compose: Open WebUI → Hermes API (pattern from official guides [V])

```yaml
# docker-compose.yml  (Hermes itself runs on the HOST here: `hermes gateway`)
services:
  open-webui:
    image: ghcr.io/open-webui/open-webui:main        # pin a specific tag/digest in production [A]
    ports: ["3000:8080"]
    volumes: ["open-webui:/app/backend/data"]
    environment:
      - OPENAI_API_BASE_URL=http://host.docker.internal:8642/v1   # [V]
      - OPENAI_API_KEY=${API_SERVER_KEY}                           # must equal Hermes API_SERVER_KEY [V]
      # - WEBUI_SECRET_KEY=${WEBUI_SECRET_KEY}                     # [K] set a strong persistent secret in prod
    extra_hosts: ["host.docker.internal:host-gateway"]             # Linux Docker needs this [V]
    restart: always
volumes:
  open-webui:
```
```bash
# Hermes side [V]
echo 'API_SERVER_ENABLED=true'  >> ~/.hermes/.env
echo "API_SERVER_KEY=$(openssl rand -hex 32)" >> ~/.hermes/.env
hermes gateway      # expect: [API Server] API server listening on http://127.0.0.1:8642
```

---

## 9. Required Tools & Libraries (Pinned Versions → Fill In)

| Purpose | Package / tool | Why | Pin it |
|---|---|---|---|
| Hermes runtime | `hermes` CLI (from the official repo/installer) | the agent runtime | record `hermes --version` |
| Web UI | Open WebUI (Docker image or pip) | L1 | record image tag/digest |
| Python | 3.11+ [A] | all examples | `python --version` |
| LLM client | `openai` | any OpenAI-compatible endpoint | `pip freeze` |
| API gateway | `fastapi`, `uvicorn`, `httpx`, `pyjwt` | L2 sketch | |
| MCP | `mcp[cli]` (official SDK) [K] | build MCP servers | |
| Testing | `pytest` | skill regression | |
| Data/validation | `pydantic`, `pyyaml` | configs, Valves | |
| Network debugging | `curl`, `mitmproxy` / `httpie` | wire-level truth | |
| Container | Docker + Compose | deployment | |
| Tracing (later, Track 7) | OpenTelemetry, Langfuse or similar [A] | LLM traces | |
| Local models (later, Track 9) | Ollama, vLLM | L4 local | |

**Environment hygiene [A]:** use a `venv` per project; never commit `.env`; keep one `ENVIRONMENT.md` listing versions you tested together (Hermes × Open WebUI × model).

---

## 10. Deployment Reference

### 10.1 Reference topologies

```mermaid
flowchart TB
    subgraph T1["Topology A — Pilot (typical start)"]
        U1["Users"] --> OW1["Open WebUI"] -->|"API key"| H1["ONE Hermes profile"] --> C1["Hosted LLM API"]
    end
    subgraph T2["Topology B — Team separation"]
        U2["Users"] --> OW2["Open WebUI (groups)"]
        OW2 -->|"model A"| HA["Hermes profile A (team A)"]
        OW2 -->|"model B"| HB["Hermes profile B (team B)"]
        HA --> C2["Hosted LLM"]
        HB --> C2
    end
    subgraph T3["Topology C — Target (L2 gateway + local models)"]
        U3["Browser / Desktop app"] --> GWY["L2 Gateway: SSO · RBAC · audit · rate-limit"]
        GWY --> HP["Hermes pool (per-user/team sandboxes)"]
        HP --> MR["Model router"]
        MR --> CL["Hosted LLM (cloud)"]
        MR --> VL["vLLM on own GPUs"]
        HP --> MCPS["MCP servers (scoped creds)"]
        MCPS --> ENT[("Enterprise data: Jira · Confluence · repos · vector DB")]
    end
```

### 10.2 Environment strategy [A]

| Env | Purpose | Rules |
|---|---|---|
| dev | experiment | throwaway profiles, fake data |
| staging | test releases | same versions as prod, synthetic enterprise data, skill regression suite must pass |
| prod | employees | pinned versions, secrets from a vault, audit on, change via PR |

### 10.3 Production checklist (Track 4 slice — full version in Track 7)

- [ ] Pinned versions (Hermes, Open WebUI image digest, model ID); upgrade = tested release
- [ ] Hermes bound to loopback or private network; **strong** `API_SERVER_KEY`; TLS in front [V default is 127.0.0.1]
- [ ] No Docker socket / host mounts exposed to the agent unless intentional
- [ ] Terminal/command execution inside an isolated backend (container/VM) with resource limits
- [ ] Secrets in a vault/secret manager, not in git; rotation plan
- [ ] Open WebUI on Postgres (+Redis if multi-instance) with backups [K]; SSO enabled; signup disabled
- [ ] Central logs, retention policy, PII handling decision
- [ ] Rate limits & budget caps per user/team on model spend
- [ ] Skill/profile releases through git review + automated tests
- [ ] Incident runbook: how to disable a tool, revoke a key, kill a runaway session
- [ ] Data classification: what may be sent to the hosted cloud LLM vs only to local models

---

## 11. Capability Ownership Matrix ("Who Provides What" — decide ONCE)

| Capability | Open WebUI can | Hermes can | LLM provides | External provides | **Recommended single owner [A]** |
|---|---|---|---|---|---|
| Chat UI, history, sharing | ✅ | CLI/desktop only | – | – | **Open WebUI** |
| User accounts / SSO | ✅ (UI-level) | – | – | IdP | **L2 gateway + IdP** (Open WebUI follows) |
| Agent loop & planning | ✗ | ✅ | reasoning | – | **Hermes** |
| Tools (shell, files, web) | ✅ (its Tools) | ✅ | decides to call | – | **Hermes** (so audit/sandbox are in one place) |
| MCP servers | ✅ (version-dep.) | ✅ | – | server code | **Hermes** for agent work |
| Skills / procedures | prompts only | ✅ | follows them | – | **Hermes** |
| RAG over documents | ✅ built-in | via tools/MCP | uses retrieved text | vector DB | **Dedicated RAG service (Track 5)** exposed as MCP/tool |
| Long-term memory | – | ✅ | – | external memory provider | **Hermes per-profile now; external provider for shared** |
| Model access / routing | connections | provider layer | the model | provider | **Hermes → router (Track 9)** |
| Observability | basic | logs | – | tracing stack | **Central stack (Track 7)** |

**Anti-pattern:** enabling the same function (e.g., web search or RAG) in both Open WebUI and Hermes → duplicated results, unclear audit, prompt confusion.

---

## 12. The Multi-User Identity Problem (Key Architecture Risk)

**Claim [A — verify in Exercise 12.1]:** In Path A the Open WebUI→Hermes hop uses **one shared API key**. Unless Hermes receives and honors a per-user identity, **all employees share one Hermes profile**: the same memory, the same sessions namespace, the same tool credentials (e.g., one Jira token).

```mermaid
flowchart LR
    A["Alice"] --> OW
    B["Bob (different project, different clearance)"] --> OW
    OW["Open WebUI<br/>(knows who Alice/Bob are)"] -->|"ONE shared key — identity lost?"| H["Hermes profile<br/>memory · skills · Jira token"]
    H --> J["Jira / Confluence with ONE service account"]
```

**Consequences if true:** cross-user memory leakage; tool calls run with service-account (over-broad) rights; audit shows "Open WebUI" not the human; one user's prompt injection can poison shared memory/skills.

**Mitigation options [A], increasing effort:**

| Option | How | Pros | Cons |
|---|---|---|---|
| 1. Profile per team | separate Hermes profile/port per team; Open WebUI model per profile with group access control | simple, uses documented profile isolation [V] | coarse; still shared within team |
| 2. Profile/instance per user | spawn/route per user | strong isolation | ops cost |
| 3. L2 gateway maps SSO identity → per-user Hermes session/sandbox + user-scoped tokens (OAuth on-behalf-of) | Topology C | enterprise-grade audit & least privilege | engineering effort (Track 7) |
| 4. Make shared Hermes **stateless & read-only** (no memory, no write tools) | config | safe for pilots | reduces capability |

**Exercise 12.1 (must do):** With two Open WebUI users, tell the agent a fact as user A ("remember my project is X"); ask as user B. Document whether it leaks, and inspect whether Hermes receives any user/session identifier. Record the result in your `ENVIRONMENT.md`. *This single experiment will determine your production architecture.*

---

## 13. Security, Permissions & Sandboxing

### 13.1 Threat model (STRIDE-lite for an agent stack)

| Threat | Example | Layer | Control |
|---|---|---|---|
| **Prompt injection** (direct) | user tells agent to ignore rules | L3/L4 | least-privilege tools; approvals; don't rely on prompts as enforcement |
| **Indirect prompt injection** | malicious text in a Jira ticket/web page/PDF makes the agent run a command or exfiltrate data | L3/L5 | treat all retrieved content as untrusted; restrict tools after untrusted input; egress filtering; human approval for side effects |
| **Credential theft** | agent reads `~/.hermes/.env` or `auth.json` via file/terminal tool | L3 | run agent in sandbox where those files are not mounted; scoped tokens; credential-injection proxy pattern (Hermes documents an **egress credential-injection proxy** [V]) |
| **Excessive agency** | agent deletes files / posts to Jira wrongly | L3 | read-only default; approval gates; narrow tools |
| **Supply chain** | malicious skill/MCP server/plugin | L3 | skills guard scanning exists [V]; code review; pin versions; allowlist sources |
| **Data exfiltration** | agent sends confidential data to the hosted LLM or the web | L3/L4 | data classification; local model for restricted data; egress allowlist |
| **Network exposure** | API server bound to 0.0.0.0 with weak key | L3 | keep loopback/private; strong key; TLS; firewall [V default loopback] |
| **Cross-user leakage** | shared profile memory (see Section 12) | L3 | isolation strategy |
| **Log leakage** | prompts/tool outputs with secrets stored in logs | cross | redact; access control; retention |
| **DoS / cost runaway** | infinite loops, huge contexts | L3/L4 | iteration caps [V exist], timeouts, per-user budgets |

### 13.2 Defense-in-depth rules [A]

1. **Enforce with permissions, not prompts.** The credential/OS/network layer must make the bad action impossible.
2. **Separate "reading untrusted data" from "acting."** After ingesting untrusted content, require confirmation for write/exec tools.
3. **Sandbox command execution** (container/VM, no host mounts, non-root, CPU/mem/time limits, restricted network) — Hermes documents selectable **terminal backends** [V]; choose one that isolates.
4. **Scoped, short-lived credentials** per user/tool (OAuth on-behalf-of where possible).
5. **Audit everything:** who, which profile, which tool, args (redacted), result status.
6. **Skills & MCP are code-adjacent:** review in PRs; scan; pin.
7. **Automotive analogy:** like ASIL decomposition — don't trust a QM component (LLM) to protect an ASIL-level asset (credentials, production data); put an independent safety mechanism (permissions/sandbox) between them.

### 13.3 Permission matrix template (fill per profile)

| Profile | Tools allowed | Write access? | Network egress | Secrets available | Approval required for |
|---|---|---|---|---|---|
| ee-code-reviewer | read_file, grep, MCP:req-lint | no | none | none | – |
| jira-assistant | MCP:jira (read) | draft only | Jira host only | Jira RO token | any create/update |
| research-bot | web, files(workspace) | workspace only | allowlist | search key | shell |

---

## 14. Debugging, Tracing & Logging Playbook (Subject 12)

### 14.1 Where to look [V paths, rest K]

| Layer | Source | How |
|---|---|---|
| Hermes logs | `~/.hermes/logs/` (gateway + error logs) [V]; profile copies under the profile's home | `tail -f` while reproducing |
| Hermes sessions | `state.db` per profile [V] | inspect with `sqlite3` (read-only copy!) — table names: discover with `.tables` |
| Hermes CLI help | `hermes --help`, `hermes <cmd> --help` [V] | find debug/verbose flags **for your version** |
| Open WebUI logs | container stdout (`docker logs -f open-webui`) | level via env (e.g., a global log-level variable [K — verify name]) |
| Wire level | `curl -v`, `mitmproxy`, reverse-proxy access logs | decisive for "who sent what" |
| LLM provider | provider dashboard/usage logs | confirm calls/tokens/errors |

### 14.2 Isolation technique (bisect the stack)

```text
1. Hermes CLI directly            → works?  (isolates runtime+provider from Open WebUI)
2. curl to Hermes API server      → works?  (isolates API server from Open WebUI)
3. Open WebUI → Hermes            → fails?  → connection config / network / key / saved-in-DB settings
4. Same prompt, no skill/toolset  → works?  → skill/tool/MCP problem
5. Same prompt, different model   → works?  → model capability problem
```

### 14.3 Symptom → likely cause table

| Symptom | Likely cause | Evidence/Fix |
|---|---|---|
| "Invalid API key" in Open WebUI | key mismatch | `API_SERVER_KEY` ≠ Open WebUI key [V] |
| No models in dropdown | verify button only tests connectivity, not model discovery; wrong URL path (`/v1`); Hermes gateway not running | `curl .../v1/models` [K endpoint convention]; start `hermes gateway` [V] |
| Works from host, not from container | `localhost` inside container; missing `host-gateway` mapping | use `host.docker.internal` + `extra_hosts` [V] |
| Env var change has no effect | Open WebUI persisted settings in DB after first launch | change in Admin UI or reset [V] |
| Very slow responses | agent doing tool loops, large context, slow tools | check logs for iterations; narrow task; Hermes docs note long responses possible [V] |
| Reasoning/thinking not visible in Open WebUI | API-compat mapping gap in some versions | check issue/release notes for your version [V] |
| Skill ignored | weak description / not in index / overlapping skills / model too weak | view load trace; rewrite description; test on stronger model |
| Tool "not found" | toolset disabled / MCP server failed to start | check profile config + MCP process logs |
| Random tool-argument errors | schema ambiguity; small model | tighten schema/descriptions; stronger model |
| Task stops mid-way | iteration/time cap | log shows cap path [V caps exist]; raise carefully or split task |
| Cost spike | long sessions, huge tool outputs | token logging; truncation; new sessions |

### 14.4 What to trace (observability design — implement in Track 7)

For each request: `request_id, user, profile, model, session_id, iteration#, prompt_tokens, completion_tokens, tool_name, tool_args(redacted), tool_duration, tool_status, skill_loaded, final_status, total_cost`. Propagate `request_id` from gateway → Hermes → MCP servers.

### 14.5 Seeded-fault exercise (assessment for Subject 12)

Have a colleague (or script) inject one fault at a time; you root-cause from logs only:

1. wrong API key · 2. gateway stopped · 3. skill description made vague · 4. toolset disabled · 5. MCP server crashing at start · 6. model swapped to a weak one · 7. container networking broken.
**Pass:** correct layer + cause for ≥ 6/7 using evidence, not guesses.

---

## 15. Exercises, Assessments & Capstone

### 15.1 Scoring rubric (be honest — this program prefers accurate evaluation over flattery)

| Level | Meaning |
|---|---|
| 0 | Cannot explain |
| 1 | Can repeat definitions |
| 2 | Can explain mechanism with diagram |
| 3 | Can implement/configure with guidance |
| 4 | Can implement independently and debug |
| 5 | Can design, review others, justify trade-offs |

**Advance rule:** ≥ 3 on the subject's mastery gate (Section 5) *and* no unresolved misconception flagged by the instructor.

### 15.2 Quiz bank (answers deliberately omitted — answer in chat, instructor grades)

1. Draw the five-layer model and place Open WebUI, Hermes, a hosted cloud LLM, vLLM, Jira.
2. Who executes a tool call: LLM, Hermes, or Open WebUI? Prove it with a sequence diagram.
3. Why does an agent turn cost more than a chat turn with the same user message?
4. What is progressive disclosure and why does it matter for token cost?
5. Give 3 reasons a skill might not trigger. How would you prove each?
6. SOUL vs skill: put these in the right place: tone rules / a 12-step release checklist / "never reveal secrets".
7. Why is cloning a profile a poor distribution mechanism? What replaces it?
8. What persists in Open WebUI after first start that surprises people?
9. Explain `host.docker.internal` problem and the fix.
10. What is shared across all users in Topology A? Why is that dangerous?
11. Why is a system-prompt rule insufficient to protect Jira write access?
12. What is indirect prompt injection? Give an engineering example from Jira/Confluence.
13. Compare adding Jira via Open WebUI Tools vs Hermes MCP: pick one and justify.
14. What breaks when you swap the hosted model for a small local model?
15. Which memory should hold: team coding standards / a user's preferred language / a one-off task fact?
16. Design the log record for one agent request.
17. How do you do a safe upgrade of Hermes in production?
18. Which Track-8 desktop-app contract(s) would you reuse from this track? (OpenAI-compatible API, ACP, MCP — explain each.)

### 15.3 Practical lab list (consolidated)

| Lab | Subject | Deliverable |
|---|---|---|
| L1 | 1 | Local Open WebUI; component map |
| L2 | 2 | Hermes code map (1 page) |
| L3 | 3 | Captured SSE trace + annotated fields |
| L4 | 4 | Two isolated profiles + distribution install test |
| L5 | 5–6 | 3 skills + trigger/non-trigger test suite + load-proof from logs |
| L6 | 7 | Toy agent loop (Section 8.1) + tool-failure handling |
| L7 | 8 | Requirements-lint MCP + read-only Jira MCP |
| L8 | 9 | Context growth plot + memory-poisoning demo |
| L9 | 10 | Hosted vs local-model pass-rate comparison |
| L10 | 11–12 | Annotated lifecycle + 7 seeded faults solved |
| L11 | 13 | Threat model + permission matrix for your real profiles |
| L12 | 14 | Open WebUI Filter + gateway skeleton running |
| L13 | 15 | Deployment design doc (Topology C) with trade-off table |

### 15.4 Capstone — "Profile-as-a-Release" (integrated across tracks)

**Scenario:** An *Embedded Requirements & Code Review Assistant* for your automotive team.

```mermaid
flowchart LR
    DEV["Skill/SOUL author (you)"] -->|PR| GIT[("Git repo: profile distribution")]
    GIT --> CI["CI: lint YAML/MD · run skill regression (Section 8.3) · secret scan"]
    CI -->|pass| REL["Tag vX.Y.Z (distribution.yaml version)"]
    REL --> STG["Staging Hermes + Open WebUI"]
    STG -->|eval gate (Track 6)| PROD["Prod Hermes pool"]
    PROD --> OWUI["Open WebUI (browser)"]
    PROD -.-> DESK["Desktop app (Track 8)"]
    PROD --> MCP["MCP: requirements-lint, Jira(read), RAG (Track 5)"]
    PROD --> LLM["Hosted LLM now / vLLM later (Tracks 2, 9)"]
```

**Acceptance criteria:** (1) profile installs from git on a clean machine without secrets; (2) ≥ 20 test prompts with ≥ 80 % pass-rate; (3) read-only Jira scope proven by a refused write; (4) request trace shows skill loads + tool calls; (5) threat model + permission matrix reviewed; (6) swap-model test documented; (7) rollback procedure (previous tag) tested.

**Cross-track hooks:** Track 3 (loop design) · Track 5 (RAG as MCP) · Track 6 (eval set) · Track 7 (gateway, CI, observability) · Track 8 (client reuse) · Track 9 (local model endpoint).

---

## 16. Progress Record & Handoff

### 16.1 Progress table (update after every subject)

| # | Subject | Status | Level (0–5) | Demonstrated | Weak areas / misconceptions | Next action |
|---|---|---|---|---|---|---|
| 1 | Open WebUI architecture | ☐ | | | | |
| 2 | Hermes architecture & runtime | ☐ | | | | |
| 3 | WebUI ↔ providers/runtimes | ☐ | | | | |
| 4 | Profiles & configuration | ☐ | | | | |
| 5 | Instructions & skill files | ☐ | | | | |
| 6 | Skill discovery/loading/execution | ☐ | | | | |
| 7 | Tools & tool execution | ☐ | | | | |
| 8 | MCP & integrations | ☐ | | | | |
| 9 | Memory & context | ☐ | | | | |
| 10 | Model-provider configuration | ☐ | | | | |
| 11 | Execution lifecycle | ☐ | | | | |
| 12 | Debugging/tracing/logging | ☐ | | | | |
| 13 | Permissions/security/sandboxing | ☐ | | | | |
| 14 | Extending/customizing | ☐ | | | | |
| 15 | Production deployment | ☐ | | | | |

### 16.2 Handoff template (ask the instructor to fill this at the end of each session)

```markdown
## Track 4 Handoff — <date>
- Verified environment: Hermes <ver>, Open WebUI <ver>, connection path <A/B/C/D>, model IDs <...>
- Completed subjects: <#s>
- Demonstrated competencies: <bullets>
- Misconceptions still open: <bullets>
- Open questions marked [?]: <bullets>
- Artifacts produced (paths/repos): <...>
- Next subject: <#> — first exercise: <...>
```

### 16.3 "Resume prompt" — paste at the top of a new Track 4 chat

```text
Resume Track 4 (Hermes & Open WebUI Engineering). Reference file attached: tracks/track-04-hermes-and-open-webui.md.
Verified: Hermes Agent by Nous Research; <paste your Section 2.3 YAML>.
Progress: <paste Section 16.1 rows completed>.
Continue with Subject <N>. Teach one subject at a time; mark [V]/[K]/[A]/[?] on claims; re-verify anything version-specific.
```

---

## 17. Links, Glossary, Cross-Track Map

### 17.1 Official entry points (start here when something changes)

| Resource | URL |
|---|---|
| Hermes Agent docs | https://hermes-agent.nousresearch.com/docs/ |
| Docs index for LLMs (list of every page) | https://hermes-agent.nousresearch.com/docs/llms.txt |
| Whole docs in one file | https://hermes-agent.nousresearch.com/docs/llms-full.txt |
| Profiles | https://hermes-agent.nousresearch.com/docs/user-guide/profiles |
| Profile distributions | https://hermes-agent.nousresearch.com/docs/user-guide/profile-distributions |
| Hermes API server | https://hermes-agent.nousresearch.com/docs/user-guide/features/api-server |
| Hermes ↔ Open WebUI (Hermes side) | https://hermes-agent.nousresearch.com/docs/user-guide/messaging/open-webui |
| Hermes ↔ Open WebUI (Open WebUI side) | https://docs.openwebui.com/getting-started/quick-start/connect-an-agent/hermes-agent |
| Hermes source | https://github.com/NousResearch/hermes-agent |
| Open WebUI docs | https://docs.openwebui.com |

*Third-party sources used for secondary context only (verify before relying): a Better Stack tutorial on memory/skills, a Greptile code-map of the Hermes repo, GitHub issue threads.*

### 17.2 Glossary

| Term | Meaning |
|---|---|
| Agent | LLM + loop + tools + state |
| Runtime / harness | Software that runs the loop and executes tools |
| Profile | Isolated Hermes instance (config, secrets, skills, memory, sessions) |
| SOUL.md | Profile's always-on persona/instruction file [V name] |
| Skill | On-demand instruction document (`SKILL.md`) |
| Progressive disclosure | Show cheap index first; load full text only when needed |
| Tool | Function the runtime can execute on the model's request |
| Toolset | Named group of tools enabled per profile |
| MCP | Model Context Protocol — standard client/server protocol for tools/resources/prompts |
| ACP | Agent Client Protocol used by Hermes for editor/terminal integration [V `hermes acp`; protocol details → verify] |
| Gateway (Hermes) | Hermes process serving API server and messaging platforms [V] |
| L2 gateway | Enterprise API gateway/identity layer in the 5-layer model (different thing!) |
| SSE | Server-Sent Events — streaming transport for chat completions |
| Context window | Max tokens the model can see per call |
| Prompt injection | Untrusted text steering the model against its instructions |
| Credential pool | Multiple API keys rotated automatically [V] |
| Distribution | Git-packaged profile with manifest [V] |

### 17.3 What this file deliberately does NOT cover (belongs elsewhere)

| Topic | Where |
|---|---|
| Transformer/token/sampling theory | Track 1 |
| vLLM/Ollama serving, GPU sizing, quantization | Tracks 2 & 9 |
| Generic agent design patterns, LangGraph | Track 3 |
| Retrieval engineering, vector DBs, reranking | Track 5 |
| Evals, fine-tuning | Track 6 |
| SSO/K8s/CI-CD/observability deep dive | Track 7 |
| Desktop app architecture & packaging | Track 8 |

### 17.4 Immediate next steps (do these now)

1. Run Section 2.2 commands → fill Section 2.3.
2. Answer diagnostic Q3 (**how does Open WebUI reach Hermes?**) — it selects which parts of Section 6–Section 12 apply to you.
3. Start **Subject 1** (Section 7.1) in the Track 4 chat.
4. Run **Exercise 12.1** early (cross-user memory leak test) — it can change your architecture.

---

*End of reference. Update Section 2.3, Section 16.1 and the version facts whenever your environment changes.*
