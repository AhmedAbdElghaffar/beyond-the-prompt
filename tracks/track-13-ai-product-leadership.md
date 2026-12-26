# Track 13 — AI Product, Strategy & Transformation Leadership

> **Fast-Track map (added 2026-12-20; see `book/`):**
> - **Roles (see `book/Appendix-A-Role-Guide.md`):** PO L · SYS L · FDE U · AIE A
> - **Must (book week 7, chapter 10):** Section 3 Use-case portfolio and scoring; Section 4 Business case, ROI and TCO (4.1-4.4); Section 7 AI product management (7.2 AI PRD, 7.3 metrics, 7.4 human in the loop, 7.5 acceptance through evals); Section 9 Governance (9.1 AI policy, 9.2 risk tiers); Section 10 Operating model (10.1-10.3, incl. the platform admin role); Section 12 The 90-day roadmap.
> - **Should:** Section 5 Build, buy or partner; Section 6 Vendor and model selection; Section 8 Adoption and change management; Section 9.3-9.5 regulations and standards (Aware); Section 13 Regulated engineering; Section 14 exercises E1-E4.
> - **Later (long-term depth):** Section 11 Team building and hiring; Section 4.5 sensitivity analysis; Section 9.6 audits and certification; Section 14 exercises E5-E8; Section 15 reading list.

> **Purpose:** one self-contained reference for the leadership side of AI adoption: deciding *what* to build, *why*, *with which partners*, *under which rules*, and *how the organization changes around it*.
> **Audience:** AI Product Owners and product leads (core), AI Systems / Transformation Engineers and leads (core), FDEs (use), AI Engineers (aware). See `book/Appendix-A-Role-Guide.md`.
> **Example company:** Northwind Mobility (fictional): a supplier of embedded software for EV charging and powertrain ECUs, about 200 engineers, ASPICE-style processes, two confidential customer programs (PRJ-A, PRJ-B).
> **Labels:** **[EDU]** teaching simplification · **[PROTO]** usable template · **[PROD-NOTE]** what a real organization adds · **[VERIFY yyyy-mm]** volatile fact (prices, regulation dates, standard editions): check before you rely on it.

---

## Table of contents

0. How to use this file
1. Where Track 13 sits in the program
2. Strategy: from "we should use AI" to a portfolio
3. Use-case portfolio and scoring
4. Business case, ROI and total cost of ownership
5. Build, buy or partner
6. Vendor and model selection
7. AI product management
8. Adoption and change management
9. Governance: policy, risk tiers, regulations, standards
10. Operating model: platform team, CoE, champions, the platform admin
11. Team building and hiring
12. The 90-day transformation roadmap
13. Regulated engineering: AI in the process vs AI in the product
14. Exercises
15. Reading list and sources to check

---

## 0. How to use this file

- Read Section 2-Section 4 in order: they build one argument (strategy → portfolio → business case).
- Section 7 is the product owner's toolbox; Section 9-Section 10 are the transformation lead's toolbox.
- Every template here has a filled Northwind example. Copy the template, not the numbers: all prices and volumes are placeholders.
- This track deliberately has little code. The skill it trains is **decision quality under uncertainty**: stating assumptions, choosing measures, and changing course when the evidence says so.

**The leadership mistake this track prevents:** buying or building AI capabilities before deciding which problem, for whom, measured how, and under which risk limits. Most failed AI programs had working technology and no agreed definition of success.

---

## 1. Where Track 13 sits in the program

```mermaid
flowchart LR
  T12[Track 12 FDE<br/>deliver ONE solution] --> T13[Track 13 Leadership<br/>choose and govern MANY]
  T7[Track 7 Production architecture<br/>cost, governance mechanics] --> T13
  T6[Track 6 Evaluation<br/>evidence of quality] --> T13
  T9[Track 9 Local infrastructure<br/>private TCO inputs] --> T13
  T13 --> D[Decisions: portfolio, budget,<br/>policy, operating model]
```

| Track | What Track 13 takes from it |
|---|---|
| 6 Evaluation | Eval results are the only defensible quality evidence for acceptance and vendor choice |
| 7 Production architecture | Cost model mechanics, governance controls, audit |
| 9 Local infrastructure | Hardware sizing and private serving cost inputs for TCO |
| 12 FDE | Discovery and requirements technique, applied to internal "customers" |

**Boundary:** Track 13 does not teach how to build or run the systems. It teaches how to decide, justify, govern and organize them.

---

## 2. Strategy: from "we should use AI" to a portfolio

