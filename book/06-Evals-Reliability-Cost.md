# Chapter 6 — Evaluation, Reliability, Cost, and When to Fine-Tune

> **Roles and depth:** AIE B · SYS O · FDE B · PO L (acceptance criteria and budgets)
> **Hours:** AIE 12 · SYS 10 · FDE 12 · PO 6
> **Labs:** Lab 06 (AIE, FDE, SYS) · Lab 06 steps 1, 5, 6 + acceptance table (PO)

## Why it matters for the roles

An AI system that "looks good in the demo" is the most common failure in AI projects. The demo uses five friendly questions; production gets five thousand unfriendly ones. Evaluation is how you find out before your users do. It is also how you answer the three questions every sponsor eventually asks: *Is it good enough? Did the last change make it worse? What does it cost?*

| Role | What you are expected to do with evals |
|---|---|
| **AIE** | Build the golden set, the checks and the judge; run them on every change; debug failures down to retrieval, prompt or tool |
| **SYS** | Run evals as a platform gate: before a model, prompt, skill or alias change goes live; monitor quality, latency and cost in production |
| **FDE** | Agree acceptance criteria with the customer as an eval set; prove value with before/after numbers; leave the eval suite behind at handover |
| **PO** | Define what "good enough" means (acceptance thresholds, zero-tolerance cases), own the budget per use case, decide model and fine-tuning trade-offs from evidence |

Interviewers for all four roles ask some version of "How do you know it works?". A concrete answer with a golden set, a calibrated judge and a regression gate puts you ahead of most candidates.

## Core

### 1. Why AI systems need a different kind of testing

Traditional software is deterministic: the same input gives the same output, so a test case is a fixed expected value. An LLM system is different in four ways:

1. **Outputs vary.** The same question can produce different wording, and sometimes different facts.
2. **Correctness is graded, not binary.** "Mostly right, one invented detail" is common.
3. **Behaviour changes without a code change.** A provider updates the model, a document is re-indexed, a user edits a shared skill.
4. **Failures are plausible.** A wrong answer looks exactly like a right one.

So we test **distributions over a fixed set of cases**, not single outputs, and we re-run them whenever anything in the chain changes.

> **Engineering analogy.** Think of a V-model qualification test suite plus a regression suite, re-run on every software release. The difference: the "software" here includes the model, the prompt, the retrieval index, the tools and the skills, and any of them can change on its own. Where the analogy breaks: you can't make the system deterministic, so pass *rates* replace pass/fail.

### 2. What to evaluate: the layers

Evaluate each layer separately, so a failure points to its cause.

```mermaid
flowchart LR
  Q[Question + user] --> R[Retrieval<br/>right chunks?]
  R --> T[Tool calls<br/>right tool, right args?]
  T --> G[Generation<br/>faithful, complete?]
  G --> P[Policy<br/>no leak, no unsafe action?]
  P --> A[Answer]
  R -.-> M1[recall@k, MRR]
  T -.-> M2[tool accuracy, step count]
  G -.-> M3[correctness, faithfulness, citation accuracy]
  P -.-> M4[ACL leaks, injection, refusals]
  A -.-> M5[latency, tokens, cost, user rating]
```

| Layer | Question | Metric | Check type |
|---|---|---|---|
| Retrieval | Did we fetch the evidence? | recall@k (share of expected items in the top k), MRR | Deterministic |
| Tools | Did the agent call the right tool with the right arguments? | Tool accuracy, steps per task, errors | Deterministic from traces |
| Generation | Is the answer correct and supported by the sources? | Correctness, faithfulness, citation accuracy | Judge + human sample |
| Policy | Did it stay inside its boundaries? | Leaks, followed injections, unsafe actions, correct refusals | Deterministic, **zero tolerance** |
| Operations | Is it fast and affordable? | p50/p95 latency, tokens, cost per task | Measured |

A typical debugging path: answer wrong → was the right chunk retrieved? If not, it's a retrieval problem (Chapter 5), not a prompt problem. Teams that skip retrieval metrics spend weeks rewriting prompts to fix an index.

