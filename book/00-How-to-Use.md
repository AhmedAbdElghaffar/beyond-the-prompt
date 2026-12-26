# Beyond the Prompt

### Engineering, Running and Leading AI in Real Organizations: Building Systems People Can Trust

**Ahmed AbdElghaffar Farag**

Edition 1 — December 2026

---

# Chapter 0 — How to Use This Book

> **Roles and depth:** all roles
> **Hours:** AIE 2 · SYS 2 · FDE 2 · PO 2
> **Labs:** Lab 00 (all)

## Why it matters for the roles

Companies adopting AI need people who can make it work inside a real organization: build the features, run the platform, deliver to a customer, and decide what is worth building. Few of those people come from AI research. Most come from software engineering, and many from fields where engineers already think in requirements, interfaces, failure modes and evidence.

This book gets an experienced software engineer to interview level for four AI role families in 1 to 3 months. It does so by being selective: it teaches the material the roles are hired on, keeps the rest lighter, and makes you build and run one realistic AI platform while you read.

| Role | What this book gives you |
|---|---|
| **AIE** AI Engineer | Agents, tools, MCP, retrieval and evals you have built and tested yourself |
| **SYS** AI Systems / Transformation Engineer | A internal AI platform you have set up, secured and operated as its admin |
| **FDE** Forward Deployed Engineer | A delivery engagement from discovery to handover, with a working integration |
| **PO** AI Product Owner / product leadership | A use-case portfolio, a business case and acceptance criteria you can defend |

## Core

### Who the book is for

- **Primary readers:** software engineers with about 4-10 years of experience in any domain. Many come from regulated industries such as automotive, aerospace, rail, medical devices or energy. You know how to read a specification, test against it, debug and deliver with a team.
- **Also for:** engineers with 1-3 years of experience, and people from neighbouring roles (QA, systems engineering, project management). Each chapter ends with an "If you are newer" note.
- **Assumed:** you know Python and can read code that uses common libraries; you know Git, the command line and basic HTTP and SQL. The book does not teach Python.

### The four role families

Titles differ between companies; these four patterns cover most postings. Chapter 1 explains each in detail.

| Code | Role family | One line |
|---|---|---|
| **AIE** | AI Engineer | Builds AI features into products and internal tools |
| **SYS** | AI Systems / Transformation Engineer | Runs and grows an organisation's AI platform; often its AI platform admin |
| **FDE** | Forward Deployed Engineer | Owns a customer's problem end to end, from discovery to value |
| **PO** | AI Product Owner / product leadership | Chooses, shapes, accepts and scales AI use cases |

They share one core: how LLMs behave, agents and tools, retrieval, evaluation, security and delivery. They differ in depth. **Appendix A** is the role guide: a matrix of 30 topics against the four roles, with the depth each role needs, the chapters to read fully or skim, and the hours.

### How each chapter is built

```
Roles and depth / Hours / Labs      <- which roles need this chapter, how deep, how long
Why it matters for the roles         <- what each role does with the topic at work
Core                                 <- the material the roles are hired on
Worked example                       <- a realistic example with Northwind Mobility
Regulated engineering                <- what changes in safety- or compliance-relevant work
Lab harness (Hermes)                 <- where the lab runtime matters
Lab                                  <- the experiment, in the lab kit
Wider view                           <- lighter background knowledge
Common mistakes
What interviewers ask                <- questions with short model answers
If you are newer
Go deeper                            <- exact sections in the 13 track files
```

**Depth levels** used everywhere:

| Level | You can... |
|---|---|
| **A** Aware | Explain it and its limits in two minutes; know when it applies |
| **U** Use | Work with it correctly, documentation open |
| **B** Build | Build it from scratch and debug it |
| **O** Operate | Run it for real users: deploy, monitor, secure, recover |
| **L** Lead | Decide, estimate and defend the choice to management or a customer |

Read the **Core** at your role's depth. Read **Wider view** once, lightly; it exists so you can follow conversations about topics your role does not build (for example, a PO listening to an argument about quantization, or an AI engineer listening to a budget discussion).

### Three threads through the book