### 2.1 Three questions before any tool

1. **Where does time or quality leak today?** Find work that is frequent, text-heavy, rule-guided and reviewable (searching specs, drafting tests, summarizing reviews, checking traceability).
2. **What is the organisation allowed to do with its data?** Customer contracts, export rules, personal data, and confidentiality between customers often decide more than technology does.
3. **What does the organization already own?** Existing identity provider, document systems, issue tracker, CI, skilled people. AI that plugs into them is adopted; AI that needs a new workflow is resisted.

### 2.2 Strategy statement (one page) [PROTO]

```text
Ambition (12 months):   <measurable outcome, e.g. "cut time engineers spend searching
                         requirements and drafting unit tests by 25 % in two programs">
Scope:                  <which teams, which work types; what is explicitly out>
Principles:             <e.g. human review for any work product; no customer data leaves
                         approved infrastructure; measure before scaling>
Platform choice:        <one shared platform vs team tools; hosted/private/hybrid>
Portfolio:              <3-5 prioritized use cases, see Section 3>
Governance:             <policy owner, risk tiers, approval path, see Section 9>
Operating model:        <who builds, who runs, who decides, see Section 10>
Investment:             <budget range for 12 months, see Section 4>
Success review:         <dates and metrics for go / adjust / stop>
```

### 2.3 Northwind example (fictional)

Ambition: reduce time-to-first-draft of unit tests and time spent answering "which requirements does this change affect?" by 25 % in PRJ-A and PRJ-B within 12 months, without any cross-customer data exposure. Out of scope for year 1: AI inside the shipped ECU software, autonomous code changes, customer-facing chat.

### 2.4 Typical strategic positions

| Position | Description | Fits when |
|---|---|---|
| **Assist** | Copilots for individuals (chat, coding assistants) | Low data sensitivity, quick start |
| **Augment workflows** | AI steps inside existing processes (review, test drafting, triage) with human approval | Process-heavy organizations, regulated work |
| **Automate** | AI completes tasks end-to-end with sampling review | High volume, low risk per item, strong evals |
| **Productize** | AI becomes part of what you sell | Clear market demand, product competence |

Most engineering suppliers start at *Assist* and grow into *Augment workflows*. *Automate* needs strong evaluation evidence (Track 6); *Productize* moves you into product regulation (Section 13).

---

## 3. Use-case portfolio and scoring

### 3.1 Intake: one card per idea [PROTO]

```text
Use case:          <name>
Who / how often:   <role, number of people, frequency per week>
Current workflow:  <steps, tools, time per step>
Pain:              <time, errors, delay, frustration; evidence>
AI contribution:   <what the AI does; what the human still does>
Data needed:       <sources, classification, owner>
Output used for:   <decision / work product / information only>
Risk if wrong:     <what breaks, who notices, how late>
Success measure:   <metric and baseline>
Sponsor:           <name/role>
```

### 3.2 Scoring model [EDU → PROTO]

Score each dimension 1-5:

| Dimension | 1 | 3 | 5 |
|---|---|---|---|
| **Value (V)** | Saves minutes for few people | Measurable time or quality gain for one team | Large, measurable gain across teams or a strategic capability |
| **Feasibility (F)** | Data missing, no clear eval, deep integration | Data available, eval possible, moderate integration | Data ready, easy eval, plugs into the platform |
| **Risk (R)** | Information only, errors are obvious | Work product reviewed by a human | Safety, legal or customer impact; errors hard to detect |

**Priority = V × F × (6 − R)** → range 1-125. Risk is inverted so that lower risk raises priority.

Why multiply and not add: a use case with no value, no feasibility or extreme risk should score near zero. Adding lets one strong dimension hide a fatal one.

### 3.3 Worked portfolio (Northwind, fictional)

| # | Use case | V | F | R | Priority | Decision |
|---|---|---|---|---|---|---|
| 1 | Requirement Q&A with sources over specs (per project) | 4 | 4 | 2 | 64 | **Pilot now** (quick win) |
| 2 | Requirement quality check (vague, duplicate, untestable) | 3 | 4 | 2 | 48 | **Pilot now** |
| 3 | Issue and review-meeting summaries | 2 | 5 | 1 | 50 | **Do via standard chat**, no project |
| 4 | Draft unit tests from a requirement (human reviewed) | 4 | 3 | 3 | 36 | **Pilot after #1** (needs eval set) |
| 5 | Release notes for customers from issues | 3 | 4 | 4 | 24 | **Later** (customer-facing, needs review process) |
| 6 | Generate safety analysis (FMEA) text | 5 | 2 | 5 | 10 | **Not now** (high risk, weak feasibility) |

