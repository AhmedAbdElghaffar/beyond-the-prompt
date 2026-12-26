# Chapter 7 — The AI Platform: Chat Front End, Agent Harness, Gateway, Local Models

> **Roles and depth:** AIE U · SYS O · FDE U · PO A
> **Hours:** AIE 8 · SYS 16 · FDE 8 · PO 2
> **Labs:** Lab 07 full (SYS) · Lab 07 steps 1-5 (AIE, FDE) · Lab 07 step 7 + onboarding checklist (PO)

## Why it matters for the roles

Most companies adopting AI end up with the same shape: one chat front end for everyone, one or more agent runtimes for specialised assistants, a mix of hosted and local models, and a person or small team who keeps it running, safe and affordable. That person is the **AI platform admin**. The title may be AI Systems Engineer, AI Platform Engineer or AI Transformation Engineer, but the job is the same: decide what runs where, who can see what, and how a new team gets onboarded without breaking the others.

| Role | What you are expected to do with the platform |
|---|---|
| **AIE** | Plug your agents, tools and retrieval into it; know its limits (identity, streaming, cancellation) so your feature works in it |
| **SYS** | Own it: install, configure, secure, monitor, upgrade; onboard teams; route models; keep data boundaries enforced |
| **FDE** | Deploy into the customer's platform or bring a small one; know what to ask about their front end, identity and model access |
| **PO** | Know what the platform can and can't do, what a new use case costs to onboard, and which decisions belong to the admin |

## Core

### 1. The platform in layers

Use the five-layer reference architecture from the track files. Every product you meet fits into one or two layers; knowing which layer it belongs to tells you what it can and can't solve.

```mermaid
flowchart TB
  subgraph L1[1 Interface]
    OW[Chat front end<br/>e.g. Open WebUI]
    IDE[IDE / desktop harness]
  end
  subgraph L2[2 Gateway and identity]
    SSO[SSO / identity provider]
    GW[Model gateway<br/>aliases, routing, usage]
  end
  subgraph L3[3 Orchestration]
    AH[Agent harness<br/>e.g. Hermes: instances, skills, memory, sandbox]
    AG[Own agent services]
    MCP[MCP servers / tools]
  end
  subgraph L4[4 Model serving]
    HOST[Hosted model APIs]
    LOC[Local inference<br/>Ollama / vLLM]
  end
  subgraph L5[5 Enterprise data]
    D[Requirements, tests, issues, documents, code]
  end
  OW --> SSO
  OW --> GW
  OW --> AH
  IDE --> AH
  AH --> GW
  AG --> GW
  AH --> MCP
  AG --> MCP
  MCP --> D
  GW --> HOST
  GW --> LOC
```

**Hosting the harness is not hosting the model.** Running an agent runtime on your own server does not make the model local. If the harness calls a hosted model API, your prompts and the data in them leave the network. Only the model serving layer decides that. Many "we run it on-premise" claims fail on exactly this point.

### 2. The chat front end

The front end is where most employees meet AI. Open WebUI is a common self-hosted choice; others work similarly. What the admin configures:

| Area | What it controls | Admin decisions |
|---|---|---|
| **Authentication** | Who can log in | SSO (OIDC/OAuth) against the organisation identity provider; disable self-signup; admin-created or group-synced accounts |
| **Users and groups** | Who belongs to which team | Groups per team or project; mirror the identity provider's groups where possible |
| **Connections** | Which backends it can call | OpenAI-compatible endpoints: the model gateway and agent harness APIs. One key per connection, stored server-side |
| **Model entries** | What users can pick | Each entry = a backend model or agent + system prompt + description + **visibility per group** |
| **Functions/filters** | Code that runs before or after each request | Pre-processing (e.g. copy uploads to the agent's sandbox, add context), post-processing (e.g. mask identifiers) |
| **Knowledge** | Built-in document collections (front-end RAG) | Which collections, attached to which model, visible to whom |
| **Usage data** | Chats, feedback, token counts | Retention, export, who may read chats |

Things that surprise new admins:

- **Front-end settings may live in its database, not in environment variables.** After the first start, changing an env var may do nothing; change it in the admin UI. [VERIFY for your version]
- **Front-end RAG and the agent's data are different paths.** A knowledge collection attached in the front end gives *the front end* extracted text to add to the prompt. An agent behind it does not automatically get those files on its own disk or tools. If the agent must read files, you need a bridge (a filter that copies or syncs them into the agent's workspace).
- **Hiding a model is not access control on its data.** If an agent can reach project B's data through its tools, hiding the agent from bob's group helps, but the real boundary must be in the tools and data services (Chapter 5, Chapter 8).
- **The end user's identity may not reach the backend.** The front end calls backends with *its own* key. Unless it forwards user headers, every request looks like the same caller to the gateway and the agent. [VERIFY header forwarding in your version]

