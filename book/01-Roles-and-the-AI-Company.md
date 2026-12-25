# Chapter 1 — The Roles and the Company Adopting AI

> **Roles and depth:** AIE L · SYS L · FDE L · PO L (you must be able to explain your role and how it fits the organisation)
> **Hours:** AIE 3 · SYS 3 · FDE 3 · PO 3
> **Labs:** none (a job-description exercise in the Worked example)

## Why it matters for the roles

"AI role" is not one job. An AI Engineer, an AI platform admin, a Forward Deployed Engineer and an AI Product Owner may all touch the same platform, yet each is hired on different evidence and judged on different outcomes. To use your study time well you need to know which outcome you are aiming at.

You also need a picture of the organisation around the roles: how organizations adopt AI step by step, who owns what, and where each role creates value. Interviewers ask about this ("How would you roll out an assistant to 200 engineers?"), and the answer shapes every later chapter.

| Role | What you take from this chapter |
|---|---|
| AIE | Where features come from, who accepts them, who runs them after you |
| SYS | The platform you will own and the teams that depend on it |
| FDE | How to read a customer organization and find the real owner of a problem |
| PO | The adoption stages and where use cases come from and die |

## Core

### 1. The four role families, by outcome

| | **AIE** AI Engineer | **SYS** AI Systems / Transformation Engineer | **FDE** Forward Deployed Engineer | **PO** AI Product Owner / lead |
|---|---|---|---|---|
| **Paid for** | AI features that work and keep working | An AI platform that teams actually use, safely and affordably | A customer's problem solved in production | The right AI use cases built, adopted and measured |
| **Daily work** | Prompts and structured outputs, agents and tools, retrieval, evals, backend integration | Platform setup and upgrades, agent instances per team, access and identity, model routing, security, onboarding, cost and usage reporting, governance | Discovery with users, scoping, building integrations and workflows on site or remote, debugging in the customer's environment, demos, handover | Use-case discovery and prioritization, acceptance criteria, business case, roadmap, adoption and change management |
| **Common titles** | AI Engineer, LLM Application Engineer, Applied AI Engineer | AI Platform Engineer, AI Systems Engineer, AI Transformation Engineer/Lead, AI Enablement Lead | FDE, Forward Deployed Software Engineer, AI Solutions Engineer, AI Deployment Engineer | Technical PO (AI), AI Product Manager, AI Program Lead |
| **Interviewed on** | Coding, LLM application design, evals | Platform design, operations scenarios, security, stakeholder handling | Coding, system design, customer case / role play | Product case, prioritization, metrics, strategy |
| **Typical employer** | Product companies, AI startups, internal AI teams | Enterprises and suppliers building internal platforms, consultancies | AI platform vendors, AI startups, consultancies | Enterprises, product companies, consultancies |

**Related titles you will meet:**

- **Solutions Engineer / Solutions Architect** (pre-sales): close to FDE but focused on demos, proposals and proofs of concept during the sale. The FDE typically writes and owns production code after the deal. Boundaries vary by company.
- **Head of AI / CTO:** owns the AI portfolio or all technology. Usually hired on a track record of shipped AI systems and people leadership. A realistic path goes through SYS, FDE or PO first; small companies sometimes hire a hands-on "first AI person" earlier.

### 2. What all four share

Strip the titles away and six competencies remain. Every role needs all six; the depth differs.

| # | Competency | AIE | SYS | FDE | PO |
|---|---|---|---|---|---|
| 1 | AI engineering (LLM behaviour, agents, MCP, RAG, evals) | ●●● | ●● | ●●● | ● |
| 2 | Software engineering (APIs, data, integration, tests) | ●●● | ●● | ●●● | ● |
| 3 | Infrastructure (deploy, operate, secure, cost) | ●● | ●●● | ●● | ● |
| 4 | Systems architecture (design under constraints) | ●● | ●●● | ●● | ●● |
| 5 | Customer-facing delivery | ● | ●● | ●●● | ●●● |
| 6 | Product and leadership | ● | ●● | ●● | ●●● |

●●● screened hard · ●● expected · ● helpful. The topic-level version of this table is Appendix A.

### 3. How a company adopts AI

Most organizations go through similar stages. Knowing the stage of a company tells you what it needs from each role.

```mermaid
flowchart LR
  S0[0 Shadow use<br/>people paste work<br/>into public chatbots] --> S1[1 Sanctioned chat<br/>company chat front end,<br/>hosted models, SSO, policy]
  S1 --> S2[2 Team assistants<br/>agents per team with skills,<br/>knowledge, file exchange]
  S2 --> S3[3 Connected systems<br/>MCP and retrieval over<br/>trackers, docs, code; evals]
  S3 --> S4[4 Platform and portfolio<br/>gateway, routing, local models,<br/>governance, cost control]
  S4 --> S5[5 Orchestrated<br/>central orchestration,<br/>shared knowledge, automation]
```