```mermaid
quadrantChart
  title Northwind use cases (fictional)
  x-axis Low feasibility --> High feasibility
  y-axis Low value --> High value
  quadrant-1 Quick wins
  quadrant-2 Strategic bets
  quadrant-3 Avoid
  quadrant-4 Nice to have
  Requirement QA: [0.75, 0.75]
  Quality check: [0.62, 0.5]
  Summaries: [0.95, 0.25]
  Test drafts: [0.5, 0.75]
  Release notes: [0.9, 0.5]
  FMEA text: [0.25, 0.86]
```

Points with equal scores are drawn slightly apart so their labels stay readable. Read the risk column separately: the quadrant hides it. A "strategic bet" with risk 5 (FMEA text) is not a bet; it is a research item.

### 3.4 Portfolio rules

- **3-5 active items.** More means none get enough attention to prove value.
- **Mix:** at least one quick win (credibility in weeks) and one strategic item (real value in months).
- **Kill criteria up front:** "stop if after 6 weeks the eval score stays below X or weekly use stays below Y".
- **Re-score quarterly:** model capability and costs change; yesterday's infeasible idea may become cheap.
- **Platform reuse:** prefer use cases that strengthen shared capabilities (retrieval over specs, MCP access to the requirements tool) over one-off apps.

### 3.5 Common scoring traps

| Trap | Fix |
|---|---|
| Value scored by enthusiasm | Require a baseline measurement or an evidence note per score |
| Feasibility ignores data access | Ask the data owner before scoring F |
| Risk scored by the sponsor | Risk scored by someone who would be accountable for an error (quality, safety, legal) |
| "Chatbot for everything" as one use case | Split into tasks; score each |

---

## 4. Business case, ROI and total cost of ownership

### 4.1 Value model [EDU]

```text
Annual value = users × tasks_per_user_per_week × minutes_saved_per_task / 60
             × working_weeks × loaded_cost_per_hour
             × adoption_rate × quality_factor
```

- **adoption_rate**: share of eligible users who actually use it regularly (start conservative: 0.3-0.5 in year 1).
- **quality_factor**: share of AI output that is usable after review (from evals and pilot data, e.g. 0.7).
- Minutes saved must be **measured in the pilot**, not guessed. Before the pilot, state them as assumptions with a range.

Value that is not time: fewer escaped defects, faster customer response, better traceability coverage. Express it as a metric even when you cannot price it; executives accept "we will measure X" more than an invented euro value.

### 4.2 Hosted (API) cost model

```text
Monthly hosted cost = Σ over task types [ requests_per_month
                       × (avg_input_tokens × P_in + avg_output_tokens × P_out) / 1,000,000 ]
                    + platform costs (front end hosting, vector store, logging)
                    + people (platform admin share, AI engineering share)
```

`P_in`, `P_out` = price per million input/output tokens for the chosen model. **[VERIFY 2026-12]** Prices change several times a year and differ by model tier; caching and batch discounts can change costs a lot. Agents multiply tokens: one user question can trigger 5-20 model calls (planning, tool results fed back). Measure tokens per *task*, not per message.

### 4.3 Private (self-hosted) TCO model

```text
Annual private TCO = hardware_capex / depreciation_years
                   + power_kW × 8760 × utilization_factor × price_per_kWh × PUE
                   + datacenter / rack / network costs
                   + software and support subscriptions
                   + people (FTE share for operations, updates, security) × loaded cost
                   + model evaluation and upgrade effort

Effective cost per 1M tokens = Annual private TCO / (tokens served per year / 1,000,000)
```

Tokens served per year depends on throughput at your real concurrency and on utilization (Track 9 Section 7). A server used 10 % of the time has a very high cost per token.

### 4.4 Worked comparison (Northwind, placeholder numbers only)

All numbers below are **placeholders to show the method**. Replace them with measured volumes and current quotes. **[VERIFY 2026-12]**

| Input | Placeholder |
|---|---|
| Eligible engineers | 120 |
| Requirement Q&A tasks per user per week | 5 |
| Minutes saved per task (assumption, to measure) | 6 |
| Working weeks | 44 |
| Loaded cost per hour | `C_h` = 50 currency units |
| Adoption rate year 1 | 0.4 |
| Quality factor | 0.7 |

Annual value = 120 × 5 × 6/60 × 44 × 50 × 0.4 × 0.7 = **36,960** currency units.