### 3. The agent harness

A chat front end sends a conversation to a model. An **agent harness** wraps a model in a loop with tools, memory, files and rules, and exposes the result as a "model" the front end can call. Coding agents, desktop assistants and server-side agent runtimes are all harnesses.

Concepts you will meet in any harness, and the decision each one forces on the admin:

| Concept | What it is | Admin decision |
|---|---|---|
| **Instance / profile** | An independent agent with its own config, keys, memory, skills, sessions | One per team or engagement whose data must not mix |
| **Identity file** (system prompt, e.g. `SOUL.md`) | Who the agent is, its rules, its boundaries | Who may edit it; version it in git; deploy it, don't hand-edit on the server |
| **Skills** | Procedures and reference material the agent loads on demand ("progressive disclosure": it sees a list, loads the full text when needed) | Which skills per instance; who may create or edit them; lock reference material read-only |
| **Memory** | Facts the agent saves and re-injects into future prompts | Off, per user, or shared; shared memory reaches *every* user of the instance |
| **Tools / MCP servers** | What the agent can do and read | Least privilege; read-only by default; writes need confirmation |
| **Sandbox** | Where the agent's commands run | A container, not the host; mount only what this instance may see |
| **API server** | OpenAI-compatible endpoint the front end calls | One key per instance; bind to localhost or an internal interface only |
| **Scheduled jobs** | Agent runs on a timer (reports, checks) | Who sees the output; cost; failure alerts |
| **Model provider** | Which model the harness calls | Point it at your gateway, not directly at a provider, so routing and logging stay central |

```mermaid
sequenceDiagram
  participant U as Engineer (alice)
  participant F as Chat front end
  participant H as Agent harness instance
  participant G as Model gateway
  participant M as MCP server (tools)
  participant D as Data services
  U->>F: "Coverage review for my project"
  F->>H: POST /v1/chat/completions (instance key, full history)
  H->>G: model call (identity file + skill list + history)
  G-->>H: tool call: get_coverage(project)
  H->>M: get_coverage
  M->>D: query filtered by allowed projects
  D-->>M: coverage
  M-->>H: result
  H->>G: model call with result
  G-->>H: final answer
  H-->>F: answer (streamed)
  F-->>U: table + IDs
```

Note the arrow from the harness to the MCP server: **whose identity does the MCP server see?** Often the instance's, not alice's. If one instance serves several projects, you need the end user's identity passed through every hop, or you need one instance per project. Many platforms choose the second because it is simpler to prove.

> **Lab harness (Hermes):** The labs use Hermes Agent (Nous Research, open source) as the harness. In Hermes terms: an instance is a **profile** (`~/.hermes/profiles/<name>/`, created with `hermes profile create <name>`), the identity file is `SOUL.md`, skills live under `skills/<category>/<name>/SKILL.md`, memory and user-profile switches are in `config.yaml`, the sandbox is the **terminal backend** (Docker), and the OpenAI-compatible API is enabled with `API_SERVER_ENABLED` and `API_SERVER_KEY` (default `127.0.0.1:8642`). One gateway process can serve several profiles. Exact keys and commands change between versions. [VERIFY 2026-12 against `hermes --help` and the official docs]

### 4. The model gateway

A gateway is one OpenAI-compatible endpoint in front of all models. Clients (front end, harnesses, your services) only know **aliases**; the gateway maps an alias to real backends.

What it gives the admin:

1. **Swap models without touching clients.** Change the alias table, not twenty configs.
2. **Enforce data classification centrally.** Confidential → local backends only, whatever the client asks for.
3. **Fallback.** Hosted provider rate-limited or down → next backend in the list (of the same classification).
4. **Usage and budgets** per user, team and alias.
5. **One place for keys.** Provider keys live in the gateway, not in every tool.

