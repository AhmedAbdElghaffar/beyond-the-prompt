# Chapter 2 — How LLMs Work, for Engineers

> **Roles and depth:** AIE U · SYS U (L on hosted vs open-weight, O on sizing) · FDE U · PO A (L on hosted vs open-weight)
> **Hours:** AIE 10 · SYS 10 · FDE 10 · PO 5
> **Labs:** Lab 02 Parts A-C (AIE, SYS, FDE) · Lab 02 Parts A-B (PO)

## Why it matters for the roles

You do not need to train a model for any of the four roles. You do need an accurate mental model of what happens between a prompt going in and text coming out, because every design decision later in the book (context size, retrieval, evals, hosting, cost) follows from it. Interviewers test this with questions like "why does the model invent a requirement ID?" or "why is the private model slower with long documents?" Wrong answers here make everything else you say less credible.

| Role | What you are expected to do with this chapter |
|---|---|
| **AIE** | Choose parameters, budget context, explain failures (hallucination, truncation, format errors) from mechanics, not folklore |
| **SYS** | Size and cost the platform, defend hosted vs private choices, explain why one GPU serves N users and not 10N |
| **FDE** | Explain limits honestly to a customer, estimate cost of their workload in the first meeting, pick a model class for their constraints |
| **PO** | Explain to stakeholders what the model can and cannot do, what drives cost, and what "the model is wrong" means; own the hosted vs private decision with SYS |

## Core

### 2.1 One request, end to end

An LLM is a function that takes a sequence of tokens and returns a probability distribution over the next token. Everything else (chat, tools, agents) is software around that function.

```mermaid
sequenceDiagram
    participant App as Application
    participant Tok as Tokenizer
    participant M as Model (weights on GPU)
    participant S as Sampler
    App->>Tok: text (system + history + context + question)
    Tok->>M: token IDs [1834, 553, 9012, ...]
    Note over M: PREFILL: process all prompt tokens in parallel,<br/>fill the KV cache
    loop DECODE: one token per step
        M->>S: scores (logits) for every vocabulary entry
        S->>M: chosen token (temperature, top-p)
        Note over M: append token, reuse KV cache
    end
    M->>Tok: generated token IDs
    Tok->>App: text (+ usage: input/output token counts)
```

Four facts to take away:

1. **The unit is the token**, not the word or character. Cost, limits and speed are all counted in tokens.
2. **There are two phases.** *Prefill* reads the whole prompt in parallel (fast per token, limited by compute). *Decode* produces output one token at a time (slow per token, limited by memory bandwidth). Long prompts make the first token late; long outputs make the whole answer slow.
3. **The model has no memory between requests.** "Chat history" is the application re-sending previous messages every time. Whatever the model "knows" about this conversation is exactly what is in the prompt.
4. **Output is sampled.** At each step the model scores every possible next token; a sampler picks one. The same prompt can produce different outputs.

### 2.2 Tokens and why they set cost and limits

A tokenizer splits text into pieces from a fixed vocabulary (typically tens of thousands to a few hundred thousand entries), built by an algorithm such as byte-pair encoding that merges frequent character sequences. Common English words are often one token; rare words, IDs, code, hex and many non-Latin scripts take more tokens per character.

| Text | Why token count matters |
|---|---|
| `The software shall open the contactors.` | Prose: roughly 3-4 characters per token in English [VERIFY with your tokenizer] |
| `PRJ-A-SWR-017, PRJ-A-SWR-018` | IDs fragment into many tokens: more cost, and more chances for the model to produce a plausible but wrong ID |
| `0x7F 0x3A 0x00` | Hex dumps are expensive and the model has weak intuition for them |
| Arabic, German compound words | Often more tokens per word than English |

Each model family has its **own** tokenizer; counts from one do not transfer exactly to another. Providers bill input and output tokens separately, usually with output priced several times higher than input [VERIFY yyyy-mm current price lists]. The formula you will use constantly:

```
cost/request = input_tokens × price_in / 1e6 + output_tokens × price_out / 1e6
monthly cost = cost/request × requests/day × working days
```

