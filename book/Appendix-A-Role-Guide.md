# Appendix A — Role Guide: What to Study, How Deep, and in Which Order

The book serves four role families. They share one core and differ in depth. This appendix tells you exactly what your role needs, so you spend your hours where interviews and jobs will test you.

| Code | Role family | One-line description |
|---|---|---|
| **AIE** | AI Engineer | Builds AI features: prompts, agents, retrieval, evals, backend code |
| **SYS** | AI Systems / Transformation Engineer | Runs and grows an organisation's AI platform (often its **AI platform admin**): front end, agent harness, models, access, onboarding teams, governance |
| **FDE** | Forward Deployed Engineer | Owns a customer's problem end to end: discovery, build, integrate, deploy, prove value |
| **PO** | AI Product Owner / product leadership | Chooses and shapes AI use cases, defines acceptance and metrics, leads adoption |

## A.1 Depth levels

| Level | Meaning |
|---|---|
| **A** Aware | Explain it and its limits in two minutes; know when it applies |
| **U** Use | Work with it correctly, documentation open |
| **B** Build | Build it from scratch and debug it |
| **O** Operate | Run it for real users: deploy, monitor, secure, recover |
| **L** Lead | Decide, estimate and defend the choice to management or a customer |
| – | Not needed for this role |

## A.2 The traceability matrix (topic × role)

**Core for everyone:** chapters 2, 4 (concepts), 5 (concepts), 6 (evals), 8 (security), 9.

| # | Topic | Ch | AIE | SYS | FDE | PO |
|---|---|---|---|---|---|---|
| 1 | LLM behaviour: tokens, context, sampling, hallucination, limits | 2 | U | U | U | A |
| 2 | Transformer and training internals | 2 | A | A | A | – |
| 3 | Hosted vs open-weight models, licensing, data terms | 2 | U | L | U | L |
| 4 | Quantization, GPU memory, sizing | 2, 7 | A | O | A | A (cost only) |
| 5 | Backend and enterprise integration (APIs, data, auth, connectors) | 3 | B | U | B | – |
| 6 | Prompts, system prompts, structured output | 4 | B | U | B | U |
| 7 | Tool calling and the agent loop | 4 | B | U | B | A |
| 8 | **MCP: concept, servers, data access, security** | 4 | B | O | B | A |
| 9 | Multi-agent and orchestration | 4, 11 | U | L | U | A |
| 10 | RAG pipeline (ingest, chunk, hybrid search, rerank, cite) | 5 | B | O | B | A |
| 11 | Permission-aware retrieval and data boundaries | 5, 8 | B | O | B | L (policy) |
| 12 | Evals: golden sets, LLM as judge, regression gates | 6 | B | O | B | L (acceptance) |
| 13 | Fine-tuning (LoRA/QLoRA) and its testing | 6 | U | A | A | A (when it pays off) |
| 14 | Observability, cost, latency | 6, 8 | U | O | U | L (budget) |
| 15 | Chat front end: users, models, filters, knowledge | 7 | U | O | U | A |
| 16 | Agent harness: profiles, skills, memory, sandbox (Hermes in labs) | 7 | U | O | U | A |
| 17 | Model gateway, routing, hosted/local mix | 7 | U | B/O | U | A |
| 18 | Local inference (Ollama, vLLM) | 7 | U | O | U | – |
| 19 | Linux, containers, CI/CD, deployment | 8 | U | O | U | – |
| 20 | Identity: SSO, roles, per-team access | 8 | U | O | U | A |
| 21 | AI security: prompt injection, leakage, sandboxing, memory/skill poisoning | 8 | B | O | B | L (risk) |
| 22 | Governance: AI policy, EU AI Act, ISO/IEC 42001 | 8, 10 | A | L | A | L |
| 23 | Regulated-engineering lens (traceability, evidence, human review) | all | U | L | U | L |
| 24 | Discovery, requirements, scoping | 9 | A | U | L | L |
| 25 | PoC, demo, acceptance, handover | 9 | U | U | L | L |
| 26 | Use-case portfolio, business case, total cost of ownership | 10 | A | L | U | L |
| 27 | Build vs buy, vendor and model selection | 10 | A | L | U | L |
| 28 | Adoption, change management, operating model, platform admin role | 10 | – | L | U | L |
| 29 | Multi-tenant supervisor with tenant isolation (case study) | 11 | U | L | U | A |
| 30 | Interview formats | 12 | Coding + LLM design | Platform design + operations | Coding + customer case | Product case + strategy |

