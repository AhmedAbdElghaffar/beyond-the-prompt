# Project Context — AI Engineering, AI Systems, Forward Deployed and AI Product Roles

Version 2 — 2026-12-20. Generic context for any learner and any AI tutor using this program. Companion to `tutor/ProjectGoal.md`.

## 1. Who this program is for

Software engineers who want to move into an AI role within 1 to 3 months:

- **Primary:** experienced engineers (about 4-10 years) from any software domain, especially regulated industries. They already have requirements, testing, debugging, architecture and delivery experience.
- **Secondary:** juniors and people from neighbouring roles.

**Assumed:** Python, Git, the command line, basic HTTP and SQL.
**Not assumed:** ML or deep learning, LLM internals, backend/web development at production level, cloud and DevOps, GPU infrastructure, production AI architecture, AI product management.

## 2. Target roles

| Code | Role family | What the job is about |
|---|---|---|
| AIE | AI Engineer | Building AI features: prompts, agents, retrieval, evals, backend integration |
| SYS | AI Systems / Transformation Engineer | Running and growing the company's AI platform: front end, agent harness, models, identity, security, onboarding of teams, governance. Often the company's **AI platform admin** |
| FDE | Forward Deployed Engineer | Owning a customer's (or internal team's) problem end to end: discovery, build, integration, deployment, value |
| PO | AI Product Owner / product leadership | Choosing, shaping and accepting AI use cases; business case, metrics, adoption |

The topic-by-role matrix (depth per topic) is in `book/Appendix-A-Role-Guide.md`.

## 3. A typical company AI platform (what the learner will run or build on)

Most companies adopting AI start with something like this, and the lab platform reproduces it:

- A **chat front end** for employees (for example Open WebUI): users and groups, model access per group, connections to model providers and agent runtimes, filters, knowledge collections.
- An **agent harness / runtime** (in the labs: Hermes Agent): one or more agent instances (profiles) per team or customer, each with identity instructions, skills, memory settings, tools, MCP servers and a sandbox for code execution, exposed through an OpenAI-compatible API.
- **Models:** hosted model APIs for most tasks; possibly small open-weight models locally (for example via Ollama) for confidential or cheap tasks; later a model gateway with aliases and routing rules.
- **Enterprise data access:** documents, requirements tools, issue trackers and code, reached through retrieval and MCP servers, with access boundaries between teams and customers.
- **Operations:** single sign-on, per-team folders for uploads and downloads, backups, cleanup jobs, logs, key rotation.

Typical real-world lessons (taught as anonymized patterns in the book): users who can change shared skills or memory can change behaviour for everyone; cloned agent instances inherit memory and skills from their source; a "Stop" button in the front end may not stop the agent run; a routine cleanup job can delete a directory that another container uses as a mount point; reference material must be made read-only to the agent.

## 4. Long-term company AI vision (typical)

- Company-owned GPU servers and private open-weight models next to hosted providers (hybrid routing by data classification).
- Agents and reusable skills per team, orchestrated centrally (see the case study in Chapter 11).
- Enterprise knowledge systems with permission-aware retrieval.
- A desktop assistant with controlled access to local files and tools.
- Governance: AI policy, risk classification, audit.

## 5. Reference enterprise AI architecture

| Layer | Examples |
|---|---|
| 1 Employee interface | Chat front end, desktop app, IDE integrations |
| 2 API gateway and identity | API gateway, FastAPI services, SSO/OIDC, RBAC, rate limiting, audit |
| 3 AI orchestration | Agent harnesses/runtimes, workflows, tools, MCP, skills, memory, RAG orchestration |
| 4 Model serving | Hosted APIs, open-weight models, Ollama, vLLM, quantization, LoRA adapters |
| 5 Enterprise data | Documents, requirements, source code, databases, Git, issue trackers, wikis |

Logical responsibilities, not mandatory products.

## 6. The thirteen tracks (deep reference)

| # | Track | Main book chapter |
|---|---|---|
| 1 | AI, ML & LLM Fundamentals | 2 |
| 2 | LLM Engineering & Deployment | 2, 7 |
| 3 | AI Agent Engineering | 4 |
| 4 | Harness Engineering with Hermes & Open WebUI | 7 |
| 5 | Advanced RAG & Enterprise Knowledge | 5 |
| 6 | Model Specialization, Fine-Tuning & Evaluation | 6 |
| 7 | Production AI & Enterprise Architecture | 8 |
| 8 | AI Harness & Desktop Application Development | 7 (Aware) |
| 9 | Local AI Platform & Infrastructure | 7 |
| 10 | Software Engineering & Enterprise Integration | 3 |
| 11 | Cloud, DevOps & Deployment | 8 |
| 12 | Forward Deployed Engineering & Solution Delivery | 9 |
| 13 | AI Product, Strategy & Transformation Leadership | 10 |

Track boundaries: model engineering (2), production architecture and governance (7), desktop harness (8), private infrastructure (9), application engineering (10), operations (11), delivery (12), product and leadership (13). Tracks reference each other instead of repeating lessons.

## 7. Competency model

1. **AI engineering:** models, agents, MCP, RAG, evals.
2. **Software engineering:** APIs, data, integration, tests.
3. **Infrastructure:** deploy, operate, secure, cost.
4. **Systems architecture:** designs that fit real constraints, ADRs.
5. **Customer-facing delivery:** discovery, requirements, demo, acceptance.
6. **Product and leadership:** prioritize, justify, govern, lead adoption.

Learners are evaluated on demonstrated capability (working labs, real outcomes), not on the number of technologies studied.

## 8. The lab platform (practical capstone)

**Northwind Mobility (fictional):** a supplier of embedded EV-charging and powertrain software with two confidential customer projects. The learner, as AI platform engineer, builds and runs:

- a traceability API over synthetic requirements, tests, trace links and issues;
- an own agent and an MCP server exposing that data to any harness;
- permission-aware retrieval over specification documents (including a planted prompt injection);
- an eval suite with regression gates;
- the platform: chat front end, Hermes agent instances, model gateway with a confidential-data rule, local model;
- a secured deployment with SSO notes, backups and a runbook;
- a simulated delivery engagement, a use-case portfolio and business case, and an orchestrator design.

Each lab also has an "apply at your company" variant. Contract: `labkit/CONTRACT.md`.

## 9. Evidence labels

REAL, REAL-SANITIZED, SIMULATED, PLANNED, on every portfolio item and interview story.