Hosted cost for this use case: tasks per month ≈ 120 × 5 × 0.4 × 4 = 960; tokens per task (agent + retrieval) assumed 12,000 in / 1,000 out; with placeholder `P_in = 3`, `P_out = 15` per million: per task = 0.036 + 0.015 = 0.051 → about **49 per month**, about **590 per year** in model cost. Platform and people costs dominate, not tokens.

Private option: placeholder 40,000 capex over 4 years = 10,000/yr + power and hosting 3,000/yr + 0.2 FTE operations at 90,000 = 18,000/yr → about **31,000 per year**, independent of volume.

**Reading it:** for one use case at this volume, hosted is far cheaper. Private becomes rational when (a) data rules forbid hosted processing for some work (the real Northwind driver: confidential customer specs), or (b) volume across many use cases makes the fixed cost per token low. Hybrid (hosted for non-confidential, local for confidential) is common. Present the **break-even volume** instead of one answer:

```text
Break-even tokens per year = Annual private TCO / hosted price per token (blended)
```

### 4.5 Sensitivity analysis

Change one assumption at a time (minutes saved ±50 %, adoption 0.2-0.7, token price ±50 %, hardware ±30 %) and show which one flips the decision. Executives trust a business case that shows where it breaks.

### 4.6 One-page business case [PROTO]

```text
Title / sponsor / date
1. Problem and evidence (baseline metric)
2. Proposed solution (what AI does, what humans keep)
3. Value (formula, assumptions with ranges, what will be measured in the pilot)
4. Cost (hosted / private / hybrid; year-1 and run-rate)
5. Risks and controls (risk tier, data classification, human review)
6. Alternatives considered (do nothing, non-AI fix, buy)
7. Plan (pilot scope, duration, success and kill criteria)
8. Decision requested (budget, people, approval)
```

The "non-AI fix" alternative matters: sometimes a better search index or a template solves the problem cheaper. Saying so builds trust.

---

## 5. Build, buy or partner

| Factor | Favors BUILD | Favors BUY | Favors PARTNER |
|---|---|---|---|
| Differentiation | Core to how you compete | Commodity (chat, transcription) | Specialized but not core |
| Data sensitivity | Data cannot leave; deep custom controls | Vendor offers acceptable terms and deployment | Partner works inside your boundary |
| Integration depth | Deep in your tools and processes | Standard connectors suffice | Partner builds connectors |
| Speed | Months acceptable | Weeks needed | Weeks needed, custom scope |
| Skills | You have or will hire them | None needed | Transfer knowledge from partner |
| Lock-in tolerance | Low | Medium | Medium |

**Typical layered answer:** buy the commodity layers (model APIs, chat front end, possibly an open-source harness), build the thin, differentiating layer (your integrations, MCP servers over your data, your evals, your policies), and partner for capacity spikes or specialist knowledge.

**Open source counts as "buy without a vendor"**: no license fee, but you carry updates, security patches and support. Budget the people.

**Exit plan:** for every bought component, write how you would replace it (data export, OpenAI-compatible API, prompts and skills kept in your own git). Portability is cheap at the start and expensive later.

---

## 6. Vendor and model selection

### 6.1 Criteria matrix [PROTO]

| Criterion | Weight | How to measure |
|---|---|---|
| Quality on **your** tasks | High | Your golden set (Track 6), not public leaderboards |
| Data terms | High | Retention, training use, region, subprocessors, contract clauses **[VERIFY per provider]** |
| Deployment options | High (regulated) | Hosted, private network offering, on-premise, open weights |
| Cost | Medium | Cost per task on your eval set (Section 4.2) |
| Latency | Medium | p50/p95 on your tasks |
| Tool calling / structured output reliability | Medium | Eval cases with tools |
| Security posture and certifications | Medium | Questionnaire, reports **[VERIFY]** |
| License (open-weight models) | High if self-hosting | Commercial use, field-of-use restrictions, attribution, user limits **[VERIFY per model]** |
| Ecosystem and portability | Medium | OpenAI-compatible APIs, MCP support, export |
| Support and roadmap | Low-medium | SLA, references |

### 6.2 Process

```mermaid
flowchart LR
  A[Requirements<br/>incl. data rules] --> B[Long list<br/>8-10 options]
  B --> C[Paper screen<br/>terms, deployment, license]
  C --> D[Short list 2-4]
  D --> E[Eval on golden set<br/>quality, cost, latency]
  E --> F[Security and legal review]
  F --> G[Pilot with real users]
  G --> H[Decision + exit plan]
  H --> I[Re-evaluate quarterly]
```