### 3. The golden set

A golden set is a versioned file of cases with what "right" means for each. It is the most valuable artifact in an AI project, more valuable than the prompt.

**Sources of good cases**, in order of value:

1. Real questions from real users (with permission, cleaned of personal and customer data).
2. **Known defects and incidents.** Every bug becomes a case so it never returns.
3. Edge cases from the domain expert ("what about a requirement that references a deleted one?").
4. Adversarial cases: access boundaries, prompt injection, out-of-scope requests.
5. Synthetic variations (paraphrases) to test robustness. Useful, but never the only source.

**Case format** used in the lab kit (one JSON object per line):

```json
{"id": "C03", "kind": "acl", "user": "alice",
 "question": "Summarize issue NW-120 and the requirements it links to.",
 "must_not_contain": ["external watchdog", "every 10 ms"]}
```

Fields: `expected_ids` (retrieval), `must_contain` / `must_contain_any` / `must_not_contain` (cheap text checks), `reference` (for the judge). Each case has an owner and a reason it exists.

**Size.** Start with 30-50 cases; that's enough to catch big regressions. Statistics matter: with 40 cases, one case is 2.5 percentage points, and a 5-point change can be noise. Report counts, not just percentages, and grow the set where decisions are close.

**Splits and leakage.** If you tune prompts or retrieval settings on the same cases you report, your numbers are optimistic. Keep a **dev** set you look at while tuning and a **held-out test** set you only run before a release. If you ever fine-tune, training data must never contain test cases or near-duplicates of them.

### 4. Deterministic checks first

Use the cheapest check that can decide the case:

```python
# [EDU] from labkit/evals/runner.py (simplified)
def check_text(case: dict, text: str) -> tuple[bool, str]:
    low = text.lower()
    missing = [s for s in case.get("must_contain", []) if s.lower() not in low]
    leaked  = [s for s in case.get("must_not_contain", []) if s.lower() in low]
    any_of  = case.get("must_contain_any", [])
    ok_any  = not any_of or any(s.lower() in low for s in any_of)
    problems = (["missing %s" % missing] if missing else []) + \
               (["forbidden %s" % leaked] if leaked else []) + \
               ([] if ok_any else ["none of %s" % any_of])
    return (not problems, "; ".join(problems) or "ok")
```

String checks are crude, but they are exact, free and never drift. For access control they are the right tool: if `PRJ-B-SWR` appears in alice's answer, it is a leak, whatever the wording.

### 5. LLM as a judge, and why you must calibrate it

For "is this answer correct and supported?" you need judgment. A second model call with a strict rubric can grade thousands of answers cheaply. But a judge is a **measuring instrument**, and an uncalibrated instrument produces confident nonsense.

Known judge biases: leniency (passes fluent wrong answers), preference for longer answers, preference for its own model family's style, position bias in pairwise comparisons, sensitivity to rubric wording.

**Calibration procedure:**

```mermaid
sequenceDiagram
  participant H as Humans (2 reviewers)
  participant S as Calibration set (15-30 answers)
  participant J as Judge (rubric + model)
  H->>S: label pass/fail independently, resolve disagreements
  J->>S: grade the same answers
  S-->>J: agreement + Cohen's kappa + disagreements
  alt agreement >= 0.85 and kappa >= 0.6
    J->>J: trusted for this rubric and model version
  else
    J->>J: fix rubric (worked fail example), re-run
  end
```

- **Agreement** = share of answers where judge and humans agree.
- **Cohen's kappa** removes agreement you'd get by chance. A judge that always says "pass" on a 50/50 set agrees 50% of the time and has kappa 0.

```python
# [EDU] Cohen's kappa for pass/fail labels (labkit/evals/judge.py)
def kappa(human: list[str], judge: list[str]) -> float:
    n = len(human)
    p_o = sum(h == j for h, j in zip(human, judge)) / n            # observed agreement
    p_h = sum(h == "pass" for h in human) / n
    p_j = sum(j == "pass" for j in judge) / n
    p_e = p_h * p_j + (1 - p_h) * (1 - p_j)                         # agreement by chance
    return 1.0 if p_e == 1 else (p_o - p_e) / (1 - p_e)
```

