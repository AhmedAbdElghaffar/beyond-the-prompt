# Appendix E — Self-Assessment Question Bank by Role

Use this bank to check yourself after each chapter, or to let a colleague or an AI tutor quiz you. Nothing here is graded in the book. A later interactive page will be generated from this file, so the format below is strict.

## E.0 Format (for readers and for the page generator)

- One `## Chapter N — Title` heading per chapter.
- Under it, exactly one Markdown table with these columns, in this order:

  `| ID | Roles | Level | Question or task | A good answer contains | Proof |`

- **ID:** `E<chapter two digits>-<item two digits>`, e.g. `E04-03`. Unique, never reused.
- **Roles:** comma-separated codes from `AIE`, `SYS`, `FDE`, `PO`.
- **Level:** one of `A` (Aware), `U` (Use), `B` (Build), `O` (Operate), `L` (Lead). Same meaning as Appendix A.
- **A good answer contains:** key points separated by ` ; ` (space, semicolon, space).
- **Proof:** `Lab NN` (the lab that demonstrates it, see `labkit/labs/`), `Ch N` (a chapter section), or `—`.
- No `|` inside cells. No line breaks inside cells.

How to use it: filter the rows by your role code, answer aloud or in writing, then compare with the key points. If you miss two or more key points on an item at your role's level, reread the chapter section or redo the lab.

## Chapter 1 — The Roles and the Company Adopting AI

| ID | Roles | Level | Question or task | A good answer contains | Proof |
|---|---|---|---|---|---|
| E01-01 | AIE, SYS, FDE, PO | L | Explain the difference between AI Engineer, AI Systems Engineer, FDE and AI PO in 90 seconds. | outcome each is paid for ; daily work ; what each is screened on ; where they overlap | Ch 1 |
| E01-02 | AIE, SYS, FDE, PO | L | Pick your target role(s) from three real job postings and justify the choice. | must-haves extracted ; hidden must-haves (e.g. live coding) ; your evidence per must-have ; gaps and plan | Ch 1 |
| E01-03 | SYS, PO | L | What does an AI platform admin own in a company adopting AI? | front end and harness operation ; access and data boundaries ; model and cost management ; onboarding teams ; governance support | Ch 1 |
| E01-04 | FDE, PO | U | Why do experienced engineers from regulated industries have an advantage in AI roles? | verification habits ; traceability ; confidentiality discipline ; requirements and customer reviews ; safety thinking about failures | Ch 1 |
| E01-05 | AIE, FDE | U | Describe what a typical company adopting AI needs in its first 6 months. | a few use cases ; a secure platform ; data access rules ; evaluation ; people who can deliver and support | Ch 1 |

## Chapter 2 — How LLMs Work, for Engineers

| ID | Roles | Level | Question or task | A good answer contains | Proof |
|---|---|---|---|---|---|
| E02-01 | AIE, SYS, FDE, PO | A | Explain what happens between a prompt and a generated token. | tokenization ; model computes scores over vocabulary ; sampling picks a token ; repeat until stop ; context limit | Ch 2 |
| E02-02 | AIE, SYS, FDE | U | Estimate the monthly token cost of an assistant for 200 users. | questions per user per day ; tokens in and out per question including retrieved context ; price per token marked as assumption ; working days ; margin | Lab 02 |
| E02-03 | SYS | O | Estimate GPU memory for a mid-size open-weight model at 16-bit and 4-bit for 20 concurrent users. | weights = parameters × bytes per parameter ; KV cache per token × context × users ; overhead ; state assumptions and measure | Lab 02 |
| E02-04 | AIE, SYS, FDE, PO | A | Why does the model sometimes invent facts? | it predicts likely text, not verified facts ; missing knowledge ; no source given ; mitigation with retrieval, abstention, evaluation | Ch 2 |
| E02-05 | SYS, PO | L | Hosted or open-weight model for confidential requirement data? | data classification and contracts ; measured quality on own tasks ; volume and latency ; total cost incl. people ; license terms | Ch 2 |
| E02-06 | AIE, FDE | U | What do temperature and max tokens change, and when do you set them? | randomness of sampling ; deterministic tasks use low values ; output length and cost limit ; some hosted models restrict parameters | Ch 2 |
| E02-07 | AIE, SYS, FDE | A | What is quantization and what does it cost you? | fewer bits per weight ; less memory and often faster ; some quality loss ; must be measured on your evals | Ch 2 |
| E02-08 | PO | A | Explain the context window to a manager. | how much text the model can consider at once ; costs grow with it ; long documents need retrieval ; more context is not always better | Ch 2 |

