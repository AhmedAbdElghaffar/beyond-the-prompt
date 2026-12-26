# Appendix C — Book-to-Track Cross Reference and the Path After the Book

The thirteen track files (`tracks/track-*.md`, next to the `book/` folder) are the deep reference. Each starts with a **Fast-Track map**: which roles need it (Roles), what the book relies on (Must), what is useful (Should), and long-term depth (Later). This appendix collects them.

## C.1 By chapter

| Chapter | Track file | Must sections | Roles that go deep |
|---|---|---|---|
| 1 Roles and the AI company | `tracks/track-12-forward-deployed-engineering.md` · `tracks/track-13-ai-product-leadership.md` | Track 12 Section 4 Topic 1, Section 2 · Track 13 operating model and roles | all |
| 2 How LLMs work | `tracks/track-01-ai-ml-llm-fundamentals.md` | M7 tokens/embeddings, M8 context, M9 pretraining vs instruction tuning, M10 inference/sampling, M11 parameter memory | AIE, SYS, FDE |
| 2 How LLMs work | `tracks/track-02-llm-engineering-and-deployment.md` | Mod. 1 proprietary vs open-weight, Mod. 3 formats/quantization, Mod. 4.3-4.4 VRAM, Mod. 9.1-9.3 KV cache/concurrency, Mod. 11.1-11.3 sizing | SYS |
| 3 Backend and integration | `tracks/track-10-software-engineering-and-integration.md` | Section 7 backend, Section 8 databases, Section 10 enterprise integration (Section 6 Python is reference only) | AIE, FDE |
| 4 Agents, tools and MCP | `tracks/track-03-ai-agent-engineering.md` | Section 5-8 agent vs chatbot, prompts, tool calling, loop · Section 13 errors · Section 16 MCP · Section 17 security | AIE, FDE, SYS (MCP) |
| 5 RAG and knowledge | `tracks/track-05-rag-and-enterprise-knowledge.md` | Section 4.1-4.4 · Subjects 1-2, 4, 5, 8, 12, 13, 14 · Section 9 eval harness | AIE, FDE, SYS |
| 6 Evals, reliability, cost | `tracks/track-06-fine-tuning-and-evaluation.md` | Modules 1, 2, 4, 11, 12, 14 | AIE, FDE, SYS; PO for acceptance |
| 7 The AI platform | `tracks/track-04-hermes-and-open-webui.md` | Section 4 verified facts, Section 6 master flow, Section 11 ownership matrix, Section 12 multi-user identity | SYS |
| 7 The AI platform | `tracks/track-09-local-ai-infrastructure.md` | Section 4 hosted vs local, Section 7 sizing math, Section 9 engines, Section 10 gateway, Section 11 routing | SYS |
| 7 The AI platform | `tracks/track-08-ai-harness-and-desktop-apps.md` | Section 2 core concepts (Aware) | — |
| 8 Production, security, governance | `tracks/track-07-production-ai-enterprise-architecture.md` | Part 1.2-1.4, 8.2/8.5, 10.3, 11.1-11.4, 14.2-14.5, App. D.1 | SYS, FDE |
| 8 Production, security, governance | `tracks/track-11-cloud-devops-deployment.md` | Section 5 Linux, Section 6 TLS/proxy, Section 7 containers, Section 9 CI/CD, Section 12.5 secrets | SYS |
| 9 FDE delivery playbook | `tracks/track-12-forward-deployed-engineering.md` | Section 4-9, Section 11, Section 14.3, Section 15.1-15.4, Section 17.3 | FDE, PO |
| 10 AI product and transformation | `tracks/track-13-ai-product-leadership.md` | see its Fast-Track map | PO, SYS |
| 11 Multi-tenant supervisor case study | `tracks/track-03-ai-agent-engineering.md` · `tracks/track-07-production-ai-enterprise-architecture.md` | Track 3 Section 15 multi-agent · Track 7 Part 8.5 agents and identity, Part 10.3 tool broker | SYS |
| 12 Interviews | `tracks/track-10-software-engineering-and-integration.md` · `tracks/track-12-forward-deployed-engineering.md` | Track 10 Section 16 assessment bank · Track 12 Section 17.4-17.6 | all |

## C.2 By track: what the book covers and what stays for later

| Track | Book covers | Later (after the book) |
|---|---|---|
| 1 Fundamentals | Tokens, embeddings, context, training stages, sampling, memory | Math, neural networks, backprop, architectures, mini-GPT |
| 2 LLM engineering | Open vs proprietary, quantization, VRAM, KV cache, sizing | CUDA, inference internals, real GPU sizing report |
| 3 Agents | Loop, tools, MCP, errors, security, multi-agent concepts | Planning, risk tiers, production agent architecture, frameworks |
| 4 Hermes and Open WebUI | Platform concepts, request flow, ownership, identity | All 15 subjects, exercises and capstone |
| 5 RAG | Ingestion to citations, hybrid, permissions, eval | Orchestration frameworks, scaling, sizing |
| 6 Fine-tuning and eval | Decision, eval design, judge, regression gates | SFT, LoRA/QLoRA, PEFT labs |
| 7 Production architecture | Lifecycle, identity, tool broker, injection, audit | Microservices, Kubernetes, full reference architecture |
| 8 Desktop harness | Concepts (Aware) | Building a desktop harness (12 increments) |
| 9 Local infrastructure | Hosted vs local, sizing, engines, gateway, routing | Multi-GPU, private infrastructure, lifecycle and cost |
| 10 Software engineering | Backend, data, integration, auth | Frontend, ORM depth, larger integration projects |
| 11 Cloud/DevOps | Linux, TLS, containers, CI/CD, secrets | Cloud providers, Terraform, Kubernetes |
| 12 FDE | Full delivery cycle at simulation level | Engagement ladder E1-E6, real engagements |
| 13 Product leadership | Portfolio, business case, governance, operating model | Full exercises, portfolio management at scale |

## C.3 After the book (months 3-12)

```mermaid
flowchart LR
  B[Book finished<br/>labs + interviews] --> R{Role}
  R -->|AIE| A[Track 3 later parts<br/>Track 5 later parts<br/>Track 6 fine-tuning labs<br/>Track 10 frontend]
  R -->|SYS| S[Track 9 serving and GPUs<br/>Track 7 governance and lifecycle<br/>Track 11 Kubernetes and IaC<br/>Track 8 desktop harness]
  R -->|FDE| F[Track 12 engagements E4-E6<br/>Track 10 integrations<br/>Track 3 production agents]
  R -->|PO| P[Track 13 exercises<br/>Track 7 cost and governance<br/>a real use case end to end]
```

| Months | Focus | Outcome |
|---|---|---|
| 3-4 | The "Later" sections for your role, one track at a time | One major lab extension (for example the gateway on a real GPU, or a real connector) |
| 5-6 | A real use case at work, with permission | One **REAL** piece of evidence |
| 7-9 | A second role's depth (AIE adds platform, SYS adds product, FDE adds platform, PO adds evals and cost) | Broader set of roles you can interview for |
| 10-12 | Leadership material: run a use-case portfolio or a small team | Lead-level stories |