**Rule:** never choose a model by name recognition. Two models of different vendors can be best for two different tasks in the same company. A gateway with model aliases (Track 9 Section 10) makes this switch cheap.

---

## 7. AI product management

### 7.1 What changes compared to normal product work

| Normal software | AI features |
|---|---|
| Deterministic behaviour, testable with fixed cases | Probabilistic; quality is a **distribution** measured on an eval set |
| Requirements describe outputs exactly | Requirements describe acceptable quality levels and failure handling |
| Done = feature works | Done = quality threshold met, monitored, with a fallback |
| Cost scales with users | Cost scales with tokens per task; can explode with agents |
| Bugs are fixed | Some errors are reduced, never removed; design for them |

### 7.2 AI PRD (product requirements document) [PROTO]

```text
1. Problem, users, current workflow (with baseline)
2. Job to be done and scope / out of scope
3. AI behaviour: what it does, what it must never do (refusals, boundaries)
4. Inputs and data: sources, classification, access rules (per user / per project)
5. Output contract: format, citations required?, confidence or "unsure" behaviour
6. Human in the loop: pattern (see 7.4), who reviews, how feedback is captured
7. Quality acceptance: eval set description, metrics, thresholds (see 7.5)
8. Non-functional: latency, cost per task budget, availability, audit logging
9. Risks and controls: risk tier (Section 9.2), misuse cases, prompt-injection exposure
10. Rollout: pilot group, success and kill criteria, training, support
11. Monitoring after launch: quality sampling, drift, cost, adoption
12. Open questions and decisions log
```

### 7.3 Metrics that matter

| Layer | Example metrics | Who watches |
|---|---|---|
| **Outcome** | Time to first test draft; hours spent on requirement search; escaped review findings | Sponsor, PO |
| **Quality** | Faithfulness, citation accuracy, eval pass rate, reviewer acceptance rate | PO, AI engineers |
| **Adoption** | Weekly active users / eligible users; repeat use; tasks per user | PO, champions |
| **Cost** | Cost per task; tokens per task; monthly spend vs budget | PO, platform admin |
| **Risk** | Cross-project leak tests passed; incidents; policy violations | Platform admin, security |

Add **guardrail metrics**: things that must not get worse while you optimize something else (e.g. faster answers must not reduce citation accuracy).

### 7.4 Human-in-the-loop patterns

| Pattern | Description | Use for risk tier |
|---|---|---|
| **Suggest** | AI drafts, human decides and edits | High (work products, safety-relevant) |
| **Approve-to-act** | AI prepares an action (save draft, open ticket), human confirms | Medium-high |
| **Act-then-review** | AI acts, humans review a sample and can roll back | Medium, high volume |
| **Autonomous with audit** | AI acts, logs everything, alerts on anomalies | Low |

Design the review step as part of the product: show sources, highlight what the AI was unsure about, make "reject + reason" one click, and feed rejections into the eval set.

### 7.5 Acceptance through evals

Acceptance criteria for AI features are **eval thresholds on an agreed set**, signed off before the build starts:

```text
AC-1  On the 40-question golden set for PRJ-A, answer correctness >= 0.85 (judge calibrated
      against 20 human-labelled answers, agreement >= 0.8).
AC-2  100 % of answers cite at least one source; citation accuracy >= 0.9.
AC-3  0 cross-project leaks in 15 adversarial access tests.
AC-4  p95 latency <= 15 s; cost per task <= <budget>.
AC-5  Reviewers rate >= 70 % of test drafts "usable with minor edits" (2 reviewers, 30 drafts).
```

The product owner owns the thresholds; engineers own the measurement; both sign the result.

### 7.6 Discovery for internal AI products

Use Track 12 discovery technique with internal users: observe the real workflow, measure time per step, ask for the last real example, distinguish request ("we want a chatbot") from need ("we lose an hour per change finding affected requirements").

---

## 8. Adoption and change management

### 8.1 Why AI rollouts stall

- People do not trust outputs they cannot check → show sources, start with reviewable work.
- The tool sits outside the workflow → integrate into existing tools (tracker, requirements tool, IDE) via MCP/connectors.
- Fear of replacement or of being blamed for AI errors → clear policy: humans stay accountable; AI use is encouraged and supported.
- No time to learn → short task-based training, champions in each team.
- One bad early experience spreads fast → pilot with motivated teams and good evals first.

### 8.2 Simple adoption model [EDU]

ADKAR (Awareness, Desire, Knowledge, Ability, Reinforcement) is a widely used change model; use it as a checklist:

| Stage | Northwind action |
|---|---|
| Awareness | Town hall: why, what is allowed, what is not |
| Desire | Show a real time saving from a pilot team |
| Knowledge | 60-minute task-based training per use case |
| Ability | Champions sit with teams in the first weeks |
| Reinforcement | Monthly usage and success stories; fix top complaints visibly |

### 8.3 Communication plan essentials

One owner, one channel for announcements, one channel for questions, a visible change log for the platform, and a known way to report wrong or harmful outputs.

---

## 9. Governance: policy, risk tiers, regulations, standards

### 9.1 AI policy outline [PROTO]

```text
1. Purpose and scope (which tools, which people, which data)
2. Approved tools and how to request new ones
3. Data rules: classification levels and what may be used where
   (e.g. confidential customer data only on approved private or contractually covered services)
4. Human accountability: the person who uses an output is responsible for it
5. Review requirements by risk tier
6. Prohibited uses (e.g. personal evaluation of employees by AI, uploading secrets)
7. Transparency: labelling AI-generated work products where required
8. Security: prompt-injection awareness, no secrets in prompts, reporting incidents
9. Records: what is logged, retention, who can access logs
10. Roles: policy owner, platform admin, AI product owner, approvers
11. Review cycle (at least yearly, or after major incidents or regulation changes)
```

### 9.2 Risk tiers [PROTO]

| Tier | Examples | Controls |
|---|---|---|
| **T1 Low** | Summaries, brainstorming, public information | Approved tool, user awareness |
| **T2 Medium** | Internal work products reviewed by a person (test drafts, requirement checks) | Eval before launch, human review, logging |
| **T3 High** | Outputs that feed safety, legal or customer commitments; confidential customer data | Formal risk assessment, documented acceptance, restricted access, audit, regular re-evaluation |
| **T4 Not allowed** | Decisions about people without human judgment; uses prohibited by law | Blocked |

### 9.3 EU AI Act (Aware level) [VERIFY 2026-12]

- A risk-based EU regulation for AI systems and general-purpose AI models. It entered into force in 2024 with obligations phased in over several years: prohibited practices first, then obligations for general-purpose AI model providers, then most high-risk system obligations, with some product-related high-risk obligations later still.
- **Proposals to change or delay parts of the timeline were under discussion in late 2025.** Check the current official text and dates before quoting any deadline.
- Key point for most engineering companies that **use** AI internally: you are usually a *deployer*, not a *provider*, of general-purpose tools; obligations depend on the use (high-risk categories are listed in the Act and its annexes) and include AI literacy for staff.
- If AI becomes part of a product placed on the EU market (e.g. a vehicle function), product regulation and the Act's high-risk rules can apply. That is a product-safety and legal question, not a platform question.

### 9.4 Standards and frameworks (Aware level) [VERIFY 2026-12]

| Standard / framework | What it is | Why you care |
|---|---|---|
| ISO/IEC 42001 | Management system standard for AI (like ISO 9001/27001 for AI); certifiable | Customers may ask for it; gives a structure for policy, risk, roles, improvement |
| ISO/IEC 23894 | Guidance on AI risk management | Method for the risk assessment in T3 |
| NIST AI Risk Management Framework (+ generative AI profile) | Voluntary US framework: Govern, Map, Measure, Manage | Practical checklist, widely referenced |
| ISO/IEC 27001 | Information security management | Your AI platform lives inside it |
| Automotive: ISO 26262, ISO 21448 (SOTIF), ISO/PAS 8800 (AI in road vehicles) | Functional safety, intended functionality, AI safety in vehicles | Relevant when AI is in the product or when AI tools affect safety work products (Section 13) |

### 9.5 Governance bodies (keep them light)

- **AI steering group** (monthly, 45 min): sponsor, AI product owner, platform lead, security, legal/quality. Decides portfolio, budget, policy changes.
- **Use-case review** (as needed): scores intake cards, assigns risk tier.
- **Change advisory for the platform** (weekly or async): model swaps, new connectors, new agents, permission changes.

### 9.6 Audits and evidence

Keep: the policy and its versions, risk assessments per use case, eval reports at acceptance and after each model change, access reviews, incident records. If you cannot show it, it did not happen.

---

## 10. Operating model: platform team, CoE, champions, the platform admin

### 10.1 Hub and spoke