```yaml
# [PROTO] labkit/services/gateway/aliases.yaml (excerpt)
aliases:
  nw-default:            # general questions: hosted first, local fallback
    backends:
      - {name: hosted-main,  location: hosted, model: <hosted-model-id>, base_url: ${NW_HOSTED_BASE_URL}}
      - {name: local-ollama, location: local,  model: <local-model-id>,  base_url: http://ollama:11434/v1}
  nw-confidential:       # project data: never leaves the network
    classification: confidential
    backends:
      - {name: local-ollama, location: local, model: <local-model-id>, base_url: http://ollama:11434/v1}
```

The rule that matters, in code rather than in a prompt:

```python
# [PROTO] labkit/services/gateway/app.py (excerpt)
def classify(body: dict, header: str | None, alias_cfg: dict) -> str:
    """Strictest of alias label, request header and request metadata. Unknown label -> confidential."""
    levels = ["public", "internal", "confidential"]
    found = [alias_cfg.get("classification", "internal"),
             (header or "internal").lower(),
             str((body.get("metadata") or {}).get("classification", "internal")).lower()]
    found = [f if f in levels else "confidential" for f in found]
    return max(found, key=levels.index)

def allowed_backends(alias_cfg: dict, classification: str) -> list[dict]:
    backends = alias_cfg.get("backends", [])
    return [b for b in backends if b["location"] == "local"] if classification == "confidential" else backends
```

Two properties to test (lab 07, step 3): a confidential request **never** reaches a hosted backend, and when the local backend is down it **fails closed** (error), not open (silent hosted call).

> Open-source gateways exist (some are full products with budgets, key management and dashboards). Build the small one in the lab to understand it; adopt a maintained one for production after checking its license and which features are paid. [VERIFY current options]

### 5. Local inference

Local inference means the model weights run on hardware you control. The usual engines:

| Engine | Strength | Typical use |
|---|---|---|
| **Ollama** | Simple install, model library, OpenAI-compatible API at `:11434/v1` | Labs, single users, small teams, CPU or one GPU |
| **vLLM** | High throughput through continuous batching and efficient KV-cache memory management; OpenAI-compatible server | Many concurrent users on GPUs |
| Others (vendor containers, llama.cpp server, TGI) | Packaging, specific hardware, CPU efficiency | Depends on environment [VERIFY] |

**When local makes sense:** data that may not leave the network, steady high volume, predictable cost, offline or air-gapped sites. **When it doesn't:** low volume, tasks that need the strongest models, no one to operate GPUs. Most companies end up **hybrid**, routed by data class and task.

**Sizing for a team: the master equation**

```
VRAM ≈ weights + KV cache (all concurrent sequences) + activations/workspace + engine overhead + margin
weights  = parameters × bytes per parameter        (FP16 = 2, 8-bit = 1, 4-bit ≈ 0.55-0.6)
KV/token = 2 × layers × kv_heads × head_dim × bytes per element
KV total = KV/token × context tokens × concurrent sequences
```

```python
# [EDU] rough sizing; read layers/kv_heads/head_dim from the model's config.json [VERIFY per model]
def vram_gib(params_b, bytes_per_param, layers, kv_heads, head_dim, ctx_tokens, concurrent,
             kv_bytes=2, overhead_gib=2.0, margin=0.15):
    weights = params_b * 1e9 * bytes_per_param
    kv = 2 * layers * kv_heads * head_dim * kv_bytes * ctx_tokens * concurrent
    return (weights + kv) / 2**30 * (1 + margin) + overhead_gib

# An 8B-class model (32 layers, 8 KV heads, head_dim 128), 8k context:
print(round(vram_gib(8, 2.0, 32, 8, 128, 8192, concurrent=8), 1))   # FP16 weights   -> ~28.3 GiB
print(round(vram_gib(8, 0.58, 32, 8, 128, 8192, concurrent=8), 1))  # 4-bit weights  -> ~16.2 GiB
```

How to turn users into concurrency: 40 engineers do not all type at once. Measure, but a first assumption is that 10-20% are active in the busy hour and each active user has a request in flight a fraction of the time, so 4-8 concurrent sequences for 40 people. **Context length × concurrency drives the KV cache**; for agents with long contexts it can exceed the weights.

Speed: generating each token reads the whole model from memory, so single-stream speed is roughly bounded by `memory bandwidth / model bytes`. Batching many users shares that read, which is why throughput engines matter for teams. All numbers here are estimates: **benchmark on the real hardware with your real prompt lengths.**

### 6. The multi-user identity problem

Every hop can lose the end user:

| Hop | Typical identity seen | Risk |
|---|---|---|
| User → front end | The real user (SSO) | — |
| Front end → gateway / harness | The front end's service key | All users look the same; per-user budgets and audit impossible |
| Harness → model | The harness's provider key | Usage not attributable per team if keys are shared |
| Harness → MCP / data | The instance's identity | One instance serving two projects can leak across them |

Options, from simplest to hardest to get right:

1. **One instance per data boundary** (per team/project), visible only to that group, with its own keys and mounts. Easy to explain and test. Costs more instances.
2. **Forward the user** (headers from the front end, propagated by the harness to tools) and filter in every data service. Needs every hop to cooperate and every hop to be tested.
3. **Signed context** (the gateway or a filter issues a short-lived token naming the user and allowed projects; tools verify it). The cleanest design, more engineering. Chapter 11 shows it in a multi-tenant supervisor case study.

### 7. Operating the platform: lessons as patterns

These are well-known operating patterns for shared agent platforms. Each one looks small and costs days when missed.

| Pattern | What happens | Control |
|---|---|---|
| **Shared storage between instances** | Files written for one team's agent are readable by another team's agent | One storage path per instance, mounted read-only where the agent only reads; test it with a second instance |
| **Cancellation not propagated** | The client disconnects, but the server-side run keeps going and keeps spending tokens | Verify that cancel reaches the backend on your versions; set server-side time and step limits; make retries idempotent |
| **Shared jobs miss new tenants** | Backups, retention and key rotation run from a hand-kept list; a new instance is not on it, so it is never backed up or never cleaned | Generate job targets from one tenant registry; add a "new tenant" checklist; alert when an instance has no recent backup |
| **New instance copied from a live one** | A copied configuration brings state and secrets with it: memory, connectors, keys | Build instances from a clean template; never copy a production instance; review the diff before go-live |
| **Shared, writable agent memory** | With memory or skill editing on, one user's instruction changes behaviour for everyone, including wrong or malicious instructions (memory poisoning) | Decide per instance; review changes; version and back up memory and skills |
| **Write access the agent does not need** | The agent "improves" a file it should only read | Least privilege at file-system level (read-only mounts, ownership), not only by instruction |
| **Restarts during long runs** | A config change needs a restart; a graceful drain waits for long runs, a hard restart cuts everyone's turn | Know which restart does what; schedule restarts; announce them |
| **Settings in two places** | Env file says one thing, the front end's database another | One source of truth per setting; document which |

### 8. Onboarding a team: the checklist

```markdown
## Onboarding: <team> / <use case>
- [ ] Use case and owner named; data classes involved (public / internal / confidential)
- [ ] Data boundary decided: own instance? (yes if its data must not mix with another team's)
- [ ] Group created in the identity provider and the front end; members added
- [ ] Model alias chosen per data class (confidential -> local-only alias)
- [ ] Instance created fresh (not cloned) with its own identity file, keys, upload folder, sandbox mount
- [ ] Memory and skill-editing policy decided and set; reference material locked read-only
- [ ] Tools/MCP servers: least privilege, read-only by default, writes need confirmation
- [ ] Front-end model entry: description, system prompt, visibility = this group only
- [ ] Shared jobs updated: cleanup exclusions, backups, download/file mounts, monitoring
- [ ] Eval set (20-30 cases incl. access-control cases) passes; report stored
- [ ] Budget per month set at the gateway; usage dashboard shows the team
- [ ] Users told: what it is for, what not to paste, how to report a bad answer, how to cancel a long run
- [ ] Runbook updated; rollback = remove model entry + disable instance
```

## Worked example

**Northwind Mobility (fictional): onboarding the PRJ-A charging team.**