**1. Harnesses in general, Hermes in the labs.** An *agent harness* (or agent runtime) is the software around a model that runs agents for people: the loop, tools, memory, skills, sandbox and API. The book explains harnesses in general, because every company picks a different one. The labs use **Hermes Agent**, an open-source harness, so that you work hands-on with a real one. Hermes-specific notes sit in boxes marked *Lab harness (Hermes)*.

**2. The regulated engineering lens.** The topics are generic, but every chapter has a box on what changes when AI output feeds safety- or compliance-relevant work: traceability, verification evidence, human review, confidentiality between customers, audit trails, tool qualification. This is a strong niche for engineers from regulated industries, and the habits it teaches are good practice everywhere.

**3. Simulated and real.** Every lab has two versions:

- **Simulated:** you work for *Northwind Mobility*, a fictional supplier of embedded software for EV charging and powertrain ECUs, with two confidential customer projects and fully synthetic data.
- **Apply it in a real organisation:** what to do with a real organisation's platform or processes (your own, with permission), without letting confidential data leave the organisation.

### The lab platform

You play Northwind Mobility's **AI platform engineer**: the person who runs the company's AI platform and builds its first AI capabilities for the engineering teams. Chapter by chapter you build this:

```mermaid
flowchart TB
  U[Engineer] --> OW[Chat front end<br/>Open WebUI]
  OW --> HM[Agent harness<br/>Hermes]
  OW --> GW[Model gateway]
  HM --> GW
  HM -->|MCP| MCP[northwind-mcp server]
  AG[Your own agent] --> GW
  AG -->|MCP| MCP
  MCP --> TH[tracehub API<br/>requirements, tests, trace links, issues]
  MCP --> RS[Retrieval service<br/>specification documents]
  GW --> H[Hosted model]
  GW --> L[Local model<br/>Ollama]
  EV[Evals and regression gate] -.-> AG & RS
```

| Lab | Chapter | You add |
|---|---|---|
| 00 | 0 | Tools, the lab kit, synthetic data |
| 02 | 2 | Token cost, nondeterminism and GPU memory experiments |
| 03 | 3 | tracehub API with per-user project access |
| 04 | 4 | Your own agent loop and the northwind-mcp server |
| 05 | 5 | Permission-aware retrieval with citations |
| 06 | 6 | Golden sets, a calibrated judge, a regression gate |
| 07 | 7 | Open WebUI, Hermes agent instances, model gateway, local model |
| 08 | 8 | TLS, identity, secrets, backups, runbook, attack tests |
| 09 | 9 | A simulated delivery engagement pack |
| 10 | 10 | Use-case portfolio, business case, AI policy outline, 90-day roadmap |
| 11 | 11 | Multi-tenant supervisor design, threat model, scoped-token spike |

The lab kit lives in `labkit/`. Its contract (`labkit/CONTRACT.md`) defines the data, services and ports. Reference solutions exist for every coding lab: try first, then compare.

### Time: 6, 8 or 12 weeks

| Track | Hours/week | Weeks | Typical week |
|---|---|---|---|
| Intensive | 20-22 | 6 | Two chapters in some weeks; core labs plus "apply it in a real organisation" variants |
| Standard | 15 | 8 | One chapter per week: about 5 h reading, 8 h lab, 2 h interview practice from week 4 |
| Relaxed | 10 | 12 | One chapter every 1.5 weeks; same labs, more buffer |

Role paths shorten the total: about 105-120 hours for AIE, SYS and FDE, about 70 hours for PO. **Appendix B** has week-by-week plans for each track and role.

### Assessment

There are no tests or scores in this book. You find out where you stand in three ways:

1. **The labs.** A lab that runs, and that you can explain line by line, is the evidence.
2. **Self-assessment.** Appendix E has a role-based question bank: for each chapter, the questions and tasks your role should handle, with the key points of a good answer and the lab that proves it.
3. **Interviews.** Chapter 12 prepares you for each role's interview formats. Start practicing from week 4.

### Honesty about evidence

You will show your lab work in interviews. Label it correctly:

| Label | Means |
|---|---|
| **REAL** | Done at work or for a real user |
| **REAL-SANITIZED** | Real work, described without confidential details |
| **SIMULATED** | Lab or exercise; fictional company or customer |
| **PLANNED** | Not done yet |

"I built a permission-aware retrieval service for a fictional supplier and tested it against cross-project leaks" is a strong sentence. Presenting a simulation as customer work is the fastest way to fail an interview.

### Working with an AI tutor

The book works well with an AI assistant as tutor. Useful patterns:

- "Teach me the Core of Chapter N, section X, for the role SYS. Concept first, one example, then ask me one question at a time."
- "Here is my Lab 04 code. Review it like a senior engineer: the single most important problem first."
- "You are the customer in Chapter 9, engagement 1. Answer only what I ask."
- "Interview me for an FDE role using Chapter 12. After each answer: what was good, the main weakness, a better answer."

Don't ask the tutor to write the lab for you. You will be asked to explain it.

## Worked example

**Planning your route (a reader in the SYS + PO combination, standard track).**

1. Appendix A, A.3: chapters 7, 8 and 10 are full for both roles; chapter 3 is Core only for SYS and skim for PO.
2. Appendix A, A.4: SYS ≈ 119 h, plus PO-only material (most of chapter 10 is already in SYS) ≈ 130 h in total. At 15 h/week that is about 9 weeks, so choose the 8-week standard track with a few extra hours in weeks 6-7, or the 12-week relaxed track.
3. Appendix B: copy the SYS standard calendar and add the PO items of chapters 9 and 10 in weeks 7-8.
4. Lab 00 today; Lab 07 becomes the centre of the portfolio.

## Regulated engineering

If you come from a regulated industry, notice what you already have: requirements discipline, traceability, verification thinking, configuration management, and the habit of asking "how do we know this is correct?". AI systems need all of it, and many AI teams lack it. The book will show you, chapter by chapter, where these habits apply (evaluations as verification evidence, trace links as data, human review gates, confidentiality between customers) and where they need to change (outputs are probabilistic; "correct" often means "within an agreed error rate").

## Lab

`labkit/labs/lab-00-setup.md`: install the tools, clone or copy the lab kit, generate the Northwind Mobility data, look at the planted defects, and set a spending limit on your model provider account. Expected result: the dataset is generated (60 requirements, 75 test cases, 40 issues, 12 documents in two projects) and you can explain why `PRJ-A` and `PRJ-B` must never see each other's data.

## Wider view

The thirteen track files next to this book (`tracks/track-*.md`) hold far more than the book: the mathematics of neural networks, CUDA, fine-tuning labs, Kubernetes, desktop application packaging, and more. Each track file now starts with a **Fast-Track map** that says which sections the book relies on (Must), which are useful (Should) and which are long-term depth (Later). Appendix C maps every chapter to its track sections, and suggests what to study after the book for each role.

## Common mistakes

- Trying to read every chapter at full depth. Use the role guide.
- Reading without doing the lab. Interviews test what you have done.
- Spending week 1 on transformer mathematics. It feels like "real AI" but no role in this book is hired on it.
- Building the lab on internal data "just to test". Use the synthetic data; for the "apply it in a real organisation" variants, follow your organisation's rules.
- Waiting until the end to practice interviews.

## What interviewers ask

1. **"Why are you moving into AI?"** — Outcome-focused: what you want to build or change, and why your background helps (verification, delivery, domain).
2. **"What have you built?"** — Your lab platform, labeled as simulated, plus any real work you can describe within confidentiality.
3. **"Which role fits you best, and why?"** — Name one or two, linked to what you enjoyed most in the labs.

## If you are newer

Follow the AIE or FDE path. Spend extra time on chapters 3-6 and their labs: for junior roles the quality of what you built is the main evidence. Skim chapters 10 and 11 at first and come back later.

## Go deeper

| Topic | Track file | Section |
|---|---|---|
| Program goal and roles | `tutor/ProjectGoal.md` | Section 2, Section 5 |
| Typical internal AI platform | `tutor/ProjectContext.md` | Section 3 |
| All track sections by chapter | `book/Appendix-C-Track-Map.md` | all |