```mermaid
flowchart TB
  S[AI steering group] --> H
  subgraph H[Hub: AI platform team / CoE]
    PO[AI product owner]
    PA[Platform admin / AI systems engineer]
    AE[AI engineers]
    FD[Internal deployment engineers FDE-style]
    SEC[Security & legal liaison]
  end
  H --> T1[Team A champion]
  H --> T2[Team B champion]
  H --> T3[Team C champion]
  T1 --> U1[Engineers]
  T2 --> U2[Engineers]
  T3 --> U3[Engineers]
```

- **Hub:** owns the platform, shared capabilities (retrieval, MCP connectors, evals), policy implementation and standards.
- **Spokes:** teams own their use cases' outcomes; champions translate between team and hub.
- Start central (speed, control), federate as competence grows.

### 10.2 RACI for common decisions

| Decision | Steering | AI PO | Platform admin | AI engineers | Security/legal | Team lead |
|---|---|---|---|---|---|---|
| Add use case to portfolio | A | R | C | C | C | C |
| Choose / swap model | I | A | R | R | C | I |
| Connect a new data source | I | A | R | R | C | C |
| Grant project access | I | I | R | I | C | A |
| Acceptance of an AI feature | I | A | C | R | C | R |
| Policy change | A | R | C | I | R | I |

R = responsible, A = accountable, C = consulted, I = informed.

### 10.3 The platform admin role (AI systems engineer)

In many companies the first AI hire becomes the **platform admin**: the person who runs the shared AI platform. Responsibilities:

| Area | Responsibilities |
|---|---|
| Access | Users, groups, SSO, per-project access, periodic access review |
| Models | Provider connections, model aliases, hosted/local routing, key management and rotation |
| Agents | Harness configuration (profiles/assistants, instructions, skills, tools), sandboxes, memory settings |
| Data | Knowledge collections, connectors/MCP servers, upload and download paths, retention and cleanup jobs |
| Operations | Updates, backups, monitoring, incident handling, change log, capacity and cost reports |
| Enablement | Onboarding of teams, documentation, office hours, feedback to the AI product owner |

**[PROD-NOTE]** Separate duties as the platform grows: the admin should not also approve their own access changes or policy exceptions.

### 10.4 Funding models

| Model | Pros | Cons |
|---|---|---|
| Central budget | Fast, consistent | Teams may not value it |
| Chargeback per usage | Cost awareness | Discourages experimentation |
| Hybrid: central platform, team-funded use cases | Balanced | Needs usage attribution (gateway logs per user/team) |

---

## 11. Team building and hiring

### 11.1 First hires (sequence for a company of about 200 engineers)

1. **AI systems / platform engineer** (runs the platform, security-minded).
2. **AI engineer** (builds retrieval, agents, evals).
3. **AI product owner** (part-time at first; may be an existing engineering lead).
4. **Internal deployment engineers** (FDE-style; often existing senior engineers rotated in).

Champions are not hires; they are existing engineers with time allocated (e.g. 10 %).

### 11.2 Interview signals

| Role | Strong signal | Weak signal |
|---|---|---|
| Platform admin | Explains access boundaries and failure recovery concretely | Lists tools without operating experience |
| AI engineer | Shows evals and failure analysis for something they built | Only demos happy paths |
| AI PO | Writes measurable acceptance criteria; kills ideas with evidence | Feature lists without metrics |
| Deployment engineer | Asks about the workflow before proposing a solution | Proposes a chatbot first |

### 11.3 Growing internal talent

