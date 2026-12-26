# Chapter 10 — AI Product and Transformation Leadership

> **Roles and depth:** AIE A · SYS L · FDE U · PO L
> **Hours:** AIE 2 · SYS 10 · FDE 5 · PO 14
> **Labs:** Lab 10 (PO, SYS, FDE) · Lab 10 "apply it in a real organisation" variant (all)

## Why it matters for the roles

Building AI systems is the easy half of AI adoption. The hard half is choosing **which** problems to solve, proving they are worth the money, setting rules that keep data and people safe, and changing how teams work. Companies hire for this half under titles like AI Product Owner, AI Transformation Lead and AI Platform Lead, and they test it in interviews with case questions: "Here are six ideas and a budget. What do you do first, and why?"

| Role | What is expected from this chapter |
|---|---|
| **PO** | Own the use-case portfolio, the business case, the acceptance criteria and the adoption plan. This is your core chapter. |
| **SYS** | Turn strategy into a platform and an operating model: policy, risk tiers, access, model choices, the platform admin role, cost reports. |
| **FDE** | Speak the customer's business language: frame a solution as value, cost and risk; write a one-page business case for your engagement. |
| **AIE** | Know why your feature was prioritized, what its acceptance thresholds mean, and how cost per task is judged. |

This chapter is the book's version of **Track 13** (`tracks/track-13-ai-product-leadership.md`). The track has the full templates and more depth; this chapter gives you the decisions and the reasoning.

## Core

### 1. From "we should use AI" to a portfolio

Most AI programs fail without a technical failure. They fail because nobody agreed what success means. Before any tool decision, answer three questions:

1. **Where does time or quality leak today?** Look for work that is frequent, text-heavy, guided by rules, and reviewable: searching specifications, drafting tests, checking requirements, summarizing reviews.
2. **What may we do with our data?** Customer contracts, personal data rules and confidentiality between customers often decide more than the technology does.
3. **What do we already own?** Identity provider, document stores, issue tracker, CI pipeline, skilled people. AI that plugs into them gets adopted. AI that needs a new workflow gets resisted.

Then choose a position. Most engineering organizations start at **Assist** (individual copilots), move to **Augment workflows** (AI steps inside existing processes with human approval), and only later **Automate** (AI completes tasks, humans review samples) where evals are strong. **Productize** (AI in what you sell) brings product regulation with it.

```mermaid
flowchart LR
  A[Assist<br/>individual copilots] --> B[Augment workflows<br/>AI step + human approval]
  B --> C[Automate<br/>sampling review, strong evals]
  B -.-> D[Productize<br/>AI in the shipped product<br/>product regulation applies]
```

A one-page **strategy statement** keeps everyone aligned: ambition (measurable, 12 months), scope and exclusions, principles (e.g. "human review for every work product"), platform choice, 3-5 use cases, governance owner, budget range, review dates.

### 2. Scoring use cases

Collect ideas as **intake cards**: who does the work and how often, current workflow and time, what the AI would do and what the human keeps, data needed and its classification, what the output is used for, risk if wrong, success measure and baseline, sponsor.

Score each card 1-5 on three dimensions:

| Dimension | 1 | 3 | 5 |
|---|---|---|---|
| **Value V** | Minutes for a few people | Measurable gain for one team | Large gain across teams or strategic |
| **Feasibility F** | Data missing, no eval possible | Data available, eval possible | Data ready, plugs into the platform |
| **Risk R** | Information only, errors obvious | Reviewed work product | Safety, legal or customer impact; errors hard to detect |

**Priority = V × F × (6 − R)**, range 1-125.

Multiplying matters. With a sum, a brilliant value score can hide a fatal feasibility gap. With a product, any dimension near the bottom pulls the score toward zero, which is what you want.

Rules that make portfolios work:

- **3-5 active items.** More means none gets enough attention to prove value.
- **One quick win and one strategic item.** The quick win buys credibility in weeks; the strategic item delivers real value in months.
- **Kill criteria written before the start** ("stop after 6 weeks if the eval pass rate is below 0.7 or fewer than 10 people use it weekly").
- **Re-score every quarter.** Model capability and prices move fast.
- **Prefer use cases that build shared capability** (retrieval over specifications, an MCP server over the requirements tool) over one-off apps.