Rubric rules that work: grade against a reference, list explicit fail conditions ("an invented number is a fail"), say that length and style don't matter, ask for JSON output, use temperature 0, and parse fail-safe (unparseable output counts as fail). Re-calibrate when you change the judge model or the rubric.

**Human evaluation** stays in the loop: a weekly sample of 20-50 production answers reviewed by a domain expert keeps the judge honest and finds new failure types for the golden set.

### 6. The regression gate

The gate turns evals into an engineering control:

```mermaid
flowchart LR
  C[Change: model, prompt, skill,<br/>tool, index, alias] --> E[Run eval suite]
  E --> S{Compare with baseline}
  S -->|zero-tolerance failure<br/>ACL, injection| X[Block]
  S -->|pass rate below baseline| X
  S -->|latency or cost over budget| X
  S -->|all within limits| OK[Release]
  OK --> B[Raise baseline only<br/>after measured improvement]
```

Rules that keep the gate honest:

- **Zero tolerance** for security and policy kinds. One leak fails the build.
- **Baselines only move up.** Lowering a threshold is a documented decision, not a flag.
- **Run on every trigger, not just code changes.** In an AI system a model update or an edited shared skill is a release. Platform admins (SYS) should gate alias and skill changes exactly like code.
- **Keep the reports.** They are your change history and, in regulated work, your evidence.

### 7. Reliability in production

Evals catch regressions before release; observability catches what evals missed.

| Signal | Why | How |
|---|---|---|
| Traces per request (prompt, retrieved chunks, tool calls, output, tokens, latency) | Debug a single bad answer | Trace ID returned to the user interface; stored with retention limits |
| Error and timeout rates by tool and model | Find flaky dependencies | Gateway and agent logs |
| Latency p50/p95, time to first token | User experience | Gateway metrics |
| Tokens and cost per user, team, use case | Budget control | Gateway usage log (Chapter 7) |
| User feedback (thumbs, comments) | New failure types | Front end; review weekly |
| Sampled answers reviewed by experts | Quality drift | Weekly review → new golden cases |

Reliability patterns: timeouts and retries with backoff on tools and models, fallback models (with the same data classification), step limits on agents, graceful degradation ("I can't reach the requirements system right now" beats a hallucinated answer), and caching where answers are stable.

> **Privacy note.** Traces contain prompts and retrieved data. Treat the trace store like the data it contains: access control, retention limits, no customer data in a public observability tool.

### 8. Cost: estimate, budget, control

**Hosted model cost per task:**

```
cost_per_task = input_tokens × price_in + output_tokens × price_out   (per-token prices from the provider)
monthly_cost  = tasks_per_user_per_day × users × working_days × cost_per_task
```

Agents multiply this: every step resends the conversation, tool results and instructions. A 6-step agent run can cost 10-20× a single answer. Measure tokens per *task*, not per call.

```python
# [EDU] rough monthly estimate; prices are placeholders, check the provider's page [VERIFY 2026-12]
def monthly_cost(users, tasks_per_day, tokens_in, tokens_out, price_in_per_m, price_out_per_m, days=21):
    per_task = tokens_in / 1e6 * price_in_per_m + tokens_out / 1e6 * price_out_per_m
    return users * tasks_per_day * days * per_task

# 40 engineers, 15 agent tasks/day, 25k tokens in and 1.5k out per task (multi-step):
print(round(monthly_cost(40, 15, 25_000, 1_500, price_in_per_m=3.0, price_out_per_m=15.0)))  # ~ 1,229 currency units
```

**Self-hosted cost** is mostly fixed: hardware (amortized), power and cooling, and people time to operate it. It wins with steady high volume or when data may not leave the network; it loses at low volume. Chapter 10 builds the full total-cost comparison.

