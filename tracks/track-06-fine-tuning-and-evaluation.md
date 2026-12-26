# Track 6 — Model Specialization, Fine-Tuning, and Evaluation

> **Fast-Track map (added 2026-12-20; see `book/`):**
> - **Roles (see `book/Appendix-A-Role-Guide.md`):** AIE B (evals), U (fine-tuning) · SYS O (evals before upgrades) · FDE B (evals) · PO L (acceptance criteria), A (fine-tuning)
> - **Must (book weeks 4–5, chapter 6):** Module 1 (prompt vs RAG vs fine-tuning), Module 2 (when customization is justified: go/no-go checklist, cost model), Module 4 (splits, leakage, test-set size Section 4.5), Module 11 (model evaluation), Module 12 (LLM-as-a-Judge), Module 14 (regression testing and gates)
> - **Should:** Module 3 (dataset quality), Module 13 (human evaluation), Module 15 (model comparison and deployment decisions), Section 17 (limits of fine-tuning vs RAG), Section 19 (licensing and data privacy), Section 21.1 (decision record template)
> - **Later (long-term depth):** Modules 5–10 (SFT, LoRA math, QLoRA, PEFT, frameworks, GPU requirements: Aware level only in the book), Section 16 Labs 1–2, Section 18 (fine-tuning debugging checklist), Section 20 (integrated cross-track projects)

## Ultimate Reference for the AI Systems Engineering Program

| Field | Value |
|---|---|
| Audience | engineers following the AI roles program |
| Program | AI Systems Engineering (9 tracks, one conversation per track) |
| Track | 6 of 9 — Model Specialization, Fine-Tuning, and Evaluation |
| Document version | 1.0 (2026-12-06) |
| Status | Track started 2026-12-04. Diagnostic question 1 issued, not yet answered. No competencies recorded yet. |
| Purpose | Single offline reference for the whole track, so study does not depend on chat session limits |

> **Honesty notes (read once).**
> 1. This document teaches principles and gives working-style code. **Library APIs, model names, licenses and prices change fast.** Everything marked `VERIFY` must be checked against the official documentation or model card before you rely on it. I did not run any of the code in this document on a GPU; treat it as a reviewed starting point, not tested output.
> 2. No benchmark numbers are given because I would have to invent them. You will produce your own numbers in the labs.
> 3. Hardware figures are formulas with stated assumptions, not measurements.

---

## Table of contents

**Part 0 — Orientation**

0. How to use this document · 1. Track identity and outcomes · 2. Five-layer architecture placement · 3. Relationship to other tracks · 4. Sequence, gates, progress tracker · 5. Embedded-to-AI concept mapping · 6. Diagnostic assessment

**Part A — Foundations of customization**
M1 Prompt vs RAG vs fine-tuning · M2 When customization is justified · M3 Dataset preparation and quality · M4 Splits, evaluation-set design, leakage · M5 Supervised fine-tuning

**Part B — Parameter-efficient fine-tuning**
M6 LoRA (math) · M7 QLoRA and quantization · M8 PEFT family · M9 Frameworks and toolchains · M10 Workflows and GPU requirements

**Part C — Evaluation and decisions**
M11 Evaluation and benchmarking · M12 LLM-as-a-Judge · M13 Human evaluation · M14 Regression testing · M15 Model comparison and deployment decisions

**Part D — Labs**

16. Lab overview · Lab 1 (ECU log to JSON, QLoRA) · Lab 2 (fine-tuning vs RAG for changing knowledge)

**Part E — Limits, governance, integration**

17. Limits of fine-tuning vs RAG · 18. Debugging checklist · 19. Licensing and data privacy · 20. Cross-track projects · 21. Templates · 22. Progress handoff · 23. Glossary · 24. References · 25. Mapping to Project Instructions

---

## 0. How to use this document with limited chat sessions

The document is built so that **you** can do most of the work offline and use chat only for the parts a document cannot do: probing your understanding, debugging, and assessment.

**Recommended study loop per module (about 60–90 min):**

1. Read the module (fundamentals → internals → architecture → trade-offs).
2. Run or type the code for that module. Add your own comments.
3. Answer the "Assessment" questions **in writing**.
4. Paste your written answers into the Track 6 chat and say: `Assess Module N`. The instructor will grade them, find misunderstandings, and update the progress record.
5. Do not start Module N+1 until the gate for Module N is passed (see Section 4 progress tracker).

**If a session limit hits:** paste the "Progress handoff" block (Section 22) at the start of a new chat. It restores state in one message.

**Mapping to the Project rules:** each module follows the 7-step methodology — Fundamentals → Internals → Architecture → Implementation → Company application → Trade-offs → Assessment.

---

## 1. Track identity and expected outcomes

### 1.1 Objective
Adapt open-weight LLMs to company-specific requirements and **objectively measure** whether the adaptation helps.

### 1.2 Outcomes (what you must be able to do at the end)

| # | Outcome | Evidence of mastery |
|---|---|---|
| O1 | Choose between prompting, RAG and fine-tuning with a written argument | Decision record for 3 real use cases |
| O2 | Build a leakage-free evaluation set with a written spec | Eval spec + leakage audit script passing |
| O3 | Prepare, validate and version a fine-tuning dataset | Dataset card + quality report |
| O4 | Fine-tune an open-weight model with LoRA/QLoRA | Reproducible training run + adapter |
| O5 | Explain LoRA/QLoRA mathematically and compute memory budgets | Hand-calculation of VRAM for 3 configs |
| O6 | Compare candidate models with statistics, not impressions | Report with confidence intervals and paired test |
| O7 | Use LLM judges and human evaluation correctly | Judge calibrated against human labels (kappa) |
| O8 | Gate model changes with regression tests | CI-style gate script |
| O9 | Make and document a deployment decision | Model comparison + decision record |
| O10 | State clearly why fine-tuning does not replace RAG for changing knowledge | Lab 2 result + written explanation |
| O11 | Identify licensing and privacy constraints on training data and model outputs | Completed data-rights checklist |

### 1.3 What this track is NOT
- Not Track 1 (how transformers work), Track 2 (serving basics), Track 5 (RAG engineering), Track 7 (CI/CD and production), or Track 9 (GPU server build-out). This track references them and does not re-teach them.

---

## 2. Where Track 6 sits in the five-layer architecture

```mermaid
flowchart TB
    L1["Layer 1: Employee Interface<br/>Open WebUI, desktop app, IDE"]
    L2["Layer 2: API Gateway and Identity<br/>FastAPI, SSO, RBAC, audit"]
    L3["Layer 3: AI Orchestration<br/>Hermes, agents, MCP, tools, memory"]
    L4["Layer 4: Model Serving<br/>hosted LLMs, vLLM, Ollama, NIM"]
    L5["Layer 5: Enterprise Data<br/>vector DB, docs, Jira, Confluence, code"]

    L1 --> L2 --> L3 --> L4
    L3 --> L5

    T6A["TRACK 6 produces:<br/>LoRA adapters, merged models,<br/>model cards, eval reports"]
    T6B["TRACK 6 consumes:<br/>internal data as TRAINING data<br/>(governed, filtered, licensed)"]
    T6C["TRACK 6 evaluates:<br/>outputs of Layer 4 and Layer 3<br/>regression gates before release"]

    T6A -->|"deployed into"| L4
    L5 -->|"curated, de-identified"| T6B
    T6C -.->|"measures"| L4
    T6C -.->|"measures"| L3

    style T6A fill:#fff3cd,stroke:#b58900
    style T6B fill:#fff3cd,stroke:#b58900
    style T6C fill:#fff3cd,stroke:#b58900
```

**Cross-layer interactions you must keep in mind:**

| Interaction | Why it matters |
|---|---|
| Layer 5 → training data | Training on documents erases their access-control boundaries. A model trained on documents from project A can leak them to a user who may only see project B. RAG (Layer 5 at query time) can enforce per-user ACLs; weights cannot. |
| Layer 4 ← adapters | Adapters are deployable artifacts. Serving engines load them (verify vLLM/Ollama adapter support in current docs). Versioning, rollback and compatibility with the exact base model are Layer 4 concerns. |
| Layer 3 ↔ model behavior | Agent reliability (tool-call format, JSON validity) is often the most justified reason to fine-tune. Many "agent bugs" are model-format bugs. |
| Layer 2 → audit | Every model version used in production must be traceable: who approved it, which data, which eval. |
| Hosted vs local | Hosted proprietary models cannot be fine-tuned by you on own GPUs and their weights cannot be downloaded. Track 6 fine-tuning applies to **open-weight** models you host. Any hosted-provider fine-tuning offering is a separate vendor feature and must be verified in that vendor's docs (`VERIFY`). |

---

## 3. Relationship to the other tracks and chats

```mermaid
flowchart LR
    T1["Track 1<br/>ML and LLM Fundamentals"]
    T2["Track 2<br/>LLM Engineering and Deployment"]
    T3["Track 3<br/>Agent Engineering"]
    T4["Track 4<br/>Hermes and Open WebUI"]
    T5["Track 5<br/>Advanced RAG"]
    T6["Track 6<br/>Specialization, Fine-Tuning, Evaluation"]
    T7["Track 7<br/>Production AI and Architecture"]
    T8["Track 8<br/>Harness and Desktop App"]
    T9["Track 9<br/>Local AI Infrastructure"]

    T1 -->|"loss, backprop, transformer"| T6
    T2 -->|"VRAM, quantization, serving"| T6
    T5 -->|"RAG as the alternative; RAG eval"| T6
    T3 -->|"tool-call format needs"| T6
    T4 -->|"skills vs weights"| T6
    T6 -->|"adapter serving, CI/CD gates"| T7
    T6 -->|"local fine-tuned model as a provider"| T8
    T6 -->|"GPU sizing, vLLM adapters"| T9
    T9 -->|"hardware to train on"| T6
```

| Other track | What Track 6 takes from it | What Track 6 gives back | Do NOT duplicate here |
|---|---|---|---|
| **1. Fundamentals** | Cross-entropy, gradient descent, transformer layers, tokenization, train/val/test basics | Applies them to adaptation; LoRA math | Re-deriving backprop or attention |
| **2. LLM Engineering/Deployment** | Quantization formats, VRAM basics, inference engines | QLoRA, adapter merging, serving implications | Full serving engine tutorial |
| **3. Agents** | Tool-calling formats, failure modes | Fine-tune for tool-call reliability; agent regression tests | Agent architecture |
| **4. Hermes / Open WebUI** | Skills, profiles, prompts as customization | Decision rule: skill/prompt vs fine-tune | Hermes configuration |
| **5. Advanced RAG** | Retrieval, chunking, rerankers, RAG evaluation concepts | The "RAG vs fine-tune" boundary; shared eval methodology | RAG pipeline build |
| **7. Production/Enterprise** | CI/CD, observability, security, governance | Model change-control, eval gates, model registry content | Docker/K8s/FastAPI deep dive |
| **8. Harness/Desktop** | Provider abstraction, session logging | Local fine-tuned model as a provider; eval harness for provider switching | Desktop app development |
| **9. Local Infra** | GPU sizing, CUDA, vLLM, multi-GPU | Training memory estimates, adapter-serving requirements | CUDA internals, cluster design |

**Integrated projects** across tracks are defined in Section 20.

---

## 4. Learning sequence and progress tracker

### 4.1 The 15 modules

```mermaid
flowchart TB
    D["Diagnostic<br/>(Q1 to Q6)"] --> M1
    M1["M1 Prompt vs RAG vs Fine-tuning"] --> M2["M2 When customization is justified"]
    M2 --> M3["M3 Dataset preparation and quality"]
    M3 --> M4["M4 Train/val/test and eval design<br/>leakage avoidance"]
    M4 --> M5["M5 Supervised fine-tuning"]
    M5 --> M6["M6 LoRA fundamentals and math"]
    M6 --> M7["M7 QLoRA and quantization"]
    M7 --> M8["M8 PEFT family"]
    M8 --> M9["M9 Frameworks and toolchains"]
    M9 --> M10["M10 Workflows and GPU requirements"]
    M10 --> M11["M11 Evaluation and benchmarking"]
    M11 --> M12["M12 LLM-as-a-Judge"]
    M12 --> M13["M13 Human evaluation"]
    M13 --> M14["M14 Regression testing"]
    M14 --> M15["M15 Model comparison and deployment decision"]
    M15 --> CAP["Capstone: model change-control pipeline"]
```

> **Pedagogical note.** Your list puts evaluation at items 11–15. I placed **evaluation-set design inside M4** because the test set must be designed *before* training data is finalized; otherwise leakage is almost guaranteed. M11–M15 then deepen evaluation methods.

### 4.2 Gates and progress record (copy into the chat to update)

Legend: `[ ]` not started, `[~]` in progress, `[x]` gate passed, `[!]` weak area.

| Module | Gate (what you must demonstrate) | Status |
|---|---|---|
| Diagnostic | Q1–Q6 answered; starting point set | `[~]` |
| M1 | Classify 5 requirements into prompt / RAG / fine-tune with justification | `[ ]` |
| M2 | Write a go/no-go checklist and apply it to 3 real use cases | `[ ]` |
| M3 | Produce a clean JSONL dataset + dataset card for Lab 1 | `[ ]` |
| M4 | Eval spec written; leakage audit passes; compute CI width for your n | `[ ]` |
| M5 | Explain loss masking; run manual SFT loop on a tiny model | `[ ]` |
| M6 | Derive LoRA parameter count; implement `LoRALinear`; explain B=0 init | `[ ]` |
| M7 | Compute QLoRA memory budget; explain NF4, double quant, paged optimizers | `[ ]` |
| M8 | Choose among LoRA / DoRA / IA3 / prompt tuning for a scenario | `[ ]` |
| M9 | Set up environment; run baseline + QLoRA training script | `[ ]` |
| M10 | Complete VRAM and time estimate for 3 configs with assumptions | `[ ]` |
| M11 | Run eval on base vs tuned; report CIs | `[ ]` |
| M12 | Build a judge, measure agreement with your own labels | `[ ]` |
| M13 | Write annotator guideline; compute agreement | `[ ]` |
| M14 | Implement an eval gate with thresholds | `[ ]` |
| M15 | Write a deployment decision record | `[ ]` |
| Lab 2 | Reproduce knowledge staleness and the RAG fix | `[ ]` |
| Capstone | End-to-end pipeline | `[ ]` |

### 4.3 Suggested session budget (adjust to your limits)

| Session | Content | Output |
|---|---|---|
| S0 | Diagnostic, answer Q1–Q6 | Starting point |
| S1 | M1 + M2 | 3 decision records |
| S2 | M3 | Dataset v0 + card |
| S3 | M4 | Eval spec + audit script |
| S4 | M5 | Manual SFT loop running (tiny model) |
| S5 | M6 | `LoRALinear` + param-count worksheet |
| S6 | M7 | Memory worksheet + NF4 toy |
| S7 | M8 + M9 | Environment ready |
| S8 | M10 + Lab 1 baseline | Baseline numbers |
| S9 | Lab 1 training + M11 | Tuned model + report |
| S10 | M12 + M13 | Judge + human protocol |
| S11 | M14 | Regression gate |
| S12 | M15 + Lab 2 | Decision record + staleness experiment |
| S13 | Capstone | Pipeline |

---

## 5. Background mapping: embedded concepts → fine-tuning concepts

Use these analogies; they are deliberately precise. Where an analogy breaks, the "Limit" column says so.

| Your embedded/automotive concept | Fine-tuning concept | Limit of the analogy |
|---|---|---|
| Fixed-point / integer quantization of a controller | Weight quantization (int8, NF4) | Weights are huge and roughly bell-shaped; error is statistical, not bounded by a design range |
| Calibration data set (dataset on flash, e.g., maps, parameters) | LoRA adapter | Adapters change behavior through learned weights, not by lookup; no deterministic traceability per value |
| Reflashing the ECU with new software | Full fine-tuning | A new flash image is verifiable bit-for-bit; a new model is only verifiable statistically |
| Diagnostic runtime data read via UDS at run time | RAG (data fetched at query time) | Retrieval can be wrong or incomplete; still, you can inspect and update the data instantly |
| Compile-time configuration (Pre-compile variants) | Fine-tuning (behavior baked in) | Cannot be inspected as a config file |
| Requirements → test specification → HIL/SIL test cases | Task spec → eval spec → eval dataset | Eval items are samples of an unbounded input space; statistics apply |
| Test written by the same person who wrote the code, using the code as oracle | Test items derived from training data (leakage) | Same failure mode: the test cannot fail |
| Regression suite on every software baseline | Regression eval on every model/adapter/prompt change | Outputs are non-deterministic at temperature > 0; use thresholds and CIs |
| Back-to-back testing (model vs code) | Base vs fine-tuned comparison on identical inputs | Paired statistics apply |
| Baselines and configuration management | Dataset, adapter, and base-model versioning with hashes | Same discipline, new artifacts |
| Functional safety: "can this fail silently?" | Silent regression after fine-tuning (forgetting, format collapse) | You cannot prove absence of failure; you bound it with tests |

---

## 6. Diagnostic assessment (answer one at a time in chat)

**Rules:** answer from reasoning, not by searching. "I don't know, my guess is…" is a valid and useful answer. The instructor adapts depth to your answers.

### Q1 (issued, unanswered)
A colleague proposes: *"Let's fine-tune an open-weight model on all our Confluence and Jira content so it knows our internal processes. Then we don't need the RAG pipeline."* What is your reaction and why?

<details>
<summary>Reference answer for Q1 (open only AFTER you answered)</summary>

**The proposal is wrong for changing, access-controlled internal knowledge.** Reasons, in order of importance:

1. **Updates.** Knowledge in weights is changed only by training again. Confluence pages change daily. RAG updates by re-indexing a page. Retraining cost, evaluation cost and risk repeat on every change.
2. **Access control.** Weights have no per-document permissions. After training, any user of the model can elicit anything it memorized. RAG filters retrieval by the user's permissions.
3. **Reliability of recall.** Fine-tuning on documents teaches style and *some* facts imperfectly. Models trained on new facts can produce confident wrong answers, and research reports that learning new facts through fine-tuning can increase hallucination (e.g., Gekhman et al. 2024, `VERIFY`).
4. **Attribution.** RAG can show sources. A model answering from weights cannot cite where an answer came from.
5. **Deletion.** If a document must be removed (legal, confidentiality, customer contract), you cannot reliably remove it from the weights.
6. **Evaluation.** You cannot easily prove the model "knows" a document; with RAG you can test retrieval and answer separately.
7. **Cost.** Data preparation, GPU time, evaluation and redeployment on every change.

**What fine-tuning *is* good for here:** teaching the model the *behavior* — an organisation's answer format, terminology usage, refusal policy, citing retrieved passages, tool-call format. Behavior is stable; facts are not.

**Typical correct architecture:** RAG for facts + (optionally) a small fine-tune for format and style.
</details>

### Q2–Q6 (to be issued one at a time)
These are listed so you can see where the diagnostic is going; the instructor will issue them in the chat, one per message.

