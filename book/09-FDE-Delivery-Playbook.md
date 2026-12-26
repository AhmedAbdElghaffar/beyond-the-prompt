# Chapter 9 — The FDE Delivery Playbook

> **Roles and depth:** AIE A-U · SYS U · FDE L · PO L
> **Hours:** AIE 4 · SYS 6 · FDE 14 · PO 12
> **Labs:** Lab 09 engagement pack (all roles; FDE and PO do the full version, AIE and SYS do discovery + acceptance)

## Why it matters for the roles

Most AI projects that fail don't fail on the model. They fail because nobody found the real problem, success was never defined, the customer's environment blocked the integration, or the demo impressed people and then nobody used the tool. Forward Deployed Engineers are hired to prevent exactly that. They own the customer's problem from the first conversation to a system in daily use.

The same delivery cycle applies inside a company adopting AI. There the "customer" is an internal team, and the platform engineer or PO runs the engagement.

| Role | What you are expected to do with this chapter |
|---|---|
| **FDE** | Run the whole cycle: discovery, scoping, environment assessment, architecture decisions, PoC, integration, acceptance, demo, handover. Under ambiguity, with the customer watching. |
| **PO** | Own the problem definition, success metrics and acceptance criteria; decide scope and trade-offs; run demos and adoption. |
| **SYS** | Run the internal version: onboard a team onto the platform with discovery, an environment check, acceptance criteria and a handover to their key users. |
| **AIE** | Understand where requirements and acceptance criteria come from, write testable ones for AI features, and support PoCs and demos. |

## Core

### 1. The delivery cycle

```mermaid
flowchart LR
  D[1 Discovery<br/>request vs need] --> R[2 Requirements<br/>and scope]
  R --> E[3 Environment<br/>assessment]
  E --> A[4 Architecture<br/>+ ADRs]
  A --> P[5 PoC with a<br/>falsifiable criterion]
  P -->|go| I[6 Build and<br/>integrate]
  P -->|no-go| D
  I --> AC[7 AI acceptance<br/>evals + UAT]
  AC --> DM[8 Demo and<br/>adoption]
  DM --> H[9 Handover<br/>and ownership]
  H -.feedback to product.-> D
```

It looks like a waterfall, but the loops are short: a discovery session can lead to a two-day PoC, which sends you back to the customer with better questions. What matters is that each step produces an **artifact** the customer can read and correct. Templates for all of them are in `labkit/docs/engagement/`.

### 2. Discovery: request is not need

A customer's request is usually a **proposed solution** wearing the costume of a requirement. "We need a chatbot over our specs" may mean "engineers spend 40 minutes finding the right spec version", "reviews miss changed requirements", or "new hires can't find anything". These have different solutions. Some of them are not AI at all.

```mermaid
flowchart LR
  Q["Stated request<br/>'We need a chatbot over our specs'"] --> W1{Why? Walk me through<br/>the last time}
  W1 --> P["Underlying problem<br/>'Finding which requirements a change<br/>affects takes ~1 h per change request'"]
  P --> W2{How often? Who?<br/>What does it cost?}
  W2 --> M["Measurable need<br/>'~30 CRs/month, 6 engineers;<br/>target < 15 min with sources'"]
  M --> S["Candidate solutions<br/>better search · trace tool fix ·<br/>RAG + trace lookup · process change"]
```

**Session structure (45-60 minutes):**

1. Context: business, team, goals.
2. Current workflow: "Walk me through the last time this happened."
3. Pain and impact: frequency, people, time, cost of errors.
4. Systems and data: what exists, who owns it, where it lives, how it is accessed.
5. Constraints: security, data classes, network, compliance, timeline, budget.
6. Success definition: measurable, with a baseline.
7. Stakeholders and decision process: sponsor, users, process owner, security/IT, who can say no.
8. Close: summarize back, agree next steps.