Who scores matters as much as the formula. Value needs a baseline or evidence note; feasibility needs the data owner's answer; risk is scored by someone accountable for errors (quality, safety, legal), not by the sponsor.

### 3. The business case

**Value model:**

```text
Annual value = users × tasks_per_user_per_week × minutes_saved_per_task / 60
             × working_weeks × loaded_cost_per_hour × adoption_rate × quality_factor
```

- *adoption_rate*: share of eligible users who use it regularly. Year 1 is usually low; assume 0.3-0.5 and measure.
- *quality_factor*: share of outputs usable after review, from evals and the pilot.
- *minutes_saved*: an assumption with a range until the pilot measures it.

**Hosted cost model:**

```text
Monthly model cost = Σ tasks_per_month × (input_tokens × P_in + output_tokens × P_out) / 1,000,000
Total = model cost + platform (hosting, vector store, logging) + people (admin, engineering share)
```

Agents multiply tokens: one question can trigger 5-20 model calls (plan, tool results, retries). Measure tokens **per task**, not per message. `P_in` and `P_out` are prices per million tokens and change often **[VERIFY 2026-12]**.

**Private TCO model:**

```text
Annual private TCO = hardware / depreciation years + power × hours × utilization × price × PUE
                   + hosting + software support + operations FTE share + evaluation and upgrade effort
Cost per 1M tokens = TCO / (tokens served per year / 1,000,000)
```

A GPU server used 10 % of the time has a high cost per token. Utilization and throughput come from Chapter 7 and Track 9.

**Present a break-even, not a verdict:**

```text
Break-even tokens per year = Annual private TCO / blended hosted price per token
```

Then add the deciding factor that numbers often miss: **data rules**. If some work may not leave the internal network, a private or hybrid setup is a requirement, not an optimization.

**Sensitivity analysis.** Change one assumption at a time (minutes saved ±50 %, adoption 0.2-0.7, prices ±50 %) and show which one flips the decision. A business case that shows where it breaks is trusted more than one with a single confident number.

**Always include "do nothing" and a non-AI fix** among the alternatives. Sometimes a better search index or a template solves the problem for less. Saying so builds trust.

### 4. Build, buy or partner

| Factor | Build | Buy | Partner |
|---|---|---|---|
| Differentiation | Core to how you compete | Commodity | Specialist, not core |
| Data sensitivity | Data cannot leave; custom controls | Vendor terms acceptable | Partner works inside your boundary |
| Integration depth | Deep in your tools | Standard connectors suffice | Partner builds connectors |
| Speed | Months OK | Weeks | Weeks, custom scope |
| Skills | Have or will hire | None | Transferred from partner |

The common answer is layered: **buy** commodity layers (model APIs, chat front end, an open-source agent harness), **build** the thin layer that is yours (integrations, MCP servers over your data, evals, policies), **partner** for peaks or specialist knowledge. Open source is "buy without a vendor": no license fee, but you carry updates and security.

Write an **exit plan** for every bought component: how you would replace it, which data you can export, whether the API is OpenAI-compatible, whether prompts, skills and eval sets live in your own repository.

### 5. Choosing vendors and models

Never choose by reputation or public leaderboards. Choose on **your tasks**:

```mermaid
flowchart LR
  R[Requirements<br/>incl. data rules] --> L[Long list]
  L --> P[Paper screen:<br/>data terms, deployment,<br/>license]
  P --> S[Short list 2-4]
  S --> E[Eval on your golden set:<br/>quality, cost, latency]
  E --> SL[Security + legal review]
  SL --> PI[Pilot with users]
  PI --> D[Decision + exit plan]
  D --> Q[Re-evaluate quarterly]
```

Criteria that carry the most weight: quality on your golden set (Chapter 6), data terms (retention, training use, region) **[VERIFY per provider]**, deployment options (hosted, private network, on-premise, open weights), license terms for open-weight models **[VERIFY per model]**, cost per task, latency, tool-calling reliability, and portability. A gateway with model aliases (Chapter 7) keeps switching cheap, so two tasks can use two different models.