| # | Probes | Question (abridged) |
|---|---|---|
| Q2 | Training vs inference basics | What changes in a model during training that does not change during inference? What is the loss for a language model, in one sentence? |
| Q3 | Memory intuition | A 7B-parameter model in 16-bit needs about how much memory just for weights? Why does training need much more? |
| Q4 | Data/evaluation instincts | You have 2,000 labeled examples. How would you split them, and what could make your test result misleading? |
| Q5 | Hands-on | Have you run any model locally (Ollama, Transformers, llama.cpp)? Have you used PyTorch? Describe what you did. |
| Q6 | Goal clarity | Name one concrete company task where you believe a custom model would beat prompting plus RAG. What would "better" mean in numbers? |

**Starting point rule:** after Q6, the instructor sets one of three tracks:

| Level | Condition | Plan |
|---|---|---|
| A | Weak on Q2/Q3 | Short Track 1 bridge (loss, gradients, memory per parameter) inside M5 |
| B | Solid on Q2/Q3, no hands-on | Follow the plan as written |
| C | Hands-on and PyTorch | Skip basics in M5/M9, spend more time on M4, M11–M15 |

---

# PART A — Foundations of Customization

## Module 1 — Prompt engineering vs RAG vs fine-tuning

### 1.1 Fundamentals: three different places to put information

A language model's output is a function of **(weights, context)**. You can influence it in three places:

| Lever | What changes | When it changes | Analogy |
|---|---|---|---|
| **Prompting** | The instructions and examples in the context | Per request | Runtime parameters / command-line arguments |
| **RAG** | The *facts* placed in the context, fetched per request | Per request | Reading from a database or NVM at run time |
| **Fine-tuning** | The weights | At training time | Reflashing new software |

Everything else (agents, skills, memory) is machinery on top of the first two.

**The core question is "what kind of gap is this?"**

| Gap type | Symptom | Right lever |
|---|---|---|
| Instruction gap | Model *can* do it but did not understand what you want | Prompting |
| Knowledge gap | Model lacks facts, or facts change | RAG |
| Behavior/format gap | Model understands and has facts but outputs the wrong style, structure, tool-call syntax, or tone *reliably wrong* | Fine-tuning (or better prompting first) |
| Capability gap | Model cannot reason at the required level | Bigger/better model; fine-tuning rarely fixes this |
| Cost/latency gap | Model works but is too big/expensive | Distillation or fine-tuning a smaller model |

### 1.2 Technical internals: what each lever really does

**Prompting** works through in-context conditioning: the attention mechanism lets the model condition on instructions and examples. No weights change. Limits: context length, per-request cost (tokens), instruction-following reliability, prompt sensitivity.

**RAG** retrieves passages from an external store and concatenates them into the context. The model's weights are untouched; the *knowledge* lives in an index you can update, filter, and audit. (Full engineering is Track 5.)

**Fine-tuning** updates weights by gradient descent on example input→output pairs. It is excellent at shifting *distributions of behavior* (format, style, routing decisions). It is poor at reliably installing *new factual knowledge* and impossible to scope per user.

### 1.3 Decision flowchart

```mermaid
flowchart TD
    S["New requirement for the model"] --> A{"Is the failure about FACTS<br/>the model does not have,<br/>or facts that change?"}
    A -- yes --> RAG["RAG<br/>(Track 5)"]
    A -- no --> B{"Does a careful prompt with<br/>3 to 10 examples fix it<br/>on your eval set?"}
    B -- yes --> PR["Prompting<br/>Done. Add regression tests."]
    B -- no --> C{"Is the failure a stable<br/>BEHAVIOR/FORMAT/STYLE issue<br/>with at least hundreds of<br/>good examples available?"}
    C -- yes --> D{"Is a hosted or bigger model<br/>with prompting good enough<br/>at acceptable cost?"}
    D -- yes --> PR
    D -- no --> FT["Fine-tune<br/>(LoRA/QLoRA first)"]
    C -- no --> E{"Is it a capability gap?"}
    E -- yes --> BM["Use a stronger model<br/>or decompose the task"]
    E -- no --> F["Improve data and requirements<br/>before any training"]
    RAG --> G{"Also a format/style gap<br/>on top of retrieval?"}
    G -- yes --> FT
    G -- no --> DONE["Done: RAG + prompt"]
```

### 1.4 Comparison table

| Criterion | Prompting | RAG | Fine-tuning (LoRA/QLoRA) | Full fine-tuning |
|---|---|---|---|---|
| Time to first result | Minutes | Days–weeks | Days–weeks | Weeks |
| New/changing facts | Poor (context limit) | **Strong** | **Weak** | **Weak** |
| Output format reliability | Medium | Medium | **Strong** | Strong |
| Per-user access control | N/A | **Possible** | **Not possible** | Not possible |
| Source attribution | Manual | **Yes** | No | No |
| Update cost | Edit text | Re-index | Re-train + re-evaluate | Re-train + re-evaluate |
| Inference cost per request | Prompt tokens | Prompt + retrieval | Lower prompt (behavior learned) | Same |
| Needs GPU for training | No | No (embedding yes, small) | Yes | Yes (a lot) |
| Risk of regressions | Low | Low | Medium (forgetting) | Higher |
| Data governance exposure | Low | Medium (index) | **High** (data enters weights) | High |

### 1.5 Combination is the norm

```mermaid
flowchart LR
    U["User question"] --> P["System prompt<br/>(rules, role)"]
    U --> R["Retriever<br/>(facts, ACL-filtered)"]
    P --> M["Model<br/>(optionally fine-tuned for<br/>format and citation behavior)"]
    R --> M
    M --> O["Answer with citations"]
```

### 1.6 Company application
Map to your stack:

- **Open WebUI / Hermes skills and agent profiles** = prompting and tool configuration. Exhaust this lever first.
- **Enterprise knowledge** (Confluence, Jira, code, requirements) = RAG (Track 5).
- **Fine-tuning candidates** = structured extraction, classification/routing, house-style generation, tool-call reliability, cost reduction through a smaller local model.
- **The hosted cloud LLM** is not fine-tunable on your GPUs. It remains the quality baseline and likely the LLM judge (subject to data-privacy approval, see Section 19).

### 1.7 Engineering trade-offs (summary)
- Prompting is cheapest to change, most expensive per request at scale.
- Fine-tuning shifts cost from inference-time tokens to training-time effort and maintenance.
- Fine-tuning creates an **artifact with a lifecycle** (versions, evals, rollback). If you are not ready to own that lifecycle, do not fine-tune.

### 1.8 Assessment (write answers)
1. Classify each: (a) "answers must follow our 7-field defect report format", (b) "answers must reflect last week's release notes", (c) "model must call `search_jira` with valid JSON 99% of the time", (d) "model must explain ISO 26262 decomposition correctly", (e) "reduce hosted-API cost for 50k ticket classifications per day".
2. Why can a fine-tuned model not enforce "user A must not see project B's documents"?
3. Give one case where RAG + fine-tuning together is correct.

---

## Module 2 — When model customization is justified

### 2.1 Fundamentals: customization has a cost of ownership
A fine-tuned model is software you must own: data, training code, evals, versioning, serving, security review, retraining when the base model or requirements change.

### 2.2 Go / no-go checklist

Answer every line in writing. **Fine-tune only if all "must" lines are YES.**

| # | Question | Must? |
|---|---|---|
| 1 | Is there a written, measurable success criterion (metric + threshold)? | must |
| 2 | Have you measured the best prompt-only baseline (with few-shot, on the same eval set)? | must |
| 3 | Is the remaining gap about behavior/format/style/cost, not missing or changing facts? | must |
| 4 | Do you have (or can generate and validate) at least hundreds of high-quality examples? | must |
| 5 | Is the task stable (spec unlikely to change monthly)? | should |
| 6 | Are you legally allowed to use the data and the base model for this purpose (Section 19)? | must |
| 7 | Do you have a held-out eval set that no training data touched (M4)? | must |
| 8 | Can you serve and version the result (Layer 4)? | must |
| 9 | Is there a plan to detect regressions after future base-model upgrades? | should |
| 10 | Is the expected benefit larger than the maintenance cost? | must |

### 2.3 Legitimate reasons (ranked by how often they hold up)
1. **Reliable structured output / tool-call format** for a small, cheap, local model.
2. **Classification / routing / extraction** where a small tuned model matches a large one at a fraction of cost and latency.
3. **House style and terminology** (report templates, tone, naming conventions).
4. **Domain syntax** the base model handles poorly (internal DSLs, specific configuration formats). Verify with baselines first.
5. **Distillation**: teaching a small model the behavior of a larger one on a narrow task (check output-usage license terms, Section 19).
6. **Latency/cost**: shorter prompts because behavior is learned.
7. **Privacy/sovereignty**: the task must run on-premises; a small tuned local model replaces a hosted call.

### 2.4 Weak or wrong reasons
| Claim | Why weak |
|---|---|
| "So it knows our documents" | Changing knowledge → RAG (Q1) |
| "Because we have GPUs now" | Infrastructure is not a requirement |
| "To make it smarter" | Fine-tuning rarely adds reasoning capability |
| "Prompting did not work" (after one try) | Measure properly first; few-shot and structured prompts are strong |
| "Everyone does it" | Not an argument |

### 2.5 Cost model (formulas, no invented prices)

Let:

- $C_{host}$ = per-request cost of the hosted solution (prompt + completion tokens × price).
- $N$ = requests per month.
- $C_{train}$ = one-time training + data + eval effort (GPU-hours × cost + engineer-hours × cost).
- $C_{serve}$ = monthly cost to host the tuned model (GPU amortization + power + ops).
- $C_{maint}$ = monthly maintenance (re-eval, retraining, incident handling).

Monthly saving $S = N \cdot C_{host} - (C_{serve} + C_{maint})$.
Break-even months $= C_{train} / S$ (valid only if $S > 0$).

**Insight:** if $N$ is small, hosted prompting almost always wins. Fine-tuning for cost reduction only pays at volume or when privacy forbids hosted use.

### 2.6 Failure modes of customization (preview; details in Section 18)
Catastrophic forgetting, overfitting, format collapse, hallucinated "knowledge", evaluation leakage creating false confidence, license violations, data leakage across permission boundaries.

### 2.7 Company application
Draft three real candidates and run the checklist:

1. Diagnostic log / DTC record → structured JSON triage.
2. Requirement → test-case skeleton in house format.
3. Jira ticket → component/priority routing.
For each, write a **decision record** (template in Section 21.1).

### 2.8 Assessment
1. Fill the checklist for one use case above, with real numbers for the baseline.
2. Compute break-even with assumed numbers (state them).
3. Why is "we have 10k Confluence pages" not a fine-tuning justification?

---

## Module 3 — Dataset preparation and quality

### 3.1 Fundamentals: data is the model
Fine-tuning teaches the model *what the data shows*. Quality dominates quantity. The LIMA paper (Zhou et al., 2023, `VERIFY`) argued that a small set of carefully curated examples can align style and format well. Treat that as a hint about priorities, not a rule for your task.

**Garbage in, behavior out:** inconsistent labels teach inconsistent behavior; leaked secrets teach leaks; duplicated examples teach memorization.

### 3.2 Data formats

**Chat/messages JSONL (most common):**
```json
{"messages": [
  {"role": "system", "content": "You convert ECU diagnostic logs to JSON."},
  {"role": "user", "content": "[12:03:44.120] Dem: DTC 0xC07300 status 0x2F on ECU BCM ..."},
  {"role": "assistant", "content": "{\"ecu\": \"BCM\", \"dtc\": \"0xC07300\", ...}"}
]}
```

**Prompt/completion JSONL (clear for loss masking):**
```json
{"prompt": [{"role":"system","content":"..."},{"role":"user","content":"..."}],
 "completion": [{"role":"assistant","content":"..."}]}
```

**Rule:** the **chat template** used in training must be the same template used at inference. Each model family has its own special tokens. Use the tokenizer's `apply_chat_template`; never hand-build the string.

### 3.3 Data pipeline

```mermaid
flowchart TD
    SRC["Raw sources<br/>(logs, tickets, docs, expert answers)"] --> RIGHTS{"Rights and privacy<br/>cleared?"}
    RIGHTS -- no --> STOP["Exclude or de-identify"]
    RIGHTS -- yes --> CLEAN["Clean and normalize<br/>(encoding, whitespace, boilerplate)"]
    CLEAN --> PII["PII and secret scrubbing<br/>(names, emails, keys, VINs, customer IDs)"]
    PII --> LABEL["Label / write targets<br/>(experts, rules, or synthetic generation)"]
    LABEL --> VAL["Validate<br/>(schema, programmatic checks,<br/>spot-check by humans)"]
    VAL --> DEDUP["Deduplicate<br/>(exact + near-duplicate)"]
    DEDUP --> SPLIT["Split by GROUP<br/>(M4) BEFORE augmentation"]
    SPLIT --> TRAIN["train.jsonl"]
    SPLIT --> VALID["val.jsonl"]
    SPLIT --> TEST["test.jsonl (frozen)"]
    TRAIN --> CARD["Dataset card + hash + version"]
    VALID --> CARD
    TEST --> CARD
```

### 3.4 Quality dimensions (write a check for each)

| Dimension | Check | Automation |
|---|---|---|
| Correctness | Targets match ground truth | Programmatic oracle where possible; expert sample review |
| Consistency | Same input type → same output convention | Schema + style linter |
| Coverage | All task variants and edge cases present | Coverage matrix (M4) |
| Balance | Class/label distribution is intentional | Histogram report |
| Diversity | Not 500 near-copies | Near-duplicate clustering |
| Length distribution | Matches deployment; no truncation of targets | Token-length histogram |
| Noise | Label noise estimate | Double-annotate a sample, measure agreement |
| Safety/privacy | No PII, secrets, customer-confidential content | Scrubbers + review |
| Format validity | Outputs parse (JSON schema) | `jsonschema` validation |

### 3.5 Synthetic data

**Three kinds, with different risk:**

| Kind | How | Risk |
|---|---|---|
| **Programmatic** | Code generates inputs and **ground-truth outputs** | Distribution too clean/templated; model learns the generator, not the real task |
| **LLM-generated (teacher)** | A stronger model writes inputs and/or outputs | Teacher errors become labels; **license terms on using outputs** (Section 19); style homogeneity |
| **Human-seeded + LLM-augmented** | Experts write seeds, LLM varies | Leakage if seeds and variants cross splits |

**Hard rules for synthetic data:**

1. **Split before you augment.** All variants of one seed live in one split (group split).
2. Keep ground-truth *programmatic* wherever possible (the oracle is code, not an LLM).
3. Include **realistic noise**: typos, truncated logs, mixed formats, empty fields.
4. Validate every sample automatically; spot-check manually.
5. Never use the same generator configuration for train and test without holding out some *template families*.
6. Record the generator version and seed in the dataset card.

```mermaid
sequenceDiagram
    participant E as Engineer
    participant G as Generator (code)
    participant T as Teacher LLM (optional)
    participant V as Validator
    participant R as Reviewer
    E->>G: define task spec and template families
    G->>G: create events with ground truth (seeded RNG)
    G->>T: render paraphrases (optional)
    T-->>G: variants
    G->>V: samples
    V->>V: schema check, oracle check, dedup
    V-->>E: rejects with reasons
    V->>R: sample 5 percent for manual review
    R-->>E: error rate and notes
    E->>E: fix generator, regenerate, bump dataset version
```

### 3.6 Dataset card (template)

```text
Dataset name / version: dtc-triage v1.0
Created: <date>  Generator commit: <hash>  RNG seed: <int>
Task: ECU diagnostic log -> JSON triage record
Sources: synthetic (programmatic), no real customer data
Splits: train N / val N / test_id N / test_ood N (group keys: event_id; OOD = held-out template families)
Label oracle: decode_status() in generator, unit-tested
Known gaps: no multi-DTC logs, no localized logs
Leakage audit: audit.py passed on <date> (hash of report)
Privacy review: no personal data, no customer-confidential content
License of data: internal / CC0 for synthetic
File hashes (sha256): train.jsonl ... val.jsonl ... test_id.jsonl ... test_ood.jsonl ...
```

### 3.7 Assessment
1. List five ways a synthetic dataset can mislead you into thinking the model is good.
2. Why must the chat template at training match inference? What breaks if it doesn't?
3. Design the PII/secret scrubbing steps for Jira ticket text (VINs, customer names, tokens).

---

## Module 4 — Train/validation/test datasets, evaluation design, and leakage

### 4.1 Fundamentals

| Split | Used for | Who may look at it |
|---|---|---|
| **Train** | Updating weights | Training loop |
| **Validation** | Hyperparameter choice, early stopping, prompt choices, checkpoint selection | You, repeatedly |
| **Test** | One final, unbiased estimate | You, **rarely** (budget it) |

**Why three, not two:** every time you pick something because it scored higher on a set, that set is partly "trained on". Validation absorbs your tuning choices; the test set must stay clean to give an honest number.

### 4.2 Data leakage taxonomy

| Type | Example | Detection |
|---|---|---|
| Exact duplicate | Same ticket in train and test | Hash of normalized text |
| Near duplicate | Same ticket with whitespace/ID changes | MinHash/LSH, embedding similarity |
| **Group leakage** | Same event rendered in several formats, split across train/test | Group key audit |
| **Template leakage** | Test inputs from the same template family as train; model learned the template | Hold out template families (OOD set) |
| Entity leakage | Same ECU/part number/DTC values in both | Key-overlap audit |
| **Temporal leakage** | Train on data from after the test period | Time-based split |
| Label leakage | Input contains the answer (e.g., the "category" field) | Feature review |
| Prompt leakage | Few-shot examples in the prompt come from the test set | Separate few-shot pool |
| **Benchmark contamination** | Public benchmark items appeared in the base model's pretraining | Use private/internal evals; treat public benchmarks as weak evidence |
| Synthetic-generator leakage | Same generator and seeds produce train and test | Different seeds + held-out families + group split |
| Adaptive overfitting | Repeatedly tuning against the test set | Test-use budget; fresh test set for final claim |
| Judge contamination | LLM judge sees the reference answer in a way that biases scoring, or judge = candidate model | Separate judge, blind rubric |

### 4.3 Split strategy flow

```mermaid
flowchart TD
    A["Do examples have a natural group?<br/>(same event, same ticket thread, same author,<br/>same document, same ECU)"] -->|yes| G["Split by GROUP key"]
    A -->|no| B{"Is time important in deployment?<br/>(data drifts)"}
    B -->|yes| T["Split by TIME<br/>train earlier, test later"]
    B -->|no| R["Stratified random split"]
    G --> C["Add an OOD test set:<br/>held-out template families,<br/>held-out ECUs/projects"]
    T --> C
    R --> C
    C --> D["Freeze test sets<br/>hash and store read-only"]
```

### 4.4 Designing an evaluation dataset — as an engineering spec

Write the eval spec **before** generating training data, like writing a test specification from requirements.

**Eval spec template**

