# Beyond the Prompt

**Engineering, Running and Leading AI in Real Organizations: Building Systems People Can Trust**

Author: Ahmed AbdElghaffar Farag · First edition

**[Read online](https://ahmedabdelghaffar.github.io/beyond-the-prompt/)** · **[Download the PDF](https://ahmedabdelghaffar.github.io/beyond-the-prompt/downloads/Beyond-the-Prompt.pdf)** · [Releases (frozen editions)](https://github.com/AhmedAbdElghaffar/beyond-the-prompt/releases)

The website lets you pick your role and time track, shows how deep to go in each chapter, gives you a week-by-week study map and an interactive self-assessment.

A time-boxed program (6, 8 or 12 weeks) for engineers who want to work, and pass interviews, as:

- **AI Engineer (AIE)**
- **AI Systems / Transformation Engineer (SYS)**, often an organisation's AI platform admin
- **Forward Deployed Engineer (FDE)**
- **AI Product Owner / product leadership (PO)**

It fits any company adopting AI, with a lens on regulated and safety-critical engineering. Readers are expected to know Python.

## What is in this repository

| Folder / file | What it is |
|---|---|
| [`book/`](book/) | The book: chapters 00-12 and appendices A-E. Start with [`book/00-How-to-Use.md`](book/00-How-to-Use.md). |
| [`book/Appendix-A-Role-Guide.md`](book/Appendix-A-Role-Guide.md) | Role guide: which topics and chapters each role needs, at what depth, and how many hours. |
| [`book/Appendix-B-Time-Tracks.md`](book/Appendix-B-Time-Tracks.md) | 6, 8 and 12-week study plans. |
| [`book/Appendix-E-Self-Assessment.md`](book/Appendix-E-Self-Assessment.md) | Role-based self-assessment questions. |
| [`labkit/`](labkit/) | Hands-on labs for every chapter, on a fictional company (Northwind Mobility). See [`labkit/README.md`](labkit/README.md). |
| [`tracks/`](tracks/) | Deep reference tracks behind the chapters ("Go deeper"). Map: [`book/Appendix-C-Track-Map.md`](book/Appendix-C-Track-Map.md). |
| [`tutor/`](tutor/) | `ProjectGoal.md` and `ProjectContext.md`: instructions to load into an AI tutor that guides you through the program. |
| [`site/`](site/), [`meta/`](meta/), `_quarto.yml` | Website pages and the build (Quarto): see [Building the book](#building-the-book). |

## What you will learn

Every skill below is taught in a chapter and practised in a lab. Each group names its chapter and lab. Appendix A shows which of them each role needs and at what depth.

### 1. Roles and the AI company (Ch 1)
- Tell apart AI Engineer, AI Systems/Transformation Engineer, Forward Deployed Engineer and AI Product Owner by what each delivers.
- Explain each role in 90 seconds.
- Name the competencies all four roles share.
- Read a job posting like a specification: separate must-haves, nice-to-haves and hidden expectations.
- Pick a target role from real postings and justify the choice.
- Describe how a company adopts AI, stage 0 to stage 5.
- Say what a company typically needs in its first 6 months of AI adoption.
- Map who owns which part of an AI platform.
- Define the AI platform admin role and what it owns.
- Turn experience from regulated or safety-critical engineering into an advantage in an AI role.

### 2. How LLMs work (Ch 2, Lab 02)
- Trace one request from prompt to generated token.
- Explain tokens and tokenization, and how they set cost and limits.
- Estimate the monthly token cost of an assistant for N users.
- Explain embeddings as geometry and similarity search.
- Explain attention and the Transformer at the level a working engineer needs.
- Explain the context window, including to a manager, and what happens when it overflows.
- Describe the training stages: pre-training, instruction tuning, preference tuning.
- Explain why models hallucinate and how to reduce it.
- Use temperature, top-p, max tokens and seeds; know the limits of "deterministic".
- Measure non-determinism experimentally.
- Read what a model API actually returns: choices, finish reasons, usage, tool calls.
- Compare hosted and open-weight models on confidentiality, cost, quality and operations.
- Explain quantization (16-bit, 8-bit, 4-bit) and what it costs.
- Estimate GPU memory: weights, KV cache, concurrency.
- Use small tools for token cost, sampling and VRAM calculations.

### 3. Backend and integration (Ch 3, Lab 03)
- Place the backend correctly in an AI system architecture.
- Design HTTP/REST APIs from the point of view of an AI tool designer.
- Follow a request through FastAPI: routing, dependencies, validation, response.
- Use one Pydantic schema three ways: API, tool definition and test.
- Model traceability data relationally: requirements, tests, links, issues.
- Build a coverage endpoint that finds untested and failing requirements.
- Detect data defects: dangling links, duplicates, vague requirements.
- Propagate identity: answer "who is this call for?"
- Put access control in the data API, not in the prompt.
- Write tests that prove a user cannot read another project's data.
- Call unreliable enterprise APIs safely with timeouts, retries with backoff and jitter, and idempotent requests.
- Check an enterprise system before connecting it: auth, rate limits, data ownership, terms.
- Run long tasks in the background and design job status.
- Write structured logs and an audit trail.

### 4. Agents, tools and MCP (Ch 4, Lab 04)
- Tell apart a chatbot, a pipeline and an agent.
- Use the instruction hierarchy (system, developer, user, tool output) and design system prompts.
- Produce structured output reliably and validate it.
- Define tools: names, descriptions, JSON schemas, error contracts.
- Implement an agent loop from scratch, without a framework.
- Handle tool errors, retries, idempotency and loop limits.
- Require confirmation before write actions.
- Manage state, context and memory, and the risks that shared memory brings.
- Know when multi-agent systems help and what they cost.
- Explain why agents cost more and behave less predictably than a single call.
- Explain what MCP solves: the N×M integration problem.
- Name MCP's parts: host, client, server; tools, resources, prompts; stdio and streamable HTTP transports.
- Build an MCP server over enterprise data and use it from two clients.
- Decide between MCP, RAG and direct API calls.
- Connect MCP to the enterprise data layer while keeping identity.
- Secure MCP: act as the user, least-privilege tools, confirmed writes, allow-listed and pinned servers, deciding which servers a team may use.
- Recognize attacks that arrive through tool output, and the "lethal trifecta" (private data + untrusted content + outbound channel).
- Configure tools and skills in an agent harness (Hermes as the lab example).

### 5. RAG and knowledge (Ch 5, Lab 05)
- Decide when RAG is the right answer and when it is not.
- Ingest and parse documents, including specifications.
- Chunk by document structure and keep metadata.
- Use embeddings and vector search.
- Use keyword search (BM25) and hybrid retrieval fused with RRF.
- Apply reranking and query transformation.
- Filter by permission inside the query, before ranking.
- Prove that retrieval never returns another project's chunks (leak counter).
- Generate grounded answers with citations; know what a user must see to trust an answer.
- Detect and defend against injection planted in documents.
- Measure retrieval with recall@k and MRR before tuning generation.
- Name three ways RAG fails and the fix for each.
- Keep an index current and correct.
- Expose retrieval as an MCP tool.

### 6. Evals, reliability and cost (Ch 6, Lab 06)
- Explain why AI systems need a different kind of testing.
- Evaluate in layers: retrieval, answer, safety/access control, injection, refusal.
- Build and maintain a golden set.
- Run deterministic checks before any model-based judging.
- Use an LLM as a judge and calibrate it against human labels (Cohen's kappa).
- Build a regression gate in CI that blocks releases that make the assistant worse.
- Compare two models fairly on one task.
- Engineer production reliability: timeouts, fallbacks, degradation, monitoring quality drift.
- Estimate, budget and control cost: caching, model tiering, limits.
- Decide between prompting, RAG and fine-tuning.
- Explain LoRA compared with full fine-tuning, and when fine-tuning is justified.
- Write acceptance criteria for an AI feature.

### 7. The AI platform, from the platform admin's view (Ch 7, Lab 07)
- Draw the five-layer platform and explain each layer's job: interface, gateway/identity, orchestration, model serving, enterprise data.
- Run a chat front end (Open WebUI): users, groups, model access, connections.
- Run an agent harness: profiles, skills, system prompts, sandboxes, memory.
- Tell hosting the harness apart from hosting the model.
- Run a model gateway: aliases, routing confidential data to local models only, failing closed.
- Run local inference (Ollama) and know when to switch to a high-throughput server.
- Solve the multi-user identity problem across front end, harness, tools and data.
- Create a new assistant for a team with its own data boundary.
- Manage the risks of skills users can edit and of shared memory.
- List the platform's maintenance jobs and how each can break things.
- Apply operating lessons as patterns: shared jobs that miss tenants, backups, logs as a data store, drift between copies.
- Onboard a team with a checklist.
- Say what a company needs before rolling out a chat assistant to everyone.

### 8. Production, security and governance (Ch 8, Lab 08)
- Draw the production picture of an AI platform.
- Use the Linux and service essentials a platform admin needs: users, permissions, systemd, cron, logs.
- Use containers and Docker Compose: images, volumes, networks, pinning.
- Run a reverse proxy with TLS (Caddy or nginx).
- Build CI/CD for an AI platform.
- Manage secrets and rotate keys; keep secrets out of the repo.
- Use SSO/OIDC, roles and JWT, and propagate identity to agents and MCP.
- Replace header-based identity with SSO and roles.
- Defend against prompt injection, data exfiltration, tool abuse and memory or skill poisoning.
- Build defence in depth for agents: sandboxing, least privilege, confirmations, output filtering.
- Write and run attack tests.
- Set up observability and audit: what to log and what to protect in logs.
- Run backups, disaster recovery and runbooks.
- Walk through an incident process for an AI data leak.
- Outline an AI policy, risk tiers and the relevant regulations and standards (at awareness level).
- Use the AI security and governance checklist.

### 9. FDE delivery (Ch 9, Lab 09)
- Run the delivery cycle from discovery to handover.
- Run a 30-minute discovery session.
- Separate the stated request from the real need.
- Write requirements and scope for AI features.
- Assess a customer environment before proposing an architecture.
- Write architecture decision records (ADRs).
- Define a proof of concept with a criterion that can actually fail.
- Integrate with customer systems.
- Run AI acceptance: evals plus user acceptance.
- Write demo scripts that show value rather than features, and drive adoption.
- Write handover packs and agree ownership.
- Communicate with stakeholders during an engagement.

### 10. AI product and transformation (Ch 10, Lab 10)
- Turn "we should use AI" into a portfolio of use cases.
- Score use cases and pick the first two.
- Build a one-page business case with total cost of ownership.
- Decide between build, buy and partner.
- Choose vendors and models.
- Do AI product management: write AI-specific product requirements, set metrics, plan iteration.
- Plan adoption and change management.
- Design governance that people actually follow.
- Design the operating model, including the platform admin role.
- Build and present a 90-day AI transformation roadmap.

### 11. Architecture case study: multi-tenant supervisor (Ch 11, Lab 11)
- Justify putting a supervisor agent in front of many specialist agents, and name its costs.
- Separate generic agent definitions from tenant content; tell definitions apart from deployments.
- Choose a tenancy model per tenant (pool, bridge or silo) from its data classification.
- Enforce tenant isolation with a policy engine, scoped tokens and enforcement points.
- Design the request flow end to end.
- Design retrieval with per-tenant indexes and a content-governance workflow.
- Onboard a tenant: data, steps, tests.
- Validate platform assumptions before building, and keep a list of open questions.
- Analyse trade-offs and alternatives.
- Prototype a scoped-token check.

### 12. Interviews (Ch 12)
- Recognize the seven interview formats and how a loop usually runs.
- Present lab work honestly, including answering "Is this real customer work?"
- Tell a 90-second story for your role.
- Do a 45-minute LLM system design out loud.
- Handle a platform incident scenario out loud.
- Open a customer case without proposing a solution in the first five minutes.
- Prioritize use cases in a product case.
- Prepare for Python live coding, take-home and review-call formats.
- Answer behavioral questions with STAR.
- Ask the employer good questions.
- Write 30-60-90 day plans.
- Follow a 7-day pre-interview routine.

### 13. Skills across all chapters
- Apply a regulated and safety-critical lens to every AI decision: traceability, evidence, audit, risk.
- Label evidence honestly: REAL, SANITIZED, SIMULATED, PLANNED.
- Run every lab twice: in the simulated setup, then adapted to your own company.
- Work against a shared contract: data schema, ports, services.
- Generate seeded test data with planted defects and find them.
- Write test-first checks for access control, injection and regressions.
- Explain technical trade-offs to managers.
- Learn to the depth each role needs, using the time tracks and the role guide.

## How to start

1. Read [`book/00-How-to-Use.md`](book/00-How-to-Use.md).
2. Find your role in [`book/Appendix-A-Role-Guide.md`](book/Appendix-A-Role-Guide.md).
3. Pick a time track in [`book/Appendix-B-Time-Tracks.md`](book/Appendix-B-Time-Tracks.md).
4. Set up the labs with [`labkit/labs/lab-00-setup.md`](labkit/labs/lab-00-setup.md).

## Building the book

The Markdown files are the only source. GitHub Actions builds the website and the PDF:

| When | What happens |
|---|---|
| Pull request | Checks only: lab tests, build-script tests, leak scan, test build, link check. Nothing is published. |
| Merge to `main` | Website and PDF are rebuilt and published to GitHub Pages. |
| Tag `vX.Y` | Same build, attached to a GitHub Release as a frozen edition. |

To build locally you need [Quarto](https://quarto.org) (version pinned in `.github/workflows/`) and Python 3.11+:

```bash
bash meta/scripts/build.sh          # writes _site/ (website) and _site/downloads/Beyond-the-Prompt.pdf
python3 meta/scripts/check_links.py
python3 meta/scripts/leak_scan.py
```

## Contributing

Corrections, lab fixes and suggestions are welcome: open an issue or a pull request. Please read [CONTRIBUTING.md](CONTRIBUTING.md) first; it holds the writing rules every chapter follows.

## License

- Text (book, tracks, tutor files, lab instructions and templates): [CC BY-NC-SA 4.0](LICENSE). Share and adapt with credit, non-commercially, under the same licence.
- Lab code (`labkit/` source code, tests and scripts): [MIT](labkit/LICENSE).

All companies, people, projects and data in the examples and labs are fictional.