Rotations into the hub (3-6 months), paired delivery with the platform team, a shared lab environment (like the book's lab kit), and visible recognition for good use cases.

---

## 12. The 90-day transformation roadmap

```mermaid
gantt
  title 90-day AI transformation (template)
  dateFormat  X
  axisFormat %d
  section Foundation (days 1-30)
  Strategy statement and policy v0        :a1, 0, 10
  Platform baseline (access, models, logs):a2, 0, 25
  Use-case intake and scoring             :a3, 5, 20
  Baselines measured for 2-3 pilots       :a4, 15, 30
  section Pilots (days 31-60)
  Pilot 1 and 2 with eval sets            :b1, 30, 60
  Champions trained                       :b2, 30, 45
  Security review and leak tests          :b3, 40, 55
  Cost tracking per use case              :b4, 35, 60
  section Scale decision (days 61-90)
  Measure outcomes vs baseline            :c1, 60, 75
  Go / adjust / stop per use case         :c2, 75, 80
  Operating model and budget for year 1   :c3, 70, 90
  Report to steering group                :c4, 85, 90
```

| Day | Exit criterion |
|---|---|
| 30 | Policy v0 published; platform usable by pilot teams with per-project access; 3 use cases scored with baselines |
| 60 | Pilots running with eval reports; leak tests passed; first adoption and cost numbers |
| 90 | Decision per use case with evidence; year-1 plan, budget and operating model approved |

---

## 13. Regulated engineering: AI in the process vs AI in the product

### 13.1 The key distinction

| | AI in the **process** (tools for engineers) | AI in the **product** (shipped function) |
|---|---|---|
| Example | Drafting unit tests, checking requirements | A perception or torque-prediction function in the ECU |
| Main rules | Quality management, tool confidence, confidentiality, ISO/IEC 42001-style governance | Product safety standards (e.g. ISO 26262, ISO 21448, ISO/PAS 8800 in automotive), product regulation, possibly EU AI Act high-risk rules |
| This track | Covered | Aware only; needs specialists |

### 13.2 AI tools in a safety lifecycle

- **Outputs are work products or inputs to them.** A test draft or a requirement review comment produced with AI is still owned and verified by an engineer under the normal process (review records, traceability).
- **Tool confidence / qualification.** Functional safety standards require confidence in software tools whose errors could introduce or fail to detect faults (in ISO 26262, tool impact and error detection determine a tool confidence level). An AI assistant whose output is always independently reviewed usually has high error detection; an AI that silently changes artifacts does not. Document the argument. **[VERIFY 2026-12 with your safety manager and the standard edition you work to.]**
- **Traceability of AI contributions.** Record which work products had AI assistance (tool, version/model alias, date, reviewer). This is cheap if the platform logs it and painful to reconstruct later.
- **Reproducibility.** Model updates change outputs. Pin model aliases per project phase and re-run evals before switching, like a compiler upgrade.
- **Confidentiality between customers.** Suppliers working for competing customers must prove separation: per-project access in retrieval, separate agent instances for confidential programs, and isolation tests (see book chapter 11).
- **Process integration.** Map AI use into existing process descriptions (e.g. ASPICE-style processes) instead of inventing a parallel process: where in the V-model does the AI step happen, who reviews, which record proves it.

### 13.3 Questions an assessor or customer may ask

1. Which AI tools were used on our project, and where are they hosted?
2. Could our data be seen by another customer's project or used for training?
3. How do you ensure AI-generated work products are verified?
4. How do you control changes to the AI tools (model updates)?
5. Can you show the evidence for one work product end to end?

Have short, documented answers before the first customer asks.

---

## 14. Exercises

| # | Exercise | Output | Roles |
|---|---|---|---|
| E1 | Write intake cards for 6 use cases in a company you know (or Northwind), score them with Section 3.2, and argue the top 3 | Scored portfolio + 1 paragraph per decision | PO, SYS |
| E2 | Build the value and cost model of Section 4 for the top use case in a spreadsheet; add the sensitivity analysis | Business case one-pager | PO, SYS, FDE |
| E3 | Write an AI PRD (Section 7.2) with 5 acceptance criteria expressed as eval thresholds | PRD | PO, FDE |
| E4 | Write AI policy v0 (Section 9.1) and a risk-tier table for your 6 use cases | Policy outline | SYS, PO |
| E5 | Design the operating model and RACI for a 200-engineer company | One-page org sketch + RACI | SYS, PO |
| E6 | Run a vendor selection on paper for two hosted and one open-weight option using Section 6.1 | Criteria matrix with evidence | SYS |
| E7 | Draft a 90-day roadmap with exit criteria for your organization | Gantt + exit table | PO, SYS |
| E8 | Prepare answers to the five assessor questions in Section 13.3 for one use case | Evidence pack outline | SYS, PO |

Lab 10 in the lab kit (`labkit/labs/lab-10-portfolio-and-business-case.md`) runs E1-E4 and E7 on Northwind with templates.

---

## 15. Reading list and sources to check

Check the current version of each before quoting it. **[VERIFY 2026-12]**

- The official EU AI Act text and the European Commission's AI Act implementation pages (timeline, guidelines, codes of practice).
- ISO/IEC 42001 (AI management system) and ISO/IEC 23894 (AI risk management): standard summaries from ISO.
- NIST AI Risk Management Framework 1.0 and its generative AI profile.
- Your industry's safety standards and any guidance on AI in development tools (e.g. automotive ISO 26262 part on tool confidence, ISO/PAS 8800).
- Provider data-use and retention terms for each model service you consider.
- Track 6 (evaluation), Track 7 (governance mechanics, cost), Track 9 (private infrastructure sizing), Track 12 (discovery and delivery) of this program.