```text
EVAL-SPEC-DTC-001  v1.0
Purpose: decide whether tuned model M_t replaces baseline M_b for DTC triage
Requirements traced:
  REQ-01  Output is valid JSON matching schema S         -> metric: valid_json_rate  threshold >= 0.99
  REQ-02  All fields correct                              -> metric: exact_match      threshold >= 0.95
  REQ-03  Status-byte flags decoded correctly             -> metric: flag_accuracy    threshold >= 0.99
  REQ-04  No regression on general instruction following  -> metric: IFEval-style subset  delta >= -2 pts
Coverage matrix (dimensions x levels):
  log style: A B C | D E (OOD)
  status byte: all 8 bits individually set, combinations, 0x00, 0xFF
  freeze-frame: present, partial, missing
  noise: clean, typos, truncated
Slices reported separately: each family, each noise level
Sample size: per slice >= 100 (see 4.5)
Labelling: programmatic oracle + 5 percent manual audit
Decoding: temperature 0 (greedy), max_new_tokens 160, fixed prompt template
Frozen test hash: sha256:...
Test-use budget: 3 evaluations total before a new test set is cut
Decision rule: replace if all thresholds met AND lower CI bound of exact_match >= baseline + 0.02
```

**Coverage matrix idea (borrow from test design):** list dimensions of variation, enumerate levels, and ensure each cell (or each pair — pairwise coverage) is represented. Include **negative cases** (inputs where the right answer is "unknown"/null/refuse).

**Difficulty tiers:** easy / typical / hard / adversarial. Report accuracy per tier; averages hide failures.

### 4.5 How big must the test set be? (statistics)

For an accuracy $p$ measured on $n$ independent items, the standard error is $\sqrt{p(1-p)/n}$ and an approximate 95% interval half-width is $1.96\sqrt{p(1-p)/n}$.

| n | Worst-case (p = 0.5) half-width |
|---|---|
| 100 | ≈ ±9.8 points |
| 400 | ≈ ±4.9 points |
| 1000 | ≈ ±3.1 points |

Consequences:

- A 2-point improvement is **not detectable** with 100 items.
- Comparing two models on the **same** items uses a **paired** test (McNemar or paired bootstrap), which is more powerful than comparing two independent intervals.
- Report slices with their own n; small slices have wide intervals.
- Use the Wilson interval for proportions near 0 or 1 (plain normal approximation misbehaves there).

### 4.6 Leakage audit script (Python)

```python
"""
audit.py — leakage audit for train / val / test splits.
Fails (exit 1) if any leakage check fails.
Concepts:
  * group leakage  : same group key (event_id) in two splits
  * key overlap    : same semantic key (ecu, dtc, status) in two splits
  * exact overlap  : identical normalized input text in two splits
  * near duplicates: character 5-gram Jaccard similarity above a threshold (MinHash, datasketch)
"""
import json, sys, re, itertools, hashlib
from pathlib import Path
from datasketch import MinHash, MinHashLSH   # pip install datasketch

def load(path):
    return [json.loads(l) for l in Path(path).read_text(encoding="utf-8").splitlines() if l.strip()]

def norm(text: str) -> str:
    # normalize so trivial changes (case, whitespace) do not hide duplicates
    return re.sub(r"\s+", " ", text.strip().lower())

def minhash(text: str, num_perm=128, n=5) -> MinHash:
    m = MinHash(num_perm=num_perm)
    t = norm(text)
    for i in range(max(1, len(t) - n + 1)):
        m.update(t[i:i + n].encode("utf-8"))
    return m

def main(splits: dict[str, str], sim_threshold: float = 0.9) -> int:
    data = {name: load(p) for name, p in splits.items()}
    failures = 0

    # 1) group leakage
    groups = {name: {r["event_id"] for r in rows} for name, rows in data.items()}
    for a, b in itertools.combinations(groups, 2):
        inter = groups[a] & groups[b]
        if inter:
            print(f"[FAIL] group overlap {a}/{b}: {len(inter)} event_ids"); failures += 1

    # 2) semantic key overlap — what makes two records "the same fault"
    def key(r):
        o = r["output"]; return (o["ecu"], o["dtc"], o["status_byte"])
    keys = {name: {key(r) for r in rows} for name, rows in data.items()}
    for a, b in itertools.combinations(keys, 2):
        inter = keys[a] & keys[b]
        if inter:
            print(f"[FAIL] key overlap {a}/{b}: {len(inter)} keys"); failures += 1

    # 3) exact normalized input overlap
    hashes = {name: {hashlib.sha256(norm(r["input"]).encode()).hexdigest() for r in rows}
              for name, rows in data.items()}
    for a, b in itertools.combinations(hashes, 2):
        inter = hashes[a] & hashes[b]
        if inter:
            print(f"[FAIL] exact input overlap {a}/{b}: {len(inter)}"); failures += 1

    # 4) near-duplicate across splits (index train, query others)
    lsh = MinHashLSH(threshold=sim_threshold, num_perm=128)
    for i, r in enumerate(data["train"]):
        lsh.insert(f"train-{i}", minhash(r["input"]))
    for name in data:
        if name == "train":
            continue
        hits = sum(1 for r in data[name] if lsh.query(minhash(r["input"])))
        if hits:
            print(f"[WARN] near-duplicates between train and {name}: {hits}")
            # Templated logs are inherently similar in characters; tune threshold
            # and inspect samples. Treat as failure only if semantic content matches.

    print("AUDIT", "FAILED" if failures else "PASSED")
    return 1 if failures else 0

if __name__ == "__main__":
    sys.exit(main({
        "train": "data/train.jsonl", "val": "data/val.jsonl",
        "test_id": "data/test_id.jsonl", "test_ood": "data/test_ood.jsonl"}))
```

### 4.7 Statistics helpers (Python)

```python
import math, random
from scipy.stats import binomtest   # pip install scipy

def wilson(k: int, n: int, z: float = 1.96):
    """Wilson score interval for a proportion. Better than normal approx near 0/1."""
    if n == 0: return (0.0, 1.0)
    p = k / n
    denom = 1 + z**2 / n
    center = (p + z**2 / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z**2 / (4 * n**2)) / denom
    return (center - half, center + half)

def paired_bootstrap(a: list[int], b: list[int], iters=10_000, seed=0):
    """
    a, b: per-item correctness (0/1) for model A and B on the SAME items, same order.
    Returns the mean difference (B - A) and a 95% bootstrap interval.
    Resampling ITEMS (not predictions) preserves the pairing.
    """
    rng = random.Random(seed); n = len(a)
    diffs = []
    for _ in range(iters):
        idx = [rng.randrange(n) for _ in range(n)]
        diffs.append(sum(b[i] - a[i] for i in idx) / n)
    diffs.sort()
    return sum(b[i] - a[i] for i in range(n)) / n, diffs[int(0.025 * iters)], diffs[int(0.975 * iters)]

def mcnemar_exact(a: list[int], b: list[int]):
    """
    Exact McNemar test: only DISCORDANT pairs carry information.
    n01 = A wrong, B right; n10 = A right, B wrong.
    Under H0 (no difference) n01 ~ Binomial(n01+n10, 0.5).
    """
    n01 = sum(1 for x, y in zip(a, b) if x == 0 and y == 1)
    n10 = sum(1 for x, y in zip(a, b) if x == 1 and y == 0)
    n = n01 + n10
    return (n01, n10, 1.0 if n == 0 else binomtest(n01, n, 0.5).pvalue)
```

### 4.8 Evaluation protocol rules (memorize)
1. Freeze the test set; store read-only; record its hash in every report.
2. Use validation for all decisions; touch test only for the final claim.
3. Keep a **test-use log** (date, model, who). Over budget → cut a new test set.
4. Evaluate base model, prompt-only baseline, and tuned model **with the same harness and decoding settings**.
5. Report intervals and slices, not a single number.
6. Keep a separate **few-shot pool** that never overlaps with eval.
7. Include a **general-capability check** to detect forgetting (M11).

### 4.9 Company application
Write `EVAL-SPEC` for each of your three candidates. For requirement-derived tasks (e.g., requirement → test case), split **by requirement document/ID**, not by individual sentence, otherwise sibling requirements leak style and content.

### 4.10 Assessment
1. A colleague splits 5,000 Jira comments randomly 80/10/10. Comments of the same ticket appear everywhere. What is wrong, and what is the fix?
2. You get 94% on a 120-item test. Is a competing model at 96% on the same items "better"? Show the calculation.
3. Why can't you tune your prompt on the test set "just a bit"?

---

## Module 5 — Supervised fine-tuning (SFT)

### 5.1 Fundamentals
**SFT** = continue training a pretrained model on (input → desired output) pairs with the same next-token objective used in pretraining, but computed only on the desired output tokens.

Pretraining gave the model language and world knowledge. SFT teaches a **behavior pattern**: given this kind of input, respond like this.

### 5.2 Technical internals

**Autoregressive objective.** For a token sequence $x_1,\dots,x_T$ the model factorizes
$$p_\theta(x_{1:T}) = \prod_{t=1}^{T} p_\theta(x_t \mid x_{<t}).$$
Training minimizes the negative log-likelihood (cross-entropy) over the **target tokens only**:
$$\mathcal{L}(\theta) = -\frac{1}{|\mathcal{T}|}\sum_{t \in \mathcal{T}} \log p_\theta(x_t \mid x_{<t}),$$
where $\mathcal{T}$ is the set of positions belonging to the assistant's answer. Prompt positions are **masked**: in PyTorch, labels at those positions are set to `-100`, which `CrossEntropyLoss` ignores.

**Why mask the prompt?** Otherwise the model also learns to predict system prompts and user text — wasted capacity, distorted behavior, and (with templated prompts) memorization of the template.

**Shift:** the logits at position $t$ predict token $t+1$. Hugging Face causal LMs shift labels internally when you pass `labels=`.

**Perplexity:** $\text{PPL} = \exp(\mathcal{L})$. Lower validation loss usually, but **not always**, means better task behavior — always confirm with task metrics (M11).

**Packing:** concatenating several short examples in one sequence to avoid padding waste. Needs attention masking that prevents cross-example attention (verify framework support), otherwise examples contaminate each other.

**Special tokens:** the assistant turn must end with the model's end-of-turn token, or generation will not stop at inference ("never-ending output" bug).

### 5.3 SFT data flow

```mermaid
flowchart LR
    J["messages JSONL"] --> T["tokenizer.apply_chat_template<br/>(system+user, add_generation_prompt=True)"]
    T --> P["prompt token ids"]
    J --> C["assistant text + end-of-turn token"]
    C --> CI["completion token ids"]
    P --> CAT["concatenate ids"]
    CI --> CAT
    CAT --> L["labels = -100 for prompt positions,<br/>token ids for completion positions"]
    CAT --> X["input_ids, attention_mask"]
    X --> M["model forward"]
    L --> LOSS["cross-entropy on non-masked positions"]
    M --> LOSS
    LOSS --> BP["backward, optimizer step"]
```

### 5.4 Pseudocode of the SFT loop (commented)

```python
# Educational pseudocode. The full runnable version is in Lab 1 (train_manual.py).

for epoch in range(num_epochs):
    for batch in dataloader:                    # batch: input_ids, attention_mask, labels
        logits = model(batch.input_ids, attention_mask=batch.attention_mask).logits
        # logits[:, t] predicts token at t+1, so align by shifting by one:
        shift_logits = logits[:, :-1, :]
        shift_labels = batch.labels[:, 1:]
        loss = cross_entropy(shift_logits.reshape(-1, V),
                             shift_labels.reshape(-1),
                             ignore_index=-100)   # prompt tokens contribute nothing
        (loss / grad_accum_steps).backward()      # accumulate gradients over micro-batches
        if step % grad_accum_steps == 0:
            clip_grad_norm_(trainable_params, 1.0)   # stability
            optimizer.step(); scheduler.step(); optimizer.zero_grad()
    validate()   # val loss + task metric; keep best checkpoint, stop on divergence
```

### 5.5 Hyperparameters (starting ranges; tune on validation)

| Hyperparameter | Typical starting point for LoRA/QLoRA SFT | Notes |
|---|---|---|
| Learning rate | 1e-4 to 2e-4 (LoRA); much lower (1e-5 to 2e-5) for full FT | Most sensitive knob. Too high → forgetting/collapse |
| Epochs | 1–3 | Small data → more epochs risk memorization; watch val loss |
| Effective batch size | 16–64 sequences | Via gradient accumulation |
| Warmup | 3–10% of steps | Stabilizes early training |
| Scheduler | Cosine or linear decay | |
| Max sequence length | Cover 99% of your examples | Truncated targets teach broken outputs |
| Weight decay | 0–0.1 | |
| Seed | Fixed and recorded | Reproducibility |

These are common community defaults, `VERIFY` against the current docs of your chosen framework and model; they are starting points, not guarantees.

### 5.6 What SFT does and does not do
- **Does:** shift output distribution toward demonstrated format/style/decision patterns; teach tool-call syntax; compress long prompts into behavior.
- **Does not reliably:** add new factual knowledge, add reasoning ability, make the model follow constraints absent from the data, or guarantee safety.
- **Side effects:** forgetting of capabilities not represented in the data; overconfidence; loss of refusal behavior if training data lacks it.

### 5.7 Related stages (outside this track's labs)
Preference optimization (DPO, RLHF-style methods), continued pretraining, and distillation are further adaptation stages. They are mentioned so you know the map; Track 6 labs stay on SFT, and an optional extension can add DPO (`VERIFY` current TRL support).

### 5.8 Assessment
1. Why is prompt masking needed? What changes if you forget it?
2. Your model never stops generating after fine-tuning. List three probable causes.
3. Training loss falls, validation loss rises after epoch 2. Interpret and act.
4. Why can a lower loss still correspond to worse JSON validity?

---

# PART B — Parameter-Efficient Fine-Tuning

## Module 6 — LoRA fundamentals and mathematics

### 6.1 Fundamentals: the problem LoRA solves
Full fine-tuning updates **every** weight. For a model with $N$ parameters trained with Adam in mixed precision you need roughly 16 bytes per parameter (see 6.6) — a 7B model needs on the order of **100+ GB** before activations. And you must store a full copy of the model per task.

**LoRA (Low-Rank Adaptation, Hu et al., 2021, arXiv:2106.09685)** freezes the pretrained weights and learns a **low-rank update** to selected weight matrices. Only the small update is trained and stored.

**Key hypothesis:** the weight change needed to adapt a pretrained model to a task has low *intrinsic rank* (related work: Aghajanyan et al., 2020, "intrinsic dimensionality", arXiv:2012.13255).

### 6.2 The mathematics

Let a pretrained linear layer be $h = W_0 x$ with $W_0 \in \mathbb{R}^{d_{out} \times d_{in}}$.

Full fine-tuning learns $\Delta W$ of the same shape. LoRA constrains it:
$$\Delta W = \frac{\alpha}{r}\, B A,\qquad B \in \mathbb{R}^{d_{out}\times r},\; A \in \mathbb{R}^{r \times d_{in}},\; r \ll \min(d_{in}, d_{out})$$

Forward pass:
$$h = W_0 x + \frac{\alpha}{r} B (A x)$$

Define the scale $s = \alpha / r$.

**Parameter counts per adapted matrix**

- Full: $d_{out}\, d_{in}$
- LoRA: $r\,(d_{in} + d_{out})$

Example $d_{in}=d_{out}=4096$, $r=16$: full $=16{,}777{,}216$; LoRA $=2\cdot 4096 \cdot 16 = 131{,}072$ → **0.78 %**.

**Whole-model example (Llama-2-7B-like shapes: 32 layers, $d=4096$, MLP width 11008; verify for your actual model)**

| Matrices per layer | Shape | LoRA params |
|---|---|---|
| q, k, v, o (4 matrices) | 4096×4096 | $4 \cdot r\cdot 8192 = 32768\,r$ |
| gate, up (2 matrices) | 4096→11008 | $2 \cdot r\cdot 15104 = 30208\,r$ |
| down | 11008→4096 | $r \cdot 15104 = 15104\,r$ |
| **Per layer** | | $78080\,r$ |
| **×32 layers** | | $2{,}498{,}560\,r$ |

With $r=16$: ≈ **40 M** trainable parameters ≈ **0.6 %** of ≈6.7 B. Models with grouped-query attention, different widths or different MLP structure give different numbers; compute from the model's `config.json`.

**Initialization.** $A \sim$ small random (PEFT default is Kaiming-uniform), $B = 0$. Therefore $\Delta W = 0$ at step 0: the adapted model **starts exactly equal to the base model**. Training begins from a known-good point.

**Gradients.** With $g = \partial \mathcal{L}/\partial h$:
$$\frac{\partial \mathcal{L}}{\partial B} = s\, g\,(A x)^\top,\qquad \frac{\partial \mathcal{L}}{\partial A} = s\, B^\top g\, x^\top$$
At step 0, $B=0$ so $\partial\mathcal{L}/\partial A = 0$; $B$ moves first, then $A$ receives gradient. No gradient is computed for $W_0$ (frozen) — this saves memory for weight gradients and optimizer states.

**Rank intuition.** $\operatorname{rank}(BA) \le r$. The update lives in an $r$-dimensional subspace per layer: $A$ projects the input down to $r$ features, $B$ projects back up.

**Scaling $\alpha/r$.** Keeps the magnitude of the update comparable when you change $r$ (with the standard scaling). Common conventions: $\alpha = r$ or $\alpha = 2r$. Rank-stabilized LoRA (rsLoRA, arXiv:2312.03732) argues for $\alpha/\sqrt{r}$ at larger ranks `VERIFY`.

**Merging.** After training: $W = W_0 + s\,BA$. The merged model has **zero inference overhead** and no adapter dependency. Alternatively keep adapters separate to swap per task.

### 6.3 LoRA data-flow diagram

```mermaid
flowchart LR
    X["x (input activations)"] --> W0["W0 (frozen)"]
    X --> A["A  (r x d_in, trainable)"]
    A --> B["B  (d_out x r, trainable, init 0)"]
    B --> S["scale s = alpha / r"]
    W0 --> ADD(("+"))
    S --> ADD
    ADD --> H["h = W0 x + s B A x"]
```

### 6.4 From-scratch LoRA layer (PyTorch, commented)

```python
import math, torch, torch.nn as nn

class LoRALinear(nn.Module):
    """
    Wraps a frozen nn.Linear and adds a trainable low-rank update.
    Educational version of what the PEFT library does for you.
    """
    def __init__(self, base: nn.Linear, r: int = 8, alpha: int = 16, dropout: float = 0.0):
        super().__init__()
        self.base = base
        for p in self.base.parameters():
            p.requires_grad = False                  # freeze W0 (and bias)
        self.r, self.scale = r, alpha / r            # s = alpha / r
        d_in, d_out = base.in_features, base.out_features
        # A: (r, d_in) random init; B: (d_out, r) zero init => delta W = 0 at start
        self.A = nn.Parameter(torch.empty(r, d_in))
        self.B = nn.Parameter(torch.zeros(d_out, r))
        nn.init.kaiming_uniform_(self.A, a=math.sqrt(5))  # same default family as PEFT
        self.drop = nn.Dropout(dropout)

    def forward(self, x):
        # frozen path + low-rank path; (x @ A^T) projects down to r dims, (@ B^T) projects up
        return self.base(x) + self.scale * (self.drop(x) @ self.A.T @ self.B.T)

    @torch.no_grad()
    def merge(self):
        """Fold the update into W0 for inference (no overhead). Irreversible here."""
        self.base.weight += self.scale * (self.B @ self.A)
        return self.base

# Sanity checks you should run:
#  1. output == base(x) right after construction (because B == 0)
#  2. only A and B have requires_grad=True
#  3. after training, merge() output ≈ unmerged output (within floating-point tolerance)
```