## Chapter 3 — Backend and Enterprise Integration for AI

| ID | Roles | Level | Question or task | A good answer contains | Proof |
|---|---|---|---|---|---|
| E03-01 | AIE, FDE | B | Build a coverage endpoint that lists uncovered and failing requirements per project. | SQL join over requirements, links and tests ; project filter from the user ; tests with fixtures ; correct HTTP codes | Lab 03 |
| E03-02 | AIE, FDE | B | Explain how a request travels through your API framework. | routing ; validation of input models ; dependency injection for auth and DB ; handler ; response model and serialization | Lab 03 |
| E03-03 | AIE, FDE, SYS | U | How do you call an unreliable enterprise API safely? | timeouts ; retries with backoff on retryable errors only ; idempotency for writes ; circuit breaking or fallback ; logging | Ch 3 |
| E03-04 | AIE, FDE | U | Where must access control live in a data API used by an AI assistant? | in the API and its queries ; derived from authenticated identity ; never from the prompt ; tested with a second user | Lab 03 |
| E03-05 | SYS | U | What do you check before connecting a new enterprise system to the platform? | owner and permission ; auth method ; rate limits ; data classification ; read-only first ; audit logging | Ch 3 |
| E03-06 | AIE, FDE | B | Write a test that proves user alice cannot read PRJ-B data. | test client with alice identity ; request PRJ-B resource ; expect 403 or empty ; also check list endpoints | Lab 03 |

## Chapter 4 — Agents, Tools and MCP

| ID | Roles | Level | Question or task | A good answer contains | Proof |
|---|---|---|---|---|---|
| E04-01 | AIE, FDE | B | Implement an agent loop without a framework. | messages + tool specs to model ; execute tool calls ; append results ; stop on answer or limits (steps, time, cost) ; trace log | Lab 04 |
| E04-02 | AIE, SYS, FDE, PO | A | Explain the difference between a chatbot, a pipeline and an agent. | chatbot answers ; pipeline fixed steps ; agent chooses actions in a loop ; agents cost more and are harder to test | Ch 4 |
| E04-03 | AIE, SYS, FDE | U | What is MCP and what are its parts? | open protocol ; host, client, server ; tools, resources, prompts ; transports (stdio, HTTP) ; one server usable by many harnesses | Lab 04 |
| E04-04 | AIE, FDE | B | Expose the Northwind requirements data through an MCP server and use it from two clients. | tool schemas with clear descriptions ; project filter from identity ; read-only tools first ; tested from own agent and the lab harness | Lab 04 |
| E04-05 | SYS | O | How do you decide which MCP servers a team's assistant may use? | least privilege per assistant ; read vs write tools ; confirmation for writes ; whose identity the server acts as ; review and logging | Lab 04 |
| E04-06 | AIE, SYS, FDE | U | When is MCP the right choice instead of RAG or a direct API call? | MCP for live actions and structured queries across harnesses ; RAG for searching unstructured text ; direct API inside one app ; often combined | Ch 4 |
| E04-07 | AIE, FDE | U | How can tool output attack your agent? | injected instructions in documents or tickets ; treat tool output as data ; restrict tools ; approval for side effects ; test with planted injection | Lab 04 |
| E04-08 | PO | A | Why does an agent cost more and behave less predictably than a single call? | several model calls per task ; variable paths ; need for step limits and evals ; benefit only when steps depend on intermediate results | Ch 4 |

## Chapter 5 — RAG and Enterprise Knowledge