The charging team (customer A's project) wants an assistant for coverage reviews and test drafts. Customer A's contract forbids sending project data outside Northwind. The admin decides:

1. **Boundary:** a dedicated harness instance `nw-prj-a`, visible only to group `prj-a`. PRJ-B gets its own instance later. Reason: proving isolation per instance is simpler than proving per-user filtering through every hop.
2. **Models:** alias `nw-confidential` (local only). A general hosted alias stays available in a separate "General assistant" entry with no project tools, for questions without project data.
3. **Data path:** the instance's MCP server only exposes PRJ-A (server-side filter), uploads go to `/exchange/nw-prj-a/` mounted read-only, outputs to the instance's own folder.
4. **Behaviour:** identity file with source-first and data-is-not-instructions rules; one skill (`requirement-coverage-review`); memory off; skill editing off for users; reference specs locked read-only.
5. **Evidence:** lab 06 suite with 8 ACL and 4 injection cases passes on this instance; report stored with model and skill versions.
6. **Capacity:** 25 engineers, 4-6 concurrent requests expected; a 4-bit 8B-class model with 8k context fits in about 16 GiB by estimate; measured on the actual GPU before go-live.
7. **Operations:** instance added to the tenant registry, so backup and retention jobs pick it up; budget alert set; team briefed on time limits for long runs and on planned restarts.

## Regulated engineering

> **Regulated engineering:** The platform is where confidentiality between customers is won or lost. Customer contracts in regulated industries often restrict where data is processed and who can see it; prove it per instance with tests, not with a policy document. Keep the platform configuration (identity files, skills, aliases, mounts) under version control with reviews, because a skill edit is a change to a tool used in development. Record which model and skill versions produced an output that entered a work product. Prefer local models for confidential project data, and keep the hosted/local decision in the gateway where it is auditable. When an agent's output can enter safety-relevant work (tests, requirements, reviews), make the human verification step visible in the workflow (DRAFT marking, named reviewer) and keep the eval reports per configuration (Chapter 6).

## Lab harness (Hermes)

How the generic concepts map in the lab:

| Generic concept | Hermes (lab) | Lab kit file |
|---|---|---|
| Instance | Profile `northwind-eng` | `deploy/hermes/README.md` |
| Identity file | `SOUL.md` | `deploy/hermes/SOUL.md` |
| Skill | `skills/engineering/requirement-coverage-review/SKILL.md` | `deploy/hermes/skills/...` |
| Memory policy | `memory.memory_enabled: false` | `deploy/hermes/config-snippets.yaml` |
| Sandbox + per-instance upload folder | Docker terminal backend + one read-only mount | `config-snippets.yaml` |
| Tools | MCP server `northwind` (streamable HTTP) | `config-snippets.yaml`, `services/mcp_server/` |
| Model via gateway | Custom OpenAI-compatible provider → `nw-confidential` | `config-snippets.yaml` |
| API for the front end | `API_SERVER_ENABLED`, `API_SERVER_KEY`, port 8642 | `deploy/hermes/env.example` |

Practical notes: create profiles fresh rather than cloning; keep the profile's `.env` at mode 600; the API listens on localhost by default, so a front end in Docker needs a route to the host; check that the sandbox cannot read the host's `.env`. All key names: [VERIFY 2026-12].

## Lab

**`labkit/labs/lab-07-platform.md`** — Run the AI platform as its admin.

1. Start the stack (tracehub, retrieval, MCP server, gateway, agent, Ollama, Open WebUI) and check each layer bottom-up.
2. Prove the classification rule: confidential stays local and fails closed.
3. Configure the front end: groups, model entries per group, a knowledge collection, usage.
4. Add the Hermes instance with identity file, skill, sandbox and MCP server; answer a coverage question.
5. Break it on purpose: cancellation, shared memory, skill editing, shared storage, a tenant missing from the backup job.
6. Onboard a fictional team with the checklist.

Expected result: a working platform where each group sees only its models, confidential requests provably stay local, and five written operations notes. **Apply it in a real organisation:** draw your organisation's AI setup on the layer diagram and list where "confidential" is actually enforced.

## Wider view

- **Desktop and IDE harnesses** (coding agents, desktop assistants) are harnesses on the user's machine: same concepts (tools, permissions, sandbox), but the "server" is a laptop with the user's files. Their admin questions are which tools are allowed, which folders, and which models.
- **Scaling the platform:** multiple front-end replicas need a shared database and session store; multiple GPUs need tensor or pipeline parallelism for large models, or several replicas of smaller ones behind the gateway; Kubernetes helps when you have many services and replicas, and is overhead when you have five containers.
- **Model selection** is a process: shortlist by license, size and language/code ability; run your eval suite; check hardware fit; pilot. Model names change monthly; the process doesn't. [VERIFY current models and licenses]
- **Licensing:** "open-weight" licenses differ (commercial use, user-count thresholds, attribution, field-of-use limits). Read each one before deploying.
- **Responses-style APIs and reasoning output:** some harnesses expose richer APIs (tool history across turns, reasoning traces). How faithfully a front end shows them depends on both versions.

## Common mistakes

- Believing "we host the agent, so data stays internal" while the agent calls a hosted model.
- One agent instance with tools for several customers' data, protected only by its prompt.
- Cloning an instance for a new team and shipping the old team's memory with it.
- Leaving skill editing and shared memory on without anyone reviewing changes.
- Configuring the front end by env vars after it stored its own settings.
- Assuming the end user's identity reaches the tools.
- Pointing harnesses directly at providers, so nobody knows the total usage or can switch models in one place.
- A confidential route that silently falls back to a hosted model when the local one is down.
- Sizing GPUs by model size only and forgetting KV cache × context × concurrency.
- No onboarding checklist, so every new team breaks one shared job.

## What interviewers ask

1. **(SYS) "Design an internal AI platform for 500 engineers across confidential customer projects."** — Layers; SSO and groups; front end with per-group model entries; gateway with aliases and classification rule; harness instances per data boundary; MCP tools with server-side filtering; local inference for confidential data, hosted for general; evals and usage per team; onboarding checklist.
2. **"What is the difference between hosting an agent and hosting a model?"** — The harness runs the loop and tools; the model serving layer decides where inference (and the data in prompts) runs. Self-hosting the harness with a hosted model still sends data out.
3. **"Why a model gateway?"** — Aliases decouple clients from models, central classification rule, fallback, usage and budgets, one place for keys and audit.
4. **"How do you size GPUs for a team?"** — Weights by precision + KV cache (layers × KV heads × head dim × context × concurrency) + overhead + margin; estimate concurrency from usage; benchmark on the real hardware.
5. **"Ollama or vLLM?"** — Ollama for simplicity and small scale; vLLM for throughput with many concurrent users on GPUs; both OpenAI-compatible behind the gateway.
6. **"A user says the assistant knew another team's internal fact. How do you investigate?"** — Check shared memory, shared skills, cloned instances, shared upload mounts, front-end knowledge visibility, tool filters; reproduce with an ACL eval case; fix in code or isolation; add the case permanently.
7. **"How do you onboard a new team safely?"** — Walk through the checklist: boundary, group, alias, fresh instance, policies, shared jobs, eval with ACL cases, budget, user briefing, runbook.
8. **(FDE) "What do you ask about a customer's existing AI setup on day one?"** — Front end and identity, model access and data terms, where data may be processed, existing agents/tools, who administers it, how changes are approved.
9. **(PO) "What does it cost to add a use case to the platform?"** — Onboarding effort (instance, tools, eval set, briefing), model usage per month at the gateway, and ongoing review time; much less than a new standalone app if the platform exists.

## If you are newer

You don't need to run a GPU cluster to learn this. Do lab 07 on a laptop with a small local model; the concepts (layers, aliases, instances, sandbox, per-team boundaries) are the same at any scale. Focus on the identity table in section 6: being able to say where the user's identity gets lost is a senior-level insight.

## Go deeper

| Topic | Track file | Section |
|---|---|---|
| Hermes verified facts (profiles, skills, API server) | `tracks/track-04-hermes-and-open-webui.md` | Section 4 |
| One request end to end | `tracks/track-04-hermes-and-open-webui.md` | Section 6 |
| Capability ownership (who provides what) | `tracks/track-04-hermes-and-open-webui.md` | Section 11 |
| Multi-user identity problem | `tracks/track-04-hermes-and-open-webui.md` | Section 12 |
| Security, permissions, sandboxing | `tracks/track-04-hermes-and-open-webui.md` | Section 13 |
| Debugging and logging playbook | `tracks/track-04-hermes-and-open-webui.md` | Section 14 |
| Harness core concepts | `tracks/track-08-ai-harness-and-desktop-apps.md` | Section 2 |
| Permission model, approval and cancel sequences | `tracks/track-08-ai-harness-and-desktop-apps.md` | Section 5.6, Section 6 |
| Hosted vs local inference | `tracks/track-09-local-ai-infrastructure.md` | Section 4 |
| Sizing math and calculator | `tracks/track-09-local-ai-infrastructure.md` | Section 7 |
| Inference engines | `tracks/track-09-local-ai-infrastructure.md` | Section 9 |
| Serving APIs and the gateway | `tracks/track-09-local-ai-infrastructure.md` | Section 10 |
| Routing, fallback, hybrid | `tracks/track-09-local-ai-infrastructure.md` | Section 11 |
| Multi-GPU and scaling (later) | `tracks/track-09-local-ai-infrastructure.md` | Section 12 |
| KV cache, batching, concurrency | `tracks/track-02-llm-engineering-and-deployment.md` | Module 9 |