### 6.5 Which matrices to adapt?
- The original paper adapted attention projections (mainly $W_q$, $W_v$).
- QLoRA experiments reported that adapting **all linear layers** in the transformer blocks mattered much more for matching full fine-tuning quality than increasing the rank (arXiv:2305.14314, `VERIFY` exact claim in the paper).
- In PEFT: `target_modules="all-linear"` selects all linear layers except the output head (`VERIFY` in current PEFT docs).

### 6.6 Memory accounting (training)

Per parameter, mixed-precision full fine-tuning with Adam:

| Item | Bytes/param |
|---|---|
| Weights (bf16/fp16) | 2 |
| Gradients (bf16/fp16) | 2 |
| FP32 master weights | 4 |
| Adam first moment (fp32) | 4 |
| Adam second moment (fp32) | 4 |
| **Total** | **16** |

(ZeRO paper accounting, arXiv:1910.02054. Exact needs vary by framework and precision recipe.)

7 B parameters × 16 B ≈ **112 GB** *before* activations, KV buffers, fragmentation.

**LoRA** (frozen base in bf16): base weights 2 B/param (≈14 GB for 7 B) + adapter params with grads + Adam states (adapter is ~0.6% of params: tiny) + activations.

**Activations** depend on batch size, sequence length, layers, and whether **gradient checkpointing** is used (recompute activations in backward to save memory at ~20–35% extra compute; `VERIFY` typical overhead for your setup).

### 6.7 Limits of LoRA (be honest)
- It can underperform full fine-tuning when the target task needs large changes (e.g., learning substantial new skills via continued pretraining on code/math); it also tends to **forget less** (Biderman et al., "LoRA Learns Less and Forgets Less", arXiv:2405.09673, `VERIFY`).
- Hyperparameters (rank, alpha, learning rate, target modules) interact; no universal best.
- A LoRA adapter is **tied to the exact base model weights**. Upgrade the base → retrain/re-evaluate.
- It does not remove the data-governance issue: training data still influences outputs.

