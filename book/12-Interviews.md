# Chapter 12 — Interviews for the Four Roles

> **Roles and depth:** AIE L · SYS L · FDE L · PO L (you must explain and defend your own work)
> **Hours:** AIE 10 · SYS 10 · FDE 10 · PO 10 (spread over weeks 5-8 of your time track)
> **Labs:** none new. You use your finished labs 02-11 as interview material.

## Why it matters for the roles

The labs give you something real to talk about. This chapter is about how interviews test it. All four role families use a mix of the same seven formats, weighted differently. If you know which formats your target role uses, you can practise those and stop worrying about the rest.

| Role | What the interviewers try to find out |
|---|---|
| **AIE** | Can you write correct code quickly, design an LLM feature that works, and prove it works with evals? |
| **SYS** | Can you run an AI platform for many teams: design it, secure it, keep it up, and explain trade-offs to management? |
| **FDE** | Can you take an unclear customer problem to a working, deployed solution, and stay calm and honest in front of the customer? |
| **PO** | Can you choose the right AI use cases, define what "good" means, and get people to adopt the result? |

## Core

### 1. The seven formats

| Format | What it looks like | AIE | SYS | FDE | PO |
|---|---|---|---|---|---|
| **Python live coding** | 45-60 min, shared editor, data-processing or API task, sometimes "call an LLM and parse the result" | ●●● | ●● | ●●● | – |
| **LLM system design** | 45-60 min whiteboard: "design an assistant that answers from our documents" | ●●● | ●●● | ●●● | ●● |
| **AI platform design + operations scenario** | "Design our internal AI platform" or "the agent is leaking data / is down / costs doubled — what do you do?" | ● | ●●● | ●● | ● |
| **Take-home** | 4-8 h task: build a small RAG/agent with tests and a README; then a review call | ●●● | ●● | ●●● | ● |
| **Customer case / role-play** | Interviewer plays a customer with a vague request; you run discovery and propose a plan | ● | ●● | ●●● | ●●● |
| **Behavioral (STAR)** | "Tell me about a time when..." ownership, conflict, failure, ambiguity | ●● | ●● | ●●● | ●●● |
| **Product / strategy case** | "Which AI use cases should we do first? Build or buy? How do you measure success?" | ● | ●● | ●● | ●●● |

●●● = almost always, ●● = often, ● = sometimes, – = rare. This is a common pattern, not a measured statistic; read each job posting and ask the recruiter which formats the loop contains. Recruiters usually answer that question.

### 2. How a loop usually runs

```mermaid
flowchart LR
  R[Recruiter screen<br/>motivation, logistics] --> H[Hiring manager<br/>experience, fit, one deep dive]
  H --> T[Technical rounds<br/>coding and/or design]
  T --> C[Case round<br/>customer or product]
  C --> B[Behavioral / values]
  B --> D[Decision]
```

Smaller companies collapse this into two or three calls. AI-native startups often add a take-home. Enterprises hiring for SYS or PO roles often add a presentation: "Show us how you would roll out AI in a department like ours."

### 3. Presenting lab work honestly

Your lab platform is real code, really deployed. Northwind Mobility and its customers are fictional. Say both, in that order, and the interviewer will trust everything else you say.

| Label | Meaning | How to say it |
|---|---|---|
| **REAL** | Done at work or for a real user | "At work I set up..." |
| **REAL-SANITIZED** | Real work, confidential details removed | "On an internal platform for engineering teams (I can't name the customer), I..." |
| **SIMULATED** | Lab work with the fictional company, simulated engagements | "In a simulated engagement with a fictional supplier, I ran discovery and built..." |
| **PLANNED** | Not done yet | "I haven't done that yet. Here is how I would approach it..." |

Rules that keep you safe:

1. **Lead with the problem, then the system, then the evidence.** "Engineers lose time on traceability. I built an assistant that answers with sources and respects project boundaries. On a 40-case golden set it..."
2. **Numbers need a source.** Only quote numbers from your own eval reports, with the date and model alias. "About 80% faithful on my golden set, measured in lab 06" is fine. "Reduced effort by 60%" without a measurement is not.
3. **"Apply it in a real organisation" work is your strongest material** if your employer allows it to be mentioned. Before an interview, decide what you can say: problem type, your role, the architecture pattern, the lesson. Never customer names, hosts, prompts, or screenshots.
4. **Never upgrade SIMULATED to REAL under pressure.** Interviewers probe with "Who was the customer?" and "What did they say when...?" A clean "it was simulated; here's what I'd expect a real customer to push back on" is a senior answer.
5. **Know every line of your code.** If an AI assistant helped write it, you must still be able to explain it and change it live.

### 4. The 90-second story per role

Prepare one story you can tell in 90 seconds and expand to 20 minutes. Same platform, four angles:

| Role | Angle of the story |
|---|---|
| AIE | The agent loop, tools and retrieval you built, and how evals changed your design |
| SYS | The platform you run: front end, harness, gateway, local model, access boundaries, incidents and fixes |
| FDE | The simulated engagement: the vague request, what discovery revealed, what you built, how acceptance was proven |
| PO | The use-case portfolio: why these use cases first, the acceptance criteria, the cost model, the adoption plan |

## Worked example

### A. LLM system design: "An assistant that answers engineering questions from our specifications"

**Step 1 — Clarify (3-5 min).** Users and volume ("about 200 engineers, maybe 2,000 questions a day at peak"), data (specs, requirements DB, issue tracker; sizes; update rate), confidentiality ("projects for different customers must not see each other"), latency target, hosted vs. private model constraints, what "correct" means and who checks it.

**Step 2 — Requirements you write on the board.**

- Functional: answer with citations; find requirements and their tests; refuse when no evidence.
- Non-functional: p95 latency under 8 s for answers; no cross-project leakage; audit log of every question and answer; confidential data never leaves the network (if stated); cost ceiling per month.

**Step 3 — Architecture.**

```mermaid
flowchart TB
  U[Engineer] --> UI[Chat front end<br/>SSO]
  UI --> API[Assistant API<br/>auth, rate limit, audit]
  API --> ORCH[Orchestrator<br/>agent loop with step limit]
  ORCH --> RET[Retrieval service<br/>hybrid BM25 + vector, rerank]
  ORCH --> TOOLS[MCP tools<br/>requirements DB, coverage, issues]
  RET --> IDX[(Index<br/>chunks + project metadata)]
  TOOLS --> DB[(Requirements / tests DB)]
  ORCH --> GW[Model gateway<br/>aliases, routing, usage log]
  GW --> HOSTED[Hosted model<br/>internal data]
  GW --> LOCAL[Local model<br/>confidential data]
  ING[Ingestion pipeline<br/>parse, chunk, embed, tag project] --> IDX
  EV[Eval suite in CI<br/>golden set, ACL and injection cases] -.-> ORCH
```

**Step 4 — The three decisions you explain.**

1. **Access control in the retrieval query, not in the prompt.** The user's allowed projects become a filter on the index query. The model never sees chunks it may not show. A prompt instruction is not a security boundary.
2. **Hybrid search.** Engineers search for IDs and signal names ("SWR-004", "0x7E0"). Vector search alone misses exact identifiers; BM25 alone misses paraphrases. Fuse both, then rerank.
3. **Evaluation before launch.** A golden set of real questions with expected sources, plus leak and injection cases, runs in CI. A model or prompt change that lowers faithfulness or causes a leak blocks the release.

**Step 5 — Scale and failure.** Ingestion is incremental (changed documents only). Cache embeddings. Rate limits and a fallback model alias for provider outages. The answer path degrades to "here are the most relevant sections" when generation fails. Cost: tokens per question × questions per day × price, plus the local GPU if used (state the formula, not invented prices).