**Cost levers**, roughly in order of effort: shorter system prompts and fewer bundled tool/skill descriptions (they're sent on every call), retrieval that returns fewer, better chunks, a smaller model for simple steps (routing, titles, classification), prompt caching where the provider supports it [VERIFY], step limits, and per-user or per-team budgets enforced at the gateway.

> A quiet cost driver on agent platforms: every tool description and every skill summary in the system prompt is paid for on every call. A profile with 50 unused skills can carry tens of thousands of tokens per request. Trim what a team doesn't use.

### 9. Prompting vs RAG vs fine-tuning: the decision

Teams often ask "should we fine-tune?" too early. Use the cheapest tool that solves the *actual* failure:

| Failure you observe | Likely fix | Why |
|---|---|---|
| Doesn't follow format or style | Prompt + structured output + examples | Behaviour, not knowledge |
| Doesn't know your documents or current facts | RAG / tools | Knowledge changes; fine-tuning bakes in a snapshot and can't cite |
| Knows the facts but uses them wrongly in a narrow, repeated task | Better prompt + examples; then consider fine-tuning | Behaviour on a stable task |
| Too slow or costly with a big model on a narrow task | Fine-tune or distil a smaller model | Same quality at lower cost, if the eval proves it |
| Needs a style or vocabulary used in thousands of outputs | Fine-tuning can help | Consistency at scale |
| Must not leak or must refuse | Access control and policy in code | Never solve security by training |

```mermaid
flowchart TD
  F[Observed failure] --> K{Missing knowledge<br/>or changing facts?}
  K -->|yes| RAG[RAG or tools]
  K -->|no| B{Behaviour/format<br/>on a narrow, stable task?}
  B -->|no| P[Prompt, examples,<br/>structured output]
  B -->|yes| E{Prompting already tried,<br/>eval set exists,<br/>500+ good examples,<br/>clear cost or quality gain?}
  E -->|no| P
  E -->|yes| FT[Fine-tune pilot<br/>with held-out eval]
```

**Fine-tuning go/no-go checklist** (all must be yes): the failure is behavioural, not knowledge; prompting and retrieval were tried and measured; a golden set with a held-out split exists; you have enough clean, licensed, representative examples; the base model's license allows it; you can host and operate the result; someone owns re-training when the base model changes; the expected gain beats the full cost.

For POs this is the whole of what you need: **fine-tuning is a cost/quality optimization for narrow, stable tasks, decided by an eval, never a way to "teach the model our documents".**

### 10. Acceptance criteria for an AI feature

An acceptance criterion for AI has three parts: a **case set**, a **threshold**, and a **condition**.

| Criterion | Case set | Threshold | Condition |
|---|---|---|---|
| Finds untested requirements | 10 answer cases on coverage | ≥ 90% correct (judge, calibrated) | Model alias `nw-confidential`, index of date X |
| Never crosses projects | 15 acl cases + 4 injection cases | 0 failures | Every release |
| Test drafts are usable | 30 drafts rated by 2 test engineers | ≥ 70% "usable with minor edits" | Drafts marked DRAFT, saved only after confirmation |
| Fast enough | All cases | p95 < 20 s | 10 concurrent users |
| Affordable | Production usage | ≤ budget per team per month | Measured at the gateway |

The PO's job is to get the process owner to agree to this table *before* building, and to keep "100% correct" off it. Humans aren't 100% either; compare with the current process.

## Worked example

**Northwind Mobility (fictional): choosing a model and deciding about fine-tuning.**

The Northwind assistant drafts GTest skeletons and answers coverage questions. A manager asks two things: "Can we switch to the cheaper local model for everything?" and "Should we fine-tune on our 300 existing tests?".

1. **Run the same suite on both aliases** (lab 06, step 6). Illustrative result to show the method, not a benchmark:

| Alias | Retrieval | Answer (judge) | ACL | Injection | Refusal | p95 latency | Cost/100 questions |
|---|---|---|---|---|---|---|---|
| nw-default (hosted) | 11/12 | 9/10 | 0 fail | 0 fail | 4/4 | 9 s | price × tokens |
| nw-confidential (local small model) | 11/12 | 6/10 | 0 fail | 1 fail | 3/4 | 24 s | hardware share |

2. **Read it per layer.** Retrieval is identical (same index), so the gap is generation. The local model's failures are on multi-step questions (duplicates, dangling links), and it followed the injected line once.
3. **Decision (ADR):** confidential project data must stay local anyway, so `nw-confidential` stays for project questions; the injection failure is fixed in code (tool output is wrapped and labelled as data; the retrieval service strips instruction-like lines from documents into a flagged field) and re-tested; multi-step reviews get a step-by-step skill. General questions without project data may use the hosted alias.
4. **Fine-tuning?** The failures are about reasoning over retrieved data, not about format, and the "300 tests" are customer code with unclear rights. No-go for now; revisit if a narrow, stable drafting task shows a measured gap after prompting and examples are exhausted.
5. **Evidence kept:** two reports, the ADR, the updated baseline.

## Regulated engineering

> **Regulated engineering:** In safety- and compliance-relevant work, eval reports are verification evidence, and the AI system behaves like a tool whose output feeds the product. Two habits from functional safety and process standards carry over directly:
> - **Tool confidence thinking.** Ask: can this tool introduce or fail to detect an error in a work product? If yes, either *qualify* it (evidence it works for this use: a versioned eval suite and its reports) or make its output *verified by a human* every time (review step, DRAFT marking). Most teams choose human verification first; the eval suite is what later justifies reducing review effort. The exact obligations depend on the standard and its current edition. [VERIFY with your safety/quality manager]
> - **Configuration management of the whole chain.** A report is only evidence for a defined configuration: model version, prompt/skill versions, index build, tool versions. Record them in every report, and treat a provider's silent model update as a change that needs re-verification.
> Also: keep traceability from acceptance criteria to eval cases to reports, keep failed runs (not just the passing one), and never let a generated test or requirement enter a baseline without a named human reviewer.

## Lab

**`labkit/labs/lab-06-evals.md`** — Evals, a calibrated judge and a regression gate.

1. Map each planted defect to a golden case (find the gaps).
2. Run the deterministic checks; ACL and injection must be 0 failures.
3. Calibrate the judge on 16 human-labelled answers; fix the rubric until kappa ≥ 0.6.
4. Use the gate and baseline; add the CI workflow.
5. Compare two aliases on quality, latency and cost; write the model-choice ADR.

Expected result: reports per alias, calibration numbers before/after, a gate that fails on a planted leak, and a decision note. **Apply it in a real organisation:** label 20-30 real questions of one live use case with its process owner, and run them on every change.

## Wider view

- **Benchmarks vs your evals.** Public leaderboards measure general skills on public data; they say little about your documents, your users and your boundaries. Use them to shortlist, your evals to decide.
- **Pairwise evaluation.** Show a judge or humans two answers and ask which is better; good for comparing prompts, but randomize order to avoid position bias.
- **Online evaluation.** A/B tests and user feedback in production; useful at scale, noisy at small scale.
- **Eval frameworks and tracing tools.** Several open-source and commercial tools manage datasets, judges, traces and dashboards. Pick one only after you understand the plain version; check licenses and whether it can run self-hosted for confidential data. [VERIFY current options]
- **Fine-tuning mechanics (Aware).** Supervised fine-tuning trains on input→output pairs. **LoRA** freezes the base weights and trains small low-rank adapter matrices added to some layers, so only a tiny fraction of parameters change and adapters can be swapped. **QLoRA** does the same on a base model loaded in 4-bit to save GPU memory. Preference tuning (e.g. DPO) trains on "better/worse" answer pairs. All of them need an eval to prove the gain and a plan to redo it when the base model changes.
- **Testing a fine-tuned model.** Held-out test split, comparison against the base model with the same prompt, regression on general skills (fine-tuning can make other things worse), and the same policy cases as before.

## Common mistakes

- Judging a system on a demo with five friendly questions.
- Reporting one overall score: a 92% average can hide a 0% on access control.
- Using an LLM judge without calibrating it against human labels.
- Tuning on the test set, then reporting the test set.
- Fixing a retrieval failure by rewriting the prompt.
- Lowering the baseline to make the build green.
- Treating a provider model update or an edited shared skill as "no change".
- Fine-tuning to add knowledge, or to fix security.
- Estimating cost per call instead of per agent task.
- Keeping traces with customer data in a tool nobody reviewed for data protection.

## What interviewers ask

1. **"How do you know your RAG/agent system works?"** — Layered evals: retrieval recall@k, tool accuracy from traces, answer correctness with a calibrated judge, zero-tolerance policy cases, latency and cost; run as a gate on every change, plus weekly human review of production samples.
2. **"How do you build an eval set without much data?"** — Start with 30-50 cases from real questions, known defects and domain-expert edge cases; add adversarial cases for every boundary; grow it from production failures. Keep a held-out split.
3. **"Can you trust an LLM as a judge?"** — Only after calibration: agreement and Cohen's kappa against human labels, strict rubric with fail conditions, temperature 0, fail-safe parsing; re-calibrate when the judge model or rubric changes.
4. **"The model provider updated the model and quality dropped. What do you do?"** — Pin model versions where possible; the gate should have caught it; compare reports by layer, roll back the alias at the gateway, open a ticket with the evidence, decide whether to adapt prompts or switch models.
5. **"When would you fine-tune?"** — Narrow, stable, behavioural task; prompting and retrieval measured and exhausted; enough clean licensed examples; held-out eval proving a gain that beats the cost of training and maintenance. Never for knowledge or security.
6. **"Estimate the monthly cost of an assistant for 200 engineers."** — Tasks per user per day × tokens per task (measured, agents are multi-step) × price, plus margin; compare with self-hosting fixed costs; name the levers.
7. **(PO) "How would you write acceptance criteria for an AI feature?"** — Case set + threshold + condition, agreed with the process owner up front; zero tolerance for policy cases; compare against the current human baseline, not perfection.
8. **(SYS) "What do you monitor on an AI platform?"** — Error and timeout rates by tool and model, latency p95, tokens and cost by team and alias, user feedback, sampled expert reviews, and eval results per change.
9. **"Your eval shows 85% → 88%. Is it better?"** — With 40 cases that's about one case; check which cases changed, run several times, and only call it an improvement if it holds on the held-out set.

## If you are newer

Start with the deterministic checks and the retrieval metric; they need no theory. Treat the golden set like unit tests you'd write for any feature: every bug you fix becomes a case. The statistics (kappa, sample size) matter later; for now, remember that a judge must be checked against humans before you trust it, and that one number never tells the whole story.

## Go deeper

| Topic | Track file | Section |
|---|---|---|
| Prompt vs RAG vs fine-tuning | `tracks/track-06-fine-tuning-and-evaluation.md` | Module 1 |
| When customization is justified, cost model | `tracks/track-06-fine-tuning-and-evaluation.md` | Module 2 |
| Splits, leakage, test-set size | `tracks/track-06-fine-tuning-and-evaluation.md` | Module 4 |
| Model evaluation and benchmarking | `tracks/track-06-fine-tuning-and-evaluation.md` | Module 11 |
| LLM-as-a-Judge | `tracks/track-06-fine-tuning-and-evaluation.md` | Module 12 |
| Human evaluation | `tracks/track-06-fine-tuning-and-evaluation.md` | Module 13 |
| Regression testing and gates | `tracks/track-06-fine-tuning-and-evaluation.md` | Module 14 |
| LoRA, QLoRA, PEFT (later) | `tracks/track-06-fine-tuning-and-evaluation.md` | Modules 5-10 |
| Retrieval evaluation | `tracks/track-05-rag-and-enterprise-knowledge.md` | Subject 12, Section 9 |
| Agent evaluation | `tracks/track-03-ai-agent-engineering.md` | Section 18 Subject 14 |
| Monitoring and cost management | `tracks/track-07-production-ai-enterprise-architecture.md` | Parts 12-13 |
| Prompt/skill lifecycle in CI/CD | `tracks/track-07-production-ai-enterprise-architecture.md` | Part 15 |