| Stage | Typical problem | Who is most needed |
|---|---|---|
| 0 Shadow use | Data leaks into public tools; no control | PO (policy, use cases), SYS (sanctioned alternative) |
| 1 Sanctioned chat | Adoption is shallow: "nice chatbot", no workflow change | PO (use cases), SYS (onboarding) |
| 2 Team assistants | Each team wants its own agent; knowledge is copied by hand; behaviour drifts | SYS (instances, skills, memory rules), AIE (skills, tools) |
| 3 Connected systems | Access boundaries, wrong answers, no proof of quality | AIE (MCP, RAG, evals), FDE (integrations), SYS (identity) |
| 4 Platform and portfolio | Cost, many models, governance, audit | SYS (gateway, routing), PO (portfolio, business case) |
| 5 Orchestrated | Reuse across teams without leaking between customers | SYS + AIE (supervisor, tenant isolation), PO (governance) |

Many companies today sit between stages 1 and 3.

### 4. The AI platform and who owns what

The lab platform in this book mirrors a typical company setup. Here is who usually does what:

| Platform part | Owner (typical) | What can go wrong |
|---|---|---|
| Chat front end (users, groups, model access, filters, knowledge) | SYS | Wrong group sees a confidential agent; a front-end update breaks a filter |
| Agent harness (instances per team, identity instructions, skills, memory, sandbox) | SYS, with AIE for skills and tools | Users change shared skills or memory and alter behaviour for everyone; a cloned instance inherits another team's memory |
| Tools and MCP servers (trackers, requirements tools, documents, code) | AIE / FDE | A tool returns data from the wrong project; a write tool runs without confirmation |
| Model access (hosted keys, gateway, local models) | SYS | A leaked key; confidential data sent to an external provider; cost spikes |
| Evaluations and quality gates | AIE, accepted by PO | Silent quality drops after a model or prompt change |
| Use-case portfolio, policy, adoption | PO, with SYS | Pilots that never reach production; nobody measures value |
| Customer delivery | FDE | Building what was requested instead of what was needed |

**The platform-admin role.** In many companies the first AI hire, or the engineer who volunteers, becomes the *AI platform admin*: one person who sets up the chat front end and the agent harness, creates agent instances for teams, manages keys and access, writes the first skills, handles incidents and onboards users. It is a SYS role with a lot of FDE work (every internal team is a customer) and some PO work (deciding which team gets what). The labs put you in this seat, because it touches every topic in the book.

### 5. Reading a job description like a specification

A job posting is an incomplete requirements document. Read it the way you would read one from a customer:

| Extract | Question |
|---|---|
| **Must-haves** | What is explicitly required? |
| **Hidden must-haves** | What will the interview test even if the text does not say it? (FDE: live coding; SYS: an operations scenario; PO: a prioritization case) |
| **Nice-to-haves** | What would make you stand out? |
| **Deal-breakers** | Travel, location, on-call, clearance |
| **Stage of the organisation** | Which adoption stage (Section 3) does the text suggest? |
| **Evidence you can show** | Which lab or real work answers each must-have? Label it. |

### 6. Where engineering experience is an advantage

Many candidates can build a chatbot. Fewer can answer the questions customers and managers actually ask:

- *How do we know the answer is correct?* → verification, test design, acceptance criteria (Chapter 6).
- *Where did this answer come from?* → traceability, citations (Chapter 5).
- *What happens when it fails?* → failure modes, fallbacks, safe defaults (Chapters 4, 8).
- *Who may see this data?* → access boundaries, confidentiality (Chapters 5, 8).
- *Is the request the real need?* → requirements engineering, discovery (Chapter 9).

Experienced engineers often answer these well. Make them part of how you present yourself.

## Worked example

**A composite SYS posting (written for this book):**

> *AI Platform Engineer. You will own our internal AI platform used by 600 engineers: the chat front end, our agent runtime and its team-specific agents, model access and routing, and integrations with our issue tracker and documentation. You will onboard teams, write and review agent skills, define access policies with Security, monitor usage and cost, and run evaluations before model upgrades. Requirements: 3+ years in software or platform engineering; Linux, containers, Python; experience with LLM applications; SSO/OIDC; strong communication. Nice to have: regulated industry experience; local model serving.*