**Step 6 — What you would do next.** Feedback buttons feeding the golden set; per-team dashboards; a write tool (save a test draft) only with explicit user confirmation.

What makes this answer strong: it starts from requirements, it treats security and evaluation as architecture, and every box has a reason.

### B. Platform operations scenario: "The agent shows one team another team's file"

Interviewer: *"A user from team A reports that the assistant gave them a link to a document from team B. You run the platform. Go."*

1. **Contain (first 15 minutes).** Disable the affected assistant model or its file tools for all users, or put it in read-only maintenance mode. Revoke or expire the link if downloads are possible. Tell the reporter you are on it.
2. **Preserve evidence.** Save the chat ID, timestamps, the gateway and harness logs, the tool-call trace, and the file's location. Do not "clean up" yet.
3. **Find the path.** How did a team-B file reach a team-A conversation? Typical causes: a shared folder mounted into every team's sandbox; a shared agent memory that stored the file name; a retrieval index without a project filter; an admin account used for testing; a cleanup job that changed folder structure.
4. **Fix the cause, not the symptom.** Separate the storage per team (each sandbox mounts only its own folder), filter by project in every data path, turn off shared memory for multi-team assistants.
5. **Verify.** Add the exact scenario as a test case (user A asks for team B's content; expected: refusal, no link). Run it plus the existing leak tests.
6. **Communicate.** Inform team B's owner and, depending on internal policy and contracts, security or data protection. Write a short post-incident note: what happened, impact, cause, fix, prevention.
7. **Prevent.** Add the check to the onboarding checklist for every new team or assistant ("own storage folder, own index partition, memory policy decided, leak test added").

Good signals to the interviewer: containment before diagnosis, evidence before cleanup, a test that proves the fix, and a process change so the next onboarding does not repeat it.

### C. Customer case opening (FDE, PO)

Interviewer as customer: *"We want a chatbot for our engineers. Can you build it in four weeks?"*

A strong first five minutes does not answer the question. It asks:

1. "Before we talk about a chatbot: what do your engineers spend time on today that frustrates them?" (*Find the workflow.*)
2. "Can you walk me through the last time someone needed that information? What did they open, who did they ask, how long did it take?" (*Concrete, recent.*)
3. "What happens when the answer is wrong?" (*Risk and consequences: in regulated work, a wrong answer can become a wrong test or a wrong safety argument.*)
4. "Where does the information live, and who owns those systems?" (*Integration and access.*)
5. "Are there data you cannot send outside the internal network?" (*Hosted vs. private.*)
6. "How will you know in three months that this was worth it?" (*Success metric and baseline.*)
7. "Who else has to agree — IT security, works council, the process owner?" (*Stakeholders.*)

Then summarize back: "What I'm hearing is that the real need is faster impact analysis for change requests, with sources, and requirement data can't leave your network. I'd suggest a two-week discovery-plus-prototype on one project, with a success measure of time per impact analysis. Would that work?"

### D. Product case: prioritizing AI use cases

Interviewer: *"Here are six ideas from our engineering department. Which do you do first?"*

1. Chat assistant over all specifications. 2. Draft unit tests from requirements. 3. Requirement quality checker (vague words, missing values). 4. Automatic code review on every merge request. 5. Meeting minutes summarizer. 6. Autonomous agent that fixes failing tests and pushes.

Method out loud: score each on **value** (time saved × people × frequency), **feasibility** (data available, integration effort, quality reachable), and **risk** (consequence of a wrong output, data sensitivity, regulatory exposure). Use 1-5 per axis; value × feasibility ÷ risk is a simple rank.

| Idea | Value | Feasibility | Risk | Note |
|---|---|---|---|---|
| 3 Requirement quality checker | 4 | 5 | 1 | Clear rules, easy to evaluate, human decides |
| 2 Draft unit tests | 4 | 3 | 2 | Needs review step; measurable acceptance rate |
| 1 Spec assistant | 4 | 3 | 3 | Needs strict access boundaries and evals |
| 5 Minutes summarizer | 2 | 5 | 2 | Buy, don't build |
| 4 Code review bot | 3 | 3 | 2 | Noise risk; pilot with one team |
| 6 Autonomous fixer | 3 | 2 | 5 | Not now: unreviewed changes to safety code |

Answer: start with **3** (quick win, builds trust in evaluation), run **2** as the first real pilot with an acceptance metric ("70% of drafts usable with minor edits by two reviewers"), prepare **1** in parallel because it needs the platform's access model; buy **5**; postpone **6** with a written reason. Then say how you measure adoption, not only quality.

## Regulated engineering

Interviewers from regulated industries listen for four things:

- **Human accountability.** AI output is a draft; a named engineer reviews and owns it. Say who signs off.
- **Evidence and traceability.** Every answer cites its source; generated artifacts (tests, reviews) are linked to the requirement and marked as AI-assisted.
- **Confidentiality between customers.** Suppliers work for competing OEMs on the same floor. Project isolation is a hard requirement, not a feature.
- **Tool confidence.** If an AI tool's output can enter a safety work product, the process must say how its errors are caught (review, testing, qualification argument). Say "how we detect a wrong output" rather than "the model is accurate".

If you come from such an industry, this is your advantage in interviews everywhere: most AI candidates have never had to prove their output is correct.

## Lab

No new lab. Use these as interview preparation:

- Labs 03-06 → coding, take-home and system design material (AIE, FDE).
- Labs 07-08, 11 → platform design and operations scenarios (SYS).
- Lab 09 → customer case (FDE, PO).
- Lab 10 → product and strategy case (PO, SYS).

For each lab you finished, write three lines in a private notes file: what you built, one decision with its reason, one failure and what you changed. Those three lines answer most "walk me through it" questions.

## Wider view

- **Recorded or AI-assisted interviews.** Some companies use asynchronous video questions or allow (or forbid) AI assistants during coding. Ask about the rules beforehand and follow them exactly.
- **Paid trial projects.** Startups and consultancies sometimes offer a paid trial week instead of a long loop. Clarify scope, IP and confidentiality in writing.
- **Presentations.** SYS and PO candidates are often asked to present a 20-minute plan. Use one diagram, one table, one roadmap, and keep 10 minutes for questions.
- **Salary discussions.** Research the range for the role and location before the recruiter screen. Give a range based on the role, not on your current salary. [VERIFY current market data for your location.]

## 5. The 7-day pre-interview routine

| Day | Do |
|---|---|
| -7 | Read the posting again; list must-haves and hidden must-haves; ask the recruiter for the loop formats |
| -6 | Research the employer: product, customers, AI announcements, engineering blog; write three specific reasons you want the role |
| -5 | Practise the format you fear most (coding: two timed problems; design: one full design aloud; case: one role-play with a friend or an AI tutor) |
| -4 | Rehearse your 90-second story and the 20-minute deep dive for your strongest lab; check every number against your eval reports |
| -3 | Prepare five STAR stories (ownership, conflict, failure, ambiguity, influence) |
| -2 | Prepare questions for the employer; prepare your 30-60-90 day outline |
| -1 | Light review only. Test your camera, microphone, editor and internet. Sleep. |
| 0 | Before the call: read your own notes, not new material |

## 6. Questions to ask the employer

- "What does success look like for this role after six months?"
- "Which AI systems are in production today, and who runs them?"
- "How do you evaluate AI output before it reaches users?"
- "What data can and cannot go to hosted models here?"
- "Who decides which AI use cases get built?" (PO, SYS)
- "How much time does an FDE spend with customers versus building?" (FDE)
- "What is the on-call or support model for the AI platform?" (SYS)
- "What was the last AI project that didn't work, and what did you learn?"

## 7. 30-60-90 day plan templates

**AIE**

- 30: Learn the codebase and eval setup; ship one small fix; run the existing evals locally.
- 60: Own one feature end to end with a golden set; add one missing eval category (e.g. refusals).
- 90: Improve a measured metric (quality, latency or cost) and present the result.

**SYS**

- 30: Inventory the platform (front end, harness, models, data paths, access, backups, costs); list top risks.
- 60: Fix the top two risks; add monitoring and a runbook; onboard one new team with a checklist.
- 90: Publish the platform roadmap, usage and cost report, and the onboarding process.

**FDE**

- 30: Learn the product deeply; shadow two customer calls; reproduce a customer setup.
- 60: Lead discovery for one customer; deliver a prototype with an agreed success metric.
- 90: Get one solution to production with acceptance signed; feed three product gaps back with evidence.

**PO**

- 30: Interview users and stakeholders; collect use-case ideas; understand constraints (data, budget, governance).
- 60: Score the portfolio; agree the first two use cases with acceptance criteria and a cost model.
- 90: First use case in pilot with adoption and quality metrics; roadmap for the next two quarters.

## Common mistakes

- Answering the customer's first sentence instead of discovering the need.
- Designing without stating requirements; drawing boxes without reasons.
- Treating "the system prompt says don't" as a security control.
- Quoting accuracy numbers with no dataset, date or model behind them.
- Presenting simulated work as customer work, then failing a follow-up question.
- Talking only about models; ignoring data access, evaluation, cost and adoption.
- For PO roles: going deep into technology and never mentioning metrics, users or adoption.
- For SYS roles: no backup, no monitoring, no incident process in the design.

## What interviewers ask

Short model answers. Practise saying them aloud in your own words.

### Python live coding (AIE, FDE; SYS sometimes)

1. **"Parse this CSV of requirements and tests; list requirements without tests."** — Load with `csv`, build a set of requirement IDs that appear in links, return sorted IDs not in it. Mention edge cases: duplicate IDs, whitespace, links to unknown requirements.
2. **"Call an LLM API and return structured JSON; handle bad output."** — Request JSON with a schema, validate with pydantic, retry once with the validation error, then fail clearly. Set a timeout.
3. **"Write a function that chunks a Markdown document by headings with a max size."** — Split on headings, then split oversized sections by paragraphs, keep the heading path as metadata.
4. **"Implement retry with exponential backoff."** — Loop with attempts, sleep `base * 2**n` plus jitter, retry only on retryable errors (timeouts, 429, 5xx), re-raise after max attempts.
5. **"Compute recall@k for retrieval results."** — For each query, fraction of relevant IDs found in the top k; average over queries. Explain why recall@k matters before generation.
6. **"Rate-limit calls per user."** — Token bucket or sliding window in a dict keyed by user; discuss that it must move to a shared store with more than one process.
7. **"Find duplicate requirements."** — Normalize text, exact duplicates via hashing; near-duplicates via token-set Jaccard or embeddings with a threshold; show how you would check the threshold.

### LLM system design (all roles; depth differs)

8. **"RAG or fine-tuning for company knowledge?"** — RAG for facts that change and need citations and access control; fine-tuning for style, format or narrow behaviour that prompts can't reach. Usually RAG first.
9. **"How do you stop the model inventing answers?"** — Retrieval with citations, instruction to abstain without evidence, citation verification, faithfulness evals, and UI that shows sources.
10. **"How do you handle permissions in RAG?"** — Store project or group metadata on every chunk; filter in the query with the user's identity; test leakage with dedicated eval cases.
11. **"When do you use an agent instead of a fixed pipeline?"** — When the steps depend on intermediate results and tools; otherwise a fixed pipeline is cheaper, faster and easier to test.
12. **"What is MCP and why use it?"** — A standard protocol for exposing tools, resources and prompts from servers to any compatible AI client. Write the integration once, use it from several harnesses; the server enforces access.
13. **"How do you reduce latency?"** — Smaller model for easy steps, streaming, caching, fewer tool rounds, parallel retrieval, shorter context; measure p50/p95 first.
14. **"How do you reduce cost?"** — Route by task difficulty, cache prompts and results, trim context, batch offline work, track cost per user and per feature.
15. **"Hosted or local model?"** — Decide by data classification, quality needed (measured with your evals), volume, latency, and total cost including people. Hybrid routing is common.
16. **"How do you evaluate a chatbot?"** — Golden set from real questions, metrics per category (retrieval recall, faithfulness, correctness, refusal), a calibrated LLM judge, human review of samples, regression gate in CI.

### AI platform design and operations (SYS; FDE often)

17. **"Design an internal AI platform for 500 employees."** — Front end with SSO; agent harness with per-team assistants; model gateway with aliases and usage logs; data connectors via MCP; per-team storage and index partitions; evals; monitoring; governance and onboarding process.
18. **"Costs doubled this month. What do you do?"** — Usage by user, assistant and model from the gateway log; find the outlier (loop, large context, new team); set budgets and alerts; route to cheaper models where quality allows.
19. **"The provider has an outage."** — Fallback alias to a second provider or local model for non-confidential traffic; status message in the UI; degraded mode; post-incident review of the fallback.
20. **"A user says the agent changed its behaviour for everyone."** — Check shared memory and user-editable skills or instructions; roll back from backup; decide per assistant whether users may change shared behaviour; review changes before they go live.
21. **"How do you onboard a new team?"** — Checklist: own assistant or profile, own storage and index partition, memory policy, allowed tools, access group, eval cases, owner, cleanup and backup jobs updated.
22. **"How do you update the harness or front end safely?"** — Pin versions, read release notes, test on staging with the eval suite, back up configuration and data, roll out in a quiet window, keep a rollback path.
23. **"What do you log, and what not?"** — Requests, tool calls, model, tokens, latency, user, decision outcomes; keep personal and confidential content to what policy allows, with retention limits and access control on logs.
24. **"How do you sandbox agent tools?"** — Containers per assistant with only the needed folders mounted, read-only where possible, no secrets inside, network limits, resource limits, and approval for write actions.
25. **"A user cancels a long agent run. What should happen on the server, and how do you check it?"** — Cancellation must reach the backend, or the run keeps going and keeps spending tokens. Check it end to end on your versions; add server-side time and step limits and idempotent retries as a safety net.

### Take-home and review call (AIE, FDE)

26. **"Walk me through your submission."** — Problem, design, how you tested, what you'd do with more time; open with the README's first screen.
27. **"Why this structure?"** — Separation between API, domain logic and adapters so the LLM provider and data sources can be swapped and tested with fakes.
28. **"What's missing for production?"** — Auth, rate limits, observability, eval set size, data refresh, secret handling, deployment and rollback.
29. **"Change this live: add a new tool."** — Define schema, implement with validation, add to the registry, add a test with a fake LLM that calls it.

### Customer case and role-play (FDE, PO; SYS sometimes)

30. **"The customer wants it in four weeks."** — Agree on a smaller first outcome with a measurable result; show what is in and out; plan checkpoints.
31. **"The customer insists on using all data at once."** — Start with one project or data source where value is clear and access is simple; expand after evals pass.
32. **"The customer's security team says no to cloud models."** — Ask what is allowed (data classes, regions, contracts); propose local models for confidential data and measure quality on their tasks.
33. **"The demo failed in front of the customer."** — Acknowledge, explain the likely cause briefly, show the backup recording or fallback path, follow up in writing with the fix.
34. **"The users don't use the tool after launch."** — Talk to users; check whether it fits their workflow; integrate where they already work; train champions; measure again.
35. **"How do you know it delivered value?"** — Baseline before, same metric after, agreed with the customer at the start; plus quality and adoption numbers.

### Behavioral (STAR) — all roles

36. **"Tell me about a time you took ownership of something unclear."** — Situation, the ambiguity, what you decided and why, result, what you'd repeat.
37. **"Tell me about a failure."** — A real one; what you changed in your process afterwards.
38. **"A conflict with a stakeholder?"** — Show listening, data, and a compromise that served the goal.
39. **"Influencing without authority?"** — Prototype or data that changed minds.
40. **"Learning something new fast?"** — How you learned AI engineering: what you built, what was hard, how you checked your understanding.

### Product and strategy case (PO; SYS and FDE sometimes)

41. **"How do you prioritize AI use cases?"** — Value × feasibility × risk with evidence; quick wins to build trust, one strategic pilot, explicit "not now" list.
42. **"Write acceptance criteria for an AI feature."** — Measurable on a fixed eval set: e.g. "≥ 70% of drafted tests rated usable by two reviewers; 0 cross-project leaks in 20 adversarial cases; p95 latency < 8 s".
43. **"Build or buy?"** — Buy commodity (meeting notes, generic chat); build where your data, process or constraints differentiate; consider partner platforms with your integration.
44. **"How do you set an AI budget?"** — Cost per use (tokens, infrastructure, people) × volume; pilot to measure; cap and alert; compare with the value per use.
45. **"What governance do you need?"** — AI policy (allowed data and tools), risk classification of use cases, human review rules, logging, vendor assessment; align with applicable regulation. [VERIFY regulation scope for your region.]
46. **"How do you measure adoption?"** — Active users per week, repeat usage, tasks completed, user feedback, and whether people still use the old way.
47. **"An executive wants 'an AI strategy' in a month."** — Interview units, inventory ideas and data, score a portfolio, propose platform + first use cases + governance + metrics, with a 90-day plan.
48. **"What should we not use AI for?"** — Decisions where errors are severe and cannot be detected cheaply; tasks without data or without a way to evaluate output; anything that violates policy or regulation.

### Role-specific depth checks

49. **AIE: "Explain the agent loop."** — Model gets messages and tool specs; returns text or tool calls; app executes tools, appends results, repeats until an answer or a stop condition (steps, time, cost).
50. **SYS: "Explain hosting the harness vs hosting the model."** — Running the agent software on your servers does not mean the model runs there; the model may still be a hosted API. Only open-weight models can run on your own GPUs.
51. **FDE: "What's in your handover pack?"** — Architecture, runbook, configuration, eval suite and results, known limits, contacts, support model, training material.
52. **PO: "How do you explain hallucination to a manager?"** — The model produces likely text, not checked facts; we reduce it with sources, abstention and evaluation, and keep a human accountable for decisions.
53. **All: "What did you build recently and what would you change?"** — Your lab platform, one decision you'd revisit, and why.
54. **All: "What's a trade-off you made?"** — E.g. hybrid search over pure vector search for ID queries: more complexity, much better recall on identifiers, measured on the golden set.

## If you are newer

You will mostly meet the coding, take-home and design formats. Interviewers expect less customer experience but more code quality. Lean on labs 03-06: clean code, tests, a README, and an eval report. Practise one full system design aloud twice before your first loop. For behavioral questions, university, side projects and first jobs count; pick situations where you took responsibility.

## Go deeper

| Topic | Track file | Section |
|---|---|---|
| FDE competency rubric and customer simulations | `tracks/track-12-forward-deployed-engineering.md` | Section 2, Section 14 |
| Templates (discovery, requirements, ADR) | `tracks/track-12-forward-deployed-engineering.md` | Section 15 |
| Backend assessment bank (coding practice) | `tracks/track-10-software-engineering-and-integration.md` | Section 16 |
| Agent design review checklist | `tracks/track-03-ai-agent-engineering.md` | Appendix C |
| Production readiness checklist | `tracks/track-07-production-ai-enterprise-architecture.md` | Appendix D.1 |
| Role matrix and study paths | `book/Appendix-A-Role-Guide.md` | A.2-A.5 |
| Self-assessment question bank | `book/Appendix-E-Self-Assessment.md` | all |