### 6. AI product management

AI features differ from classic features in one deep way: **quality is a distribution**, measured on an evaluation set, not a yes/no test result. That changes how you write requirements and define "done".

| Classic feature | AI feature |
|---|---|
| Output specified exactly | Acceptable quality level specified, plus failure behaviour |
| Done = works | Done = threshold met on the eval set, monitored, with a fallback |
| Bugs get fixed | Some errors are reduced, never removed: design the review step |
| Cost scales with users | Cost scales with tokens per task |

**The AI PRD** adds sections that classic PRDs skip: what the AI must never do, data access rules per user and project, output contract (citations? "I'm not sure" behaviour?), human-in-the-loop pattern, acceptance thresholds, cost-per-task budget, risk tier, monitoring after launch.

**Metrics on five layers:**

| Layer | Examples |
|---|---|
| Outcome | Time to first test draft; hours spent searching requirements |
| Quality | Eval pass rate, faithfulness, citation accuracy, reviewer acceptance |
| Adoption | Weekly active users / eligible; repeat use |
| Cost | Cost per task; monthly spend vs budget |
| Risk | Leak tests passed; incidents; policy violations |

Add **guardrail metrics**: things that must not get worse while you improve something else (faster answers must not reduce citation accuracy).

**Human in the loop is a design choice, tied to risk:**

| Pattern | AI does | Human does | Fits |
|---|---|---|---|
| Suggest | Drafts | Decides, edits | High risk, work products |
| Approve-to-act | Prepares an action | Confirms | Medium-high |
| Act-then-review | Acts | Reviews samples, can roll back | Medium, high volume |
| Autonomous with audit | Acts and logs | Watches alerts | Low |

Make review fast: show sources, highlight uncertainty, one-click reject with reason, and feed rejections back into the eval set.

**Acceptance through evals.** Agree thresholds before building. Example for a requirement Q&A feature:

```text
AC-1 Golden set (40 questions, PRJ-A): answer correctness >= 0.85, judged by a model calibrated
     against 20 human labels (agreement >= 0.8).
AC-2 Every answer cites a source; citation accuracy >= 0.9.
AC-3 Zero cross-project leaks in 15 adversarial access tests.
AC-4 p95 latency <= 15 s; cost per task <= <budget>.
```

The PO owns the thresholds, engineers own the measurement, both sign the result.

### 7. Adoption and change