| Type | Item | Evidence from this book's labs (label) |
|---|---|---|
| Must | Own chat front end + agent runtime | Lab 07: Open WebUI + Hermes instances per team (SIMULATED) |
| Must | Integrations with tracker and docs | Labs 04-05: northwind-mcp + retrieval (SIMULATED) |
| Must | Access policies, SSO/OIDC | Lab 08: proxy, identity notes, cross-project leak tests (SIMULATED) |
| Must | Usage and cost monitoring | Lab 07: gateway usage log per user and alias (SIMULATED) |
| Must | Evals before model upgrades | Lab 06: regression gate (SIMULATED) |
| Hidden must | Incident scenario in the interview | Chapter 12 operations scenario |
| Hidden must | Explaining trade-offs to Security | Chapter 8 checklist; Chapter 10 policy outline |
| Nice | Regulated industry | Regulated engineering boxes; your own background if you have it |
| Nice | Local model serving | Lab 07: Ollama behind the gateway |
| Stage | 3 → 4 (connected systems moving to platform/portfolio) | — |

**Exercise (2 hours, any role):** collect 15-20 current postings for your target role(s), fill the table above for each, and count which items appear in more than half. Compare them with your role column in Appendix A. Where they differ, the postings win: adjust your plan in Appendix B.

## Regulated engineering

Companies in regulated industries adopt AI more slowly and more carefully, and they hire for that care:

- **Confidentiality between customers** is often contractual. A supplier working for several OEMs must guarantee that one customer's data never reaches another customer's project, including through a shared agent's memory or skills.
- **Outputs that feed work products** (requirements, tests, analyses) need traceability to their sources and a human review step before they count.
- **Tools used in development** may need qualification arguments: how much do we trust this tool's output, and how do we detect its errors?
- **Process frameworks** (for example ASPICE-style process models and functional-safety standards) do not forbid AI, but they demand evidence. An AI assistant that drafts test cases is a productivity tool; the review and the evidence remain the engineer's responsibility.

Postings in these industries often mention "AI enablement", "engineering productivity" or "AI for systems engineering". Engineers who understand both worlds are rare.

## Lab

No lab-kit lab for this chapter. The job-description exercise at the end of the Worked example is the practical part: 15-20 real postings for your target role(s), analysed like specifications and compared with Appendix A.

## Wider view

- **Startups vs enterprises.** Startups hire for speed and breadth (often FDE or "first AI engineer"); enterprises hire for platform ownership, security and adoption (SYS, PO). Interviews differ accordingly.
- **Consultancies** sell all four roles to clients; they value client handling and the ability to deliver in unfamiliar environments.
- **Market facts change quickly.** Which pool hires most in your region, salary ranges and remote options are volatile. [VERIFY yyyy-mm] with current postings rather than general claims.

## Common mistakes

- Targeting "any AI job". Pick one or two role families and prepare their interview formats.
- Confusing SYS with "DevOps for models". The platform admin also onboards people, writes policies and decides who gets which agent.
- Thinking FDE means "consultant who codes a little". FDE interviews usually include real coding.
- Thinking PO means "no technical depth". An AI PO must understand evals, cost and failure modes well enough to set acceptance criteria.
- Treating Head of AI or CTO as a near-term title without a path.

## What interviewers ask

1. **"What does an FDE do, in your words?"** — Owns a customer's problem end to end: discovers the real need, builds on the platform in the customer's environment, gets it to production, measures value, and feeds product gaps back.
2. **"How is a platform engineer for AI different from a DevOps engineer?"** — Same operational base, plus model access and routing, agent instances, skills and memory governance, data boundaries between teams, evals before upgrades, and a lot of user onboarding.
3. **"How would you roll out an AI assistant to 200 engineers?"** — Start from use cases and a sanctioned platform (SSO, policy), pilot with one team, measure, add connectors and evals, then scale with champions and support. Mention the adoption stages.
4. **"What does an AI PO own that a normal PO does not?"** — Acceptance as an error rate measured by evals, cost per task, data and model risk, human-in-the-loop design, and expectation management.
5. **"Which stage is our organisation in, and what would you do first?"** — Use Section 3; ask questions before answering.
6. **"Why should we hire someone without an AI title?"** — Show labeled evidence (labs, real work) and the engineering questions you ask that others don't (Section 6).

## If you are newer

Aim at AIE or associate FDE roles first; SYS and PO roles usually expect delivery experience. Your strongest evidence will be the quality of your labs. Read Section 3 carefully anyway: understanding how companies adopt AI helps you in every interview.

## Go deeper

| Topic | Track file | Section |
|---|---|---|
| What an FDE is, operating models | `tracks/track-12-forward-deployed-engineering.md` | Section 4 Topic 1 |
| FDE competency rubric | `tracks/track-12-forward-deployed-engineering.md` | Section 2 |
| AI product and transformation roles | `tracks/track-13-ai-product-leadership.md` | operating model, roles |
| Typical internal AI platform | `tutor/ProjectContext.md` | Section 3 |
| Role-by-topic matrix | `book/Appendix-A-Role-Guide.md` | A.2 |