| ID | Roles | Level | Question or task | A good answer contains | Proof |
|---|---|---|---|---|---|
| E05-01 | AIE, FDE | B | Build ingestion that chunks specs by structure and keeps metadata. | split by headings and requirement IDs ; size limits ; project, doc id, section, version on every chunk ; deterministic chunk ids | Lab 05 |
| E05-02 | AIE, FDE | B | Implement hybrid search and explain why. | BM25 for IDs and exact terms ; vectors for paraphrases ; fusion such as reciprocal rank ; measured improvement | Lab 05 |
| E05-03 | AIE, SYS, FDE | O | Prove that retrieval never returns another project's chunks. | filter in the index query from identity ; adversarial queries ; zero leaks reported ; re-test after re-index | Lab 05 |
| E05-04 | AIE, FDE | U | Measure retrieval quality before tuning generation. | labelled questions with expected sources ; recall@k and MRR ; compare variants ; fix retrieval before prompts | Lab 05 |
| E05-05 | AIE, SYS, FDE, PO | A | Name three ways RAG fails and the fix for each. | wrong chunking ; missing exact match ; stale index ; missing permissions ; answer not grounded ; each with a fix | Ch 5 |
| E05-06 | SYS | O | How do you keep the index current and correct? | incremental re-ingestion on change ; versioning ; deletion handling ; permission changes trigger re-index ; monitoring of ingestion errors | Ch 5 |
| E05-07 | PO | A | What must a user see in a RAG answer to trust it? | citations to sources ; clear "not found" behaviour ; date or version of the source ; how to report a wrong answer | Ch 5 |

## Chapter 6 — Evaluation, Reliability, Cost, and When to Fine-Tune

| ID | Roles | Level | Question or task | A good answer contains | Proof |
|---|---|---|---|---|---|
| E06-01 | AIE, SYS, FDE | B | Build a golden set covering retrieval, answers, ACL, injection and refusal. | real or realistic questions ; expected sources or facts ; planted defects as cases ; versioned file | Lab 06 |
| E06-02 | AIE, FDE | B | Calibrate an LLM judge. | rubric ; hand labels on a sample ; agreement measured ; rubric changed until agreement is acceptable ; judge model fixed and versioned | Lab 06 |
| E06-03 | AIE, SYS | O | Block a release that makes the assistant worse. | baseline file ; runner in CI ; thresholds per metric ; hard zero for leaks ; report with model alias and date | Lab 06 |
| E06-04 | PO | L | Write acceptance criteria for an AI feature. | measurable metrics on a fixed eval set ; quality, safety and latency targets ; who reviews ; what happens below target | Ch 6 |
| E06-05 | AIE, SYS, FDE, PO | A | When is fine-tuning justified? | prompts and RAG tried and measured ; stable task with enough quality data ; format or behaviour not knowledge ; maintenance cost accepted | Ch 6 |
| E06-06 | SYS, PO | L | Explain where the cost of an AI feature comes from and how you control it. | tokens per task × volume ; model choice and routing ; caching ; context trimming ; budgets and alerts per team | Lab 06 |
| E06-07 | AIE, FDE | U | Compare two models for one task fairly. | same eval set ; same prompts ; quality, latency and cost table ; several runs for variance ; decision documented | Lab 06 |
| E06-08 | AIE | U | What does LoRA change compared with full fine-tuning? | trains small adapter matrices ; base weights frozen ; much less memory ; adapters can be swapped ; still needs evals | Ch 6 |

## Chapter 7 — The AI Platform

| ID | Roles | Level | Question or task | A good answer contains | Proof |
|---|---|---|---|---|---|
| E07-01 | SYS | O | Draw the platform and explain each layer's job. | chat front end ; agent harness ; model gateway ; models hosted and local ; data and MCP servers ; identity ; logs | Lab 07 |
| E07-02 | SYS | B | Set up model aliases so confidential traffic never leaves the network. | alias per data class ; confidential alias routes to local model only ; no fallback to hosted for it ; test proves it | Lab 07 |
| E07-03 | SYS, AIE, FDE | U | Explain the difference between hosting the harness and hosting the model. | harness runs agents and tools ; model may still be a hosted API ; only open-weight models run on own GPUs ; routing decides | Ch 7 |
| E07-04 | SYS | O | Create a new assistant for a team in the lab harness with its own data boundary. | own profile or assistant ; own instructions and skills ; own storage mount and index partition ; memory policy ; access group ; leak test | Lab 07 |
| E07-05 | SYS | O | What risks come from user-editable skills or shared memory? | users change behaviour for everyone ; data from one user leaks to others ; review or lock shared items ; backups and rollback | Lab 07 |
| E07-06 | AIE, SYS, FDE | U | When do you choose Ollama vs a high-throughput inference server? | simple setup and dev vs many concurrent users ; batching and memory management ; measured throughput ; operational effort | Ch 7 |
| E07-07 | SYS | O | List the maintenance jobs a platform needs and one way each can break things. | cleanup of outputs and uploads ; backups ; index refresh ; key rotation ; updates ; each needs every tenant registered and a test | Ch 7 |
| E07-08 | PO | A | What does a company need before rolling out a chat assistant to everyone? | access rules ; data policy ; support owner ; evals for main use cases ; cost limits ; training for users | Ch 7 |