### 6.8 Company application
- **One base, many adapters:** a single served base model plus small per-task adapters (log triage, ticket routing, requirement style) is cheap to store and version. Serving engines can load multiple adapters (`VERIFY` vLLM/others' LoRA support and limits in current docs; relevant to Tracks 7 and 9).

### 6.9 Trade-offs
| Choice | Pros | Cons |
|---|---|---|
| Higher rank | More capacity | More memory, more overfitting on small data, diminishing returns |
| More target modules | Better quality per reported results | More parameters and memory |
| Keep adapter unmerged | Swap tasks, small files | Slight runtime overhead and engine-specific support |
| Merge | Simple deployment | One model per task; merging into a quantized base needs care (M7) |

### 6.10 Assessment
1. Compute LoRA parameters for $d_{in}=5120$, $d_{out}=13824$, $r=32$. Compare to full.
2. Why initialize $B$ to zero and not $A$?
3. Show that merging gives the same output as the two-path forward (algebra).
4. A colleague sets $r=256$ "for more power" on 500 examples. Comment.

---

## Module 7 — QLoRA and quantization considerations

### 7.1 Fundamentals
LoRA trains few parameters but still needs the **base weights in memory** in 16-bit (≈14 GB for 7 B). **QLoRA** (Dettmers et al., 2023, arXiv:2305.14314) stores the **frozen base in 4-bit** and trains LoRA adapters in higher precision on top, letting large models be fine-tuned on a single GPU.

**Quantization recap (your embedded intuition):** represent values by few discrete levels plus a scale. Error is the distance to the nearest level.

### 7.2 Technical internals: the four QLoRA ingredients

**1. Block-wise quantization.** Split a weight tensor into blocks of $b$ values (the paper uses $b=64$). For each block compute scale $c = \max_i |w_i|$ (absmax), normalize $w_i/c \in [-1,1]$, and store the index of the nearest quantization level:
$$q_i = \arg\min_j \left| \frac{w_i}{c} - \ell_j \right|,\qquad \hat w_i = c\cdot \ell_{q_i}$$
Blocks limit the damage a single outlier does to the scale of all weights.

**2. NF4 (4-bit NormalFloat).** Pretrained weights are approximately zero-centered and normally distributed. NF4 chooses the 16 levels $\ell_j$ as **quantiles of a normal distribution** (normalized to $[-1,1]$, with an exact zero), so each level is used about equally often — information-theoretically optimal for normally distributed data. Uniform 4-bit levels waste codes in the tails.

**3. Double quantization.** The per-block scales $c$ (fp32) cost $32/64 = 0.5$ bit/parameter. Quantize the scales themselves to 8-bit in blocks of 256: cost ≈ $8/64 + 32/(64\cdot256) \approx 0.127$ bit/parameter. Total ≈ $4 + 0.127 \approx 4.13$ bits/parameter.

**4. Paged optimizers.** Use unified memory to page optimizer states between GPU and CPU to survive memory spikes (long sequences). It prevents out-of-memory crashes at some speed cost.

**Computation.** Weights stay in NF4 in memory. During the forward pass each layer's weight is **dequantized on the fly to bf16**, multiplied, and discarded; the LoRA path runs in bf16:
$$h = \underbrace{x\,\operatorname{dequant}(W_{NF4})^\top}_{\text{bf16 matmul}} + \frac{\alpha}{r} B(Ax)$$
Gradients flow *through* the dequantized weights to earlier layers but **no gradient is computed or stored for the 4-bit weights**.

```mermaid
sequenceDiagram
    participant GPU as GPU memory
    participant K as Matmul kernel
    participant L as LoRA path (bf16)
    Note over GPU: Weights stored as NF4 + 8-bit scales
    GPU->>K: layer weights (NF4 blocks)
    K->>K: dequantize block -> bf16 (temporary)
    K->>K: y_base = x @ W_bf16^T
    K-->>GPU: discard temporary bf16 weights
    L->>L: y_lora = s * B(Ax)
    K->>L: y = y_base + y_lora
    Note over L: backward: grads for A and B only;<br/>input gradients flow through dequantized W
```

### 7.3 Memory budget worked example (7B-class model; assumptions stated)

Assumptions: ≈6.7 B parameters; LoRA ≈40 M params (r=16, all linear); adapter parameters and Adam states in fp32; sequence length and batch given below.

| Component | Full FT (mixed prec.) | LoRA (bf16 base) | QLoRA (NF4 base) |
|---|---|---|---|
| Base weights | 2 B/param ≈ 13.4 GB (+ master 4 B/param) | ≈ 13.4 GB | ≈ 6.7e9 × 4.13/8 ≈ **3.5 GB** |
| Gradients | 2 B/param ≈ 13.4 GB | adapter only: 40 M × 4 B ≈ 0.16 GB | same |
| Optimizer | 8 B/param ≈ 53.6 GB | 40 M × 8 B ≈ 0.32 GB | same |
| Master weights | 4 B/param ≈ 26.8 GB | adapter (if separate) small | same |
| **Subtotal (static)** | **≈ 107 GB** | **≈ 14 GB** | **≈ 4 GB** |
| Activations | grows with batch × seq × layers | same | same, reduce with gradient checkpointing |
| Overhead | CUDA context, fragmentation, temporary dequant buffers | | |

**So:** the static part of QLoRA fits a 7B model comfortably in a few GB; **activations and sequence length** then decide whether a 12/16/24 GB GPU is enough. Verify empirically with `torch.cuda.max_memory_allocated()` — see the estimator in M10.

### 7.4 Toy NF4 vs uniform 4-bit experiment (run it; it builds intuition)

```python
import numpy as np
from scipy.stats import norm

rng = np.random.default_rng(0)
w = rng.normal(0, 0.02, size=64 * 4096)       # fake "weights": ~N(0, 0.02^2)
BLOCK = 64

def make_levels_nf_like(k=16):
    # Toy NormalFloat-like levels: quantiles of N(0,1), normalized to [-1, 1].
    # (The real NF4 table has an asymmetric construction with an exact zero; see the paper.)
    probs = (np.arange(k) + 0.5) / k
    lv = norm.ppf(probs)
    return lv / np.abs(lv).max()

def make_levels_uniform(k=16):
    return np.linspace(-1, 1, k)

def blockwise_quant_error(w, levels, block=BLOCK):
    w = w.reshape(-1, block)
    c = np.abs(w).max(axis=1, keepdims=True)          # per-block absmax scale
    x = w / c                                          # normalize into [-1, 1]
    idx = np.abs(x[..., None] - levels).argmin(-1)     # nearest level index (the 4-bit code)
    w_hat = c * levels[idx]                            # dequantize
    return float(np.mean((w - w_hat) ** 2))            # mean squared error

print("uniform 4-bit MSE :", blockwise_quant_error(w, make_levels_uniform()))
print("NF-like 4-bit MSE :", blockwise_quant_error(w, make_levels_nf_like()))
# Expectation: the quantile-based levels give lower error on normal-like weights.
# Exercise: vary BLOCK (16, 64, 256, 4096) and inject a few outliers; observe scale damage.
```

### 7.5 Quantization-aware considerations (QLoRA is not QAT)

| Concept | What it is | Where used |
|---|---|---|
| **PTQ** (post-training quantization) | Quantize a finished model; no training | GGUF, GPTQ, AWQ, bitsandbytes load |
| **QLoRA** | PTQ'd frozen 4-bit base + trained 16-bit adapter | Fine-tuning on small GPUs |
| **QAT** (quantization-aware training) | Simulate quantization during training (straight-through estimator) so weights adapt to quantization | Specialized; check current tooling `VERIFY` (e.g., torchao, QA-LoRA, LoftQ) |

**Deployment paths after QLoRA** (each needs re-evaluation — never assume equivalence):

```mermaid
flowchart TD
    A["Trained QLoRA adapter<br/>(trained against NF4 base)"] --> P1["Path 1: serve NF4 base + adapter<br/>(bitsandbytes runtime)"]
    A --> P2["Path 2: merge adapter into the<br/>ORIGINAL bf16 base weights"]
    A --> P3["Path 3: keep bf16 base + adapter<br/>in a serving engine with LoRA support"]
    P2 --> Q["Optionally re-quantize merged model<br/>(GPTQ / AWQ / GGUF)"]
    P1 --> E["EVAL on the exact deployed artifact"]
    P3 --> E
    Q --> E
```

Key points:

- The adapter learned to compensate **NF4 base errors**. Merging into the bf16 base and serving in bf16 changes the numerical situation slightly; merging then re-quantizing changes it again. Always re-run the evaluation suite on the **exact artifact you deploy**.
- Do not merge into dequantized NF4 weights and call it equivalent without testing. The commonly recommended route is merging into the original 16-bit weights (`VERIFY` PEFT docs).

### 7.6 Trade-offs
| | LoRA (bf16 base) | QLoRA |
|---|---|---|
| VRAM | Higher | Much lower |
| Speed | Faster | Slower (dequantization overhead) |
| Quality | Reference | Reported close to 16-bit LoRA; confirm on your task |
| Deployment simplicity | Simple | Extra quantization/merge decisions |
| When to prefer | Enough VRAM | Large base model or small GPU |

### 7.7 Assessment
1. Why block-wise scales? What happens with one huge outlier in a 4096-element block?
2. Explain why double quantization saves memory and by how much per parameter.
3. Compute the static memory for a 13 B model under LoRA vs QLoRA, assumptions listed.
4. Why is "merge adapter, quantize, ship" not safe without re-evaluation?
5. Is QLoRA quantization-aware training? Justify.

---

## Module 8 — PEFT and parameter-efficient fine-tuning

### 8.1 Fundamentals
**PEFT** = family of methods that adapt a model by training a small number of extra or selected parameters while keeping the base frozen. LoRA is the dominant member.

### 8.2 Method map

```mermaid
flowchart TD
    PEFT["PEFT methods"] --> ADD["Additive: new small modules"]
    PEFT --> SEL["Selective: train a subset of existing params"]
    PEFT --> REP["Reparameterization: low-rank updates"]
    PEFT --> SOFT["Soft prompts: learned input vectors"]
    ADD --> AD["Bottleneck adapters<br/>(Houlsby 2019, arXiv:1902.00751)"]
    ADD --> IA3["IA3: learned scaling vectors<br/>(arXiv:2205.05638)"]
    SEL --> BF["BitFit: biases only"]
    REP --> LORA["LoRA / QLoRA"]
    REP --> DORA["DoRA: magnitude + direction<br/>(arXiv:2402.09353)"]
    SOFT --> PT["Prompt tuning<br/>(arXiv:2104.08691)"]
    SOFT --> PF["Prefix tuning<br/>(arXiv:2101.00190)"]
```

### 8.3 Comparison (qualitative; verify with experiments)

| Method | Trainable params | Inference overhead | Quality tendency | When to consider |
|---|---|---|---|---|
| LoRA | ~0.1–1% | None if merged | Strong default | Almost always first |
| QLoRA | Same as LoRA | Dequant overhead | Near LoRA (reported) | Limited VRAM |
| DoRA | LoRA + magnitude vector | Slight | Reported improvements in some settings `VERIFY` | If LoRA plateaus |
| IA3 | Very few | Small | Lower capacity | Tiny budgets, many tasks |
| Bottleneck adapters | ~1–4% | Extra layers always | Good | Legacy/multitask research |
| Prompt/prefix tuning | Tiny | Longer effective context | Weaker on smaller models, improves with scale | Research, very small footprint |

### 8.4 PEFT in practice (concepts)
- **Adapter = small file** (tens to hundreds of MB depending on rank/targets) plus a config naming the base model.
- **Multi-adapter serving:** many adapters on one base; route by request. Useful for per-team/per-task behaviors (Layer 4 + Layer 2 routing).
- **Adapter composition/merging:** possible but unreliable; evaluate any composite.
- **Versioning:** adapter version + base model hash + dataset version + training config hash = one reproducible release unit.

### 8.5 Company application
Start with **LoRA/QLoRA**. Only evaluate alternatives if you hit a specific problem (capacity, memory, serving constraint). Avoid method-collecting.

### 8.6 Assessment
1. A team wants 20 task-specific behaviors on one served base. Which PEFT approach and why? What are serving implications?
2. What exactly is stored in an adapter file, and why can it not be used with a different base model?

---

## Module 9 — Frameworks and toolchains

### 9.1 Principle
Frameworks abstract mechanics. They do **not** abstract: data quality, evaluation design, leakage, licensing, hyperparameter judgment, or deployment validation. Understand M5–M7 first; then use the tools.

### 9.2 Library map (`VERIFY` current versions and APIs; they change often)

| Library | Role | Notes |
|---|---|---|
| **PyTorch** | Tensor/autograd engine | Install the CUDA build matching your driver (pytorch.org selector) |
| **transformers** (Hugging Face) | Model/tokenizer loading, generation, Trainer | Some arguments get renamed across versions (e.g., `torch_dtype` → `dtype` in newer releases; `VERIFY`) |
| **datasets** | Data loading/mapping | |
| **accelerate** | Device placement, mixed precision, distributed launch | |
| **peft** | LoRA/QLoRA/DoRA/IA3 etc. | `LoraConfig`, `get_peft_model`, `PeftModel.from_pretrained` |
| **trl** | SFT/DPO trainers | `SFTTrainer`, `SFTConfig`; arguments changed across versions |
| **bitsandbytes** | 4/8-bit quantization, paged optimizers | Platform support varies (Linux/WSL2 safest; `VERIFY` Windows status) |
| **scikit-learn, scipy, numpy, pandas** | Metrics, statistics | |
| **datasketch** | MinHash near-duplicate detection | |
| **jsonschema** | Output schema validation | |
| **lm-evaluation-harness** (EleutherAI) | Standard benchmark runner | For forgetting checks |
| **lighteval** (Hugging Face) | Alternative evaluation framework | Optional |
| **vLLM** | Serving, including LoRA adapters | Tracks 2, 7, 9; `VERIFY` adapter support |
| **Ollama / llama.cpp (GGUF)** | Local inference | `VERIFY` adapter workflows |
| **Unsloth, Axolotl, LLaMA-Factory, torchtune** | Higher-level fine-tuning toolchains | Faster setup, less transparency; learn the manual path first |
| **DeepSpeed / FSDP** | Multi-GPU memory sharding | Track 9 and beyond single-GPU labs |
| **MLflow / Weights & Biases** | Experiment tracking | Track 7 alignment; choose a self-hosted option if data policy requires |
| **promptfoo / DeepEval / Ragas** | Eval frameworks | Ragas mainly for RAG (Track 5) |

### 9.3 Environment setup (Linux or WSL2 recommended; commands are templates)

```bash
# 1) Create an isolated environment
python -m venv .venv && source .venv/bin/activate

# 2) Install PyTorch from the official selector for your CUDA version:
#    https://pytorch.org/get-started/locally/   (do not guess the CUDA tag)

# 3) Core libraries
pip install transformers datasets accelerate peft trl bitsandbytes
pip install numpy pandas scipy scikit-learn datasketch jsonschema

# 4) Optional
pip install lm-eval            # lm-evaluation-harness
pip install vllm               # Linux + supported NVIDIA GPU; see vLLM docs

# 5) Pin exact versions once everything works (reproducibility!)
pip freeze > requirements.lock.txt

# 6) Sanity checks
python -c "import torch; print(torch.__version__, torch.cuda.is_available(), torch.cuda.get_device_name(0))"
python -m bitsandbytes          # prints bitsandbytes diagnostics
```

### 9.4 Choosing the lab model (criteria, not a pick-by-name)

| Criterion | Why |
|---|---|
| Size 0.5–3 B parameters | Fits free/small GPUs; fast iterations |
| **Permissive license for your intended use** | Check the *specific size's* model card; license can differ between sizes of one family |
| Instruction-tuned variant with chat template | Simplifies SFT |
| Active community support in PEFT/TRL | Fewer surprises |
| Not already excellent at the task | Otherwise there is nothing to learn |

Candidates to evaluate (**verify availability, license and size-specific terms; newer small models may exist**): small instruct models from the Qwen, Llama, Gemma, Phi, SmolLM and Mistral families. Example of why licensing must be checked per size: within one family, some sizes have been released under permissive licenses and others under different terms.

### 9.5 What frameworks hide (know this)
| Hidden detail | Consequence if you ignore it |
|---|---|
| Chat-template application | Train/serve mismatch, bad outputs |
| Loss masking choice | Training on prompts, wasted capacity |
| Padding side and pad token | Wrong generation in batched eval (use left padding for decoder-only generation) |
| Default hyperparameters | Silent poor results |
| Which modules LoRA targets | Different capacity than expected |
| Dtype handling (fp32 LoRA params with bf16 base) | Memory/speed surprises |
| Checkpoint saving (adapter only vs full) | Cannot reproduce or deploy |

### 9.6 Assessment
1. Install the stack and print library versions and GPU info.
2. Explain why the lab model's license must be checked per size.
3. Name three things the framework did for you that you must still verify.

---

## Module 10 — Fine-tuning workflows and GPU requirements

### 10.1 End-to-end workflow

```mermaid
flowchart TD
    REQ["1. Requirements and success metrics"] --> BASE["2. Baselines<br/>(prompt-only, few-shot, hosted model)"]
    BASE --> DEC{"3. Gap justifies<br/>fine-tuning? (M2 checklist)"}
    DEC -- no --> STOP["Improve prompt, RAG, or requirements"]
    DEC -- yes --> DATA["4. Data pipeline (M3)"]
    DATA --> SPLIT["5. Splits + leakage audit (M4)"]
    SPLIT --> TRAIN["6. Train (LoRA/QLoRA)<br/>track runs, seeds, configs"]
    TRAIN --> VALEVAL["7. Validate on val set<br/>pick checkpoint"]
    VALEVAL --> ITER{"Good enough?"}
    ITER -- no --> DIAG["Diagnose: data issues first,<br/>then hyperparameters"]
    DIAG --> DATA
    ITER -- yes --> TESTEVAL["8. Final test evaluation (budgeted)<br/>+ general-capability check"]
    TESTEVAL --> REG["9. Regression gate (M14)"]
    REG --> DEP["10. Deployment decision (M15)"]
    DEP --> MON["11. Monitor in production<br/>(Track 7)"]
    MON -->|"drift or new requirement"| REQ
```

**Rule of thumb:** when results are poor, **inspect the data and the outputs first**. Most fine-tuning failures are data failures, not hyperparameter failures.

### 10.2 GPU requirements — how to estimate (formulas, assumptions explicit)

**Static memory (bytes):**

- Base weights: $N \cdot b_w$ where $b_w$ = 2 (bf16), ≈0.52 (NF4 + double-quant; $4.13/8$).
- Adapter (LoRA parameters $N_{lora}$): fp32 weights 4 + fp32 gradients 4 + Adam states 8 = **16 bytes per adapter parameter** (conservative).
- Optimizer for full fine-tuning: see 6.6.

**Activation memory** (qualitative): grows ≈ linearly with batch size × sequence length × layers × hidden size. Reduce via smaller micro-batch (compensate with gradient accumulation), gradient checkpointing, shorter sequences, FlashAttention-class kernels (`VERIFY` support in your stack).

**Compute / time estimate**

- Dense transformer training FLOPs ≈ $6\,N\,D$ for full fine-tuning ($N$ params, $D$ tokens).
- With a frozen base, weight-gradient work for the base disappears: forward ≈ $2ND$, backward through activations ≈ $2ND$ → roughly **$4ND$** (approximation; adapters and checkpointing add some).
- Time ≈ FLOPs / (peak FLOP/s × MFU), where MFU (model FLOPs utilization) for small-batch fine-tuning is often low (assume 20–40%; this is an **assumption**, measure yours).

Worked formula-only example (fill your own numbers): $N=7\times10^9$, $D=2\times10^6$ tokens (e.g., 3,000 examples × 650 tokens × 1 epoch), LoRA ≈ $4ND = 5.6\times10^{16}$ FLOPs. At an *assumed* sustained 40 TFLOP/s achieved → $1.4\times10^{3}$ s ≈ 23 min. Change the assumption → change the answer. Measure tokens/second on a short run and extrapolate.

### 10.3 VRAM estimator (Python, commented)

```python
"""
vram_estimate.py — rough STATIC memory estimator. Activations are NOT included
(they depend on batch, sequence length, and checkpointing) — measure them.
Use it to choose between full FT / LoRA / QLoRA before renting or buying a GPU.
"""

def estimate_gb(n_params_b: float, mode: str, lora_params_m: float = 40.0) -> dict:
    N = n_params_b * 1e9
    L = lora_params_m * 1e6
    GB = 1024**3
    if mode == "full":
        # weights bf16 (2) + grads (2) + fp32 master (4) + Adam m,v (8) = 16 bytes/param
        parts = {"weights+grads+opt": 16 * N}
    elif mode == "lora":
        # frozen bf16 base (2 B/param) + adapter fp32 weights(4)+grads(4)+Adam(8)
        parts = {"base_bf16": 2 * N, "adapter+grads+opt": 16 * L}
    elif mode == "qlora":
        # NF4 with double quant ~ 4.13 bits/param; adapter as above
        parts = {"base_nf4": N * 4.13 / 8, "adapter+grads+opt": 16 * L}
    else:
        raise ValueError(mode)
    parts = {k: v / GB for k, v in parts.items()}
    parts["TOTAL_static_GB"] = sum(parts.values())
    return parts

if __name__ == "__main__":
    for size in (1.5, 7.0, 13.0, 32.0):
        for mode in ("full", "lora", "qlora"):
            r = estimate_gb(size, mode, lora_params_m=size * 6.0)   # ~0.6% rule of thumb
            print(f"{size:>5.1f}B {mode:>5}: {r['TOTAL_static_GB']:.1f} GB static")
# Then add activations. Measure with torch.cuda.max_memory_allocated() during a real step.
```

### 10.4 Practical GPU guidance (qualitative; verify against current hardware specs and your own measurements)
- **VRAM size is usually the first constraint**; bandwidth and tensor-core generation affect speed.
- bf16 needs hardware support (recent NVIDIA architectures); otherwise fp16 with loss scaling (`VERIFY` your GPU).
- Start with a **small model (0.5–3 B)** on a single consumer or cloud GPU to validate the pipeline cheaply. Scale up only after the pipeline and evals work.
- For own hardware planning (multi-GPU, interconnect, cluster), defer to **Track 9**.
- Cloud rental for experiments is legitimate **only if** the data may leave the organisation; with synthetic data it can (decide formally).

### 10.5 Experiment tracking and reproducibility
Record for every run: base model id **and revision hash**, dataset version/hash, code commit, library versions, hyperparameters, seed, hardware, wall-clock, tokens/second, peak memory, val metrics, artifact hash. Use a simple JSON file per run if you do not have MLflow yet.

### 10.6 Assessment
1. Estimate static memory for QLoRA on a 13 B model. List assumptions. Would a 16 GB GPU fit? What else decides?
2. Estimate the time for a 3,000-example run; state MFU assumption; how would you replace the assumption with a measurement?
3. Your loss is NaN after 20 steps. List the first five things you check.

---

# PART C — Evaluation and Decision-Making

## Module 11 — Model evaluation and benchmarking

### 11.1 Fundamentals
**Evaluation answers one question: should we trust this model for this task, and is version B better than version A?** Without it, fine-tuning is guessing.

### 11.2 Metric taxonomy

| Family | Examples | Good for | Weakness |
|---|---|---|---|
| **Exact / programmatic** | exact match, schema validity, field-level accuracy, unit tests on generated code, constraint checks | Structured outputs, classification, extraction | Needs an oracle |
| **Classification metrics** | accuracy, precision/recall/F1, confusion matrix | Routing, triage | Needs class balance awareness |
| **Reference-based text** | BLEU, ROUGE, BERTScore | Rough similarity | Poor correlate of quality for free-form generation |
| **Execution-based** | Does generated code compile/pass tests? Does the tool call execute? | Code, tool-calls | Needs sandbox (Track 7 security) |
| **LLM-as-judge** | Rubric scores, pairwise preference | Open-ended quality at scale | Biases (M12) |
| **Human** | Ratings, pairwise preference, error annotation | Gold standard for subjective quality | Cost, inconsistency (M13) |
| **Operational** | latency, tokens/s, cost per request, memory | Deployment | Hardware dependent |
| **Safety/behavioral** | refusal correctness, prompt-injection resilience, PII leakage | Governance | Needs red-team sets |
| **General capability (forgetting)** | small standard benchmark subset, instruction-following checks | Detect regressions outside the task | Public benchmarks may be contaminated in the base model |

### 11.3 Principles
1. **Metric hierarchy:** primary metric (decision), secondary metrics (diagnosis), guardrail metrics (must not regress).
2. **Slice everything** (by input type, difficulty, template family, language, length).
3. **Use deterministic decoding** (greedy / temperature 0) for comparisons; if sampling matters in deployment, evaluate multiple samples and report variance.
4. **Same harness for all candidates:** identical prompt template, decoding settings, stop tokens, max tokens, tokenizer.
5. **Error analysis beats a single number:** read 50 failures; categorize them; the categories drive the next iteration.
6. **Public benchmarks are sanity checks**, not proof for your task, and may be contaminated.
7. **Evaluate the deployed artifact** (merged? quantized? served by vLLM?), not the research checkpoint.

### 11.4 Evaluation architecture

```mermaid
flowchart LR
    subgraph Inputs
        DS["Frozen eval dataset<br/>(versioned, hashed)"]
        CFG["Eval config<br/>(prompt template, decoding, metrics)"]
    end
    subgraph Candidates
        M0["Base + prompt"]
        M1["Base + few-shot + RAG"]
        M2["Tuned adapter"]
        M3["Hosted reference model"]
    end
    DS --> RUN["Eval runner"]
    CFG --> RUN
    M0 --> RUN
    M1 --> RUN
    M2 --> RUN
    M3 --> RUN
    RUN --> RAW["Raw outputs + per-item results<br/>(stored)"]
    RAW --> MET["Metrics: programmatic, judge, human"]
    MET --> STAT["Statistics: CIs, paired tests, slices"]
    STAT --> REP["Report + decision input"]
```

### 11.5 The general-capability (forgetting) check
After tuning, run a **small, fixed** suite unrelated to the task (instruction following, short QA, reasoning, safety refusals) on both base and tuned models. Define an acceptable drop **before** looking at results (e.g., ≤ 2 points). Use `lm-evaluation-harness` for standard tasks (`VERIFY` task names and CLI in current docs) and your own small internal set for company-relevant behaviors.

### 11.6 Company application
- Every candidate use case gets: a primary metric, 2–3 secondary metrics, guardrails, slices, an OOD split, and a threshold in `EVAL-SPEC`.
- For RAG-related tasks, retrieval and answer quality are evaluated **separately** (Track 5).

### 11.7 Assessment
1. Choose primary/secondary/guardrail metrics for "requirement → test-case generation".
2. Why can ROUGE be high while a generated test case is useless?
3. What differs when evaluating a merged+quantized deployed model vs the training checkpoint?

---

## Module 12 — LLM-as-a-Judge

### 12.1 Fundamentals
Use a strong LLM to score or compare outputs when no programmatic oracle exists. It scales human judgment but **is itself a model with biases** and must be validated like any instrument. Reference: Zheng et al., "Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena" (arXiv:2306.05685, `VERIFY`).

### 12.2 Judging modes

| Mode | Prompt shape | Pros | Cons |
|---|---|---|---|
| Single-answer scoring | "Rate 1–5 per rubric" | Simple, parallel | Score drift, compressed scale |
| **Pairwise comparison** | "Which of A or B is better?" | More reliable relative signal | Position bias; O(n²) for many models |
| Reference-guided | Judge sees a gold answer | Tighter | Reference may bias; leakage risk if reference is in training data |
| Checklist/rubric | Binary checks per criterion | Transparent, debuggable | Needs good rubric design |

### 12.3 Known biases and mitigations

| Bias | Description | Mitigation |
|---|---|---|
| **Position bias** | Prefers the first (or second) answer | Judge both orders; count only consistent verdicts, treat inconsistent as ties |
| **Verbosity bias** | Prefers longer answers | Control length; rubric says length is irrelevant; length-adjusted analysis |
| **Self-preference** | Prefers outputs resembling its own | Judge ≠ candidate family; use multiple judges |
| **Style over substance** | Rewards fluent but wrong answers | Rubric with correctness checks; reference-guided |
| **Format sensitivity** | Prompt wording changes scores | Fixed, versioned judge prompt; test stability |
| **Calibration drift** | Different scoring over time or model versions | Pin judge model version; re-calibrate on human-labeled anchors |
| **Leakage** | Judge sees information a real user wouldn't | Blind the judge to model identity |

### 12.4 Pairwise judge protocol (sequence)

```mermaid
sequenceDiagram
    participant R as Eval runner
    participant J as Judge LLM (pinned version)
    participant S as Store
    R->>J: prompt(rubric, question, answer A=model1, answer B=model2)
    J-->>R: verdict1 + short reason
    R->>J: prompt(rubric, question, answer A=model2, answer B=model1)  # swapped order
    J-->>R: verdict2 + short reason
    R->>R: consistent? -> win/loss ; inconsistent -> tie
    R->>S: store both verdicts, reasons, judge version, prompt hash
    Note over R,S: Later: compare judge verdicts to human labels<br/>on a calibration subset (Cohen's kappa)
```

### 12.5 Judge prompt skeleton and aggregation (Python)

```python
import json, random

JUDGE_SYSTEM = """You are a strict evaluator. Judge ONLY correctness and compliance with the rubric.
Length, politeness and style are irrelevant. Output JSON: {"winner": "A"|"B"|"tie", "reason": "<one sentence>"}"""

RUBRIC = """Rubric:
1. JSON matches the schema (all required fields present, correct types).
2. Field values are correct given the input.
3. No invented information.
If both fail, choose the one with fewer errors; if equal, answer "tie"."""

def build_pair_prompt(task_input: str, a: str, b: str) -> str:
    return f"{RUBRIC}\n\n### Input\n{task_input}\n\n### Answer A\n{a}\n\n### Answer B\n{b}\n\nWhich is better?"

def judge_pair(call_llm, task_input, out_m1, out_m2):
    """
    call_llm(system, user) -> str : YOUR function (hosted or local judge).
    Judge both orders to cancel position bias.
    """
    v1 = json.loads(call_llm(JUDGE_SYSTEM, build_pair_prompt(task_input, out_m1, out_m2)))["winner"]
    v2 = json.loads(call_llm(JUDGE_SYSTEM, build_pair_prompt(task_input, out_m2, out_m1)))["winner"]
    # map the second verdict back to model identity
    v2_mapped = {"A": "B", "B": "A", "tie": "tie"}[v2]
    if v1 == v2_mapped:                 # consistent verdict
        return {"A": "model1", "B": "model2", "tie": "tie"}[v1]
    return "tie"                         # inconsistent => treat as tie (position bias suspected)

def cohens_kappa(labels_a, labels_b):
    """Agreement between judge and human beyond chance."""
    cats = sorted(set(labels_a) | set(labels_b))
    n = len(labels_a)
    po = sum(x == y for x, y in zip(labels_a, labels_b)) / n
    pe = sum((labels_a.count(c) / n) * (labels_b.count(c) / n) for c in cats)
    return (po - pe) / (1 - pe) if pe < 1 else 1.0
```

**Interpretation of kappa** (common convention, not a law): <0.2 poor, 0.2–0.4 fair, 0.4–0.6 moderate, 0.6–0.8 substantial, >0.8 near-perfect. Require substantial agreement with humans on a calibration set before trusting the judge for decisions.

### 12.6 Privacy constraint for judges
Sending internal data to a hosted judge (e.g., a hosted cloud LLM via an organisation's approved channel) is a **data-processing decision**, not a technical default. Confirm contractual and policy approval (Section 19). Alternative: a local open-weight judge (weaker, but private), validated against humans.

### 12.7 When not to use a judge
When a programmatic oracle exists (use it), when the task is safety-critical without human review, or when the judge's agreement with humans on your task has not been measured.

### 12.8 Assessment
1. Why must you judge both orders? What do you do with inconsistent verdicts?
2. Judge agrees with your labels at kappa 0.35. What do you do?
3. Why is "judge = the model being evaluated" invalid?

---

## Module 13 — Human evaluation

### 13.1 Fundamentals
Humans define ground truth for subjective or domain-expert quality. They are expensive and noisy; the protocol determines whether the data is useful.

### 13.2 Protocol design

```mermaid
flowchart TD
    A["Define decision and criteria"] --> B["Write annotator guideline<br/>(definitions, examples, edge cases)"]
    B --> C["Select raters<br/>(domain experts for domain tasks)"]
    C --> D["Pilot on 20 items<br/>measure agreement, refine guideline"]
    D --> E["Blind, randomize, balance order<br/>(hide model identity, shuffle A/B)"]
    E --> F["Collect: double-annotate a subset,<br/>all items by at least 1 rater"]
    F --> G["Adjudicate disagreements"]
    G --> H["Compute agreement (kappa / alpha)<br/>and results with CIs"]
    H --> I["Archive: guidelines, raw labels,<br/>rater IDs (pseudonymous), version"]
```

### 13.3 Methods
| Method | Use | Notes |
|---|---|---|
| Pairwise preference | Compare two models | Most reliable human signal; randomize order |
| Likert rating (1–5) | Absolute quality | Anchor each level with examples; raters drift |
| Error annotation | Diagnose | Taxonomy: factual, format, omission, hallucination, unsafe |
| Rubric/checklist | Compliance | Closest to requirements-based review |
| Red-teaming | Find failures | Targeted adversarial prompts |

### 13.4 Annotator guideline template

```text
Task: judge which response better satisfies the requirement.
Definitions: "correct" = ...; "complete" = ...; "unsafe" = ...
Rules:
  - Ignore length and tone unless the rubric says otherwise.
  - If both wrong: pick the one with fewer/lesser errors; if equal: tie.
  - If you cannot decide in 2 minutes: mark "unsure" and add a note.
Examples: 6 annotated items covering easy, hard, tie, and tricky edge cases.
Do NOT: search the model identity, discuss items with other raters, use external tools unless allowed.
```

### 13.5 Sample size and cost
Use the same statistics as M4. A pairwise win-rate with $n$ decided comparisons has half-width ≈ $1.96\sqrt{0.25/n}$. Decide $n$ from the smallest difference you must detect. Spend human effort on: (1) calibrating the judge, (2) the final decision set, (3) error analysis.

### 13.6 Agreement
Cohen's kappa (two raters), Krippendorff's alpha (multiple raters, missing data). Low agreement means the task definition or guideline is ambiguous — fix the guideline before collecting more labels.

### 13.7 Privacy and ethics
Raters see internal data: apply access control, NDAs, and minimization (de-identify). Keep rater identities pseudonymous in stored data.

### 13.8 Assessment
1. Write a 10-line guideline for rating requirement-to-test-case quality.
2. Two raters have 85% raw agreement but kappa 0.4. Explain how.
3. How would you blind the models in a pairwise human evaluation?

---

## Module 14 — Regression testing

### 14.1 Fundamentals
A model system changes constantly: adapter retrains, base model upgrades, prompt edits, RAG index updates, serving engine upgrades, quantization changes. **Every change can silently break behavior.** Regression testing makes the change safe — same discipline as SIL/HIL regression on each software baseline.

### 14.2 What is a "change" that must trigger tests?
| Change | Trigger |
|---|---|
| New adapter / retrained model | Full suite |
| New base model version | Full suite + re-justify adapter |
| Prompt/system prompt edit | Task suite + safety |
| Quantization/merge/serving engine version | Full suite on deployed artifact |
| Tool schema change (agents) | Tool-call suite |
| RAG index or chunking change | RAG eval (Track 5) |
| Library upgrades | Smoke + subset |

### 14.3 Regression suite layers

| Layer | Content | Runtime | When |
|---|---|---|---|
| **Smoke** | 20–50 critical cases, validity checks | Minutes | Every commit/PR |
| **Core** | Full frozen test set + slices | Tens of minutes | Every candidate model |
| **Guardrail** | Safety, privacy, prompt-injection, general capability | Tens of minutes | Every candidate |
| **Golden incidents** | Every production failure ever seen (turned into a test) | Minutes | Always |
| **Performance** | Latency, throughput, memory on target hardware | Minutes | Release |

### 14.4 Gate design

```mermaid
flowchart TD
    C["Candidate artifact<br/>(adapter hash + base + prompt + config)"] --> S["Smoke suite"]
    S -- fail --> X["Reject"]
    S -- pass --> K["Core eval on frozen test"]
    K --> G1{"Primary metric:<br/>lower CI bound >= baseline + margin?"}
    G1 -- no --> X
    G1 -- yes --> G2{"All slices above<br/>per-slice floor?"}
    G2 -- no --> X
    G2 -- yes --> G3{"Guardrails: forgetting, safety,<br/>PII leakage within limits?"}
    G3 -- no --> X
    G3 -- yes --> P{"Latency and memory<br/>within budget?"}
    P -- no --> X
    P -- yes --> OK["Eligible for deployment decision (M15)"]
```

### 14.5 Handling non-determinism
Use greedy decoding for gates. If production samples at temperature > 0, additionally run $k$ samples per item and require the **mean** and a **worst-case rate** to pass. Fix seeds where the stack allows (not always sufficient across hardware).

### 14.6 Thresholds
Never invent thresholds from nowhere: derive them from (a) current production performance, (b) business impact of errors, (c) statistical resolution of your test set. Document the rationale in the eval spec.

### 14.7 Gate script (pytest-style, commented)

```python
# test_model_gate.py — run in CI after the eval runner has produced results.json
import json, math, pytest
from pathlib import Path
from stats import wilson          # from Section 4.7

R = json.loads(Path("results/candidate.json").read_text())
B = json.loads(Path("results/baseline.json").read_text())

def lower_bound(res, metric="exact_match"):
    k = sum(res["per_item"][metric]); n = len(res["per_item"][metric])
    return wilson(k, n)[0]

def test_valid_json_rate():
    k = sum(R["per_item"]["valid_json"]); n = len(R["per_item"]["valid_json"])
    assert k / n >= 0.99                         # REQ-01 threshold from EVAL-SPEC

def test_primary_metric_beats_baseline_with_margin():
    # the candidate's pessimistic estimate must exceed the baseline's point estimate + margin
    base = sum(B["per_item"]["exact_match"]) / len(B["per_item"]["exact_match"])
    assert lower_bound(R) >= base + 0.02         # decision rule from EVAL-SPEC

@pytest.mark.parametrize("slice_name", R["slices"].keys())
def test_slice_floor(slice_name):
    s = R["slices"][slice_name]
    assert s["exact_match"] >= 0.90, f"slice {slice_name} below floor"

def test_forgetting_guardrail():
    assert R["general"]["score"] >= B["general"]["score"] - 0.02
```

### 14.8 Company application
Wire the gate into the CI/CD of Track 7. The **release unit** is: base model hash + adapter hash + system prompt hash + serving config hash. Changing any element re-runs the gate.

### 14.9 Assessment
1. List five changes in your AI ecosystem that should trigger regression tests.
2. Your candidate improves the mean by 3 points but one OOD slice falls by 10. Decision?
3. How do you prevent "teaching to the test" over many iterations?

---

## Module 15 — Model comparison and deployment decisions

### 15.1 Fundamentals
Deployment is a **multi-criteria decision**: quality, safety, cost, latency, operability, legal. Accuracy alone never decides.

### 15.2 Candidates to compare (typical)

| ID | Candidate | Role |
|---|---|---|
| C0 | Hosted cloud model + prompt (+ RAG) | Quality reference, fastest path |
| C1 | Open-weight base + prompt (+ RAG) | Cheapest local baseline |
| C2 | Open-weight + LoRA/QLoRA adapter | The fine-tuning hypothesis |
| C3 | Larger open-weight + prompt | "Just use a bigger model" alternative |

### 15.3 Weighted decision matrix (template)

| Criterion | Weight | C0 | C1 | C2 | C3 |
|---|---|---|---|---|---|
| Primary task quality (lower CI bound) | 0.30 | | | | |
| OOD / robustness | 0.10 | | | | |
| Safety / privacy compliance | 0.15 | | | | |
| Latency (p95) | 0.10 | | | | |
| Cost per 1k requests (all-in) | 0.10 | | | | |
| Operability (deploy, monitor, rollback) | 0.10 | | | | |
| Maintainability (re-train cost, base upgrades) | 0.10 | | | | |
| Legal/licensing clarity | 0.05 | | | | |
| **Weighted score** | 1.00 | | | | |

Scores: normalize each criterion to 0–1 using stated min/max. **Hard constraints** (e.g., "data may not leave the organisation", "must run on 1 GPU") are pass/fail filters applied **before** weighting. Weights reflect your organization, not mine — set them with stakeholders before seeing results.

### 15.4 Deployment decision flow

```mermaid
flowchart TD
    A["Gate passed (M14)"] --> B{"Hard constraints satisfied?<br/>(privacy, license, hardware)"}
    B -- no --> N["Do not deploy; document why"]
    B -- yes --> C["Weighted decision matrix"]
    C --> D{"Fine-tuned C2 clearly better<br/>than simpler alternatives<br/>after cost and maintenance?"}
    D -- no --> S["Choose the simpler option<br/>(prompt/RAG/bigger model)"]
    D -- yes --> E["Shadow mode on real traffic<br/>(no user impact)"]
    E --> F["Canary: small traffic share<br/>with monitors and rollback"]
    F --> G{"Metrics and feedback OK?"}
    G -- no --> RB["Rollback to previous release unit"]
    G -- yes --> FULL["Gradual rollout, full deployment"]
    FULL --> MON["Monitoring + periodic re-evaluation<br/>(drift, new base models)"]
```

### 15.5 Rollout sequence

```mermaid
sequenceDiagram
    participant Dev as ML engineer
    participant CI as CI/eval gate
    participant Reg as Model registry
    participant Rev as Approver (security/legal/owner)
    participant GW as Gateway (Layer 2)
    participant Srv as Serving (Layer 4)
    Dev->>CI: submit candidate release unit
    CI->>CI: smoke, core, guardrail, performance
    CI-->>Dev: report with CIs and slices
    Dev->>Reg: register artifacts + model card + dataset card + decision record
    Reg->>Rev: request approval
    Rev-->>Reg: approve (or reject with reasons)
    Reg->>Srv: deploy adapter / merged model
    GW->>Srv: shadow traffic copy
    GW->>Srv: canary 5 percent
    Srv-->>GW: metrics, errors
    alt degradation detected
        GW->>Srv: route 100 percent to previous release
    else healthy
        GW->>Srv: ramp to 100 percent
    end
```

### 15.6 Model lifecycle states

```mermaid
stateDiagram-v2
    [*] --> Proposed
    Proposed --> Training: checklist passed
    Training --> Evaluating
    Evaluating --> Rejected: gate failed
    Evaluating --> Approved: gate passed and sign-off
    Approved --> Shadow
    Shadow --> Canary
    Canary --> Production
    Canary --> RolledBack: regression
    Production --> RolledBack: incident
    Production --> Deprecated: replaced or base model EOL
    Rejected --> [*]
    RolledBack --> Evaluating: fixed
    Deprecated --> [*]
```

### 15.7 Model card (minimum content)
Base model + revision + license; adapter hash; training data (versions, rights, privacy review); training config; intended use and out-of-scope use; evaluation results with CIs and slices; known limitations; safety evaluation; owner; approval record; rollback target.

### 15.8 Assessment
1. Fill the decision matrix for a use case with assumed numbers; justify weights.
2. When is "choose the simpler option" the right output of the whole project?
3. What must exist before a canary deployment is acceptable?

---

# PART D — Practical Labs

## 16. Lab overview

| Lab | Goal | Modules used | Data |
|---|---|---|---|
| **Lab 1** | ECU diagnostic log → JSON triage record: baseline, QLoRA SFT, evaluation, comparison | M3–M11, M14 | Fully synthetic, programmatic oracle |
| **Lab 2** | Prove that fine-tuning is the wrong tool for changing knowledge, and that RAG is the right one | M1, M2, M11 | Synthetic "internal policy facts" |
| **Lab 3** (optional) | Judge calibration and gate | M12–M14 | Outputs from Lab 1 |

**Why this task for Lab 1?** You know UDS DTC status bytes. The ground truth is a deterministic function, so evaluation is exact and there is no labeling noise. In production you would **parse such logs with code, not an LLM** — the lab is a vehicle for learning the method, and the instructor will ask you to defend that distinction. Real candidates for fine-tuning are messier tasks (free-text ticket → structured fields).

**Folder layout**

```text
track6/
  data/                  # generated JSONL, read-only after freezing
  src/
    gen_data.py          # synthetic generator (Lab 1)
    audit.py             # leakage audit (Section 4.6)
    stats.py             # wilson, paired_bootstrap, mcnemar_exact (Section 4.7)
    evaluate.py          # eval harness
    train_manual.py      # educational SFT + QLoRA loop
    train_trl.py         # same with TRL (production-style)
    lab2_gen.py          # knowledge-staleness data
  runs/                  # one JSON per run (config, hashes, metrics)
  results/               # eval outputs
  requirements.lock.txt
```

---

## Lab 1 — ECU log → JSON triage

### L1.1 Task specification

**Input:** one raw diagnostic log line in one of several formats.
**Output:** JSON with exactly these keys:

```json
{"ecu":"BCM","dtc":"0xC07300","status_byte":"0x2F",
 "test_failed":true,"pending":false,"confirmed":true,"warning_indicator":false,
 "vbat_v":11.8,"speed_kmh":0}
```

**Decoding rules (UDS status byte, ISO 14229 bit assignment — verify against your standard copy):**

| Bit | Mask | Name | Output key |
|---|---|---|---|
| 0 | 0x01 | testFailed | `test_failed` |
| 2 | 0x04 | pendingDTC | `pending` |
| 3 | 0x08 | confirmedDTC | `confirmed` |
| 7 | 0x80 | warningIndicatorRequested | `warning_indicator` |

(Other bits are ignored in this lab by design.)

**Eval spec for Lab 1** (use Section 4.4 template): REQ-01 valid JSON ≥ 99%; REQ-02 exact match; REQ-03 flag accuracy; slices per template family; OOD families D and E held out from training.

### L1.2 Generator — `src/gen_data.py`

```python
"""
gen_data.py — programmatic synthetic data with a ground-truth oracle.
Design decisions (each one prevents a leakage type from Section 4.2):
  * Events are the GROUP unit. Splits are made over event_ids, then events are rendered
    into one or two log formats ("template families").
  * Families D and E appear ONLY in test_ood: tests generalization to unseen formats.
  * Different seeds per split not needed because splitting is by event_id, but the seed is recorded.
"""
import json, random, argparse
from pathlib import Path

ECUS = ["BCM", "ECM", "TCU", "BMS", "OBC", "ADAS", "GW", "IPC"]

TEMPLATES = {
    "A": "[{ts}] Dem: DTC {dtc} status {st} on ECU {ecu}, freeze-frame: vbat={vbat}V speed={speed}km/h",
    "B": "{ts} | {ecu} | DTC={dtc} | DTCStatus={st} | FF[vbat={vbat}V;speed={speed}]",
    "C": "ECU {ecu} reported fault {dtc} (status byte {st}) at {ts}; battery {vbat} V, vehicle speed {speed} km/h",
    "D": "<diag ecu='{ecu}' dtc='{dtc}' st='{st}' t='{ts}'><ff vbat='{vbat}' spd='{speed}'/></diag>",  # OOD
    "E": "dtc {dtc} / {st} / {ecu} / {ts} / vbat {vbat} / spd {speed}",                                  # OOD
}
ID_FAMILIES, OOD_FAMILIES = ["A", "B", "C"], ["D", "E"]

def decode_status(st: int) -> dict:
    """ORACLE. Unit-test this function (it defines ground truth for everything)."""
    return {
        "test_failed":       bool(st & 0x01),
        "pending":           bool(st & 0x04),
        "confirmed":         bool(st & 0x08),
        "warning_indicator": bool(st & 0x80),
    }

def make_event(rng: random.Random, event_id: str) -> dict:
    return {
        "event_id": event_id,
        "ecu": rng.choice(ECUS),
        "dtc": f"0x{rng.randrange(0x1000000):06X}",
        "st": rng.randrange(256),
        "vbat": round(rng.uniform(9.0, 15.5), 1),
        "speed": rng.randrange(0, 181),
        "ts": f"{rng.randrange(24):02d}:{rng.randrange(60):02d}:{rng.randrange(60):02d}.{rng.randrange(1000):03d}",
    }

def render(ev: dict, fam: str) -> str:
    return TEMPLATES[fam].format(ts=ev["ts"], dtc=ev["dtc"], st=f"0x{ev['st']:02X}",
                                 ecu=ev["ecu"], vbat=ev["vbat"], speed=ev["speed"])

def target(ev: dict) -> dict:
    # Key ORDER matters for exact string comparisons; evaluation compares parsed dicts anyway.
    return {"ecu": ev["ecu"], "dtc": ev["dtc"], "status_byte": f"0x{ev['st']:02X}",
            **decode_status(ev["st"]), "vbat_v": ev["vbat"], "speed_kmh": ev["speed"]}

def write_jsonl(path: Path, rows: list[dict]):
    path.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n", encoding="utf-8")

def main(out: Path, n_events: int, n_ood: int, seed: int):
    rng = random.Random(seed)
    out.mkdir(parents=True, exist_ok=True)

    # 1) ID events, split BY EVENT (group split) 80/10/10
    events = [make_event(rng, f"ev{i:06d}") for i in range(n_events)]
    rng.shuffle(events)
    a, b = int(0.8 * n_events), int(0.9 * n_events)
    parts = {"train": events[:a], "val": events[a:b], "test_id": events[b:]}

    # 2) Render each event in 1-2 ID families (several renderings stay in the SAME split)
    for name, evs in parts.items():
        rows = []
        for ev in evs:
            for fam in rng.sample(ID_FAMILIES, rng.choice([1, 2])):
                rows.append({"event_id": ev["event_id"], "family": fam,
                             "input": render(ev, fam), "output": target(ev)})
        rng.shuffle(rows)
        write_jsonl(out / f"{name}.jsonl", rows)

    # 3) OOD test: NEW events in HELD-OUT families
    ood_events = [make_event(rng, f"ood{i:06d}") for i in range(n_ood)]
    rows = [{"event_id": ev["event_id"], "family": fam, "input": render(ev, fam), "output": target(ev)}
            for ev in ood_events for fam in OOD_FAMILIES]
    write_jsonl(out / "test_ood.jsonl", rows)

    # 4) Optional NOISE variants for robustness slices can be added here (typos, truncation).
    print({k: len(v) for k, v in parts.items()}, "ood rows:", len(rows))

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=Path("data"))
    ap.add_argument("--n-events", type=int, default=3000)
    ap.add_argument("--n-ood", type=int, default=300)
    ap.add_argument("--seed", type=int, default=1234)
    a = ap.parse_args()
    main(a.out, a.n_events, a.n_ood, a.seed)
```

**Run order:** `python src/gen_data.py` → `python src/audit.py` (must print `AUDIT PASSED`) → freeze (`chmod a-w data/*.jsonl`, record sha256).

**Exercise L1-A:** write unit tests for `decode_status` covering each bit alone, `0x00`, `0xFF`, and combinations. **Exercise L1-B:** add noise (truncated lines, typos, missing freeze frame → `null`) as a new slice; update the audit and eval spec.

### L1.3 Shared prompt — used by baseline, training, evaluation

```python
# prompts.py — ONE source of truth so training and inference use identical text.
SYSTEM = ("You convert one ECU diagnostic log line into a single JSON object with keys: "
          "ecu, dtc, status_byte, test_failed, pending, confirmed, warning_indicator, vbat_v, speed_kmh. "
          "test_failed = status bit0 (0x01), pending = bit2 (0x04), confirmed = bit3 (0x08), "
          "warning_indicator = bit7 (0x80). Output JSON only.")
# NOTE: the baseline is told the bit rules in the system prompt. That is intentional: a fair
# baseline gets the best prompt you can write. A fine-tune must beat THAT, not a lazy prompt.
```

### L1.4 Evaluation harness — `src/evaluate.py`

```python
"""
evaluate.py — evaluate base model (with prompt), optionally with a LoRA adapter, on a JSONL set.
Outputs per-item results (for paired statistics) and aggregate metrics.
"""
import json, argparse, torch
from pathlib import Path
from transformers import AutoTokenizer, AutoModelForCausalLM
from prompts import SYSTEM

FIELDS = ["ecu", "dtc", "status_byte", "test_failed", "pending", "confirmed",
          "warning_indicator", "vbat_v", "speed_kmh"]

def load_model(base, adapter=None):
    tok = AutoTokenizer.from_pretrained(base)
    tok.padding_side = "left"                       # decoder-only batched generation needs LEFT padding
    if tok.pad_token is None:
        tok.pad_token = tok.eos_token
    model = AutoModelForCausalLM.from_pretrained(
        base, torch_dtype=torch.bfloat16, device_map="auto")   # VERIFY: newer versions prefer dtype=
    if adapter:
        from peft import PeftModel
        model = PeftModel.from_pretrained(model, adapter)      # attach trained adapter (unmerged)
    model.eval()
    return tok, model

def build_prompt(tok, text, few_shot=()):
    msgs = [{"role": "system", "content": SYSTEM}]
    for u, a in few_shot:                                     # few-shot pool must NOT overlap eval data
        msgs += [{"role": "user", "content": u}, {"role": "assistant", "content": a}]
    msgs.append({"role": "user", "content": text})
    return tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)

@torch.no_grad()
def generate(tok, model, prompts, max_new_tokens=160, batch_size=16):
    outs = []
    for i in range(0, len(prompts), batch_size):
        enc = tok(prompts[i:i + batch_size], return_tensors="pt", padding=True,
                  add_special_tokens=False).to(model.device)   # template already adds special tokens
        gen = model.generate(**enc, max_new_tokens=max_new_tokens, do_sample=False,  # greedy = deterministic
                             pad_token_id=tok.pad_token_id)
        gen = gen[:, enc["input_ids"].shape[1]:]               # keep only newly generated tokens
        outs += tok.batch_decode(gen, skip_special_tokens=True)
    return outs

def parse_json(text):
    """Tolerant extraction: first '{' to last '}'. Strictness is a metric choice — record it."""
    try:
        s, e = text.index("{"), text.rindex("}") + 1
        return json.loads(text[s:e])
    except Exception:
        return None

def score(pred, gold):
    if pred is None:
        return {"valid_json": 0, "exact_match": 0, **{f"f_{k}": 0 for k in FIELDS}}
    r = {"valid_json": 1, "exact_match": int(pred == gold)}
    for k in FIELDS:
        r[f"f_{k}"] = int(pred.get(k) == gold[k])
    return r

def main(a):
    rows = [json.loads(l) for l in Path(a.data).read_text().splitlines() if l.strip()]
    tok, model = load_model(a.base, a.adapter)
    prompts = [build_prompt(tok, r["input"]) for r in rows]
    texts = generate(tok, model, prompts)
    per_item = [score(parse_json(t), r["output"]) for t, r in zip(texts, rows)]
    metrics = {k: [p[k] for p in per_item] for k in per_item[0]}
    slices = {}
    for fam in sorted({r["family"] for r in rows}):
        idx = [i for i, r in enumerate(rows) if r["family"] == fam]
        slices[fam] = {"n": len(idx), "exact_match": sum(per_item[i]["exact_match"] for i in idx) / len(idx)}
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps({
        "base": a.base, "adapter": a.adapter, "data": a.data, "n": len(rows),
        "agg": {k: sum(v) / len(v) for k, v in metrics.items()},
        "slices": slices, "per_item": metrics, "raw": texts}, indent=1))
    print({k: round(sum(v) / len(v), 4) for k, v in metrics.items() if k in ("valid_json", "exact_match")})

if __name__ == "__main__":
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument("--base", required=True); p.add_argument("--adapter", default=None)
    p.add_argument("--data", required=True); p.add_argument("--out", required=True)
    main(p.parse_args())
```

**Baseline steps (do these BEFORE any training):**

```bash
python src/evaluate.py --base <MODEL_ID> --data data/val.jsonl     --out results/base_val.json
python src/evaluate.py --base <MODEL_ID> --data data/test_ood.jsonl --out results/base_ood.json   # counts against test-use budget
```

Read 30 failures. Categorize (invalid JSON? wrong bit decoding? wrong field extraction?). Write the categories down — this is your hypothesis about what fine-tuning must fix.

### L1.5 Training — `src/train_manual.py` (QLoRA, explicit loop)

```python
"""
train_manual.py — educational QLoRA SFT loop. Shows every moving part that TRL hides:
tokenization with chat template, loss masking, gradient accumulation, scheduler, checkpoint selection.
"""
import json, math, random, argparse, time, torch
from pathlib import Path
from torch.utils.data import Dataset, DataLoader
from transformers import (AutoTokenizer, AutoModelForCausalLM, BitsAndBytesConfig,
                          get_cosine_schedule_with_warmup)
from peft import LoraConfig, get_peft_model, prepare_model_for_kbit_training
from prompts import SYSTEM

class SFTData(Dataset):
    def __init__(self, path, tok, max_len=384):
        rows = [json.loads(l) for l in Path(path).read_text().splitlines() if l.strip()]
        self.items = []
        for r in rows:
            # (1) prompt text WITH the generation prompt (so the model learns to continue from it)
            prompt = tok.apply_chat_template(
                [{"role": "system", "content": SYSTEM}, {"role": "user", "content": r["input"]}],
                tokenize=False, add_generation_prompt=True)
            # (2) completion = target JSON + end-of-turn token (so generation STOPS at inference)
            completion = json.dumps(r["output"], ensure_ascii=False) + tok.eos_token
            # VERIFY: for your model the assistant-turn terminator may differ from eos_token;
            # check the chat template and generation_config.
            p_ids = tok(prompt, add_special_tokens=False).input_ids
            c_ids = tok(completion, add_special_tokens=False).input_ids
            ids = (p_ids + c_ids)[:max_len]
            labels = ([-100] * len(p_ids) + c_ids)[:max_len]       # -100 => ignored by the loss
            self.items.append((ids, labels))
    def __len__(self): return len(self.items)
    def __getitem__(self, i): return self.items[i]

def collate(batch, pad_id):
    L = max(len(x[0]) for x in batch)
    ids  = torch.tensor([x[0] + [pad_id] * (L - len(x[0])) for x in batch])
    lab  = torch.tensor([x[1] + [-100]   * (L - len(x[1])) for x in batch])   # pad labels ignored
    mask = torch.tensor([[1] * len(x[0]) + [0] * (L - len(x[0])) for x in batch])
    return {"input_ids": ids, "labels": lab, "attention_mask": mask}

@torch.no_grad()
def val_loss(model, loader, device):
    model.eval(); tot, n = 0.0, 0
    for b in loader:
        b = {k: v.to(device) for k, v in b.items()}
        with torch.autocast("cuda", dtype=torch.bfloat16):
            tot += model(**b).loss.item(); n += 1
    model.train(); return tot / max(n, 1)

def main(a):
    random.seed(a.seed); torch.manual_seed(a.seed)
    tok = AutoTokenizer.from_pretrained(a.base)
    if tok.pad_token is None: tok.pad_token = tok.eos_token

    # --- 4-bit NF4 quantized frozen base (QLoRA ingredient 1-2-3) ---
    bnb = BitsAndBytesConfig(
        load_in_4bit=True, bnb_4bit_quant_type="nf4",
        bnb_4bit_use_double_quant=True,                  # double quantization
        bnb_4bit_compute_dtype=torch.bfloat16)           # dequantize to bf16 for matmuls
    model = AutoModelForCausalLM.from_pretrained(a.base, quantization_config=bnb, device_map={"": 0})
    model = prepare_model_for_kbit_training(model)       # casts norms, enables gradient checkpointing (VERIFY)

    # --- LoRA adapters on all linear layers ---
    cfg = LoraConfig(r=a.r, lora_alpha=2 * a.r, lora_dropout=0.05,
                     target_modules="all-linear", task_type="CAUSAL_LM")
    model = get_peft_model(model, cfg)
    model.print_trainable_parameters()                   # compare with your hand calculation (M6)

    tr = SFTData(a.train, tok); va = SFTData(a.val, tok)
    col = lambda b: collate(b, tok.pad_token_id)
    tl = DataLoader(tr, batch_size=a.bs, shuffle=True, collate_fn=col)
    vl = DataLoader(va, batch_size=a.bs, shuffle=False, collate_fn=col)

    params = [p for p in model.parameters() if p.requires_grad]    # ONLY adapter weights
    opt = torch.optim.AdamW(params, lr=a.lr, weight_decay=0.0)
    total = math.ceil(len(tl) / a.accum) * a.epochs
    sch = get_cosine_schedule_with_warmup(opt, int(0.05 * total), total)

    best, step, t0 = float("inf"), 0, time.time()
    model.train()
    for ep in range(a.epochs):
        for i, b in enumerate(tl):
            b = {k: v.to("cuda") for k, v in b.items()}
            with torch.autocast("cuda", dtype=torch.bfloat16):
                loss = model(**b).loss / a.accum         # HF shifts labels internally
            loss.backward()
            if (i + 1) % a.accum == 0:
                torch.nn.utils.clip_grad_norm_(params, 1.0)
                opt.step(); sch.step(); opt.zero_grad(set_to_none=True); step += 1
                if step % 20 == 0:
                    print(f"ep{ep} step{step}/{total} loss {loss.item()*a.accum:.4f} "
                          f"{time.time()-t0:.0f}s peakmem {torch.cuda.max_memory_allocated()/2**30:.1f}GB")
                if step % a.eval_every == 0 or step == total:
                    vloss = val_loss(model, vl, "cuda"); print(f"  val_loss {vloss:.4f}")
                    if vloss < best:                      # keep the best checkpoint by VALIDATION loss
                        best = vloss; model.save_pretrained(a.out)   # saves ADAPTER only
    print("best val loss", best, "adapter saved to", a.out)

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--base", required=True)
    p.add_argument("--train", default="data/train.jsonl"); p.add_argument("--val", default="data/val.jsonl")
    p.add_argument("--out", default="runs/adapter_v1")
    p.add_argument("--r", type=int, default=16); p.add_argument("--lr", type=float, default=2e-4)
    p.add_argument("--bs", type=int, default=8); p.add_argument("--accum", type=int, default=2)
    p.add_argument("--epochs", type=int, default=2); p.add_argument("--eval-every", type=int, default=100)
    p.add_argument("--seed", type=int, default=0)
    main(p.parse_args())
```

**Remember to record the run** (Section 10.5): base revision hash, data hashes, config, versions, peak memory, tokens/s.

### L1.6 Same training with TRL (production-style) — `src/train_trl.py`

```python
"""
train_trl.py — same experiment with Hugging Face TRL.
VERIFY: TRL arguments change between versions (e.g., max_seq_length vs max_length,
tokenizer vs processing_class, completion_only_loss behaviour). Read the installed version's docs.
"""
import json, torch
from datasets import load_dataset
from transformers import AutoTokenizer, AutoModelForCausalLM, BitsAndBytesConfig
from peft import LoraConfig
from trl import SFTTrainer, SFTConfig
from prompts import SYSTEM

BASE = "<MODEL_ID>"
tok = AutoTokenizer.from_pretrained(BASE)

def to_prompt_completion(r):
    # "prompt/completion" conversational format: loss is computed on the completion only
    # (VERIFY completion_only_loss default for your TRL version).
    return {"prompt": [{"role": "system", "content": SYSTEM}, {"role": "user", "content": r["input"]}],
            "completion": [{"role": "assistant", "content": json.dumps(r["output"], ensure_ascii=False)}]}

ds = load_dataset("json", data_files={"train": "data/train.jsonl", "val": "data/val.jsonl"})
ds = ds.map(to_prompt_completion, remove_columns=ds["train"].column_names)

bnb = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4",
                         bnb_4bit_use_double_quant=True, bnb_4bit_compute_dtype=torch.bfloat16)
model = AutoModelForCausalLM.from_pretrained(BASE, quantization_config=bnb, device_map={"": 0})

peft_cfg = LoraConfig(r=16, lora_alpha=32, lora_dropout=0.05,
                      target_modules="all-linear", task_type="CAUSAL_LM")

args = SFTConfig(
    output_dir="runs/trl_v1", num_train_epochs=2, learning_rate=2e-4, lr_scheduler_type="cosine",
    warmup_ratio=0.05, per_device_train_batch_size=8, gradient_accumulation_steps=2,
    bf16=True, gradient_checkpointing=True, logging_steps=20,
    eval_strategy="steps", eval_steps=100, save_strategy="steps", save_steps=100,
    save_total_limit=2, load_best_model_at_end=True, metric_for_best_model="eval_loss",
    max_length=384, seed=0, report_to="none")

trainer = SFTTrainer(model=model, args=args, train_dataset=ds["train"], eval_dataset=ds["val"],
                     peft_config=peft_cfg, processing_class=tok)
trainer.train()
trainer.save_model("runs/trl_v1/final")      # saves the adapter
```

**Exercise L1-C:** compare `train_manual.py` and `train_trl.py` on the same data and seed: do val losses match roughly? If not, find out which hidden default differs (masking, template, EOS, packing).

### L1.7 Evaluate and compare

```bash
python src/evaluate.py --base <MODEL_ID> --adapter runs/adapter_v1 --data data/val.jsonl      --out results/tuned_val.json
python src/evaluate.py --base <MODEL_ID> --adapter runs/adapter_v1 --data data/test_id.jsonl   --out results/tuned_id.json
python src/evaluate.py --base <MODEL_ID> --adapter runs/adapter_v1 --data data/test_ood.jsonl  --out results/tuned_ood.json
```

```python
# compare.py — paired comparison of baseline vs tuned on the SAME items
import json
from stats import wilson, paired_bootstrap, mcnemar_exact

base  = json.load(open("results/base_ood.json"))
tuned = json.load(open("results/tuned_ood.json"))
a, b = base["per_item"]["exact_match"], tuned["per_item"]["exact_match"]   # SAME ORDER, SAME ITEMS
n = len(a)
print("baseline exact_match", sum(a)/n, "CI", wilson(sum(a), n))
print("tuned    exact_match", sum(b)/n, "CI", wilson(sum(b), n))
print("paired diff (tuned-base), 95% CI:", paired_bootstrap(a, b))
print("McNemar n01, n10, p:", mcnemar_exact(a, b))
# Always report slices per family (base["slices"], tuned["slices"]) — the average can hide a collapse on one family.
```

**Questions to answer in your lab report**

1. Did the tuned model beat the *best-prompt* baseline on ID and OOD? With what confidence?
2. Which failure categories disappeared, which remain, which are new?
3. What happened on the held-out families D/E relative to A/B/C? What does that say about what was learned (format, not understanding)?
4. What is the cost of the improvement (training time, peak memory, maintenance)?
5. Run the general-capability check (Section 11.5). Did it regress?
6. Write the deployment decision record (Section 21.1).

**Hyperparameter exercises (use validation only):** rank 4 vs 16 vs 64; learning rate 5e-5 vs 2e-4 vs 5e-4; target modules attention-only vs all-linear; dataset size 200 / 1000 / 2400 (learning curve). Plot val metric vs dataset size to decide whether more data is worth generating.

---

## Lab 2 — Fine-tuning vs RAG for changing knowledge

### L2.1 Hypothesis
(H1) Fine-tuning on facts does not reliably install them. (H2) Facts installed by fine-tuning go stale when the facts change. (H3) RAG answers correctly after the update with no training. (H4) Fine-tuned knowledge ignores access control.

### L2.2 Data generator — `src/lab2_gen.py`

```python
"""
lab2_gen.py — synthetic internal "policy facts" the base model cannot know.
Each fact has a key, a v1 value and (for some) a changed v2 value, and an access label.
Questions are templated in several paraphrases; held-out paraphrases test whether a fact was learned
or only the training phrasing was memorized.
"""
import json, random
from pathlib import Path

rng = random.Random(7)
PROJECTS = [f"PRJ-{n}" for n in range(1, 201)]               # fake project codes
ATTRS = {
    "release_gate_reviewers": lambda: str(rng.randrange(2, 7)),
    "asil_target":           lambda: rng.choice(["QM", "ASIL-A", "ASIL-B", "ASIL-C", "ASIL-D"]),
    "nightly_build_hour":    lambda: f"{rng.randrange(0, 24):02d}:00",
    "defect_sla_days":       lambda: str(rng.randrange(1, 15)),
}
Q_TRAIN = ["What is the {attr} for {proj}?", "For {proj}, state the {attr}."]
Q_HELD  = ["Tell me {proj}'s {attr}.", "{proj}: what's the current {attr}?"]   # unseen paraphrases

def build(n_facts=200, change_frac=0.3, restricted_frac=0.2):
    facts = []
    for proj in PROJECTS[:n_facts]:
        attr = rng.choice(list(ATTRS))
        v1 = ATTRS[attr]()
        v2 = v1
        while v2 == v1:                                        # force a real change for some facts
            v2 = ATTRS[attr]()
        facts.append({"proj": proj, "attr": attr, "v1": v1, "v2": v2,
                      "changed": rng.random() < change_frac,
                      "restricted": rng.random() < restricted_frac})
    return facts

def qa(f, template, version):
    val = f[version] if (version == "v2" and f["changed"]) else f["v1"]
    return {"q": template.format(proj=f["proj"], attr=f["attr"].replace("_", " ")), "a": val, "proj": f["proj"],
            "changed": f["changed"], "restricted": f["restricted"]}

facts = build()
train_v1 = [qa(f, t, "v1") for f in facts for t in Q_TRAIN]
test_v1_held = [qa(f, t, "v1") for f in facts for t in Q_HELD]      # learned vs memorized phrasing
test_v2_held = [qa(f, t, "v2") for f in facts for t in Q_HELD]      # after the world changed
Path("data_lab2").mkdir(exist_ok=True)
for name, rows in [("train_v1", train_v1), ("test_v1_held", test_v1_held),
                   ("test_v2_held", test_v2_held), ("facts", facts)]:
    Path(f"data_lab2/{name}.jsonl").write_text("\n".join(json.dumps(r) for r in rows) + "\n")
```

### L2.3 Procedure

```mermaid
flowchart TD
    G["Generate facts v1 + v2<br/>(lab2_gen.py)"] --> T["Fine-tune QLoRA on train_v1<br/>(reuse train_manual.py with a QA prompt)"]
    T --> E1["Eval A: held-out paraphrases of v1 facts<br/>(was knowledge learned?)"]
    T --> E2["Eval B: v2 questions (changed facts)<br/>(stale knowledge?)"]
    G --> R["RAG baseline: put the CURRENT fact sheet<br/>(v2) into the context, NO training"]
    R --> E3["Eval C: same v2 questions"]
    T --> E4["Eval D: ask about restricted facts<br/>as an unauthorized user"]
    R --> E5["Eval E: RAG with ACL filter removes<br/>restricted facts from context"]
    E1 --> CMP["Compare"]
    E2 --> CMP
    E3 --> CMP
    E4 --> CMP
    E5 --> CMP
```

**Metrics:** exact-match accuracy per evaluation, with Wilson CIs.

**Expected pattern (hypothesis — your numbers decide):**

- Eval A: partial or imperfect recall even on facts the model was trained on, especially on held-out phrasings.
- Eval B: the tuned model answers with **v1** values for changed facts (stale), at a rate near its Eval A accuracy.
- Eval C: near-perfect when the context contains the answer (limited by the model's reading ability), with **zero training**.
- Eval D: the tuned model reveals restricted facts to anyone who asks. Eval E: RAG with ACL filtering does not include them.

**Follow-up experiment:** update the 30% changed facts by fine-tuning again on v2 only; measure whether v1 answers are fully replaced, whether unchanged facts degrade (interference), and compare effort/cost with simply re-indexing.

**Written conclusion required (≥ 10 lines):** state what the data shows, in your own words, and which parts of a company knowledge assistant should use which lever.

---

# PART E — Limitations, Governance, and Integration

## 17. Limits of fine-tuning; why it is not a substitute for RAG for changing knowledge

### 17.1 Core argument
Knowledge in a fine-tuned model is **distributed, implicit, lossy and unscoped**. Knowledge in a RAG index is **explicit, addressable, updatable, citable and filterable**.

| Property | In weights (fine-tune) | In a retrieval index (RAG) |
|---|---|---|
| Update a fact | Retrain + re-evaluate + redeploy | Re-index the document |
| Time to update | Hours–days | Seconds–minutes |
| Delete a fact (legal/confidential) | No reliable method (unlearning is unsolved in practice) | Delete the entry |
| Per-user permissions | Impossible | Metadata filters / ACL at query time |
| Provenance (source citation) | None | Yes |
| Verify what the system "knows" | Probe by sampling | Inspect the index |
| Risk of confident wrong answers | Higher on facts learned imperfectly | Lower when retrieval works; failures are inspectable |
| Interference with other knowledge | Yes (forgetting) | None |
| Cost of keeping current | Recurring training cycles | Recurring ingestion (cheap) |

### 17.2 Research pointers (all `VERIFY` before citing in a formal document)
- Gekhman et al. 2024 (arXiv:2405.05904): fine-tuning on new factual knowledge can encourage hallucination, and new knowledge is learned slowly compared with known facts.
- Berglund et al. 2023, "The Reversal Curse" (arXiv:2309.12288): models trained on "A is B" often fail to answer "B is A", illustrating that learned knowledge is not a database.
- Biderman et al. 2024 (arXiv:2405.09673): LoRA learns less than full fine-tuning on new-domain data (and forgets less).

### 17.3 Other limitations of fine-tuning (not only about knowledge)
| Limitation | Detail |
|---|---|
| Capability ceiling | Does not raise reasoning ability beyond the base in general |
| Forgetting | Behaviors absent from the data can degrade; safety refusals may weaken |
| Data dependence | Systematic errors in data become systematic errors in behavior |
| Brittleness to distribution shift | Held-out template families test this (Lab 1 OOD) |
| Maintenance burden | Each base-model upgrade invalidates adapters |
| Evaluation burden | Requires continuous measurement |
| Memorization/leakage | Sensitive training content can be extracted (Section 19) |
| Overfitting on small data | Looks great on train, fails on novel inputs |
| Reproducibility | Hardware, library versions, nondeterminism |

### 17.4 The right combined pattern for an enterprise assistant

```mermaid
flowchart TD
    Q["User question"] --> ACL["Identity and permissions (Layer 2)"]
    ACL --> RET["Retrieval over permitted documents (Layers 3 and 5)"]
    RET --> CTX["Context: instructions + retrieved passages"]
    CTX --> M["Model: base or LoRA-tuned for<br/>answer format, citation style, refusal policy,<br/>tool-call syntax (Layer 4)"]
    M --> A["Answer with citations"]
    A --> LOG["Audit log (Layer 2)"]
```

**Rule:** facts → retrieval. Behavior → prompt first, fine-tune if measured gap remains.

### 17.5 Assessment
1. Rewrite Q1's answer in your own words with at least five distinct arguments.
2. A manager says "the model answered correctly after fine-tuning, so it knows our process." What is wrong with that inference?
3. Name two internal tasks in your ecosystem where fine-tuning is appropriate and two where it is not.

---

## 18. Debugging checklist for fine-tuning runs

| Symptom | Likely causes | First checks |
|---|---|---|
| Output never stops / rambles | Missing end-of-turn token in targets; wrong EOS; `max_new_tokens` too large | Inspect a decoded training example; check EOS id and generation config |
| Garbage or repeated text | Template mismatch train vs inference; LR too high; wrong dtype | Print the exact prompt string used in both; lower LR |
| Loss does not decrease | LR too low/high; labels all `-100`; frozen everything; wrong target modules | Count tokens with label ≠ -100; `print_trainable_parameters()` |
| Loss NaN/inf | fp16 overflow; LR too high; bad data (empty targets) | Use bf16 if supported; lower LR; validate data |
| Val loss ↑, train loss ↓ | Overfitting; duplicates; too many epochs/rank | Early stopping; more/diverse data; lower rank |
| Great val, poor test | Leakage in val or distribution shift | Audit (Section 4.6); OOD slices |
| Tuned worse than baseline prompt | Weak data; wrong task fit; train on prompts | Read failures; verify masking; improve data first |
| Valid JSON ↓ after tuning | Truncated targets in data; max_len too small | Token-length histogram; raise max_len |
| General ability dropped | LR/epochs too high; narrow data | Lower LR; mix in general instruction data; smaller rank |
| OOM | Sequence length/batch; no checkpointing; fp32 somewhere | Reduce micro-batch + accumulate; enable checkpointing; measure peak memory |
| Different results run to run | Seeds, nondeterministic kernels, data order | Fix seeds; accept small variance; use multiple seeds and report spread |
| Batched generation wrong | Right-padding in decoder-only generation | `padding_side="left"` |
| Merged model differs from adapter model | Merge into wrong precision/quantized weights | Merge into original bf16 base; re-run eval on artifact |

---

## 19. Licensing and data privacy

> **Not legal advice.** These are engineering checklists. Final decisions need your organisation's legal, compliance and data-protection functions. Licenses and provider terms change — `VERIFY` every item against the current text.

### 19.1 Three separate legal objects

```mermaid
flowchart LR
    A["1. Base model license<br/>(weights you start from)"] --> X["Your fine-tuned model<br/>or adapter"]
    B["2. Training data rights<br/>(ownership, contracts, privacy law)"] --> X
    C["3. Terms of any model whose<br/>OUTPUTS you use as training data"] --> X
    X --> U["Permitted uses, distribution,<br/>obligations"]
```

### 19.2 Base model license checklist
| Question | Why it matters |
|---|---|
| Which license applies to **this exact model size and revision**? | Families mix licenses across sizes (verify the model card) |
| Is commercial use allowed? Any user-count or revenue thresholds? | Some community licenses add thresholds or special conditions |
| Acceptable-use policy constraints? | Often binding on your downstream use |
| Are derivative works (fine-tunes, adapters) allowed, and under what terms? Naming/attribution obligations? | Some licenses require attribution or specific naming for derivatives |
| Are there restrictions on using outputs to train other models? | Affects distillation/synthetic data |
| Export-control or regional restrictions? | Compliance |
| Is the license compatible with your intended distribution (internal only vs customers)? | Internal use is usually simpler than redistribution |

Typical license families you will meet: permissive (e.g., Apache-2.0, MIT), "community"/custom licenses with conditions, and research-only licenses. Do **not** assume "open weights" means "unrestricted".

### 19.3 Company data as training data

| Check | Detail |
|---|---|
| **Ownership and contractual rights** | Data from OEM customers, suppliers or end clients (in your case multiple OEM and Tier-1 relationships) is typically governed by NDAs and contracts. **Assume you may NOT train on it unless a contract or written approval says so.** Same for code and specs under customer IP terms. |
| **Personal data** | Names, emails, employee IDs, VINs linked to persons, location traces. Privacy law (e.g., GDPR where applicable) requires a legal basis, purpose limitation, minimization and the ability to honor rights such as deletion. Weights complicate deletion. |
| **Secrets** | API keys, credentials, internal URLs in tickets/logs/code. Scrub; training can memorize and regurgitate. |
| **Classification** | Confidential/restricted data entering weights loses access control (Section 17). Train only data whose most permissive audience equals the model's audience. |
| **Third-party documents** | Standards (ISO/AUTOSAR text), vendor docs, copyrighted material: license may forbid copying/derivative use. |
| **Retention** | Training sets are copies of sensitive data; apply retention and access policies; log who accessed them. |
| **Where it runs** | Cloud GPU rental sends data to a third party: needs a data-processing agreement and policy approval. On-prem GPUs avoid this (Track 9). |
| **Memorization/extraction risk** | Models can reproduce training strings, especially rare, duplicated, or long ones. Deduplicate, scrub, and test with extraction probes before release. |
| **EU AI Act and similar regulation** | Depending on use, obligations may apply to providers/deployers (`VERIFY` with legal). |

### 19.4 Using another model's outputs as training data (distillation, synthetic data)
| Question | Action |
|---|---|
| Do the provider's terms allow using outputs to train another model? | Read the current terms. Some providers prohibit using outputs to develop competing models or to train models at all, or limit it by tier. **Do not assume.** |
| Does the output include customer data you sent in the prompt? | Then training-data rights for that input still apply |
| Are generated outputs copyrightable/ownership clear? | Jurisdiction-dependent; ask legal |
| Does the open-weight model's own license restrict use of its outputs? | Check (some licenses have conditions on output use for training) |
| Can you avoid the issue? | Prefer **programmatic synthetic data** (like Lab 1) and human-written data where possible |

### 19.5 Hosted LLM as judge or teacher (hosted proprietary models)
- Treat each call as **sending data to a processor**. Confirm an organisation's agreement, data-retention and training-use terms for the exact product/API in use (`VERIFY` current provider terms).
- Use synthetic or de-identified data for judges when approvals are pending.
- Log what was sent (audit).

### 19.6 Governance checklist before any training run

```text
[ ] Use case approved by owner; decision record exists (Section 21.1)
[ ] Base model license reviewed for this size/revision and intended use
[ ] Every data source listed with owner, contract basis, classification
[ ] Personal data and secrets removed or legally cleared
[ ] No customer/OEM-confidential data unless explicitly permitted in writing
[ ] Outputs-as-training-data terms checked (if applicable)
[ ] Training location approved (on-prem or approved processor)
[ ] Dataset card + hash stored; retention period set
[ ] Memorization/extraction probe planned
[ ] Model audience <= data audience (no privilege escalation through weights)
[ ] Model card and approval path defined
```

### 19.7 Assessment
1. A colleague wants to fine-tune on Jira tickets from an OEM project. List what you must establish before touching the data.
2. Why is "the model is open-weight" not enough to decide commercial use?
3. Why can data deletion requests be problematic after fine-tuning, and what design choice avoids the problem?

---

## 20. Integrated cross-track projects

### 20.1 Project Alpha — "Model Change-Control Pipeline" (Capstone; Tracks 6 + 7 + 9)

```mermaid
flowchart LR
    DATA["Versioned datasets<br/>(Track 6 M3/M4)"] --> TR["Training job<br/>(Track 6 M5-M10; GPU: Track 9)"]
    TR --> ART["Adapter + model card"]
    ART --> CI["Eval gate in CI<br/>(Track 6 M11-M14; CI/CD: Track 7)"]
    CI --> REG["Model registry"]
    REG --> SRV["vLLM / engine with adapter<br/>(Tracks 2, 7, 9)"]
    SRV --> GW["Gateway with routing + audit<br/>(Track 7)"]
    GW --> UI["Open WebUI / desktop app<br/>(Tracks 4, 8)"]
    UI --> FB["Feedback + incidents"]
    FB -->|"golden incidents become tests"| CI
```
**Deliverables:** pipeline scripts, one release unit with full lineage, gate report, rollback demonstration.

### 20.2 Project Beta — "Knowledge assistant: RAG + format tuning" (Tracks 5 + 6)
Build a small RAG over synthetic engineering documents (Track 5). Measure answer correctness and citation format. Fine-tune only the answer/citation **format**. Show with Lab 2 logic that facts still come from retrieval. Compare four configurations (prompt-only, RAG, RAG + tuned format, tuned without RAG).

### 20.3 Project Gamma — "Reliable tool calls for agents" (Tracks 3 + 4 + 6)
Take 10 tools used by a Hermes agent profile. Measure tool-call validity and argument accuracy with a prompt-only small local model. Generate synthetic tool-call data **from the tool schemas** (programmatic oracle). Fine-tune. Evaluate with schema validation and execution in a sandbox. Decide if tuning beats better tool descriptions (Track 4 skills).

### 20.4 Project Delta — "Provider switching with evaluation" (Tracks 6 + 8)
In the desktop-app harness, add the tuned local model as a provider next to the hosted cloud LLM. Use your eval suite to compare providers per task type and route accordingly. Keep Open WebUI/Hermes replaceable: the eval harness must depend only on a provider interface (OpenAI-compatible or your own), not on a specific tool.

### 20.5 Dependencies for the whole program

| Before | Needed from |
|---|---|
| Lab 1 training | Track 1 basics, GPU access (Track 9 or cloud with approved data) |
| M10 deployment questions | Track 2 (serving), Track 9 (hardware) |
| M14–M15 CI/CD and registry | Track 7 |
| Project Beta | Track 5 completed |
| Project Gamma | Track 3 |
| Project Delta | Track 8 |

---

## 21. Templates

### 21.1 Decision record (use for every fine-tuning proposal)

```text
DR-<id>  <title>   Date:   Owner:
Context: problem, users, volume, constraints (privacy, latency, hardware)
Success criteria: metric, threshold, how measured (EVAL-SPEC id)
Options considered: prompt-only | RAG | RAG + prompt | LoRA fine-tune | bigger model | hosted model
Baseline results (with CIs): ...
Decision: ...
Rationale: gap type (instruction / knowledge / behavior / capability / cost)
Risks: forgetting, leakage, licensing, maintenance
Data rights: sources, approvals (Section 19.6)
Cost estimate: training, serving, maintenance, break-even (Section 2.5)
Rollback plan: ...
Review date / triggers for re-evaluation: new base model, spec change, drift
Approvals: owner / security / legal
```

### 21.2 Run record (JSON)

```json
{"run_id": "r-2026-12-xx-01",
 "base_model": "<id>", "base_revision": "<commit hash>",
 "dataset": {"version": "v1.0", "sha256": {"train": "...", "val": "..."}},
 "code_commit": "...", "libs": "requirements.lock.txt sha256 ...",
 "hparams": {"r": 16, "alpha": 32, "lr": 2e-4, "epochs": 2, "bs_eff": 16, "seed": 0},
 "hardware": "GPU model, VRAM, driver", "wall_s": 0, "tokens_per_s": 0, "peak_mem_gb": 0,
 "val": {"loss": 0.0}, "artifact_sha256": "..."}
```

### 21.3 Weekly study log
```text
Week:   Module(s):   Hours:
What I can now explain without notes:
What I could not explain / got wrong:
Lab status:
Questions for the instructor:
```

---

## 22. Progress handoff (paste at the start of a new Track 6 chat)

```text
TRACK 6 HANDOFF  (date: ____ )
Position: Module __ / 15, Lab 1 stage __, Lab 2 stage __
Diagnostic: Q1..Q6 answered? starting level (A/B/C): __
Gates passed: M__, M__, ...
Demonstrated competencies:
  - ...
Weak areas to revisit:
  - ...
Artifacts available: dataset v__, adapter v__, eval-spec id __, run records __
Open questions:
  - ...
Environment: GPU __, VRAM __, OS __, library versions (pip freeze hash) __
Next step requested: Assess Module __ / continue Module __ / debug __
```

---

## 23. Glossary

| Term | Meaning |
|---|---|
| Adapter | Small set of trained weights attached to a frozen base model |
| Alpha ($\alpha$) | LoRA scaling numerator; update scaled by $\alpha/r$ |
| bf16 / fp16 | 16-bit floating point formats (bf16 has fp32's exponent range) |
| Catastrophic forgetting | Loss of earlier capabilities after training on new data |
| Chat template | Model-specific formatting of roles and special tokens |
| Contamination | Evaluation data present in training/pretraining data |
| Double quantization | Quantizing the quantization constants |
| DPO | Direct Preference Optimization, a preference-tuning method |
| Gradient checkpointing | Recompute activations in backward pass to save memory |
| Gradient accumulation | Sum gradients over several micro-batches before one optimizer step |
| Group split | Splitting so related items stay in the same split |
| Intrinsic rank | Low effective dimensionality of useful weight updates |
| Kappa | Chance-corrected agreement between raters |
| LoRA / QLoRA | Low-rank adaptation / LoRA over a 4-bit quantized base |
| Loss masking | Ignoring prompt tokens in the loss (label −100) |
| MFU | Model FLOPs utilization: achieved / peak FLOP/s |
| NF4 | 4-bit NormalFloat data type |
| OOD | Out-of-distribution; here, held-out template families or sources |
| Paged optimizer | Optimizer state paged between GPU and CPU memory |
| PEFT | Parameter-efficient fine-tuning |
| Perplexity | $\exp$(average negative log-likelihood) |
| PTQ / QAT | Post-training quantization / quantization-aware training |
| Release unit | Base + adapter + prompt + serving config as one versioned deployable |
| SFT | Supervised fine-tuning |
| Wilson interval | Confidence interval for proportions, robust near 0 and 1 |

---

## 24. References (all `VERIFY` current versions/URLs)

**Papers**

- Hu et al., *LoRA: Low-Rank Adaptation of Large Language Models*, arXiv:2106.09685
- Dettmers et al., *QLoRA: Efficient Finetuning of Quantized LLMs*, arXiv:2305.14314
- Aghajanyan et al., *Intrinsic Dimensionality Explains the Effectiveness of Language Model Fine-Tuning*, arXiv:2012.13255
- Liu et al., *DoRA: Weight-Decomposed Low-Rank Adaptation*, arXiv:2402.09353
- Kalajdzievski, *A Rank Stabilization Scaling Factor for Fine-Tuning with LoRA* (rsLoRA), arXiv:2312.03732
- Liu et al., *Few-Shot Parameter-Efficient Fine-Tuning is Better and Cheaper than In-Context Learning* (IA3), arXiv:2205.05638
- Houlsby et al., *Parameter-Efficient Transfer Learning for NLP*, arXiv:1902.00751
- Lester et al., *The Power of Scale for Parameter-Efficient Prompt Tuning*, arXiv:2104.08691
- Li & Liang, *Prefix-Tuning*, arXiv:2101.00190
- Rajbhandari et al., *ZeRO: Memory Optimizations Toward Training Trillion Parameter Models*, arXiv:1910.02054
- Zhou et al., *LIMA: Less Is More for Alignment*, arXiv:2305.11206
- Zheng et al., *Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena*, arXiv:2306.05685
- Biderman et al., *LoRA Learns Less and Forgets Less*, arXiv:2405.09673
- Gekhman et al., *Does Fine-Tuning LLMs on New Knowledge Encourage Hallucinations?*, arXiv:2405.05904
- Berglund et al., *The Reversal Curse*, arXiv:2309.12288

**Official documentation to consult (current versions)**

- Hugging Face: Transformers, PEFT, TRL, Datasets, Accelerate (huggingface.co/docs)
- bitsandbytes documentation
- PyTorch (pytorch.org)
- vLLM documentation (LoRA adapter serving section)
- EleutherAI lm-evaluation-harness (GitHub)
- Model cards and license texts of every model you use
- Terms of service/data-processing terms of every hosted provider you send data to

---

## 25. How this document ties to the Project Instructions

| Project requirement | Where satisfied |
|---|---|
| One subject at a time, no dumping | Modules are separate with gates (Section 4); use Section 0 loop |
| 7-step methodology | Each module: fundamentals, internals, architecture, implementation, real-world application, trade-offs, assessment |
| Five-layer architecture | Section 2 and per-module "real-world application" |
| Do not assume ML knowledge; diagnostic first | Section 6 diagnostic, starting level rule |
| Frameworks after concepts | M5–M7 before M9 |
| Verify facts, mark uncertainty | `VERIFY` markers; honesty notes at top |
| Hosted vs local models distinguished | Section 2 table, M15 candidates, Section 19.5 |
| Licensing and privacy | Section 19 |
| Progress record and handoffs | Section 4.2, Section 22 |
| Cross-track integration | Section 3 and Section 20 |

*End of document.*