## A.3 Chapters by role

● = full chapter and lab · ◐ = Core section only, lab optional · ○ = skim (Why it matters + Wider view)

| Chapter | AIE | SYS | FDE | PO |
|---|---|---|---|---|
| 0 How to use | ● | ● | ● | ● |
| 1 Roles and the AI company | ● | ● | ● | ● |
| 2 How LLMs work | ● | ● | ● | ◐ |
| 3 Backend and integration | ● | ◐ | ● | ○ |
| 4 Agents, tools and MCP | ● | ● | ● | ◐ |
| 5 RAG and knowledge | ● | ● | ● | ◐ |
| 6 Evals, reliability, cost | ● | ● | ● | ◐ (acceptance, cost) |
| 7 The AI platform | ◐ | ● | ◐ | ○ |
| 8 Production, security, governance | ◐ | ● | ● | ◐ (risk, governance) |
| 9 FDE delivery playbook | ◐ | ◐ | ● | ● |
| 10 AI product and transformation | ○ | ● | ◐ | ● |
| 11 Multi-tenant supervisor case study | ◐ | ● | ◐ | ○ |
| 12 Interviews | ● | ● | ● | ● |

## A.4 Hours by role (approximate)

| Chapter | AIE | SYS | FDE | PO |
|---|---|---|---|---|
| 0-1 | 5 | 5 | 5 | 5 |
| 2 | 10 | 10 | 10 | 5 |
| 3 | 12 | 6 | 12 | 1 |
| 4 | 16 | 12 | 16 | 5 |
| 5 | 14 | 12 | 14 | 4 |
| 6 | 12 | 10 | 12 | 6 |
| 7 | 8 | 16 | 8 | 2 |
| 8 | 8 | 14 | 10 | 5 |
| 9 | 4 | 6 | 14 | 12 |
| 10 | 2 | 10 | 5 | 14 |
| 11 | 4 | 8 | 4 | 2 |
| 12 | 10 | 10 | 10 | 10 |
| **Total** | **~105** | **~119** | **~120** | **~71** |

Combining roles (common): **AIE + FDE** ≈ 125 h; **SYS + PO** ≈ 130 h. Appendix B turns these hours into 6-, 8- and 12-week calendars.

## A.5 Study paths

- **AIE path:** 0 → 1 → 2 → 3 → 4 → 5 → 6 → 7◐ → 8◐ → 11◐ → 12. Strength to show: built and tested AI features (labs 03-06).
- **SYS path:** 0 → 1 → 2 → 4 → 5 → 7 → 8 → 6 → 10 → 11 → 3◐ → 9◐ → 12. Strength to show: a platform you run, secure and govern (labs 07-08, 11).
- **FDE path:** 0 → 1 → 2 → 3 → 4 → 5 → 6 → 9 → 8 → 7◐ → 10◐ → 12. Strength to show: a delivered engagement with a working integration (labs 04-06, 09).
- **PO path:** 0 → 1 → 2◐ → 4◐ → 5◐ → 6◐ → 9 → 10 → 8◐ → 12. Strength to show: a use-case portfolio, a business case and acceptance criteria (labs 09-10, plus the "use" parts of 04-06).

## A.6 What each role can safely skip

| Role | Skip or keep at Aware |
|---|---|
| AIE | Business case math, operating model, GPU purchase sizing |
| SYS | Fine-tuning mechanics, front-end coding |
| FDE | Fine-tuning mechanics, GPU sizing beyond estimates, operating-model design |
| PO | Code labs, fine-tuning and its testing, inference engines, container internals, transformer math |