## Chapter 8 — Production, Security and Governance

| ID | Roles | Level | Question or task | A good answer contains | Proof |
|---|---|---|---|---|---|
| E08-01 | SYS, FDE | O | Deploy the lab platform with TLS, secrets outside the repo and backups. | reverse proxy with TLS ; env or secret store ; non-root containers ; backup and tested restore ; runbook | Lab 08 |
| E08-02 | AIE, SYS, FDE | B | Explain prompt injection and the defenses that actually work. | instructions in data ; model cannot reliably separate them ; limit tools and data per assistant ; approval for side effects ; output and link controls ; tests | Lab 08 |
| E08-03 | SYS | O | Replace header identity with SSO and roles. | identity provider ; tokens validated at the edge ; roles and groups mapped to projects ; services trust only verified identity | Lab 08 |
| E08-04 | SYS, PO | L | Outline an AI policy for a company. | allowed tools and data classes ; human review rules ; logging and retention ; vendor assessment ; incident reporting ; owners | Ch 8 |
| E08-05 | SYS, PO | A | Which regulations and standards might apply, and how do you check? | AI-specific regulation by region ; AI management system standards ; data protection ; sector safety standards ; verify scope with legal | Ch 8 |
| E08-06 | SYS | O | Walk through your incident process for an AI data leak. | contain ; preserve evidence ; find the path ; fix the cause ; add a regression test ; notify per policy ; post-incident note | Ch 12 |
| E08-07 | AIE, FDE | U | What do you log for an AI system, and what must you protect? | requests, tool calls, model, tokens, latency, user ; content per policy ; access control and retention on logs | Lab 08 |

## Chapter 9 — The FDE Delivery Playbook

| ID | Roles | Level | Question or task | A good answer contains | Proof |
|---|---|---|---|---|---|
| E09-01 | FDE, PO | L | Run a 30-minute discovery for "we want a chatbot". | workflow questions ; recent concrete example ; consequences of errors ; data and owners ; constraints ; success metric ; stakeholders | Lab 09 |
| E09-02 | FDE, PO | L | Separate the stated request from the real need. | restate the request ; evidence for the need ; confidence level ; what you'd verify next | Lab 09 |
| E09-03 | FDE, SYS | U | Assess a customer environment before proposing an architecture. | identity and network ; data locations and access ; allowed models and regions ; deployment target ; support model ; blockers | Lab 09 |
| E09-04 | FDE | L | Define a PoC with a falsifiable success criterion. | one workflow ; baseline ; metric and threshold ; time box ; what decision follows pass or fail | Lab 09 |
| E09-05 | FDE, PO | L | Write a demo script that shows value, not features. | the pain ; two real tasks end to end ; a boundary case ; evidence ; next step ask | Lab 09 |
| E09-06 | FDE, SYS | U | What belongs in a handover pack? | architecture ; runbook ; configuration ; eval suite and results ; known limits ; contacts and support | Lab 09 |
| E09-07 | AIE, FDE | U | Write an ADR for a key decision. | context ; decision ; rejected alternatives with reasons ; consequences | Lab 09 |

## Chapter 10 — AI Product and Transformation Leadership