In retrieval-heavy assistants, **input dominates**: a 6,000-token prompt with a 500-token answer spends most of its money on context. Prompt caching (provider-side reuse of a stable prompt prefix) can cut the input part substantially, and the discount and rules differ per provider [VERIFY]. Lab 02 Part A makes you compute this for the Northwind assistant.

### 2.3 Embeddings: meaning as geometry

The first step inside the model maps each token ID to a vector (an *embedding*) of a few thousand numbers. Training arranges these vectors so that tokens used in similar contexts end up near each other. Separate **embedding models** do the same for whole sentences or chunks: one vector per text, where nearby vectors mean similar meaning.

This is the basis of semantic search in Chapter 5. Two properties to remember now:

- Similarity is measured with cosine similarity (or dot product on normalized vectors). It captures **topic and phrasing**, not truth.
- Embeddings are weak at **exact identifiers and numbers**: `PRJ-A-SWR-017` and `PRJ-A-SWR-071`, or `0x77` and `0x78`, can be almost identical vectors. This is why Chapter 5 combines vector search with keyword search.

### 2.4 Attention and the Transformer, at the level you need

Modern LLMs are Transformers: a stack of identical layers (dozens in typical models). Each layer has two parts:

- **Attention:** every token computes how relevant every earlier token is to it and mixes in their information. This is how "it" finds its noun, and how a question finds the relevant line in a long document.
- **Feed-forward network:** a per-token computation where much of the learned "knowledge" is stored.

Mechanically, attention computes for each token a *query* vector and for each earlier token a *key* and a *value*. Relevance = query · key, normalized with softmax; output = weighted sum of values. Many attention "heads" run in parallel, each learning different relations.

Two engineering consequences matter more than the math:

1. **Attention looks back over the whole context**, so cost grows with context length. Naively, attention compute grows with the square of the sequence length; inference engines use optimized kernels, but long contexts are still expensive in memory and time.
2. **The KV cache.** During decoding, keys and values of past tokens do not change, so the engine stores them instead of recomputing. That cache lives in GPU memory and grows with *context length × concurrent requests*. It is usually the reason a GPU that easily holds the model cannot serve many long conversations at once (2.8).

> Analogy for embedded engineers: the KV cache is like a per-connection receive buffer. One connection is cheap; a thousand long-lived connections exhaust RAM even though the code size did not change. Where the analogy breaks: the buffer size here is not configured per message but grows with every token generated.

### 2.5 Context window: the model's whole world

The **context window** is the maximum number of tokens (input + output) per request. Modern models offer from a few thousand to hundreds of thousands or more [VERIFY per model]. Three practical rules:

1. **Bigger is not free.** More context = more cost, slower first token, more GPU memory.
2. **Bigger is not perfect.** Models use information at the start and end of long contexts more reliably than in the middle, and accuracy on "find the fact" tasks drops with length and distractors. Test it on your own documents; do not trust a headline number.
3. **Overflow is silent unless you handle it.** When history plus context exceeds the window, the application (not the model) must decide what to drop: oldest turns, a summary, fewer retrieved chunks. Many "the assistant forgot what I said" bugs are truncation policies.

This is why Chapter 5 retrieves *a few good chunks* instead of pasting whole specifications.

### 2.6 How a model becomes an assistant: the training stages

| Stage | Data | Result | What it means for you |
|---|---|---|---|
| **Pretraining** | Huge amounts of public text and code; objective: predict the next token | A *base model*: completes text, broad knowledge, no notion of "assistant" | Knowledge has a cutoff date and gaps; your internal documents were never in it |
| **Instruction tuning (SFT)** | Curated prompt → good answer pairs | Follows instructions, uses a chat format | Behaviour (format, tone, refusals) is learned here |
| **Preference tuning** (e.g. RLHF, DPO and variants) | Human or AI preferences between answers | More helpful, safer, more consistent | Why models are polite, hedge, refuse some things |
| **Tool-use / reasoning tuning** | Traces with tool calls, step-by-step reasoning | Can call functions, plan, "think" before answering | Quality of tool calling differs a lot between models (Chapter 4) |

**Knowledge vs behaviour** is the most useful distinction in the whole book:

- Missing **knowledge** (your specs, your Jira, last week's decisions) → give it to the model at request time: retrieval (Chapter 5) or tools (Chapter 4).
- Wrong **behaviour** (format, style, a domain-specific procedure) → first prompts and examples, then evaluation, and only rarely fine-tuning (Chapter 6).

Fine-tuning a model on your documents to "teach it the facts" is usually the wrong tool: it is expensive, hard to update, cannot enforce access control, and does not give citations.

**Chat templates.** Under the hood, "system", "user" and "assistant" messages are flattened into one token sequence with special marker tokens, using a model-specific template. APIs hide this, but it explains two things: system instructions are only text with higher *trained* priority, not an enforced boundary (Chapter 8), and running an open-weight model with the wrong template quietly degrades it.

### 2.7 Why models hallucinate

A model produces the most plausible continuation of the text it has, given what it learned. It has no built-in check against a source of truth. When the prompt does not contain the answer, the most plausible continuation is often a fluent, confident fabrication: a requirement ID with the right format, a function that "should" exist in the API, a standard clause number.

Causes you can act on:

| Cause | Mitigation (chapter) |
|---|---|
| Answer not in context | Retrieval or tools that fetch it (4, 5) |
| Answer in context but buried | Fewer, better chunks; ask for quotes with source IDs (5) |
| Model asked for exact identifiers from memory | Never; look them up via tools and validate (4) |
| Ambiguous question | Clarifying question, or answer with stated assumptions (4) |
| Format pressure ("always give 5 items") | Allow "not found" and "I don't know" in the prompt and the schema (4, 6) |
| No measurement | Golden sets with "should abstain" cases (6) |

Hallucination is not fixed by a better prompt alone; it is managed by **grounding plus verification plus evaluation**.

### 2.8 Sampling: temperature, top-p, determinism

At each decode step the model outputs a score (logit) per vocabulary entry. Softmax turns scores into probabilities; the sampler picks one.

- **Temperature** divides the scores before softmax. Low (→ 0) sharpens toward the top token (greedy at 0); high flattens and adds variety.
- **Top-p (nucleus)** keeps only the smallest set of tokens whose probabilities sum to p, then samples among them. It removes the long tail of unlikely tokens.
- **Max tokens** caps output length (and cost). A response cut by the cap is not an error from the API's point of view; check the finish reason.

```python
# [EDU] the core of a sampler (full version in labkit/tools/sampling.py)
import math, random
def softmax(logits, t):
    if t <= 0:
        best = max(range(len(logits)), key=logits.__getitem__)
        return [float(i == best) for i in range(len(logits))]
    m = max(x / t for x in logits)
    e = [math.exp(x / t - m) for x in logits]
    return [x / sum(e) for x in e]

probs = softmax([3.0, 2.2, 1.0], t=0.7)          # "shall", "must", "should"
token = random.Random(7).choices(range(3), weights=probs)[0]
```

Practical defaults: low temperature for extraction, classification, code and tool calling; moderate for drafting text. Some hosted models restrict or ignore sampling parameters, especially reasoning models [VERIFY per provider].

**Determinism is not guaranteed even at temperature 0.** Batching with other users' requests, floating-point summation order, hardware differences and silent model updates on the provider's side can all change outputs. Seeds help on some servers, not all. Design consequence: **store what the model produced; don't plan to reproduce it**.

### 2.9 Hosted vs open-weight models

This is the decision PO and SYS own together, and FDEs face in every customer meeting.

| | Hosted (proprietary API) | Open-weight (self-hosted or private cloud) |
|---|---|---|
| Weights | Not available; you call an API | Downloadable under a license; you run them |
| Quality on hard tasks | Usually the strongest available at a given time [VERIFY per task with your own evals] | Strong and improving; gap depends on task and size |
| Data path | Data leaves your network to the provider (terms on retention/training differ; enterprise and regional offerings exist) [VERIFY current terms] | Data can stay inside your network |
| Cost model | Pay per token; no hardware | Hardware + power + people; cost per token falls with utilization |
| Operations | Provider runs it; you handle rate limits, outages, model deprecations | You run, patch, monitor, scale it |
| Control | Model can change or be retired on the provider's schedule | You pin versions; you own updates |
| License | Terms of service | Model license: check commercial use, attribution, use restrictions, user-count thresholds [VERIFY per model and version] |

Do not confuse two different things: **hosting the agent harness or chat front end** (e.g. running your own Open WebUI or agent runtime on your server) and **hosting the model**. A company can run its whole platform on-premise and still send every prompt to a hosted model API. Chapter 7 builds a gateway that routes per request: confidential data to a local model, general questions to a hosted one.

```mermaid
flowchart TD
    Q[New AI use case] --> D{Data classification allows<br/>sending to an external provider?}
    D -- No --> L[Open-weight model on own/private infra]
    D -- Yes --> E{Hosted quality clearly better<br/>on YOUR eval set?}
    E -- Yes --> H[Hosted API, with enterprise terms]
    E -- No / equal --> C{Volume high and steady<br/>enough for own GPUs to pay off?}
    C -- Yes --> L
    C -- No --> H
    L --> R[Re-evaluate every quarter: models, prices and terms change]
    H --> R
```

### 2.10 Quantization and GPU memory

**Quantization** stores weights with fewer bits: 16-bit (fp16/bf16) as the usual baseline, 8-bit, 4-bit. Memory drops roughly in proportion; quality drops a little to noticeably, depending on model, method and task. You find out by running your eval set (Chapter 6), not by reading a blog.

Common formats you will meet: safetensors (standard for full-precision weights), GGUF (used by llama.cpp/Ollama, many quantization levels), and engine-specific quantized formats for vLLM and similar [VERIFY current support matrix].

The sizing model (Lab 02 Part C implements it):

```
weights  = parameters × bytes per parameter            (fp16 = 2, 8-bit ≈ 1, 4-bit ≈ 0.5-0.6)
KV cache = 2 × layers × kv_heads × head_dim × context × concurrent sequences × bytes per element
total    ≈ weights + KV cache + overhead (runtime, activations; plan 10-20 % and measure)
```

Example with a typical 8B shape (32 layers, 8 KV heads, head dim 128; [VERIFY] from the real model's `config.json`):

| | fp16 | 4-bit |
|---|---|---|
| Weights | ~14.9 GiB | ~4.2 GiB |
| KV cache, 8 sequences × 8k tokens (fp16 cache) | 8 GiB | 8 GiB |
| Overhead (assumption) | ~3 GiB | ~1.9 GiB |
| Total | ~26 GiB → does not fit 24 GB | ~14 GiB → fits, room for ~15 sequences at 8k |

Notice that after quantization the **KV cache is bigger than the weights**. Long contexts and many concurrent users, not model size alone, decide how many GPUs you need.

**Speed.** Decoding one sequence reads roughly all weights from GPU memory for every token, so a single-stream ceiling is about *memory bandwidth ÷ weight bytes*. Serving engines batch many users' decode steps together, so total throughput is much higher than one stream while each user sees a bit less. Two metrics matter to users: **time to first token** (prefill, grows with prompt length) and **tokens per second** during generation.

### 2.11 What the model API actually returns

Whatever provider you use, a chat completion response carries: the output (text and/or tool calls, Chapter 4), a **finish reason** (stop, length cap, tool call, content filter), and **usage** (input and output tokens, sometimes cached tokens). Log all three for every call. They are your cost data (Chapter 6), your truncation detector, and part of your audit trail (Chapter 8).

## Worked example

**Northwind Mobility (fictional) asks: "Can we use an AI assistant for requirement questions, and what will it cost?"** The FDE and the platform engineer answer in one page.

1. **Workload assumption:** 40 engineers, 10 questions/day, 22 days. Prompt: 1,500 system + 4,000 retrieved context + 500 history = 6,000 input tokens; 500 output tokens.
2. **Cost (hosted):** with placeholder prices `P_in` and `P_out` per million tokens:
   ```
   per request  = 6000·P_in/1e6 + 500·P_out/1e6
   per month    = per request × 400 × 22 = 8,800 requests
   ```
   With `P_out = 5 × P_in`, input is 6000 vs 2500 "price units": **about 70 % of the cost is input**. Halving retrieved context saves more than shortening answers. With 60 % of input cached at a 90 % discount, input cost falls by more than half [VERIFY provider caching terms].
3. **Data classification:** PRJ-A and PRJ-B specifications are confidential customer material. Customer contracts may forbid sending them to third parties. → Hosted is acceptable for general questions only; requirement content needs either an approved hosted offering or a private model.
4. **Private option sizing:** an 8B open-weight model at 4-bit on one 24 GB GPU holds weights + about 15 concurrent 8k-token sequences. Peak concurrency for 40 users is far lower (perhaps 4-6 generating at once). Risk: users pasting long specs (32k context → 4× KV cache per sequence).
5. **Quality unknown:** neither option is chosen until both run the same Northwind eval set (Chapter 6).
6. **Evidence:** every answer stores model id, prompt version, retrieved source IDs, parameters, usage and timestamp.

The output is not a recommendation yet. It is a **decision frame** with numbers and the open question that settles it (eval results). That is what a credible first answer looks like for all four roles.

## Regulated engineering

> **Regulated engineering:** In safety- and compliance-relevant work, the question is not "is the model good?" but "can we show, later, why an output was accepted?". LLM outputs are nondeterministic and models change under you, so you cannot rely on regenerating a result. Treat every AI output that enters an engineering record (a review comment, a drafted test, a traceability suggestion) as a **proposal by a tool**, accepted by a named human, with stored evidence: model and version, prompt/template version, sources used, parameters, output, reviewer, decision. Tool-qualification approaches in safety standards assume a tool whose behaviour can be characterized; for LLM-based tools that characterization is your **evaluation set plus the human review step**, not the model vendor's claims [VERIFY applicable guidance in your standard and with your assessor]. Also check the data path: specifications from one customer program are often contractually confidential from other customers and from third parties, which drives the hosted vs private decision more than model quality does.

## Lab

**`labkit/labs/lab-02-llm-behaviour.md`**

- Part A: count tokens of the Northwind specs, model the monthly cost of the assistant, add prompt caching, find the dominant cost driver.
- Part B: simulate temperature and top-p offline; optionally measure distinct answers from a real endpoint at temperature 0 and 1; write down what evidence you must store.
- Part C (AIE, SYS, FDE): size VRAM for an 8B model at fp16 and 4-bit on a 24 GB GPU; find max concurrency; check the long-context risk.
- **Apply it in a real organisation:** replace assumptions with measured usage aggregates; check whether past AI answers are reconstructable.

Expected result: a one-page cost and sizing note with explicit, dated assumptions.

## Wider view

Aware level only; read for orientation, go to Track 1 later if your role needs depth.

- **Neural network training in one paragraph.** A network is layers of matrix multiplications with non-linear functions between them. Training compares the output with the target using a loss function, computes how each weight affects the loss (backpropagation, the chain rule applied systematically), and nudges weights against that gradient (gradient descent and variants like Adam). Repeat over billions of examples. It is a large feedback loop that tunes parameters to minimize an error signal.
- **Positional information.** Attention alone ignores word order; models add position information, commonly rotary position embeddings (RoPE). Context-extension techniques stretch these to longer windows, which is one reason long-context quality varies.
- **Mixture of Experts (MoE).** Some models route each token through a subset of "expert" feed-forward blocks. Compute per token is lower than the total parameter count suggests, but **all experts must still be in memory**, so VRAM sizing uses total parameters.
- **Reasoning models.** Some models generate hidden or visible intermediate reasoning tokens before the answer. Better on multi-step problems, but slower and you pay for those tokens [VERIFY billing per provider].
- **Small vs large models.** Smaller models are cheaper and faster and can be good at narrow tasks (classification, extraction, routing). Large models are better at open-ended reasoning and following complex instructions. Many production systems use both (routing, Chapter 7).
- **Multimodal models** accept images (diagrams, screenshots, scanned PDFs) as input. Useful for legacy documents, but verify extraction accuracy on your own drawings.
- **CUDA and GPU internals.** GPUs run thousands of threads in parallel; inference is mostly matrix multiplication limited by memory bandwidth during decode. You need this at Aware level unless you go into serving optimization (Track 2 Module 4-5).

## Common mistakes

- Estimating cost from output length only; in retrieval systems input usually dominates.
- Believing a long context window means the model reads everything equally well.
- Asking the model for IDs, versions or clause numbers from memory instead of fetching them.
- Expecting temperature 0 to give byte-identical answers over time, and designing audit on that assumption.
- Fine-tuning to add knowledge that changes weekly and needs access control.
- Sizing GPUs from weights alone and forgetting the KV cache for concurrent long contexts.
- Picking hosted vs open-weight from benchmark tables instead of your own eval set and your data classification.
- Confusing "we host Open WebUI/the agent harness" with "we host the model".

## What interviewers ask

1. **"What happens when I send a prompt to an LLM?"** Tokenization; prefill over the whole prompt fills the KV cache; decode generates one token at a time, each sampled from a probability distribution; tokens are detokenized; usage is reported. The model keeps no state between requests.
2. **"Why do LLMs hallucinate, and how do you reduce it?"** They generate plausible continuations without a truth check. Reduce by grounding (retrieval, tools), allowing "not found", requiring citations and verifying them, low temperature for factual tasks, and measuring with eval sets that include "should abstain" cases.
3. **"Our assistant costs too much. Where do you look first?"** Token usage breakdown: input vs output, size of retrieved context and history, retries, prompt caching opportunities, model choice per task (routing small/large).
4. **"Why can't we just fine-tune the model on all our documents?"** Fine-tuning changes behaviour more reliably than it adds facts; it cannot enforce per-user access, gives no citations, is costly to update when documents change. Use retrieval for knowledge; fine-tune only for narrow behaviour after prompts and evals show a need.
5. **"How much GPU do we need to run an 8B model for 50 users?"** Weights by quantization, plus KV cache = f(layers, KV heads, head dim, context, concurrent sequences), plus overhead; estimate realistic peak concurrency, not user count; then measure with a load test.
6. **"Hosted or private model for this customer?"** Start from data classification and contracts, then quality on their eval set, then volume and cost, then operations capacity. Often hybrid with a gateway.
7. **"Is temperature 0 deterministic?"** Not guaranteed: batching, numerics and provider updates. Store outputs and metadata; don't rely on regeneration.
8. **"What is the KV cache and why should a platform engineer care?"** Stored attention keys/values for past tokens; grows with context × concurrency; often the real limit on concurrent users per GPU.

## If you are newer

Focus on 2.1, 2.2, 2.5, 2.7, 2.8 and the hosted vs open-weight table. Do Lab 02 Parts A and B fully; they are the fastest way to make these ideas concrete. Skip the attention mechanics on first reading. If "memory bandwidth" is unfamiliar: it is how many bytes per second the GPU can read from its memory, and for generating text it matters more than raw compute.

## Go deeper

| Topic | Track file | Section |
|---|---|---|
| Tokens, tokenization, embeddings | `tracks/track-01-ai-ml-llm-fundamentals.md` | M7 |
| Context windows, positional encoding, KV cache preview | `tracks/track-01-ai-ml-llm-fundamentals.md` | M8 |
| Pretraining, instruction tuning, knowledge vs behaviour, hallucination | `tracks/track-01-ai-ml-llm-fundamentals.md` | M9 (Section 7-9) |
| Inference, sampling, structured output | `tracks/track-01-ai-ml-llm-fundamentals.md` | M10 |
| Parameter counting and memory | `tracks/track-01-ai-ml-llm-fundamentals.md` | M11 |
| Attention and Transformers (Wider view) | `tracks/track-01-ai-ml-llm-fundamentals.md` | M6 |
| Proprietary vs open-weight decision | `tracks/track-02-llm-engineering-and-deployment.md` | Module 1 (1.1-1.5) |
| Formats and quantization | `tracks/track-02-llm-engineering-and-deployment.md` | Module 3 |
| Prefill vs decode, what occupies VRAM | `tracks/track-02-llm-engineering-and-deployment.md` | Module 4 (4.3-4.4) |
| KV cache formula, batching, concurrency | `tracks/track-02-llm-engineering-and-deployment.md` | Module 9 (9.1-9.3) |
| GPU sizing method | `tracks/track-02-llm-engineering-and-deployment.md` | Module 11 (11.1-11.3) |