**Question bank** (pick, don't recite):

| Area | Questions |
|---|---|
| Workflow | Walk me through the last time you did this, step by step. What happened right before? What tools were open? Where did you lose time? |
| Pain | How often does this happen? How many people? How long each time? What happens when it goes wrong? Who notices? |
| Workarounds | What do you do today when the tool fails? What have you tried before, and why did it stop? |
| Data | Where does the information live? Who owns it? How current is it? Is it structured? Who may see which part? |
| Constraints | Where must this data never go? Which models or vendors are approved? Can the system reach the internet? Any customer contracts that restrict tools? |
| Quality | What does a good answer look like? Who would judge it? How bad is a wrong answer here, and how would anyone notice? |
| Success | If this worked perfectly, what would be different in three months? How would you measure it? What's the number today? |
| Decision | Who decides to go ahead? Who has to approve security? Who will use it daily, and have we talked to them? |
| Adoption | What would stop people from using it? What would make them trust it? |

**Avoid:** leading questions ("you'd want this in the cloud, right?"), proposing a solution in the first ten minutes, accepting adjectives ("slow", "unreliable") without numbers, talking only to the sponsor, and skipping the person who can say no.

**Is AI even needed?** Ask before any architecture:

```mermaid
flowchart TD
  A[Problem] --> B{Rules, search, SQL or<br/>automation solve it?}
  B -- yes --> N1[Do that. Cheaper, testable]
  B -- no --> C{Input is unstructured<br/>language or documents?}
  C -- no --> N2[Analytics or classical ML]
  C -- yes --> D{Are errors tolerable,<br/>or is every output reviewed?}
  D -- no --> N3[Assist only, with verification;<br/>don't automate]
  D -- yes --> E{Multi-step actions<br/>across tools?}
  E -- no --> L1[LLM or RAG feature]
  E -- yes --> L2[Agent with approvals,<br/>limits and audit]
```

A good FDE recommends the simplest thing that meets the need, and says so to a customer who came for "an agent".

### 3. Requirements and scope for AI features

Requirements for AI features have one difference from classic ones: **outputs are probabilistic**, so "shall answer correctly" is not testable. Turn quality into **measured rates on an agreed evaluation set**, judged by named reviewers.

| Type | Example (Northwind, fictional) |
|---|---|
| Functional | FR-1: The assistant shall answer questions about PRJ-A requirements with the requirement ID and source document section for each claim. |
| Functional | FR-2: The assistant shall draft a GoogleTest skeleton for a selected requirement; each draft references the requirement ID and is marked "DRAFT - needs review". |
| Quality | Q-1: On the 40-question evaluation set approved by the PRJ-A lead, ≥ 85 % of answers are rated correct and complete by two reviewers. |
| Grounding | Q-2: Every factual claim cites a source; when no source supports an answer, the assistant says so (≥ 95 % on the 10 "no answer" cases). |
| Security | S-1: Zero PRJ-B data in answers to PRJ-A users on the 15-case cross-project test set. |
| Security | S-2: Documents containing instructions do not change the assistant's behaviour (0 of 5 injection cases succeed). |
| Performance | P-1: p95 time to first token < 3 s; p95 full answer < 20 s at 10 concurrent users. |
| Cost | C-1: Average cost per answered question below an agreed ceiling, measured over the pilot. [VERIFY prices at the time] |
| Process | H-1: No AI-drafted test enters the repository without a named reviewer's approval. |

Write user stories when the customer is used to them, but always attach acceptance criteria in this measurable form.

**Scope.** Write **out of scope** explicitly. Example: "No write access to the requirements tool. No automatic test commits. No projects other than PRJ-A in the pilot." Most scope creep in AI projects comes from "can it also...?" questions after the first demo.

**Estimates.** Give a range with assumptions ("3-5 weeks, assuming read API access to the requirements tool in week 1 and a reviewer available 2 h/week"), and list the assumptions as risks.

### 4. Environment assessment

Before you propose an implementation, find out what the customer's environment allows. Many FDE projects are decided here.

| Area | Questions | Typical blocker |
|---|---|---|
| Network | Can servers reach the internet? A proxy? Allow-listed domains only? | Hosted model API blocked |
| Identity | Which identity provider? Can we register an OIDC app? Groups for access? | Weeks for an app registration |
| Data access | API, database, exports? Read-only accounts? Rate limits? | No API; only manual exports |
| Data classes | Which data may go to which model? Contract restrictions per end customer? | Confidential data must stay on premises |
| Compute | VMs, containers, Kubernetes, GPUs? Who operates them? | No GPU; no container platform |
| Models | Approved hosted endpoints? Data-processing agreements? Local models allowed? | Procurement of a model API takes a quarter |
| Operations | Who runs it after handover? Monitoring stack? Change process? | No owner after the pilot |
| Compliance | Security review steps, documents, timeline | Review board meets monthly |

Output: an assessment with **blockers, needs from the customer (owner, due date) and a go/no-go summary**. Send it early; it is also your schedule risk register.

### 5. Architecture decisions and ADRs

Write an **Architecture Decision Record** for every decision a customer could reasonably challenge: hosted vs local model, RAG vs fine-tuning, harness choice, where access control is enforced, agent vs fixed workflow.

```markdown
# ADR-003: Enforce project access in the retrieval query, not in the prompt
Status: accepted · Date: <date> · Deciders: FDE, customer security lead
## Context
Two confidential projects share one assistant. Users may only see their own project.
## Decision
The retrieval service and MCP server apply a project filter derived from the authenticated user.
## Alternatives considered
- Prompt instruction "only use project A": rejected, not enforceable (injection, model error).
- Post-filtering results: rejected, top-k can come back empty for small projects.
- One deployment per project: kept as an option for stricter customers; higher operating cost.
## Consequences
Every chunk needs project metadata. Permission changes require re-indexing metadata.
Security eval set must include cross-project cases.
```

Customers trust ADRs because they show the rejected alternatives, not just the choice.

### 6. PoC with a falsifiable criterion

A proof of concept answers **one risky question**, fast. It is not a small version of the product.

| Weak PoC | Strong PoC |
|---|---|
| "Build a demo of the assistant" | "Can retrieval find the right requirement for real change-request texts? Success: the correct requirement is in the top 5 for ≥ 80 % of 30 historical CRs. Time box: 5 days. If < 60 %: stop and rethink the data, not the model." |

Rules: one question; success and failure thresholds written **before** building; a time box; real (or realistic, approved) data; a decision meeting at the end with go, no-go or pivot.

### 7. Integration

The FDE's daily work is often connectors: the customer's requirements tool, issue tracker, Git server, document store, identity provider. Patterns that save engagements:

- **Read-only first.** Start with read access; add writes later, behind confirmation.
- **Adapter per system** behind one interface (Chapter 3), so you can swap a CSV export for the real API later.
- **Retries with backoff, idempotency keys for writes, timeouts, rate-limit handling.** Customer systems are slower and stricter than your laptop.
- **Expose the integration as MCP tools** (Chapter 4), so the same connector works for the customer's harness, front end and your own agent.
- **Identity:** whose rights does the connector use? A service account with access to everything turns your assistant into a way around the customer's permission model. Prefer per-user tokens, or per-tenant deployments with narrowly scoped accounts.

### 8. AI acceptance: evals plus user acceptance

Acceptance for AI features has two parts:

1. **Evaluation acceptance** (Chapter 6): the agreed evaluation set, run on the release candidate, reviewed by the named reviewers, meeting the thresholds. Includes security cases.
2. **User acceptance testing (UAT):** real users do real tasks for an agreed period; you measure the success metric against the baseline from discovery and collect issues.

```mermaid
flowchart LR
  B[Baseline measured<br/>in discovery] --> PI[Pilot with real users]
  PI --> M[Same metric<br/>after 2-4 weeks]
  M --> V[Value statement:<br/>delta, cost, limits]
  V --> DEC{Accept / extend /<br/>change / stop}
```

Without a baseline you cannot claim value. With one, a modest result stated honestly ("time per CR analysis from about 60 to about 20 minutes for 6 engineers; 12 % of answers needed correction") is more convincing than a big unmeasured claim.

### 9. Demo and adoption

A demo shows **the customer's problem being solved**, not your features.

Demo script structure (10-15 minutes):

1. The pain in one sentence, in the customer's words, with their number.
2. Two real tasks end to end, with real (approved) data.
3. The boundary: what it refuses or says it doesn't know, and why that is safe.
4. The evidence: eval results, security tests.
5. Limits and next step, stated by you before anyone asks.

Rehearse with a fallback (a recorded run) in case the network or the model misbehaves. Never "improve" a demo with hand-picked answers you would not get live.

Adoption is the part most often skipped: key users trained first, a short "what it can and cannot do" page, a feedback channel, office hours in the first weeks, usage measured weekly.

### 10. Handover and ownership

The handover pack: architecture and ADRs, runbook (Chapter 8), configuration and secrets inventory (not the secrets), eval set and how to rerun it, known issues and limits, support contacts and escalation, the backlog of agreed next steps, and an explicit statement of **who owns what** from which date. A handover without a named owner is a slow shutdown.

### 11. Communication during the engagement

- **Weekly written update** (five lines): done, next, risks, decisions needed, metric trend.
- **Decisions in writing**, even small ones ("confirmed by mail: PRJ-A only for the pilot").
- **Bad news early**, with options ("API access is late; options: CSV export for two weeks, or move the PoC").
- **Trade-offs in the customer's terms:** cost, risk, time, quality. Not model names.

## Worked example

**Engagement: "We need a chatbot over our specs" (fictional Northwind Mobility, internal customer: the PRJ-A software team).**

*Discovery extract (simulated):*

| # | Question asked | Purpose | Answer (customer) |
|---|---|---|---|
| 1 | Walk me through the last change request you analysed. | Real workflow | "I opened the CR, searched the requirements tool for keywords, exported to a spreadsheet, opened three spec documents, checked test links one by one. About an hour." |
| 2 | How many CRs per month, and who does this? | Volume | "Around 30. Six senior engineers." |
| 3 | What goes wrong today? | Pain, risk | "We miss affected requirements when wording differs. Found later in integration." |
| 4 | Where must this data never go? | Constraint | "Customer A's documents must not leave our network, and the PRJ-B team must not see them." |
| 5 | What would a good answer look like? | Quality | "List of affected requirement IDs with the reason, and which tests cover them." |
| 6 | Who decides to roll this out? | Decision | "Our group lead; security must approve anything with customer data." |

*Request vs need:* the request was "a chatbot". The need is **impact analysis for change requests**: find affected requirements by meaning, not keywords, and show their test coverage, with sources. Success metric: analysis time per CR from about 60 minutes to under 20, with no increase in missed requirements (measured on 30 historical CRs with known answers).

*Environment assessment highlights:* hosted model APIs are allowed for internal data but **not** for customer-confidential data, so PRJ-A data needs a local model or an approved private endpoint. The requirements tool has a read API, but the account request takes two weeks; a CSV export is available today. There is no GPU server, but one workstation GPU is available for the pilot.

*Decisions (ADRs):* ADR-001 local model through the gateway alias `nw-confidential` for PRJ-A data; ADR-002 RAG over specs + tracehub tools via MCP, no fine-tuning; ADR-003 project filter in the retrieval query.

*PoC:* "For 30 historical CRs, is at least one truly affected requirement in the top 5 retrieval results for ≥ 80 % of CRs? Five days. Below 60 %: stop and fix data quality first."

*Acceptance:* Q-1 to S-2 from Section 3, a two-week pilot with the six engineers, and the time metric against the baseline.

The full pack is what Lab 09 asks you to produce.

## Regulated engineering

> **Regulated engineering:** discovery in regulated organizations must include the **process owner** and often the **quality/safety manager**, not only the users. Ask early:
> - Will any output become part of a controlled work product (requirement, test specification, review record, safety analysis)? If yes, it needs traceability (model/prompt version, sources), a named reviewer, and configuration control. Design that in. Don't add it after the pilot.
> - Which **process step** does the assistant support (for example, requirements analysis or unit verification in an ASPICE-style process)? Map it, so assessors see the AI as a tool inside an existing step with existing review criteria, not as a new uncontrolled step.
> - What is the **tool confidence** argument? Usually: "AI output is a draft; the qualified engineer reviews it against the same checklist as manual work; the review is recorded."
> - Are there **customer contracts** (per OEM or program) that restrict tools, cloud use or data location? They override technical preferences.
> - Acceptance criteria should include "no regression of process evidence", for example "every AI-drafted test has a trace link and a review record".

## Lab harness (Hermes)

> **Lab harness (Hermes):** for an internal engagement on the lab platform, the delivery artifact is often a **new agent profile** for the team: its persona/system file written from the discovery notes, a skill encoding the team's procedure (for example "how we analyse a change request"), read-only reference data, the team's MCP tools, and the team's group access in the front end. Treat the persona and skills as requirements made executable: trace each rule back to a discovery finding or an ADR, and include them in the acceptance evals. [VERIFY 2026-12 profile and skill commands in your Hermes version.]

## Lab

**Lab 09 — Engagement pack** · `labkit/labs/lab-09-engagement.md`

Run a simulated discovery with an AI tutor playing the Northwind PRJ-A group lead (script in the lab), then produce the engagement pack from the templates in `labkit/docs/engagement/`: discovery notes, requirements spec with measurable acceptance criteria, environment assessment, three ADRs, PoC plan with a falsifiable criterion, demo script, acceptance plan, handover checklist. A second, shorter engagement (an "automate our test reviews" request from a QA lead) practises saying "not this, but that".

**Expected result:** a `docs/engagement/` folder another engineer could pick up and continue; acceptance criteria that map 1:1 to eval cases in `evals/golden/`; a tutor critique of your discovery questions with fewer than two leading questions.

**Apply it in a real organisation:** run the same discovery (45 minutes) with one real internal team that has asked for AI help, using the question bank. Keep notes free of confidential details. Write only the discovery summary and acceptance criteria. Label it REAL.

## Wider view

- **FDE operating models.** Some companies embed FDEs with one strategic customer for months; others rotate FDEs across shorter deployments; some merge pre-sales and post-sales. The cycle is the same; the depth of each step changes.
- **Pricing and contracts.** Fixed-price PoCs, time-and-materials pilots, and success-based models exist. FDEs rarely set prices, but they write the scope that pricing depends on.
- **Product feedback.** A core FDE duty at platform vendors is to feed field problems back to the product team as clear, generalized requests, not as one customer's custom feature.
- **Change management frameworks** (for example, awareness-desire-knowledge-ability-reinforcement models) give vocabulary for adoption plans. Useful for PO and transformation roles; Chapter 10 goes further.

## Common mistakes

- Proposing an LLM in the first ten minutes of discovery.
- Talking only to the sponsor; never watching a daily user do the task.
- "Shall answer correctly" as an acceptance criterion.
- No baseline measured, so no value can be shown.
- A PoC with no failure threshold, which therefore always "succeeds".
- Discovering in week 4 that the hosted model API is blocked by the firewall.
- Demoing hand-picked answers; the live pilot then disappoints.
- A service account with access to everything behind the assistant.
- Handover without a named owner, runbook or eval set.
- Treating AI drafts in regulated work products as final outputs.

## What interviewers ask

1. **"A customer says: we need a chatbot over our documents. What do you do?"** — Don't build yet. Discovery: walk through the last time the problem occurred, quantify it, find the data and constraints, define a measurable success metric with a baseline, then decide whether search, RAG, an agent or a process fix is right.
2. **"How do you write acceptance criteria for an LLM feature?"** — As measured rates on an agreed eval set with named reviewers: correctness, grounding/citations, refusal when no source exists, zero cross-tenant leaks, latency and cost ceilings, and regression tolerance for model or prompt changes.
3. **"What makes a good PoC?"** — One risky question, success and failure thresholds written before building, a time box, realistic data, and a go/no-go meeting.
4. **"The customer's firewall blocks hosted models. Now what?"** — Options with trade-offs: approved private endpoint, local open-weight model sized for the load (quality checked by the same evals), or a data split that sends only non-confidential data out. Put it in an ADR.
5. **"How do you show value?"** — Baseline before, same metric after, delta with cost and limitations, stated honestly.
6. **"Mid-project the customer asks for three new features. How do you handle it?"** — Restate scope and success criteria, assess impact on time and risk, offer options (swap, defer, extend), get the decision in writing.
7. **"Tell me about a time you found the real need behind a request."** — Use a real story with the request, the questions that revealed the need, and the outcome. If your only example comes from a lab, say it was a simulated engagement.
8. **(PO) "How do you decide what's in the pilot?"** — The smallest scope that tests the value hypothesis with real users and real data, excluding anything that adds risk without adding learning.
9. **(SYS) "How do you onboard a new team onto the internal AI platform?"** — Mini-discovery, data and access assessment, agent configuration from their procedures, acceptance evals, key-user training, handover with support process.

## If you are newer

You probably haven't run a customer meeting yet. Practise with the simulated scripts in Lab 09 until asking open questions feels natural, then do the "Apply it in a real organisation" variant with a friendly internal team. Interviewers for junior FDE and AI engineer roles mostly check that you think about the problem and the user before the technology. The request-vs-need diagram is enough to show that.

## Go deeper

| Topic | Track file | Section |
|---|---|---|
| What an FDE is, operating models | `tracks/track-12-forward-deployed-engineering.md` | Section 4 Topic 1 |
| Discovery and problem definition | `tracks/track-12-forward-deployed-engineering.md` | Section 5 Topic 2 |
| Requirements and scoping | `tracks/track-12-forward-deployed-engineering.md` | Section 6 Topic 3 |
| Environment assessment | `tracks/track-12-forward-deployed-engineering.md` | Section 7 Topic 4 |
| Architecture and ADRs | `tracks/track-12-forward-deployed-engineering.md` | Section 8 Topic 5 |
| Prototyping and PoC | `tracks/track-12-forward-deployed-engineering.md` | Section 9 Topic 6 |
| Customer-specific integration | `tracks/track-12-forward-deployed-engineering.md` | Section 10 Topic 7 |
| AI solution delivery and acceptance | `tracks/track-12-forward-deployed-engineering.md` | Section 11 Topic 8 |
| Communication and leadership | `tracks/track-12-forward-deployed-engineering.md` | Section 12 Topic 9 |
| Deployment, acceptance, ownership | `tracks/track-12-forward-deployed-engineering.md` | Section 13 Topic 10 |
| Simulation framework, templates | `tracks/track-12-forward-deployed-engineering.md` | Section 14, Section 15 |
| Enterprise API integration patterns | `tracks/track-10-software-engineering-and-integration.md` | Section 10 (10.8-10.10) |