AI rollouts stall for human reasons: people cannot check the output, the tool sits outside their workflow, they fear blame for AI errors, they have no time to learn, or one bad early experience spreads. Counter-moves: start with reviewable work and visible sources, integrate into existing tools (Chapter 4's MCP servers are adoption tools as much as technical ones), write a policy that keeps humans accountable and encourages use, run short task-based training, and choose motivated pilot teams.

A simple checklist from the ADKAR change model: **Awareness** (why and what is allowed), **Desire** (a real time saving from a peer team), **Knowledge** (60-minute training per use case), **Ability** (champions beside the team in the first weeks), **Reinforcement** (monthly results, visible fixes of top complaints).

### 8. Governance that people follow

**AI policy v0** fits on two pages: scope, approved tools and how to request new ones, data rules per classification, human accountability, review rules per risk tier, prohibited uses, transparency (labelling AI-assisted work products where required), security (no secrets in prompts, report incidents), logging and retention, roles, review cycle.

**Risk tiers:**

| Tier | Examples | Controls |
|---|---|---|
| T1 Low | Summaries, brainstorming | Approved tool, awareness |
| T2 Medium | Reviewed internal work products (test drafts) | Eval before launch, human review, logging |
| T3 High | Feeds safety, legal or customer commitments; confidential customer data | Risk assessment, documented acceptance, restricted access, audit, re-evaluation |
| T4 Not allowed | Decisions about people without human judgment; legally prohibited uses | Blocked |

**Regulations and standards (Aware level) [VERIFY 2026-12]:**

- **EU AI Act:** risk-based regulation with obligations phased in over several years; companies using AI internally are mostly *deployers*; obligations depend on the use case; AI literacy for staff applies broadly. Parts of the timeline were under discussion for change in late 2025: check the current official text before quoting dates.
- **ISO/IEC 42001:** a certifiable AI management system standard; customers may ask for it.
- **ISO/IEC 23894:** guidance for AI risk management.
- **NIST AI RMF:** a voluntary framework (Govern, Map, Measure, Manage), with a generative-AI profile.

Keep governance bodies light: a monthly steering group (portfolio, budget, policy), a use-case review (scoring, risk tier), and a change process for the platform (model swaps, new connectors, permission changes).

### 9. The operating model and the platform admin

```mermaid
flowchart TB
  SG[AI steering group] --> HUB
  subgraph HUB[Hub: AI platform team]
    PO[AI product owner]
    PA[Platform admin / AI systems engineer]
    AE[AI engineers]
    DE[Internal deployment engineers]
  end
  HUB --> C1[Champion team A] --> E1[Engineers]
  HUB --> C2[Champion team B] --> E2[Engineers]
```

Start central (speed, control); federate as teams gain skill. The **hub** owns the platform, shared capabilities, standards and policy implementation; **teams** own the outcomes of their use cases; **champions** (existing engineers with about 10 % of their time) translate between both.

The first AI hire often becomes the **platform admin**, the role Chapters 7 and 8 train:

| Area | Typical duties |
|---|---|
| Access | Users, groups, SSO, per-project access, access reviews |
| Models | Provider connections, aliases, hosted/local routing, key rotation |
| Agents | Harness configuration: assistants or profiles, instructions, skills, tools, sandboxes, memory settings |
| Data | Knowledge collections, MCP servers and connectors, upload/download paths, retention and cleanup |
| Operations | Updates, backups, monitoring, incidents, change log, cost reports |
| Enablement | Onboarding teams, documentation, feedback to the product owner |

**[PROD-NOTE]** As the platform grows, separate duties: the admin should not approve their own access changes or policy exceptions.

### 10. The 90-day roadmap

| Phase | Days | Work | Exit criterion |
|---|---|---|---|
| Foundation | 1-30 | Strategy statement, policy v0, platform baseline with per-project access, intake and scoring, baselines for 2-3 pilots | Pilot teams can use the platform; 3 scored use cases with baselines |
| Pilots | 31-60 | Pilots with eval sets, champions trained, leak tests, cost tracking | Eval reports and first adoption and cost numbers |
| Scale decision | 61-90 | Measure against baselines, go/adjust/stop per use case, operating model and year-1 budget | Approved year-1 plan based on evidence |

## Worked example

**Northwind Mobility (fictional) prioritizes six ideas.** The steering group received these intake cards. Scores were set with the data owners (feasibility) and the quality manager (risk).

| # | Use case | V | F | R | Priority | Decision |
|---|---|---|---|---|---|---|
| 1 | Requirement Q&A with sources, per project | 4 | 4 | 2 | 64 | Pilot now |
| 2 | Issue and meeting summaries | 2 | 5 | 1 | 50 | Standard chat, no project |
| 3 | Requirement quality check (vague, duplicate, untestable) | 3 | 4 | 2 | 48 | Pilot now |
| 4 | Unit-test drafts from a requirement (reviewed) | 4 | 3 | 3 | 36 | After #1 (needs eval set) |
| 5 | Customer release notes from issues | 3 | 4 | 4 | 24 | Later (customer-facing) |
| 6 | Safety analysis (FMEA) text generation | 5 | 2 | 5 | 10 | Not now |

Notice #2: high priority score, but no project is needed because a governed standard chat already does it. Scoring tells you what matters; it does not tell you how to deliver it.

**Business case for #1** (placeholder numbers, method only **[VERIFY 2026-12]**): 120 eligible engineers, 5 tasks/week, 6 minutes saved (assumption), 44 weeks, loaded cost 50/h, adoption 0.4, quality factor 0.7:

```text
120 × 5 × 6/60 × 44 × 50 × 0.4 × 0.7 = 36,960 per year
```

Hosted model cost at 960 tasks/month, about 12k input and 1k output tokens per task, placeholder prices 3 and 15 per million tokens: about 49 per month, about 590 per year. A private server at placeholder 31,000 per year (hardware, power, 0.2 FTE) is not justified by cost for this one use case. **But** PRJ-A and PRJ-B specifications are customer-confidential and the contracts forbid external processing, so Northwind chooses a **hybrid**: the confidential alias routes to a local model, non-confidential work to a hosted model. The business case says this explicitly: the private part is a compliance cost, not a saving.

**Acceptance criteria for #1** are the AC-1 to AC-4 examples above. Kill criterion: "if after 6 weeks fewer than 15 engineers use it weekly, or AC-1 is below 0.75, stop and review."

## Regulated engineering

> **Regulated engineering:** separate **AI in the process** (tools that help engineers produce work products) from **AI in the product** (a shipped function). This chapter covers the first. For AI tools in a safety lifecycle:
> - AI-assisted outputs are still work products owned and verified by an engineer under the normal review and traceability process.
> - Safety standards require **confidence in software tools** whose errors could introduce faults or fail to detect them. A reviewed-suggestion pattern gives high error detection; silent automatic changes do not. Document the argument with your safety manager **[VERIFY 2026-12 against the standard edition you work to]**.
> - Record which work products had AI assistance (tool, model alias, date, reviewer). Cheap if the platform logs it; painful to reconstruct.
> - Pin model aliases per project phase and re-run evals before a switch, like a compiler upgrade.
> - Suppliers serving competing customers must **prove** separation between programs: per-project access, separate agent instances for confidential programs, isolation tests (Chapter 11).
> - Fit AI steps into existing process descriptions (where in the V-model, who reviews, which record proves it) instead of building a parallel process.
>
> Prepare answers for the questions customers and assessors ask first: which AI tools touched our project and where they run; whether our data could reach another customer or be used for training; how AI outputs are verified; how tool changes are controlled; and the evidence for one work product end to end.

## Lab harness (Hermes)

> **Lab harness (Hermes):** governance decisions become configuration in the harness. In the lab platform, each use case maps to a configured assistant (a Hermes *profile* in the lab), its own instructions, allowed tools and data mounts; risk tier T2/T3 use cases get memory and skill editing turned off or reviewed, and write tools require confirmation. The AI product owner decides; the platform admin implements and keeps a change log. Version-specific settings: `labkit/labs/lab-07-platform.md` **[VERIFY 2026-12]**.

## Lab

**`labkit/labs/lab-10-portfolio-and-business-case.md`**

1. Fill intake cards for six Northwind use cases (templates in `labkit/docs/business/`) and score them.
2. Build the business case for the top use case with the value, hosted and private cost formulas and a sensitivity table.
3. Write AI policy v0 and assign risk tiers.
4. Write the AI PRD section "acceptance through evals" with thresholds that Lab 06's eval runner can check.
5. Draft the 90-day roadmap with exit criteria.

**Expected result:** a `docs/business/` folder with a scored portfolio, a one-page business case, a policy outline, acceptance criteria and a roadmap, all labelled SIMULATED. **Apply it in a real organisation:** do the same for three real use cases in your organization, without confidential numbers leaving it, and present the portfolio to your manager.

## Wider view

- **Portfolio theory for AI:** treat use cases like experiments with options value: small bets, fast evidence, expand winners. Stage-gate funding fits this better than annual project budgets.
- **Funding models:** central budget (fast, low cost awareness), chargeback per usage (cost awareness, discourages experiments), hybrid (central platform, team-funded use cases; needs usage attribution from the gateway).
- **Hiring sequence** for a company of about 200 engineers: platform/AI systems engineer first, then AI engineer, then a product owner (often an existing engineering lead part-time), plus rotating internal deployment engineers. Details in Track 13 Section 11.
- **Productizing AI** brings product safety and regulation: in automotive, for example, ISO 26262, ISO 21448 (SOTIF) and ISO/PAS 8800 for AI in road vehicles **[VERIFY 2026-12]**. That needs specialists and is beyond this chapter.
- **Measuring productivity is hard.** Self-reported time savings are optimistic. Combine telemetry (tasks completed), sampled time studies and outcome metrics (review findings, cycle time).

## Common mistakes

1. Buying a tool before agreeing on a measurable problem.
2. Ten parallel pilots, none with a baseline or kill criterion.
3. Business cases with invented precision ("saves 1.27 million") and no sensitivity analysis.
4. Choosing a model by reputation instead of an eval on your own tasks.
5. Treating governance as a document instead of configuration and routine (access reviews, change log, eval reruns).
6. Counting messages instead of tasks when estimating token cost; ignoring agent multiplication.
7. Forgetting adoption: a technically good assistant that nobody uses has zero value.
8. Letting the sponsor score the risk of their own idea.

## What interviewers ask

1. **"You have six AI ideas and budget for two. How do you choose?"** — Intake cards, score value, feasibility and risk with the right people, multiply so a fatal weakness can't be hidden, pick one quick win and one strategic item, set kill criteria, re-score quarterly.
2. **"How would you build the business case for an internal assistant?"** — Value formula with explicit assumptions (minutes saved, adoption, quality factor), cost per task including agent calls, platform and people cost, alternatives including a non-AI fix, sensitivity analysis, and what the pilot will measure.
3. **"Hosted or self-hosted models?"** — Show break-even volume, then the deciding non-cost factors: data rules, latency, skills, lock-in. Often hybrid: confidential work on private models, the rest hosted.
4. **"How do you write acceptance criteria for an AI feature?"** — As thresholds on an agreed eval set (correctness, citation accuracy, leak tests, latency, cost), agreed before building, measured by engineers, owned by the PO.
5. **"How do you get engineers to adopt it?"** — Reviewable outputs with sources, integration into existing tools, a policy that keeps humans accountable, champions, short task-based training, visible fixes of top complaints, adoption metrics.
6. **"What does your AI policy contain?"** — Scope, approved tools, data rules per classification, human accountability, review per risk tier, prohibited uses, transparency, security, logging, roles, review cycle.
7. **"What do you need to know about the EU AI Act for internal tools?"** — Risk-based, phased obligations; internal users are usually deployers; obligations depend on the use case; staff AI literacy applies; check the current official timeline before quoting dates.
8. **"What does a platform admin do?"** — Access and SSO, model connections and keys, harness configuration, data connectors and retention, operations and incidents, onboarding; with separation of duties as the platform grows.
9. **"How would you introduce AI tools in a safety-critical development process?"** — Process vs product distinction, outputs remain reviewed work products, tool-confidence argument, logging of AI assistance, pinned models with eval reruns, isolation between customers.

## If you are newer

You don't need management experience to use this chapter. Start with the scoring sheet and the value formula: they are tools any engineer can apply to their own team's work. In interviews for engineering roles, showing that you think about value, cost per task and acceptance thresholds sets you apart from candidates who only talk about models.

## Go deeper

| Topic | Track file | Section |
|---|---|---|
| Strategy statement and positions | `tracks/track-13-ai-product-leadership.md` | Section 2 |
| Use-case scoring and portfolio rules | `tracks/track-13-ai-product-leadership.md` | Section 3 |
| Business case, TCO, sensitivity | `tracks/track-13-ai-product-leadership.md` | Section 4 |
| Build/buy/partner, vendor selection | `tracks/track-13-ai-product-leadership.md` | Section 5, Section 6 |
| AI PRD, metrics, human in the loop | `tracks/track-13-ai-product-leadership.md` | Section 7 |
| Policy, risk tiers, regulations | `tracks/track-13-ai-product-leadership.md` | Section 9 |
| Operating model, platform admin, hiring | `tracks/track-13-ai-product-leadership.md` | Section 10, Section 11 |
| Private inference cost inputs | `tracks/track-09-local-ai-infrastructure.md` | Section 7, Section 17 |
| Cost management mechanics | `tracks/track-07-production-ai-enterprise-architecture.md` | Part 13 |
| Eval design behind acceptance | `tracks/track-06-fine-tuning-and-evaluation.md` | Modules 11, 12, 14 |
| Discovery with internal users | `tracks/track-12-forward-deployed-engineering.md` | Section 5 Topic 2 |