| ID | Roles | Level | Question or task | A good answer contains | Proof |
|---|---|---|---|---|---|
| E10-01 | PO, SYS | L | Score six AI use cases and choose the first two. | value, feasibility and risk with evidence ; quick win plus strategic pilot ; explicit not-now list with reasons | Lab 10 |
| E10-02 | PO, SYS | L | Build a one-page business case with total cost of ownership. | value per use × volume ; costs incl. tokens, infrastructure and people ; assumptions stated ; sensitivity ; decision asked | Lab 10 |
| E10-03 | PO, SYS, FDE | L | Build, buy or partner for a given use case? | differentiation ; data and integration needs ; vendor lock-in ; time to value ; cost over 3 years | Lab 10 |
| E10-04 | PO | L | Plan adoption for a new assistant. | champions ; training ; integration into existing workflow ; feedback loop ; adoption metrics | Lab 10 |
| E10-05 | SYS, PO | L | Propose an operating model for AI in a 200-person engineering company. | platform team ; use-case owners in teams ; governance board ; intake process ; support and onboarding | Lab 10 |
| E10-06 | PO | L | Write an AI-specific product requirement for one feature. | user and job ; acceptance on eval set ; human-in-the-loop design ; failure behaviour ; data and privacy needs ; metrics | Lab 10 |
| E10-07 | PO, SYS | L | Present a 90-day AI transformation roadmap. | discovery and inventory ; platform baseline ; first use cases ; governance ; metrics and review points | Lab 10 |

## Chapter 11 — Case Study: A Multi-Tenant Supervisor Architecture

| ID | Roles | Level | Question or task | A good answer contains | Proof |
|---|---|---|---|---|---|
| E11-01 | SYS | L | Why put a supervisor agent in front of many specialist agents, and what does it cost? | one entry point ; reuse of agent definitions and shared content ; consistent policy ; extra model calls and latency per delegation ; control plane becomes critical ; harder debugging | Lab 11 |
| E11-02 | SYS, AIE | L | How do you guarantee tenant isolation when one supervisor serves all tenants? | OIDC sign-in and policy engine decide ; token exchange to a short-lived scoped token ; narrowed per agent call ; tool gateway and retrieval service verify it ; per-tenant indexes and ABAC ; isolation tests | Lab 11 |
| E11-03 | SYS, FDE | U | How do you choose between pool, bridge and silo tenancy for a tenant? | highest data classification sets the minimum ; contract or regulator may raise it, never lower ; silo for restricted data ; cost of separate deployments ; automation from the agent definition | Lab 11 |
| E11-04 | SYS, PO | L | How does content become shared across tenants? | draft queue ; sanitize tenant data and names ; review by the collection owner ; publish by pull request with provenance ; never automatic | Lab 11 |
| E11-05 | AIE, SYS | U | Which assumptions would you validate before building the supervisor platform? | token propagation through tool calls ; attachments reach the harness ; supervisor cannot reach agents directly ; cancellation and timeouts ; delegation cost ; each with a check and a fallback | Lab 11 |

## Chapter 12 — Interviews

| ID | Roles | Level | Question or task | A good answer contains | Proof |
|---|---|---|---|---|---|
| E12-01 | AIE, SYS, FDE, PO | L | Tell the 90-second story of your lab platform for your role. | problem ; what you built or decided ; evidence with source ; one failure and change ; honest labels | Ch 12 |
| E12-02 | AIE, FDE | L | Do a full LLM system design aloud in 45 minutes. | clarify ; requirements ; architecture ; three justified decisions ; scale and failure ; next steps | Ch 12 |
| E12-03 | SYS | L | Handle a platform incident scenario aloud. | contain ; evidence ; root cause ; fix ; regression test ; communication ; prevention | Ch 12 |
| E12-04 | FDE, PO | L | Open a customer case without proposing a solution in the first five minutes. | workflow questions ; consequences ; data and owners ; success metric ; summary back to the customer | Ch 12 |
| E12-05 | PO, SYS | L | Prioritize six use cases in a product case. | scoring method stated ; evidence ; first two chosen ; buy vs build ; adoption metrics | Ch 12 |
| E12-06 | AIE, SYS, FDE, PO | L | Answer "Is this real customer work?" about a lab. | states SIMULATED clearly ; real engineering parts ; what a real customer would add ; no exaggeration | Ch 12 |
