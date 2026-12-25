# Track 2 — LLM Engineering and Deployment

> **Fast-Track map (added 2026-12-20; see `book/`):**
> - **Roles (see `book/Appendix-A-Role-Guide.md`):** AIE U · SYS O (model choice, sizing, serving) · FDE U · PO A (cost only)
> - **Must (book week 1, chapter 2):** Module 1 — Proprietary vs open-weight (1.1-1.3, 1.5); Module 3 — Formats and quantization (3.1-3.3, 3.5); Module 4 — GPU/VRAM (4.3 prefill vs decode, 4.4 what occupies VRAM); Module 9 — KV cache, batching, concurrency (9.1-9.3, Little's Law); Module 11 — GPU sizing (11.1-11.3 method, memory model, `sizing.py`).
> - **Should (book week 5, chapter 7):** Module 6 — Ollama and local inference; Module 7 — vLLM and NVIDIA NIM (overview); Module 8 — Model serving architecture (8.5 minimal gateway lab); Module 10 — Latency/throughput metrics (10.1, 10.4); Module 12 — Local vs cloud vs hybrid; Module 13 — Benchmarking and model selection.
> - **Later (long-term depth):** Module 2 — Architectures and parameter counting (beyond 2.2); Module 4.5 — CUDA fundamentals; Module 5 — Inference internals; Module 9.4 — prefill/decode interference; Module 11.4-11.6 (performance sanity check, infrastructure checklist, sizing report) when a real GPU purchase is on the table.
### Master Reference for the AI Systems Engineering Program

> **Audience:** engineers following the AI roles program · **Program:** AI Systems Engineering (9 tracks) · **Track position:** Layer 4 — Model Serving
> **Document status:** v1.0, written 2026-12-05. Treat all model names, versions, prices, licenses and GPU specs as **time-sensitive**. Every such item is marked `[VERIFY]` and must be checked against official documentation before a decision is made.
> **Purpose:** One self-contained plan so the learning can continue even if a chat session is cut off. Paste this file (or its relevant section) into any new Track 2 conversation to restore context instantly.

---

## Table of Contents

0. [How to use this document](#0-how-to-use-this-document)
1. [Where Track 2 sits in the program](#1-where-track-2-sits-in-the-program)
2. [Expected outcomes and competency checklist](#2-expected-outcomes-and-competency-checklist)
3. [Diagnostic assessment and placement](#3-diagnostic-assessment-and-placement)
4. [Learning sequence (13 modules)](#4-learning-sequence-13-modules)
5. [Environment and required libraries](#5-environment-and-required-libraries)
6. [Module 1 — Proprietary vs open-weight LLMs](#module-1--proprietary-vs-open-weight-llms)
7. [Module 2 — Architectures, families, parameters, weights](#module-2--model-architectures-families-parameters-and-weights)
8. [Module 3 — Model formats and quantization](#module-3--model-formats-and-quantization)
9. [Module 4 — GPU architecture, VRAM, bandwidth, CUDA](#module-4--gpu-architecture-vram-memory-bandwidth-and-cuda-fundamentals)
10. [Module 5 — Local LLM execution and inference internals](#module-5--local-llm-execution-and-inference-internals)
11. [Module 6 — Ollama and other local inference tools](#module-6--ollama-and-other-local-inference-solutions)
12. [Module 7 — vLLM and NVIDIA NIM](#module-7--vllm-and-nvidia-nim)
13. [Module 8 — Model serving and inference architecture](#module-8--model-serving-and-inference-architecture)
14. [Module 9 — Context length, KV cache, batching, concurrency](#module-9--context-length-kv-cache-batching-and-concurrency)
15. [Module 10 — Latency, throughput, optimization](#module-10--latency-throughput-and-performance-optimization)
16. [Module 11 — GPU sizing and infrastructure planning](#module-11--gpu-sizing-and-infrastructure-planning)
17. [Module 12 — Local vs cloud vs hybrid architectures](#module-12--local-vs-cloud-vs-hybrid-deployment-architectures)
18. [Module 13 — Benchmarking and model selection](#module-13--model-benchmarking-and-selection)
19. [Capstone: Track 2 integrated project](#capstone-track-2-integrated-project)
20. [Cross-track dependency map](#cross-track-dependency-map)
21. [Embedded-engineering analogies](#embedded-engineering-analogies-cheat-sheet)
22. [Glossary](#glossary)
23. [Verification checklist and official sources](#verification-checklist-and-official-sources)
24. [Progress tracker and handoff template](#progress-tracker-and-handoff-template)

---

## 0. How to use this document

**Teaching rule for the instructor (AI tutor):** one module per session, following the project methodology:

1. Fundamentals → 2. Technical internals → 3. Architecture (five-layer placement) → 4. Practical implementation → 5. Company application → 6. Engineering trade-offs → 7. Assessment.

**Suggested rule for deep study (outside the time-boxed book):** do not advance to the next module until the module's *gate questions* are answered correctly and the lab runs.

**Hardware rule:** no hardware number is ever given without stated assumptions (model, precision, context length, concurrency, overhead, GPU, utilization target). All sizing in this document uses the calculator in [Module 11](#module-11--gpu-sizing-and-infrastructure-planning) so assumptions are explicit and reproducible.

**Fact rule:** numbers inside worked examples are *illustrations of the method*, not recommendations. Verify real values from the model's `config.json`, the vendor datasheet and official docs.

**Overlap rule (avoid duplication across tracks):**

| Topic | Taught fully in | Track 2 only covers |
|---|---|---|
| Transformer math, embeddings, attention theory | Track 1 | What it implies for memory and speed |
| Production hardening, K8s, SSO, CI/CD | Track 7 | Serving architecture basics |
| Full GPU/CUDA/multi-GPU/networking infra | Track 9 | Fundamentals needed to size and run one node |
| Fine-tuning, LoRA, eval datasets | Track 6 | How to load and serve adapters; benchmarking basics |
| RAG pipelines | Track 5 | How context length affects serving |
| Agents, tool calling loops | Track 3 | Tool-calling support in serving engines |
| Open WebUI / Hermes configuration | Track 4 | How they connect to an OpenAI-compatible endpoint |
| Desktop harness, provider switching | Track 8 | The API contract the harness will call |

---

## 1. Where Track 2 sits in the program

### 1.1 Nine tracks and their relationships

```mermaid
flowchart TD
    T1["Track 1<br/>AI/ML/LLM Fundamentals"] --> T2["Track 2<br/>LLM Engineering & Deployment<br/>(THIS TRACK)"]
    T2 --> T3["Track 3<br/>AI Agent Engineering"]
    T2 --> T5["Track 5<br/>Advanced RAG"]
    T2 --> T6["Track 6<br/>Specialization / Fine-Tuning / Eval"]
    T2 --> T9["Track 9<br/>Local AI Platform & Infrastructure"]
    T3 --> T4["Track 4<br/>Hermes & Open WebUI"]
    T3 --> T8["Track 8<br/>AI Harness & Desktop App"]
    T5 --> T7["Track 7<br/>Production AI & Enterprise Architecture"]
    T6 --> T7
    T9 --> T7
    T4 --> T7
    T8 --> T7
    classDef sep stroke-dasharray: 5 5,fill:#f6f6f6,color:#555;
```

### 1.2 Five-layer reference architecture and Track 2's footprint

```mermaid
flowchart TB
    subgraph L1["Layer 1 — Employee Interface"]
        OW["Open WebUI"]
        DA["Desktop app (Track 8)"]
        IDE["IDE integrations"]
    end
    subgraph L2["Layer 2 — API Gateway & Identity"]
        GW["FastAPI / API gateway"]
        SSO["SSO · RBAC · Audit"]
    end
    subgraph L3["Layer 3 — AI Orchestration"]
        HM["Hermes / agent runtimes"]
        MCP["MCP · tools · memory"]
    end
    subgraph L4["Layer 4 — Model Serving   ★ TRACK 2 ★"]
        HOST["Hosted LLM (cloud provider)"]
        OLL["Ollama"]
        VLLM["vLLM"]
        NIM["NVIDIA NIM"]
        FT["Fine-tuned / adapter models"]
    end
    subgraph L5["Layer 5 — Enterprise Data"]
        VDB["Vector DB"]
        DOCS["Docs · repos · Jira · Confluence"]
    end
    L1 --> L2 --> L3 --> L4
    L3 --> L5
    L4 -. "OpenAI-compatible API contract" .- L3
```

**Key cross-layer interaction for this track:** Layers 2 and 3 should talk to Layer 4 through **one stable API contract** (OpenAI-compatible `/v1/chat/completions` is the de facto standard that vLLM, Ollama and NIM expose). This is what keeps models replaceable and prevents the current tools from becoming permanent dependencies.

> A hosted cloud LLM is a **hosted** model: you call it over an API. Its weights cannot be downloaded or run on own GPUs. Everything in Track 2 about local serving applies to **open-weight** models only. The architecture must support both behind one gateway.

---

## 2. Expected outcomes and competency checklist

By the end of Track 2, the learner can (tick when demonstrated in a lab or assessment):

**Conceptual**

- [ ] Explain the difference between open-weight, open-source, and proprietary models, including license and data-privacy consequences.
- [ ] Read a model's `config.json` and derive parameter count, weight size and KV-cache per token by hand.
- [ ] Explain quantization (bits, groups, scales) and its quality/speed/memory trade-off.
- [ ] Explain why decode is memory-bandwidth-bound and prefill is compute-bound.
- [ ] Narrate everything that happens from "model file on disk" to "token streamed to client".
- [ ] Explain PagedAttention, continuous batching, prefix caching, speculative decoding.

**Practical**

- [ ] Run a small model with Hugging Face Transformers, llama.cpp/Ollama and vLLM.
- [ ] Expose an OpenAI-compatible endpoint and call it from Python.
- [ ] Benchmark TTFT, TPOT, throughput under concurrency and plot the curve.
- [ ] Build a sizing calculator and justify a GPU choice with explicit assumptions.
- [ ] Run a small internal evaluation comparing two models on company-style tasks.

**Architectural**

- [ ] Draw and defend a hybrid (hosted + local) architecture with routing rules.
- [ ] Produce a break-even analysis (hosted API vs owned GPUs) with stated assumptions.
- [ ] Specify Layer 4 requirements that Tracks 3, 4, 5, 7, 8, 9 can rely on.

---

## 3. Diagnostic assessment and placement

Ask **one question at a time**. Record answers in the tracker (Section 24). The goal is to calibrate depth, not to grade.

| # | Area | Question | What a strong answer shows |
|---|---|---|---|
| D1 | LLM mechanics | What happens between sending a prompt and receiving the first token? | Tokenization → embeddings → N transformer layers → logits → sampling; mentions attention and KV cache |
| D2 | Python | Write/describe an async function that calls an HTTP API and streams the response. Have you used `venv`, `pip`, `asyncio`, `FastAPI`? | Comfortable with async, packaging, type hints |
| D3 | Linux | Do you use Linux regularly? SSH, `systemd`, `journalctl`, permissions, `tmux`, package managers? | Can administer a server unattended |
| D4 | Containers | Have you used Docker/Compose? GPU passthrough (`--gpus`)? | Can run and debug containers |
| D5 | GPUs | What limits a GPU's speed running an LLM: compute (FLOPs) or memory? What is VRAM used for besides weights? | Mentions bandwidth, KV cache, activations |
| D6 | Hands-on | What have you built so far with a chat front end or agent runtime? Which model backend does it call and how? | Establishes a real baseline for applying the track |

### 3.1 Placement rules

| Result | Starting point |
|---|---|
| Weak on D1 | Insert a 30-minute **Track 1 bridge** (tokens → attention → KV cache) before Module 1 |
| Weak on D2–D4 | Add **Lab 0** (Python/Linux/Docker readiness) before Module 5 |
| Weak on D5 | Spend extra time in Module 4 (roofline model) |
| Strong overall | Compress Modules 1–3 into one session; spend saved time on Modules 9–11 |

**Assumption to confirm:** the learner has strong systems fundamentals (for embedded engineers: C/C++, memory maps, bandwidth, schedulers, real-time budgets). These transfer directly to GPU memory hierarchy and batching/scheduling concepts. Python/Linux/Docker depth is **not** assumed until the diagnostic confirms it.

---

## 4. Learning sequence (13 modules)

```mermaid
flowchart LR
    M1["1. Proprietary vs<br/>open-weight"] --> M2["2. Architectures,<br/>params, weights"]
    M2 --> M3["3. Formats &<br/>quantization"]
    M3 --> M4["4. GPU, VRAM,<br/>bandwidth, CUDA"]
    M4 --> M5["5. Local inference<br/>internals"]
    M5 --> M6["6. Ollama &<br/>local tools"]
    M6 --> M7["7. vLLM &<br/>NIM"]
    M7 --> M8["8. Serving<br/>architecture"]
    M8 --> M9["9. Context, KV cache,<br/>batching, concurrency"]
    M9 --> M10["10. Latency, throughput,<br/>optimization"]
    M10 --> M11["11. GPU sizing &<br/>infra planning"]
    M11 --> M12["12. Local / cloud /<br/>hybrid"]
    M12 --> M13["13. Benchmarking &<br/>selection"]
    M13 --> CAP["Capstone"]
```

| Module | Topic | Est. sessions | Lab (deliverable) | Gate to proceed |
|---|---|---|---|---|
| 1 | Proprietary vs open-weight | 1 | Decision matrix for 3 real use cases | Explain open-weight ≠ open-source; list 4 license/privacy risks |
| 2 | Architectures, params, weights | 1–2 | `param_counter.py` from `config.json` | Compute 8B-class param count within ±3% |
| 3 | Formats & quantization | 1–2 | `quant_demo.py` (group-wise int4) + GGUF download | Explain scale/zero-point/group size and error |
| 4 | GPU, VRAM, bandwidth, CUDA | 2 | `bandwidth_test.py`, `nvidia-smi` reading | Derive decode ceiling = bandwidth / weight bytes |
| 5 | Local inference internals | 2 | Manual generate loop with KV cache | Draw prefill vs decode sequence diagram from memory |
| 6 | Ollama & local tools | 1 | Run Ollama, Modelfile, call REST API | Compare Ollama vs llama.cpp vs vLLM use cases |
| 7 | vLLM & NIM | 2 | Serve a model with vLLM; call from OpenAI client | Explain PagedAttention + continuous batching |
| 8 | Serving architecture | 1–2 | FastAPI gateway in front of 2 backends | Draw request path through all layers |
| 9 | Context, KV, batching, concurrency | 2 | `kv_calculator.py` + concurrency test | Compute KV memory for given model/context/users |
| 10 | Latency/throughput/optimization | 2 | `bench_client.py`, throughput-vs-latency plot | Identify bottleneck from metrics |
| 11 | GPU sizing & infra | 2 | `sizing.py` + sizing report for an organisation | Produce sizing with all assumptions listed |
| 12 | Local/cloud/hybrid | 1–2 | Break-even model + routing policy | Defend a hybrid design against two objections |
| 13 | Benchmarking & selection | 2 | `eval_harness.py` on company-style tasks | Ranked shortlist with evidence |
| — | Capstone | 2–3 | Integrated deliverable | See capstone rubric |

---

## 5. Environment and required libraries

### 5.1 Hardware reality check (before labs)

| Lab tier | What you need | Notes |
|---|---|---|
| **Tier A — no GPU** | Any laptop, 16 GB RAM | Modules 1–3, 6 (small GGUF models on CPU via llama.cpp/Ollama), calculators |
| **Tier B — one consumer/workstation GPU** | NVIDIA GPU with ≥ 12–24 GB VRAM `[VERIFY what hardware is available]` | Modules 4, 5, 7, 9, 10 with small/medium models |
| **Tier C — rented cloud GPU** | Hourly GPU VM `[VERIFY provider/pricing]` | Use when no own GPU is available; **do not upload internal data** |

> **Data rule:** labs use public models and public/synthetic data only. Never send company documents to a rented machine without Security approval.

### 5.2 Python environment

```bash
# Python 3.10+ recommended  [VERIFY against each library's current support matrix]
python -m venv .venv
source .venv/bin/activate            # Windows: .venv\Scripts\activate
python -m pip install --upgrade pip
```

### 5.3 Library map (what each is for)

| Library / tool | Purpose | Introduced in |
|---|---|---|
| `torch` (PyTorch) | Tensor math, GPU execution | M4, M5 |
| `transformers` | Load models/tokenizers, reference generation | M2, M5 |
| `safetensors` | Safe weight file format | M3 |
| `huggingface_hub` | Download models/configs | M2 |
| `accelerate` | Device placement/loading helper | M5 |
| `bitsandbytes` | Optional 4/8-bit loading in Transformers (NVIDIA GPU) | M3 |
| `llama-cpp-python` or `llama.cpp` binaries | GGUF inference on CPU/GPU | M3, M6 |
| `ollama` (service + Python client) | Easy local serving | M6 |
| `vllm` | High-throughput serving engine | M7 |
| `openai` (Python client) | Call any OpenAI-compatible endpoint | M7+ |
| `httpx`, `aiohttp`, `asyncio` | Async clients for benchmarking | M10 |
| `fastapi`, `uvicorn`, `pydantic` | Gateway / router service | M8 |
| `pynvml` / `nvidia-ml-py` | Read GPU metrics from Python | M4, M10 |
| `prometheus-client` | Expose metrics | M8, M10 |
| `numpy`, `pandas`, `matplotlib` | Analysis and plots | M3, M10 |
| `lm-eval` (EleutherAI harness) | Standard benchmark runs `[VERIFY current name/usage]` | M13 |
| `locust` or `k6` | Load testing (optional) | M10 |
| Docker + NVIDIA Container Toolkit | Containerized GPU serving | M7, M8 |

```bash
# Minimal install for Tier A labs
pip install numpy pandas matplotlib huggingface_hub safetensors transformers openai httpx fastapi uvicorn pydantic

# Add for Tier B/C (GPU)  [VERIFY CUDA/driver/torch compatibility matrix first]
pip install torch accelerate bitsandbytes pynvml
pip install vllm                      # install in its own venv; it pins specific torch/CUDA versions
```

> **Pitfall (embedded-style discipline):** vLLM pins specific `torch`/CUDA versions. Use **one venv per engine** (like separate toolchain installs per ECU target) to avoid dependency conflicts.

### 5.4 Suggested repository layout for all labs

```text
track2-labs/
├── README.md
├── lab00_env_check/
├── lab01_decision_matrix/        # markdown + spreadsheet
├── lab02_param_counter/
├── lab03_quantization/
├── lab04_gpu_basics/
├── lab05_manual_inference/
├── lab06_ollama/
├── lab07_vllm/
├── lab08_gateway/
├── lab09_kv_calculator/
├── lab10_benchmarks/
├── lab11_sizing/
├── lab12_hybrid_routing/
├── lab13_eval_harness/
└── capstone/
```

---

# Module 1 — Proprietary vs open-weight LLMs

## 1.1 Fundamentals: why the distinction matters

A trained LLM is, at deployment time, two things: **architecture code** and **weights** (billions of numbers). Who controls the weights determines where the model can run, who sees your data, what you can modify and what it costs.

| Term | Meaning | Example nature |
|---|---|---|
| **Proprietary / hosted** | Weights are private; you access via API only | Hosted proprietary models (several vendors) |
| **Open-weight** | Weights downloadable under a license; training data/code often not released | Llama-family, Mistral-family, Qwen-family, Gemma-family, DeepSeek-family `[VERIFY current models/licenses]` |
| **Open-source (strict, OSI-style)** | Weights *and* enough to reproduce, under an open-source-definition license | Rare for frontier-scale LLMs |

> **Common mistake:** "open-weight" does **not** mean "free for any use". Licenses can restrict commercial use, user-count thresholds, acceptable use, or derivative naming. Always read the actual license text.

## 1.2 Comparison

| Dimension | Hosted proprietary (cloud provider) | Local open-weight |
|---|---|---|
| Data leaves internal network | Yes (to provider; check contract/retention terms) | No (if fully on-prem) |
| Capability ceiling | Typically highest available | Varies; gap to frontier changes over time `[VERIFY via current benchmarks]` |
| Capex | None | GPUs, servers, power, cooling |
| Opex | Per-token pricing | Staff time, power, maintenance |
| Scaling | Provider handles | You handle |
| Customization | Prompting, limited fine-tuning options if offered | Full: LoRA, full fine-tune, quantization, custom serving |
| Latency control | Limited | Full (but you own the tuning) |
| Availability/SLA | Provider SLA | Your ops maturity |
| Vendor lock-in | API-level | Hardware/stack-level |
| Compliance posture | Contractual (DPA, region, retention) | Technical (physical control) |

## 1.3 Decision flow

```mermaid
flowchart TD
    A["New AI use case"] --> B{"Data classification<br/>allows external processing?"}
    B -- "No (restricted/export-controlled/IP-critical)" --> L["Local open-weight only"]
    B -- "Yes" --> C{"Needs frontier-level<br/>reasoning/quality?"}
    C -- "Yes" --> H["Hosted model<br/>(with contract & logging review)"]
    C -- "No" --> D{"High, steady volume?"}
    D -- "Yes" --> E["Local open-weight<br/>(cost + latency control)"]
    D -- "No / bursty" --> H
    L --> F{"Quality sufficient<br/>in internal eval?"}
    F -- "No" --> G["Larger/better model,<br/>fine-tune (Track 6), or RAG (Track 5)"]
    F -- "Yes" --> OK["Deploy"]
```

## 1.4 Company application

- Example starting stack: a hosted cloud LLM behind a chat front end (e.g. Open WebUI) and an agent runtime (e.g. Hermes). Good for quality and fast start.
- Future: some workloads (restricted code, customer-confidential specs, high-volume batch jobs) may need local models.
- **Architecture consequence:** build Layer 2/3 so the model is a *configuration value*, not hard-coded. See Module 8 and Module 12.

## 1.5 Trade-offs to be able to argue

1. Quality vs control.
2. Predictable capex vs variable opex.
3. Fast time-to-value vs long-term independence.
4. Compliance by contract vs compliance by architecture.

## 1.6 Lab 1 — Decision matrix

Fill this table for **three real use cases** (e.g., code review assistant, requirement/spec Q&A, Jira ticket summarization):

| Use case | Data class | Volume/day | Quality need | Latency need | Recommended | Why |
|---|---|---|---|---|---|---|
| | | | | | | |

## 1.7 Gate questions

1. Why is "open-weight" not the same as "open-source"?
2. Name four things to check in a model license before commercial use.
3. Which parts of the five-layer stack change if you move from hosted to local, and which should not?

---

# Module 2 — Model architectures, families, parameters, and weights

## 2.1 Fundamentals

Almost all current chat LLMs are **decoder-only transformers**: a stack of identical blocks that predict the next token. The *size* is determined by a few hyperparameters in `config.json`.

```mermaid
flowchart TB
    T["Token IDs"] --> E["Embedding lookup<br/>(vocab × d_model)"]
    E --> B1
    subgraph "Repeated N layers"
        B1["RMSNorm"] --> ATT["Self-attention<br/>(Q,K,V,O projections, RoPE)"]
        ATT --> R1["+ residual"]
        R1 --> B2["RMSNorm"]
        B2 --> FFN["Feed-forward (SwiGLU)<br/>gate, up, down projections"]
        FFN --> R2["+ residual"]
    end
    R2 --> FN["Final norm"]
    FN --> LM["LM head<br/>(d_model × vocab)"]
    LM --> LG["Logits → sampling → next token"]
```

## 2.2 Parameter counting (the math)

For a Llama-style dense model with:

- `V` = vocab size, `d` = hidden size, `L` = layers,
- `H` = attention heads, `Hkv` = KV heads, `dh` = head dim (`d = H·dh`),
- `f` = FFN intermediate size.

Per layer:

```
Attention  = d·(H·dh)        # Wq
           + d·(Hkv·dh)      # Wk
           + d·(Hkv·dh)      # Wv
           + (H·dh)·d        # Wo
FFN (SwiGLU) = 3 · d · f     # gate, up, down
Norms       ≈ 2 · d          # negligible
```

Total ≈ `V·d` (embeddings) `+ L·(Attention + FFN + Norms) + d` (final norm) `+ V·d` (LM head, unless tied to embeddings).

**Weight memory** ≈ `params × bytes_per_param` (FP16/BF16 = 2, FP8/INT8 = 1, 4-bit ≈ 0.5 plus scale overhead).

## 2.3 Lab 2 — `param_counter.py`

```python
# lab02_param_counter/param_counter.py
# Purpose: derive parameter count and weight memory from a Hugging Face config.json
# Requires: pip install huggingface_hub
# Note: some model repos are "gated" and need you to accept the license and log in.

import json
import sys
from huggingface_hub import hf_hub_download

def load_config(repo_id: str) -> dict:
    # Downloads ONLY config.json (a few KB), not the multi-GB weights.
    path = hf_hub_download(repo_id=repo_id, filename="config.json")
    with open(path) as f:
        return json.load(f)

def count_params(cfg: dict) -> dict:
    # --- Read hyperparameters (names are standard for Llama-style configs) ---
    V   = cfg["vocab_size"]
    d   = cfg["hidden_size"]
    L   = cfg["num_hidden_layers"]
    H   = cfg["num_attention_heads"]
    Hkv = cfg.get("num_key_value_heads", H)       # GQA: fewer KV heads than Q heads
    f   = cfg["intermediate_size"]
    dh  = cfg.get("head_dim", d // H)             # per-head dimension
    tied = cfg.get("tie_word_embeddings", False)  # LM head shares embedding matrix?

    # --- Per-layer parameters ---
    attn = d * (H * dh) + 2 * d * (Hkv * dh) + (H * dh) * d   # Wq + (Wk+Wv) + Wo
    ffn  = 3 * d * f                                          # gate, up, down (SwiGLU)
    norms = 2 * d                                             # two RMSNorm weight vectors
    per_layer = attn + ffn + norms

    # --- Whole model ---
    embed = V * d
    lm_head = 0 if tied else V * d
    total = embed + L * per_layer + d + lm_head               # + final norm

    return {
        "total_params": total,
        "per_layer": per_layer,
        "embed": embed,
        "lm_head": lm_head,
        "fp16_GB": total * 2 / 1e9,                           # 2 bytes per param
        "int8_GB": total * 1 / 1e9,
        "int4_GB_approx": total * 0.5 / 1e9,                  # ignores scale overhead (~5-10%)
        "kv_bytes_per_token_fp16": 2 * L * Hkv * dh * 2,      # K and V, all layers, 2 bytes
    }

if __name__ == "__main__":
    repo = sys.argv[1]            # e.g. python param_counter.py <org>/<model>  [VERIFY repo exists]
    cfg = load_config(repo)
    r = count_params(cfg)
    print(f"Params: {r['total_params']/1e9:.2f} B")
    print(f"FP16 weights: {r['fp16_GB']:.1f} GB | INT8: {r['int8_GB']:.1f} GB | ~INT4: {r['int4_GB_approx']:.1f} GB")
    print(f"KV cache per token (FP16): {r['kv_bytes_per_token_fp16']/1024:.1f} KiB")
```

**Worked example (illustration of the method; read real values from the config):** a Llama-3.1-8B-style config has `L=32, d=4096, H=32, Hkv=8, dh=128, f=14336, V≈128k` → ≈ 8.0 B parameters → ≈ 16 GB in FP16; KV per token = `2·32·8·128·2` = 131,072 B = **128 KiB**. `[VERIFY against the actual config.json]`

## 2.4 Architectural variants you must recognize

| Variant | Idea | Effect on deployment |
|---|---|---|
| **MHA** (multi-head attention) | Every head has its own K,V | Largest KV cache |
| **MQA** (multi-query) | One shared K,V for all heads | Smallest KV cache, some quality cost |
| **GQA** (grouped-query) | K,V shared within head groups | Common compromise; shrinks KV cache by `H/Hkv` |
| **MoE** (mixture of experts) | Many FFN "experts", only top-k used per token | **Memory = total params; compute ≈ active params.** You must still load *all* experts into VRAM |
| **Sliding-window / hybrid attention** | Limit attention span in some layers | Reduces long-context KV memory/compute |
| **RoPE scaling / long-context tuning** | Extend usable context | Longer context ≠ better quality at max length; test it |

> **Critical MoE insight for sizing:** an MoE with 100B total / 15B active parameters is *fast like a 15B model per token* but needs memory *like a 100B model*. Many people mis-size on this.

## 2.5 Model families and how to select (process, not names)

Model names/versions change quickly. **Method:**

1. Define the task and constraints (language, code vs prose, context length, tool-calling needs, license, size ceiling).
2. Shortlist from the current leaderboard/model hubs `[VERIFY live at selection time]`.
3. Check license and size/quantization availability.
4. Evaluate on *your* tasks (Module 13).

## 2.6 Weights vs code vs tokenizer vs config

| Artifact | What it is | Note |
|---|---|---|
| `config.json` | Architecture hyperparameters | Drives all sizing math |
| `*.safetensors` | The weights (tensors) | The big files |
| `tokenizer.json` / `tokenizer_config.json` | Text↔token mapping + chat template | **Wrong chat template = bad outputs**, a very common bug |
| `generation_config.json` | Default sampling parameters | |
| Model code | Implemented by library (`transformers`, vLLM) | Architecture must be supported by your engine |

## 2.7 Gate questions

1. A model has 70B params. How many GB are the FP16 weights? INT4? State assumptions.
2. Why does GQA reduce KV-cache size but not weight size (much)?
3. An MoE has 8 experts, top-2 routing. What does it save and what does it not save?
4. Why can a wrong chat template silently degrade quality?

---

# Module 3 — Model formats and quantization

## 3.1 Fundamentals

A model file stores billions of numbers. **Precision** controls memory and speed:

| Format | Bits | Typical use |
|---|---|---|
| FP32 | 32 | Training internals; rarely for serving |
| FP16 / BF16 | 16 | Baseline serving quality |
| FP8 | 8 | Newer GPUs with FP8 support `[VERIFY GPU support]` |
| INT8 | 8 | Memory saving with small quality loss |
| INT4 / 4-bit | 4 | Large memory saving; some quality loss |
| 2–3 bit | 2–3 | Aggressive; noticeable degradation risk |

**Why quantization works for inference:** decode is memory-bandwidth-bound (Module 4). Fewer bytes per weight means fewer bytes to move per token, so it is both **smaller** and **faster** (if the kernel supports it well).

## 3.2 File formats

| Format | Ecosystem | Notes |
|---|---|---|
| **safetensors** | Hugging Face, vLLM | Safe (no pickle code execution), fast load, mmap-friendly |
| **PyTorch `.bin` / pickle** | Legacy | **Security risk**: unpickling can execute code. Avoid untrusted files |
| **GGUF** | llama.cpp, Ollama, LM Studio | Single file with weights + metadata + tokenizer; many quant variants (e.g., `Q4_K_M`, `Q5_K_M`, `Q8_0`) `[VERIFY current names]` |
| **GPTQ / AWQ** | GPU-oriented 4-bit post-training methods | Supported in several engines `[VERIFY per engine]` |
| **FP8 checkpoints** | vLLM/NIM on supporting GPUs | Good quality/speed balance on supported hardware |
| **TensorRT-LLM engines** | NVIDIA | Compiled per-GPU/precision/shape; higher peak performance, higher operational complexity |

> **Security note (relevant to enterprise):** downloading model weights is *supply-chain risk*. Prefer safetensors/GGUF from verified publishers, verify hashes, scan, and never load pickle-based weights from untrusted sources. Covered further in Track 7.

## 3.3 Quantization math

Symmetric group-wise quantization to `b` bits:

```
scale_g  = max(|w_g|) / (2^(b-1) - 1)       # per group g of weights (e.g., group size 64 or 128)
q        = round(w / scale_g)               # integer stored in b bits
w_hat    = q * scale_g                      # dequantized approximation
error    = w - w_hat                        # what you lose
```

- **Group size** smaller → better accuracy, more scale overhead.
- **Bits per weight (effective)** = `b + (scale_bits / group_size)`. Example: 4-bit with FP16 scale per 128 weights ≈ `4 + 16/128 = 4.125` bits.
- **Smarter methods (AWQ, GPTQ, K-quants, importance-based)** protect sensitive weights/channels; naive rounding is for teaching only.
- **Activations and KV cache** can be quantized separately (e.g., FP8 KV cache) `[VERIFY engine support]`.

## 3.4 Lab 3 — `quant_demo.py`

```python
# lab03_quantization/quant_demo.py
# Educational implementation: group-wise symmetric quantization + error measurement.
# NOT production quantization (no calibration, no outlier handling). Shows the principle.
# Requires: pip install numpy

import numpy as np

def quantize_groupwise(w: np.ndarray, bits: int = 4, group_size: int = 64):
    """Quantize a 1-D weight vector in groups. Returns (q_int, scales)."""
    assert w.ndim == 1 and w.size % group_size == 0
    qmax = 2 ** (bits - 1) - 1                    # e.g. 7 for signed 4-bit
    groups = w.reshape(-1, group_size)            # [n_groups, group_size]
    # One scale per group so an outlier only damages its own group.
    scales = np.abs(groups).max(axis=1, keepdims=True) / qmax
    scales[scales == 0] = 1.0                     # avoid divide-by-zero for all-zero groups
    q = np.clip(np.round(groups / scales), -qmax - 1, qmax).astype(np.int8)
    return q, scales.astype(np.float16)

def dequantize_groupwise(q: np.ndarray, scales: np.ndarray) -> np.ndarray:
    """Reconstruct approximate weights."""
    return (q.astype(np.float32) * scales.astype(np.float32)).reshape(-1)

if __name__ == "__main__":
    rng = np.random.default_rng(0)
    # LLM weights are roughly bell-shaped with occasional outliers; simulate that.
    w = rng.normal(0, 0.02, size=1_048_576).astype(np.float32)
    w[::10000] *= 20                              # inject outliers

    for bits in (8, 6, 4, 3, 2):
        for gs in (32, 128, 1024):
            q, s = quantize_groupwise(w, bits, gs)
            w_hat = dequantize_groupwise(q, s)
            mse = float(np.mean((w - w_hat) ** 2))
            eff_bits = bits + 16 / gs             # effective bits/weight incl. FP16 scale
            print(f"bits={bits} group={gs:5d}  eff_bits={eff_bits:5.2f}  MSE={mse:.3e}")
```

**Exercise:** run it, then answer: which combination gives the best error per effective bit? How do outliers affect large group sizes?

**Second exercise (Tier A):** download one small model in two GGUF quantizations (e.g., a 4-bit and an 8-bit variant) and compare file size, load time, tokens/sec and answer quality on 10 fixed prompts.

## 3.5 Quality/memory/speed trade-offs

| Choice | Memory | Speed (decode) | Quality risk | When to use |
|---|---|---|---|---|
| FP16/BF16 | Highest | Baseline | Lowest | Quality-critical, ample VRAM |
| FP8 / INT8 | ~½ of FP16 | Often faster | Low | Good default on supported GPUs |
| 4-bit (AWQ/GPTQ/Q4_K_M) | ~¼ of FP16 | Often faster | Low–moderate; task-dependent | Fit big model on limited VRAM |
| ≤3-bit | Smallest | Variable | Higher | Experiments, edge |

> **Rule:** never trust a generic "4-bit loses X%" number. Evaluate the *specific* quantization on *your* tasks (Module 13). Code generation and long-context tasks are often more sensitive than casual chat.

## 3.6 Gate questions

1. Compute effective bits/weight for 4-bit with an FP16 scale per 64 weights.
2. Why is pickle-based weight loading a security concern?
3. Why can quantization increase speed, not only reduce memory?
4. Name two things besides weights that can be quantized.

---

# Module 4 — GPU architecture, VRAM, memory bandwidth, and CUDA fundamentals

> Track 9 goes deeper on infrastructure (multi-GPU, networking, scaling). This module gives the minimum needed to **reason about LLM performance and sizing**.

## 4.1 Fundamentals: why GPUs

LLM inference is dominated by **matrix multiplications** over huge arrays. GPUs have thousands of simple cores running the same operation on different data (SIMT), and very high memory bandwidth.

**Embedded analogy:** a GPU is like a DMA-fed vector accelerator with a deep memory hierarchy; performance is often limited by **how fast you can feed it data**, not raw arithmetic — same as a Cortex-M running a DSP loop starved by flash wait states.

## 4.2 Memory hierarchy

```mermaid
flowchart TB
    CPU["Host CPU + system RAM (DDR)<br/>~50–100s GB/s, large"] -->|"PCIe / NVLink"| VRAM
    subgraph GPU
        VRAM["VRAM (HBM or GDDR)<br/>weights + KV cache live here<br/>~1–3+ TB/s class on data-center GPUs [VERIFY]"]
        L2["L2 cache (tens of MB)"]
        SM["Streaming Multiprocessors (SMs)<br/>shared memory/L1 + registers + CUDA/Tensor cores"]
        VRAM --> L2 --> SM
    end
```

| Level | Size (order of magnitude) | Speed | LLM role |
|---|---|---|---|
| Registers / shared memory | KBs–100s KB per SM | Fastest | Tile of a matmul / attention block |
| L2 cache | Tens of MB | Fast | Reuse across SMs |
| **VRAM (HBM/GDDR)** | 8–200+ GB | ~0.3–3+ TB/s `[VERIFY per GPU]` | **Weights, KV cache, activations** |
| Host RAM | 10s–1000s GB | ~tens GB/s via PCIe | Offload (slow) |
| NVMe/disk | TBs | ~GB/s | Model storage, load time |

## 4.3 The two phases and what limits each (core concept)

| Phase | What happens | Limiting factor |
|---|---|---|
| **Prefill** (prompt processing) | All prompt tokens processed in parallel; large matmuls | **Compute-bound** (FLOPs) |
| **Decode** (token generation) | One token per step per sequence; must read *all weights* (and the KV cache) for each step | **Memory-bandwidth-bound** |

**Roofline reasoning for decode (batch size 1):**

```
Max decode tokens/s ≈ memory_bandwidth / bytes_read_per_token
bytes_read_per_token ≈ weight_bytes_active (+ KV cache bytes for the context)
```

Example method (illustrative; `[VERIFY]` real bandwidth from the vendor datasheet):

- 8B model FP16 = 16 GB. GPU bandwidth ≈ 1000 GB/s → ceiling ≈ 1000/16 ≈ **62 tokens/s** for a single stream.
- Same model 4-bit ≈ 4–5 GB → ceiling ≈ 200+ tokens/s.
- Real-world is lower (kernel efficiency, KV reads, overhead), commonly a fraction of this ceiling. Measure it.

**Why batching helps:** at batch size `B`, weights are read **once per step** and reused for `B` sequences, so throughput rises almost linearly with `B` until compute or KV-cache bandwidth/memory becomes the limit. This is the fundamental reason serving engines batch requests (Module 9).

```mermaid
flowchart LR
    A["Batch size ↑"] --> B["Weights read once per step<br/>shared by all sequences"]
    B --> C["Throughput ↑ (tokens/s total)"]
    A --> D["KV cache memory ↑ (per sequence)"]
    A --> E["Per-user latency ↑ slightly"]
    D --> F["VRAM limit → max concurrency"]
```

## 4.4 What occupies VRAM

```
VRAM_total >= weights
            + KV cache (per token × tokens in flight)
            + activations / workspace buffers
            + CUDA context + framework overhead
            + fragmentation headroom
```

## 4.5 CUDA fundamentals (just enough)

| Concept | Meaning | Embedded analogy |
|---|---|---|
| **Kernel** | Function executed on the GPU by many threads | An ISR/task body replicated across lanes |
| **Thread / warp (32 threads) / block / grid** | Execution hierarchy | Like task → core partitioning |
| **SM** | Streaming multiprocessor, the compute unit | A core cluster |
| **Tensor Cores** | Matrix-multiply hardware units (FP16/BF16/FP8/INT8…) | A hardware MAC accelerator |
| **Stream** | Ordered queue of GPU work; async | DMA channel / command queue |
| **Host ↔ Device copy** | Data movement across PCIe | Peripheral bus transfer |
| **Compute capability** | GPU architecture generation number | MCU family revision |
| **Driver vs CUDA toolkit vs runtime** | Driver (OS-level, on host) must be ≥ what the CUDA runtime in your libs needs | BSP/driver vs SDK version |

**Compatibility rule `[VERIFY with NVIDIA docs]`:** the NVIDIA **driver** on the host must be new enough for the CUDA version used by PyTorch/vLLM wheels or containers. Containers bring their own CUDA user-space libraries; the host provides the driver.

You normally do **not** write CUDA in this track. You need it to understand why engines behave as they do. Writing custom kernels belongs in Track 9 (optional deep dive).

## 4.6 Lab 4 — GPU basics

### 4.6.1 Inspect the machine

```bash
nvidia-smi                                  # GPU model, driver, CUDA version, VRAM used/total, utilization
nvidia-smi --query-gpu=name,memory.total,memory.used,utilization.gpu,power.draw \
           --format=csv -l 1                # live metrics every second
nvidia-smi topo -m                          # multi-GPU topology (NVLink vs PCIe) — relevant in Track 9
```

### 4.6.2 `bandwidth_test.py` — measure effective memory bandwidth

```python
# lab04_gpu_basics/bandwidth_test.py
# Measures effective GPU memory bandwidth with a large copy, to compare with the datasheet.
# Requires: pip install torch (CUDA build) and an NVIDIA GPU.

import time
import torch

assert torch.cuda.is_available(), "No CUDA GPU detected"
dev = torch.device("cuda")
print("GPU:", torch.cuda.get_device_name(0))

n_bytes = 2 * 1024**3                           # 2 GiB buffer (adjust to fit VRAM)
x = torch.empty(n_bytes // 4, dtype=torch.float32, device=dev)   # float32 = 4 bytes
y = torch.empty_like(x)

# Warm-up so one-time initialization (context, kernels) is not measured.
for _ in range(3):
    y.copy_(x)
torch.cuda.synchronize()                        # GPU is async: always sync before timing

iters = 20
t0 = time.perf_counter()
for _ in range(iters):
    y.copy_(x)                                  # reads n_bytes and writes n_bytes
torch.cuda.synchronize()
dt = time.perf_counter() - t0

bytes_moved = iters * n_bytes * 2               # read + write
print(f"Effective bandwidth ≈ {bytes_moved / dt / 1e9:.0f} GB/s")
# Compare with the datasheet number. Expect noticeably below peak; that gap is normal.
```

### 4.6.3 `decode_ceiling.py` — predicted vs measured decode speed

```python
# lab04_gpu_basics/decode_ceiling.py
# Back-of-envelope ceiling for single-stream decode speed.

def decode_ceiling_tokens_per_s(weight_bytes: float, bandwidth_gb_s: float,
                                kv_bytes_read_per_token: float = 0.0,
                                efficiency: float = 1.0) -> float:
    """
    weight_bytes            : bytes of weights read per generated token (dense model: all weights)
    bandwidth_gb_s          : effective memory bandwidth in GB/s (use measured value from bandwidth_test)
    kv_bytes_read_per_token : KV cache bytes read per step (grows with context length)
    efficiency              : 0..1 fudge factor for kernel/overhead inefficiency (ASSUMPTION; measure it)
    """
    bytes_per_token = weight_bytes + kv_bytes_read_per_token
    return efficiency * (bandwidth_gb_s * 1e9) / bytes_per_token

# Example (illustration only): 8B model, FP16 (16e9 bytes), 1000 GB/s, 70% efficiency assumption
print(decode_ceiling_tokens_per_s(16e9, 1000, efficiency=0.7))
```

**Exercise:** run a real model (Module 5/6) on the same GPU, measure tokens/s, and compute the *efficiency* you actually achieved. Explain the gap.

## 4.7 Consumer vs data-center GPUs (conceptual; specs `[VERIFY]`)

| Aspect | Consumer/workstation | Data-center |
|---|---|---|
| VRAM size | Smaller | Larger |
| Memory type/bandwidth | GDDR, lower bandwidth | HBM, much higher bandwidth |
| Multi-GPU interconnect | PCIe (limited) | NVLink/NVSwitch on many models |
| ECC, reliability, support | Varies | Designed for 24/7 |
| **Licensing/driver terms** | Check vendor terms regarding data-center use `[VERIFY]` | Intended for server use |
| Cost | Lower | Much higher |

> Do **not** pick GPUs from this table. Hardware selection is done in Module 11 with measured needs, current prices and availability.

## 4.8 Gate questions

1. Why is decode memory-bandwidth-bound while prefill is compute-bound?
2. Compute the decode ceiling for a 13B model at 8-bit on a GPU with 900 GB/s. State assumptions.
3. Why does batching increase throughput?
4. What goes into VRAM besides weights?
5. What is the relationship between host driver version and CUDA version in a container?

---

# Module 5 — Local LLM execution and inference internals

## 5.1 Fundamentals

"Inference" = running the trained network forward to predict the next token, repeatedly. **Autoregressive generation:** each new token is appended to the input and the next is predicted.

## 5.2 What happens when a model is loaded

```mermaid
sequenceDiagram
    participant U as Operator
    participant E as Engine (Transformers/vLLM/llama.cpp)
    participant D as Disk (NVMe)
    participant H as Host RAM
    participant G as GPU VRAM
    U->>E: start(model_path, dtype, max_len)
    E->>D: read config.json + tokenizer files
    E->>E: build model graph from config (layers, heads, dims)
    E->>D: read weight shards (safetensors / GGUF)
    D->>H: stream/mmap tensors
    H->>G: copy tensors over PCIe (cast/quantize if required)
    E->>G: allocate KV-cache pool (size from remaining VRAM)
    E->>G: allocate workspace buffers, init CUDA graphs/kernels (warm-up)
    E-->>U: ready (endpoint listening)
```

**Notes**

- Load time ≈ model bytes / min(disk, PCIe) throughput plus initialization. Big models on slow storage load slowly; this matters for restart/failover design (Track 7).
- Engines like vLLM **reserve a fraction of VRAM** (e.g., `gpu_memory_utilization`) and pre-allocate the KV-cache pool after loading weights.

## 5.3 What happens per request

```mermaid
sequenceDiagram
    participant C as Client
    participant S as Server/Scheduler
    participant T as Tokenizer
    participant G as GPU (model)
    participant KV as KV cache
    C->>S: POST chat messages (stream=true)
    S->>T: apply chat template + tokenize
    T-->>S: prompt token IDs [t1..tn]
    S->>G: PREFILL: process t1..tn in parallel
    G->>KV: store K,V for all n tokens, all layers
    G-->>S: logits for position n
    S->>S: sample token t(n+1)  (temperature/top-p/top-k)
    S-->>C: stream token 1  → this delay = TTFT
    loop DECODE until EOS / max_tokens / stop string
        S->>G: feed last token only
        G->>KV: read all previous K,V ; append new K,V
        G-->>S: logits
        S->>S: sample next token
        S-->>C: stream token (detokenized)
    end
    S->>KV: free (or retain via prefix cache)
```

## 5.4 Inside one forward pass (for one token position)

```text
x = Embedding[token_id]                      # [d]
for layer in layers:
    h = RMSNorm(x)
    q = h·Wq ; k = h·Wk ; v = h·Wv           # project
    q,k = RoPE(q,k, position)                # inject position info
    cache.append(k,v)                        # KV cache write
    a = softmax(q·K_cache^T / sqrt(dh)) · V_cache   # attention over ALL past tokens
    x = x + a·Wo                             # residual
    h = RMSNorm(x)
    x = x + (SiLU(h·Wgate) ⊙ (h·Wup))·Wdown # SwiGLU FFN + residual
logits = RMSNorm(x)·W_lm_head                # [vocab]
```

**Insight:** without the KV cache, step *t* would recompute K,V for all *t−1* previous tokens → quadratic waste. With it, each step computes K,V only for the new token and *reads* the rest.

## 5.5 Sampling (what the engine does with logits)

| Parameter | Effect |
|---|---|
| `temperature` | Scales logits; low = deterministic, high = diverse |
| `top_k` | Keep only k most probable tokens |
| `top_p` (nucleus) | Keep smallest set with cumulative prob ≥ p |
| `repetition/frequency penalties` | Discourage loops |
| `max_tokens`, `stop` | Termination |
| **Greedy (`temperature=0`)** | Always argmax; still not bit-exact reproducible across hardware/batching |
| **Structured/guided decoding** | Mask invalid tokens to force JSON/grammar (supported by several engines `[VERIFY]`) |

## 5.6 Lab 5 — manual generation loop with KV cache

```python
# lab05_manual_inference/manual_generate.py
# Educational: implement the generate loop yourself using Hugging Face Transformers,
# to SEE prefill vs decode and the KV cache. Production engines do this far more efficiently.
# Requires: pip install torch transformers accelerate
# Use a SMALL model first (Tier A/B). Replace MODEL with any small causal LM you have access to.

import time
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

MODEL = "REPLACE_WITH_SMALL_MODEL_ID"    # [VERIFY] choose a small, license-appropriate model
device = "cuda" if torch.cuda.is_available() else "cpu"
dtype = torch.bfloat16 if device == "cuda" else torch.float32

tok = AutoTokenizer.from_pretrained(MODEL)
model = AutoModelForCausalLM.from_pretrained(MODEL, torch_dtype=dtype).to(device).eval()

# 1) Build the prompt with the model's CHAT TEMPLATE (never hand-format it).
messages = [{"role": "user", "content": "Explain what a CAN bus is in two sentences."}]
prompt_ids = tok.apply_chat_template(messages, add_generation_prompt=True,
                                     return_tensors="pt").to(device)

@torch.no_grad()
def generate(prompt_ids, max_new_tokens=64, temperature=0.7, top_p=0.9):
    # ---------- PREFILL: process the whole prompt in one parallel pass ----------
    t0 = time.perf_counter()
    out = model(input_ids=prompt_ids, use_cache=True)     # returns logits + past_key_values (KV cache)
    past = out.past_key_values
    logits = out.logits[:, -1, :]                         # only the LAST position predicts next token
    if device == "cuda": torch.cuda.synchronize()
    ttft = time.perf_counter() - t0                       # ≈ time to first token

    generated = []
    t_dec = time.perf_counter()
    for _ in range(max_new_tokens):
        # ---------- SAMPLE ----------
        probs = torch.softmax(logits / max(temperature, 1e-5), dim=-1)
        # top-p (nucleus) filtering
        sorted_p, sorted_idx = torch.sort(probs, descending=True)
        cum = torch.cumsum(sorted_p, dim=-1)
        mask = cum - sorted_p > top_p                     # drop tokens beyond the nucleus
        sorted_p[mask] = 0
        sorted_p /= sorted_p.sum(dim=-1, keepdim=True)
        next_tok = sorted_idx.gather(-1, torch.multinomial(sorted_p, 1))   # [1,1]

        if next_tok.item() == tok.eos_token_id:
            break
        generated.append(next_tok.item())

        # ---------- DECODE STEP: feed ONLY the new token; reuse the KV cache ----------
        out = model(input_ids=next_tok, past_key_values=past, use_cache=True)
        past = out.past_key_values                        # cache grew by one position
        logits = out.logits[:, -1, :]

    if device == "cuda": torch.cuda.synchronize()
    dec_time = time.perf_counter() - t_dec
    return tok.decode(generated), ttft, len(generated) / max(dec_time, 1e-9)

text, ttft, tps = generate(prompt_ids)
print(text)
print(f"TTFT={ttft*1000:.0f} ms | decode speed={tps:.1f} tokens/s")

# EXPERIMENTS:
#  a) Double the prompt length: which metric changes — TTFT or tokens/s? (prefill vs decode)
#  b) Disable the cache (pass the full growing sequence each step): measure the slowdown.
#  c) Print torch.cuda.memory_allocated() before/after generation: where did the memory go?
```

## 5.7 Gate questions

1. Draw from memory the sequence for load → prefill → decode.
2. Why does TTFT grow with prompt length but tokens/s mostly not (at small contexts)?
3. What is stored in the KV cache and why is it needed?
4. Why is `temperature=0` still not guaranteed to be perfectly reproducible?

---

# Module 6 — Ollama and other local inference solutions

## 6.1 Fundamentals: the landscape

| Tool | What it is | Strengths | Limits | Typical use |
|---|---|---|---|---|
| **llama.cpp** | C/C++ inference engine, GGUF | Runs on CPU/GPU/Apple/edge; very portable; quantization-rich | Lower multi-user throughput than server-grade engines | Laptops, edge, experiments |
| **Ollama** | Packaging/serving layer (built on llama.cpp-family engines) with model registry and simple CLI/API | Easiest start; model pull/run; REST + OpenAI-compatible API | Limited tuning, concurrency and observability vs vLLM | Developer workstations, small teams, PoC |
| **LM Studio / similar GUIs** | Desktop apps for local models | User-friendly | Not a server platform | Individual exploration |
| **Hugging Face Transformers** | Reference Python library | Flexibility, newest models | Slow for serving | Research, teaching, prototyping |
| **vLLM** | High-throughput serving engine | Continuous batching, PagedAttention, OpenAI API | Needs NVIDIA/other supported accelerators, more setup | Production serving (Module 7) |
| **NVIDIA NIM** | Pre-packaged, optimized containers | Fast to deploy, NVIDIA-optimized | Licensing, NVIDIA lock-in | Enterprise NVIDIA deployments (Module 7) |
| **TensorRT-LLM** | NVIDIA compiled-engine library | Peak NVIDIA performance | Complexity, per-config builds | Performance-critical NVIDIA deployments |
| **SGLang, TGI, others** | Alternative serving engines `[VERIFY current status]` | Various | | Evaluate in Module 13 |

> Which engine is "best" is **workload- and time-dependent**. Decide by benchmarking your workload (Module 10/13).

## 6.2 Ollama internals (conceptually)

```mermaid
flowchart LR
    CLI["ollama CLI / REST client"] --> SRV["Ollama server (localhost:11434)"]
    SRV --> REG["Model store<br/>(GGUF blobs + manifests)"]
    SRV --> RUN["Runner process<br/>(llama.cpp-based)"]
    RUN --> HW["CPU / GPU"]
    SRV --> API["/api/chat · /api/generate · /v1/chat/completions"]
```

## 6.3 Lab 6 — Ollama

```bash
# Install per official instructions  [VERIFY: https://ollama.com]
ollama pull <model-name>                # download a model (GGUF) — choose a small one first
ollama run <model-name>                 # interactive chat
ollama list                             # installed models
ollama ps                               # loaded models + VRAM/CPU split
ollama show <model-name>                # parameters, quantization, template
```

Native REST API:

```bash
curl http://localhost:11434/api/chat -d '{
  "model": "<model-name>",
  "messages": [{"role": "user", "content": "What is AUTOSAR in one sentence?"}],
  "stream": false
}'
```

OpenAI-compatible API (this is what Open WebUI, Hermes-style agents and your harness can reuse):

```python
# lab06_ollama/call_openai_compat.py
# Requires: pip install openai
from openai import OpenAI

# Ollama ignores the key but the client requires a non-empty string.
client = OpenAI(base_url="http://localhost:11434/v1", api_key="ollama")

resp = client.chat.completions.create(
    model="<model-name>",
    messages=[{"role": "user", "content": "Summarize ISO 26262 in 3 bullets."}],
    temperature=0.2,
)
print(resp.choices[0].message.content)
```

Custom model definition (system prompt + parameters), a `Modelfile`:

```text
# Modelfile  — syntax [VERIFY against current Ollama docs]
FROM <base-model-name>
PARAMETER temperature 0.2
PARAMETER num_ctx 8192            # context window; larger = more KV-cache memory (Module 9)
SYSTEM "You are an automotive software assistant. Answer concisely and cite assumptions."
```

```bash
ollama create auto-assistant -f Modelfile
ollama run auto-assistant
```

**Exercises**

1. Run `ollama ps` while a model is loaded. How much is on GPU vs CPU? What happens when the model exceeds VRAM?
2. Change `num_ctx` from 2048 to 16384: watch VRAM via `nvidia-smi`. Explain the delta using the KV formula.
3. Point Open WebUI (or any OpenAI-compatible client) at this endpoint. *(Open WebUI configuration is taught in Track 4; here you only verify the endpoint works.)*

## 6.4 Company application

- Ollama is a good **developer sandbox and PoC** tool: engineers can test an open-weight model quickly without a platform team.
- It is generally **not** the right foundation for a multi-user production service where concurrency, observability and predictable latency matter. That is where Module 7 comes in. `[Confirm with Module 10 benchmarks]`

## 6.5 Gate questions

1. When would you choose Ollama over vLLM, and the reverse?
2. What does partial GPU offload do to speed?
3. Why is the OpenAI-compatible API strategically important for the organisation?

---

# Module 7 — vLLM and NVIDIA NIM

## 7.1 The problem serving engines solve

Naive serving wastes the GPU:

1. **Static batching** waits for a full batch and for the slowest sequence to finish.
2. **KV cache fragmentation:** pre-allocating `max_len` per request wastes most of the memory.
3. **Redundant prefill** for repeated prompt prefixes (system prompts, RAG templates).

## 7.2 Core ideas inside vLLM

### Continuous (iteration-level) batching

Scheduling decisions happen **every decode step**; finished sequences leave, new ones join immediately.

```mermaid
gantt
    title Static vs continuous batching (conceptual)
    dateFormat  X
    axisFormat %s
    section Static batch
    Req A (short) :a1, 0, 3
    idle waiting for C :crit, a2, 3, 8
    Req B (short) :b1, 0, 4
    idle waiting for C :crit, b2, 4, 8
    Req C (long)  :c1, 0, 8
    section Continuous batch
    Req A :ca, 0, 3
    Req D joins :cd, 3, 7
    Req B :cb, 0, 4
    Req E joins :ce, 4, 9
    Req C :cc, 0, 8
```

### PagedAttention

KV cache is split into fixed-size **blocks** (pages) mapped via a block table — like virtual memory paging.

```mermaid
flowchart LR
    subgraph Logical["Sequence A (logical tokens)"]
        LA["blk0 | blk1 | blk2"]
    end
    subgraph Table["Block table"]
        BT["0→phys 7<br/>1→phys 2<br/>2→phys 9"]
    end
    subgraph Phys["GPU KV pool (physical blocks)"]
        P["0 1 [2] 3 4 5 6 [7] 8 [9] ..."]
    end
    LA --> BT --> P
```

**Embedded analogy:** paged memory with an MMU instead of one contiguous static buffer per task — eliminates internal fragmentation and enables sharing (e.g., prefix caching, copy-on-write for parallel sampling).

### Other features (verify availability in your version `[VERIFY]`)

| Feature | Purpose |
|---|---|
| Prefix caching | Reuse KV blocks for shared prompt prefixes |
| Chunked prefill | Interleave long prefills with decode to protect latency |
| Speculative decoding | Draft model/heads propose tokens; big model verifies in parallel |
| Tensor/pipeline parallelism | Split a model across GPUs (Track 9 detail) |
| Quantization support | AWQ/GPTQ/FP8 etc. |
| LoRA adapter serving | Multiple adapters on one base model (Track 6 link) |
| Structured output / guided decoding | JSON schema/grammar constraints |
| Tool/function-calling parsers | Needed by agents (Track 3) — parser must match the model's format |
| OpenAI-compatible server | `/v1/chat/completions`, `/v1/completions`, `/v1/models`, embeddings (model-dependent) |
| Prometheus metrics | Production monitoring |

## 7.3 Lab 7 — serve with vLLM

```bash
# In a dedicated venv. [VERIFY: https://docs.vllm.ai for current install + flags]
pip install vllm

# Launch an OpenAI-compatible server.
# Flag names change between versions — confirm with `vllm serve --help`.
vllm serve <HF_MODEL_ID> \
  --host 0.0.0.0 --port 8000 \
  --max-model-len 8192 \                # max context per sequence → bounds KV memory per request
  --gpu-memory-utilization 0.90 \       # fraction of VRAM vLLM may use (weights + KV pool)
  --dtype auto                          # or bfloat16/float16/fp8 per hardware support
# Optional: --tensor-parallel-size N, --quantization <method>, --enable-prefix-caching, API key flag
```

Call it with the same client code as Ollama (only `base_url` and `model` change):

```python
# lab07_vllm/call_vllm.py
from openai import OpenAI
client = OpenAI(base_url="http://localhost:8000/v1", api_key="EMPTY")   # use a real key in production

# Streaming — what interactive UIs (Open WebUI, desktop app) use.
stream = client.chat.completions.create(
    model="<HF_MODEL_ID>",
    messages=[{"role": "user", "content": "Explain ASIL decomposition briefly."}],
    stream=True,
)
for chunk in stream:
    delta = chunk.choices[0].delta.content
    if delta:
        print(delta, end="", flush=True)
```

Docker version (GPU passthrough requires NVIDIA Container Toolkit `[VERIFY]`):

```bash
docker run --gpus all --ipc=host -p 8000:8000 \
  -v ~/.cache/huggingface:/root/.cache/huggingface \
  vllm/vllm-openai:<pinned-tag> \              # ALWAYS pin an explicit tag, never :latest
  --model <HF_MODEL_ID> --max-model-len 8192
```

**Exercises**

1. Start vLLM, read the startup log, and find: weight memory, KV-cache memory, number of KV blocks, maximum concurrency estimate it reports.
2. Change `--max-model-len` and `--gpu-memory-utilization` and predict (then verify) the change in KV capacity.
3. Send 1, 8, 32 simultaneous requests; compare per-request speed and total throughput. (Preview of Module 10.)

## 7.4 NVIDIA NIM

**What it is:** NVIDIA-packaged **containers** that bundle a model with an optimized inference stack (TensorRT-LLM/other optimized backends), exposing an OpenAI-compatible API. `[VERIFY current architecture and supported models at https://docs.nvidia.com/nim]`

| Aspect | vLLM | NVIDIA NIM |
|---|---|---|
| Deployment effort | Moderate; you choose flags | Low; pre-built per model/GPU profile |
| Performance tuning | You tune | NVIDIA pre-tuned profiles |
| Hardware | Broader (NVIDIA, some others `[VERIFY]`) | NVIDIA GPUs |
| Licensing | Open-source engine license `[VERIFY]` | Commercial/enterprise terms; production use may require NVIDIA AI Enterprise licensing `[VERIFY]` |
| Model flexibility | Any supported HF model | Catalog of supported models (custom support varies) |
| Support | Community / vendors | NVIDIA enterprise support (with subscription) |
| Lock-in | Low | Higher |

**Decision guidance:** evaluate NIM when you have NVIDIA data-center GPUs, want vendor-supported containers and fast time-to-production, and licensing/cost are acceptable. Evaluate vLLM when you want flexibility, open tooling and control. Keep the **OpenAI-compatible contract** so you can switch.

## 7.5 Gate questions

1. Explain PagedAttention to someone who knows MMUs and paging.
2. Why does continuous batching beat static batching for chat workloads?
3. What does `--max-model-len` bound, and how does it affect concurrency?
4. List three considerations when choosing NIM over vLLM.

---

# Module 8 — Model serving and inference architecture

## 8.1 Fundamentals

An inference service is a distributed system with a very expensive, stateful backend (GPU + KV cache). Architecture goal: **a stable API contract in front, replaceable engines behind, safe sharing of GPUs among users**.

## 8.2 Reference serving architecture (maps to the five layers)

```mermaid
flowchart TB
    subgraph L1["L1 Clients"]
        OW["Open WebUI"]
        DA["Desktop app"]
        AG["Agent runtimes (Hermes…)"]
    end
    subgraph L2["L2 Gateway & Identity"]
        AUTH["AuthN/Z · SSO · RBAC"]
        RL["Rate limits · quotas · audit log"]
        RT["Model router / policy engine"]
    end
    subgraph L4["L4 Model Serving"]
        direction TB
        subgraph LOCAL["On-prem GPU cluster"]
            LB["Internal load balancer"]
            V1["vLLM instance A<br/>(model X)"]
            V2["vLLM instance B<br/>(model Y)"]
            N1["NIM container (optional)"]
        end
        CLOUD["Hosted API (cloud provider)"]
    end
    MON["Observability<br/>metrics · logs · traces"]
    OW --> AUTH
    DA --> AUTH
    AG --> AUTH
    AUTH --> RL --> RT
    RT -->|"restricted data / bulk / cheap"| LB
    LB --> V1
    LB --> V2
    LB --> N1
    RT -->|"frontier quality / overflow"| CLOUD
    V1 --> MON
    V2 --> MON
    RT --> MON
```

## 8.3 End-to-end request path (with policy)

```mermaid
sequenceDiagram
    participant U as User (Open WebUI / Desktop)
    participant GW as API Gateway (L2)
    participant PE as Policy/Router
    participant LM as Local vLLM (L4)
    participant HC as Hosted cloud LLM (L4)
    participant AU as Audit/Metrics
    U->>GW: request + SSO token
    GW->>GW: verify identity, role, quota
    GW->>PE: request + user/department + data-classification tag
    alt restricted OR cost-tier-low
        PE->>LM: /v1/chat/completions (stream)
        LM-->>PE: token stream
    else frontier-quality required & allowed
        PE->>HC: provider API call (stream)
        HC-->>PE: token stream
    end
    PE-->>GW: unified stream
    GW-->>U: stream
    GW->>AU: log (who, model, tokens, latency, route) — NOT raw sensitive content unless policy allows
```

## 8.4 Design decisions

| Decision | Options | Guidance |
|---|---|---|
| API contract | Provider-native vs OpenAI-compatible | Standardize on OpenAI-compatible at the gateway; adapt providers behind it |
| Model-per-GPU | One model per GPU group vs multi-model per GPU | Start with one model per GPU group; multi-model sharing complicates memory |
| Load balancing | Round-robin vs least-loaded vs prefix-aware | Prefix-aware routing improves cache hits for repeated prefixes `[advanced]` |
| Streaming | SSE token streaming | Required for good perceived latency |
| Queueing | Reject / queue / shed load | Define explicit overload behavior and timeouts |
| Autoscaling | Static vs elastic | GPUs are slow to start (model load); scale conservatively |
| State | Stateless gateway; KV state stays inside engine | Do not try to move KV caches between engines in v1 |
| Multi-tenancy | Separate pools vs shared | Isolation vs utilization trade-off (Track 7) |

## 8.5 Lab 8 — minimal gateway/router (educational)

```python
# lab08_gateway/gateway.py
# Educational FastAPI gateway: OpenAI-compatible endpoint that routes to a local engine or a hosted one.
# Production gateways (auth, quotas, audit, retries, circuit breakers) are Track 7 work.
# Requires: pip install fastapi uvicorn httpx pydantic
# Run: uvicorn gateway:app --port 9000

import os
import httpx
from fastapi import FastAPI, Header, HTTPException, Request
from fastapi.responses import StreamingResponse, JSONResponse

app = FastAPI()

# --- Configuration (in production: from a secrets manager / config service) ---
BACKENDS = {
    "local-vllm": {"base_url": "http://localhost:8000/v1", "api_key": "EMPTY"},
    # Hosted provider entry shown as a placeholder: real hosted APIs may NOT be OpenAI-compatible
    # and need an adapter; implement per provider docs [VERIFY].
}
ROUTING_RULES = {
    # model name exposed to clients -> backend key + real model id
    "company-default": ("local-vllm", "<HF_MODEL_ID>"),
}
GATEWAY_KEYS = {"dev-key-123": {"user": "alice", "role": "engineer"}}   # placeholder identity store

def authenticate(auth_header: str | None) -> dict:
    # Placeholder: real systems validate SSO/OIDC tokens (Track 7).
    if not auth_header or not auth_header.startswith("Bearer "):
        raise HTTPException(401, "missing bearer token")
    ident = GATEWAY_KEYS.get(auth_header.removeprefix("Bearer "))
    if not ident:
        raise HTTPException(403, "invalid key")
    return ident

@app.post("/v1/chat/completions")
async def chat(req: Request, authorization: str | None = Header(default=None)):
    ident = authenticate(authorization)
    body = await req.json()

    # --- Policy/routing decision (here: trivial name lookup; real: data class, role, cost, load) ---
    backend_key, real_model = ROUTING_RULES.get(body.get("model"), (None, None))
    if backend_key is None:
        raise HTTPException(404, "unknown model")
    be = BACKENDS[backend_key]
    body["model"] = real_model

    headers = {"Authorization": f"Bearer {be['api_key']}"}
    url = f"{be['base_url']}/chat/completions"

    if body.get("stream"):
        async def relay():
            # Pass the SSE stream through unchanged; add metering hooks here.
            async with httpx.AsyncClient(timeout=None) as client:
                async with client.stream("POST", url, json=body, headers=headers) as r:
                    async for chunk in r.aiter_raw():
                        yield chunk
        return StreamingResponse(relay(), media_type="text/event-stream")

    async with httpx.AsyncClient(timeout=120) as client:
        r = await client.post(url, json=body, headers=headers)
        # TODO (Track 7): audit log {user, model, tokens, latency}, quota accounting, retries
        return JSONResponse(r.json(), status_code=r.status_code)
```

**Exercise:** call the gateway with the `openai` client (`base_url="http://localhost:9000/v1"`, `api_key="dev-key-123"`, `model="company-default"`). Then add a second backend (e.g., Ollama) and a rule that routes by a custom header.

## 8.6 What frameworks/engines abstract vs what they do not

| Abstracted for you | NOT abstracted (still your job) |
|---|---|
| Batching, KV paging, kernels | Capacity planning, GPU purchasing |
| OpenAI-compatible schema | Authentication, authorization, audit |
| Tokenization/chat templates | Choosing the right template/model/parser |
| Basic metrics | Alerting, SLOs, on-call |
| Model loading | Weight provenance and security scanning |
| — | Data governance, prompt-injection defense (Track 7) |

## 8.7 Gate questions

1. Why put a gateway between clients and engines?
2. What should be logged for audit, and what should *not* be logged?
3. How would you route restricted-data requests vs general requests?
4. Why is scaling LLM replicas slower and more expensive than scaling a stateless web service?

---

# Module 9 — Context length, KV cache, batching, and concurrency

## 9.1 Fundamentals

**Context window** = maximum tokens (prompt + generated) the model attends to. Each token in context costs **KV-cache memory** *per sequence*. Concurrency multiplies it.

## 9.2 KV-cache formula (core of all sizing)

```
KV_bytes_per_token = 2 (K and V) × L (layers) × Hkv (KV heads) × dh (head dim) × bytes_per_element

KV_total = KV_bytes_per_token × tokens_per_sequence × concurrent_sequences
```

| Reduces KV memory | How |
|---|---|
| GQA/MQA models | Fewer `Hkv` |
| KV-cache quantization (FP8/INT8) | Smaller `bytes_per_element` `[VERIFY engine/model support & quality]` |
| Shorter max context | Fewer tokens |
| Prefix sharing | One copy of shared prefix |
| Sliding-window attention | Bounded tokens for some layers |

**Illustration (method, not recommendation) — `[VERIFY with real config.json]`:**

| Model-style | `L` | `Hkv` | `dh` | KV/token (FP16) | 8k context | 32k context |
|---|---|---|---|---|---|---|
| ~8B GQA-style | 32 | 8 | 128 | 128 KiB | 1.0 GiB | 4.0 GiB |
| ~70B GQA-style | 80 | 8 | 128 | 320 KiB | 2.5 GiB | 10 GiB |

→ 20 concurrent 8k-context users on the 8B-style model ≈ 20 GiB of KV cache **on top of** ~16 GB of FP16 weights. This is why concurrency, not just model size, drives GPU purchases.

## 9.3 Batching and concurrency vocabulary

| Term | Meaning |
|---|---|
| **Concurrent requests** | Requests in flight at the same time |
| **Batch size (running)** | Sequences decoded together in one step |
| **Queue depth** | Requests waiting for a slot/KV blocks |
| **Max num seqs / max batched tokens** | Engine limits (vLLM-style knobs `[VERIFY names]`) |
| **Preemption** | Engine evicts/pauses a sequence when KV memory runs out (hurts latency) |
| **Little's Law** | `concurrency = arrival_rate × avg_time_in_system` — use for capacity math |

**Little's Law example (illustrative assumptions):** 200 active users, each sends 1 request every 60 s on average, average request duration 12 s → arrival rate = 200/60 = 3.33 req/s → concurrency ≈ 3.33 × 12 = **40 concurrent requests**. Then size KV memory for 40 sequences at expected average (not maximum) context, plus headroom for peaks.

## 9.4 Prefill/decode interference

Long prompts monopolize compute during prefill and can stall decoding for others → latency spikes for streaming users. Mitigations: chunked prefill, prefill/decode disaggregation (advanced), request length limits, separate pools for long-context jobs (e.g., big document analysis vs short chat).

## 9.5 Lab 9 — `kv_calculator.py`

```python
# lab09_kv_calculator/kv_calculator.py
# KV-cache and concurrency calculator. All assumptions are explicit parameters.

from dataclasses import dataclass

@dataclass
class ModelSpec:
    name: str
    layers: int
    kv_heads: int
    head_dim: int

def kv_bytes_per_token(m: ModelSpec, kv_dtype_bytes: float = 2.0) -> float:
    # 2 = one tensor for Keys, one for Values
    return 2 * m.layers * m.kv_heads * m.head_dim * kv_dtype_bytes

def kv_total_gib(m: ModelSpec, tokens_per_seq: int, concurrent_seqs: int,
                 kv_dtype_bytes: float = 2.0) -> float:
    return kv_bytes_per_token(m, kv_dtype_bytes) * tokens_per_seq * concurrent_seqs / 1024**3

def max_concurrency(m: ModelSpec, free_vram_gib: float, tokens_per_seq: int,
                    kv_dtype_bytes: float = 2.0) -> int:
    per_seq_gib = kv_bytes_per_token(m, kv_dtype_bytes) * tokens_per_seq / 1024**3
    return int(free_vram_gib // per_seq_gib)

if __name__ == "__main__":
    # Spec values below are ILLUSTRATIVE. Replace with numbers from the real config.json.
    m = ModelSpec("example-8B-GQA", layers=32, kv_heads=8, head_dim=128)

    print("KV/token:", kv_bytes_per_token(m) / 1024, "KiB")
    for ctx in (4096, 8192, 32768):
        print(f"ctx={ctx:6d}  1 seq: {kv_total_gib(m, ctx, 1):6.2f} GiB   "
              f"20 seqs: {kv_total_gib(m, ctx, 20):7.2f} GiB")

    # Example: 24 GiB GPU, FP16 weights ≈ 15 GiB, 10% overhead assumption → free for KV:
    gpu_gib, weights_gib, overhead_frac, util = 24, 15, 0.10, 0.90
    free = gpu_gib * util - weights_gib - gpu_gib * overhead_frac
    print(f"Free for KV ≈ {free:.1f} GiB → max concurrent 8k seqs ≈ {max_concurrency(m, free, 8192)}")
    # FP8 KV cache assumption (1 byte/element) doubles capacity — verify engine support & quality.
    print("With 1-byte KV:", max_concurrency(m, free, 8192, kv_dtype_bytes=1.0))
```

## 9.6 Gate questions

1. Compute KV cache for a model with `L=60, Hkv=8, dh=128` at 16k context, 10 sequences, FP16.
2. Why does doubling concurrency not double weight memory but does double KV memory?
3. Use Little's Law to estimate concurrency for a given user population.
4. What happens when the engine runs out of KV blocks?

---

# Module 10 — Latency, throughput, and performance optimization

## 10.1 Metrics (define precisely)

| Metric | Definition | User-facing meaning |
|---|---|---|
| **TTFT** | Time from request sent to first token received | "Is it responding?" |
| **TPOT / ITL** | Time per output token (inter-token latency) | Streaming smoothness; ~reading speed ≥ ~5–10 tok/s feels fine to many users `[heuristic; test with users]` |
| **E2E latency** | Total request time | Batch/agent step time |
| **Throughput (tokens/s, total)** | Output tokens/s across all requests | Cost efficiency |
| **Goodput** | Throughput of requests meeting SLO | Real capacity |
| **Requests/s** | Completed requests per second | |
| **p50/p95/p99** | Percentiles | **Always report tails, not just averages** |
| **GPU utilization / memory / power** | Resource view | Does *not* equal efficiency (busy ≠ efficient) |

**The central trade-off:**

```mermaid
flowchart LR
    A["More concurrency / bigger batches"] --> B["Total throughput ↑<br/>cost per token ↓"]
    A --> C["Per-user TPOT ↑ and TTFT ↑<br/>(queueing, shared compute)"]
    D["Lower concurrency"] --> E["Snappy per-user latency"]
    D --> F["Poor GPU utilization, higher cost/token"]
```

You pick the operating point from the **SLO** (e.g., "p95 TTFT < 2 s and p95 TPOT < 80 ms at 40 concurrent users").

## 10.2 Lab 10 — `bench_client.py` (streaming TTFT/TPOT under concurrency)

```python
# lab10_benchmarks/bench_client.py
# Async load generator for ANY OpenAI-compatible endpoint (Ollama, vLLM, NIM, your gateway).
# Measures TTFT, TPOT, E2E and aggregate throughput at several concurrency levels.
# Requires: pip install httpx numpy

import asyncio, json, time
import httpx
import numpy as np

BASE_URL = "http://localhost:8000/v1"
MODEL = "<MODEL_ID>"
API_KEY = "EMPTY"
PROMPT = "Explain the difference between CAN and CAN-FD in about 150 words."   # fix prompt for repeatability
MAX_TOKENS = 200

async def one_request(client: httpx.AsyncClient) -> dict:
    body = {"model": MODEL, "stream": True, "max_tokens": MAX_TOKENS, "temperature": 0.0,
            "messages": [{"role": "user", "content": PROMPT}]}
    t_start = time.perf_counter()
    t_first = None
    n_tokens = 0                      # counting SSE chunks ≈ tokens (approximation; prefer server usage stats)
    async with client.stream("POST", f"{BASE_URL}/chat/completions", json=body,
                             headers={"Authorization": f"Bearer {API_KEY}"}) as r:
        async for line in r.aiter_lines():
            if not line.startswith("data:"):
                continue
            payload = line[5:].strip()
            if payload == "[DONE]":
                break
            delta = json.loads(payload)["choices"][0]["delta"].get("content")
            if delta:
                n_tokens += 1
                if t_first is None:
                    t_first = time.perf_counter()
    t_end = time.perf_counter()
    ttft = (t_first or t_end) - t_start
    tpot = (t_end - (t_first or t_end)) / max(n_tokens - 1, 1)
    return {"ttft": ttft, "tpot": tpot, "e2e": t_end - t_start, "tokens": n_tokens}

async def run_level(concurrency: int, total_requests: int) -> dict:
    sem = asyncio.Semaphore(concurrency)          # cap in-flight requests
    async with httpx.AsyncClient(timeout=None) as client:
        async def guarded():
            async with sem:
                return await one_request(client)
        t0 = time.perf_counter()
        results = await asyncio.gather(*[guarded() for _ in range(total_requests)])
        wall = time.perf_counter() - t0
    ttft = np.array([r["ttft"] for r in results]); tpot = np.array([r["tpot"] for r in results])
    return {
        "concurrency": concurrency,
        "throughput_tok_s": sum(r["tokens"] for r in results) / wall,
        "ttft_p50": np.percentile(ttft, 50), "ttft_p95": np.percentile(ttft, 95),
        "tpot_p50_ms": np.percentile(tpot, 50) * 1000, "tpot_p95_ms": np.percentile(tpot, 95) * 1000,
    }

async def main():
    # Warm-up request: first call includes one-time costs (kernel compile, cache warm).
    async with httpx.AsyncClient(timeout=None) as c:
        await one_request(c)
    for conc in (1, 2, 4, 8, 16, 32, 64):
        print(await run_level(conc, total_requests=max(conc * 3, 12)))

asyncio.run(main())
# Plot throughput vs concurrency and p95 TPOT vs concurrency (matplotlib).
# The "knee" of the curve is your sizing operating point.
```

> **Benchmarking hygiene:** fixed prompts or a realistic prompt mix; warm-up; stable GPU clocks/thermals; same `max_tokens`; separate prompt-length and output-length experiments; report percentiles; record software versions, flags and hardware. Vendor benchmarks are marketing until reproduced on your workload.

## 10.3 Bottleneck diagnosis

| Symptom | Likely cause | Fix to try |
|---|---|---|
| High TTFT, low load | Long prompts / prefill compute | Prefix caching, shorter prompts, faster GPU, chunked prefill, quantization |
| TTFT spikes under load | Queueing / prefill interference | More replicas, chunked prefill, separate pools, limits |
| Low tokens/s per user, GPU memory full | KV pressure → small batches/preemption | Lower max context, KV quantization, more VRAM, fewer slots |
| Low total throughput, GPU util low | Client/gateway bottleneck, small batches, CPU-bound tokenization | Raise concurrency, check CPU, async I/O |
| OOM at startup | Weights + KV pool exceed VRAM | Smaller model/quant, lower `max-model-len`, tensor parallel |
| Good speed then degradation | Thermal/power throttling | Cooling, clocks (check `nvidia-smi -q -d PERFORMANCE`) |
| Quality drops after optimization | Over-aggressive quantization / sampling changes | Re-run eval (Module 13) |

## 10.4 Optimization toolbox (ordered by typical effort)

1. **Right-size the model** (smallest model that passes your eval).
2. **Quantize** (FP8/INT8/4-bit) — validate quality.
3. **Tune context limits** to real needs.
4. **Enable prefix caching** for repeated system prompts/RAG templates.
5. **Tune batching limits** (max seqs / batched tokens) to SLO.
6. **Speculative decoding** for latency-sensitive single-user flows `[VERIFY gains on your workload]`.
7. **Tensor parallelism** only when the model does not fit or you need lower latency and have fast interconnect (Track 9).
8. **Compiled engines (TensorRT-LLM)** for peak NVIDIA performance, after the above.
9. **Route** small/easy requests to smaller models (see Module 12).

## 10.5 Gate questions

1. Define TTFT and TPOT; which depends mainly on prefill and which on decode?
2. Why report p95/p99?
3. Given a throughput-vs-concurrency curve, how do you pick the operating point?
4. A user complains the first token is slow only when others are using the system. Hypotheses and tests?

---

# Module 11 — GPU sizing and infrastructure planning

> Deep infrastructure design (networking, multi-node, cooling, power, scheduling) is Track 9. This module produces a defensible **single-node sizing** and the method that Track 9 extends.

## 11.1 Sizing method (always follow these steps)

```mermaid
flowchart TD
    A["1. Workload definition<br/>users, requests/user/hour, prompt & output lengths,<br/>peak factor, SLOs, quality tier"] --> B["2. Model candidates<br/>from Module 13 eval"]
    B --> C["3. Memory model<br/>weights + KV(ctx × concurrency) + overhead"]
    C --> D["4. Performance model<br/>decode ceiling from bandwidth; prefill from FLOPs;<br/>then MEASURE on real hardware"]
    D --> E["5. GPU options<br/>VRAM, bandwidth, interconnect, price, availability, power"]
    E --> F["6. Redundancy & growth<br/>N+1, headroom, 12–24 month growth"]
    F --> G["7. Total cost<br/>capex + power + cooling + ops + licensing"]
    G --> H["8. Validate with a pilot / rental benchmark before purchase"]
```

## 11.2 The memory model (explicit assumptions)

```
VRAM_required =
      W   (weights bytes at chosen precision)
    + KV  (kv_bytes_per_token × avg_tokens_per_seq × concurrent_seqs)
    + A   (activations/workspace — ASSUMPTION: 5–15% of weights or measured)
    + O   (CUDA context/framework overhead — ASSUMPTION: ~1–3 GiB per GPU, measure)
VRAM_available = GPU_VRAM × utilization_cap     (ASSUMPTION: 0.85–0.95)
Need: VRAM_required ≤ VRAM_available  (per GPU, or aggregated across tensor-parallel GPUs with per-GPU overheads)
```

## 11.3 Lab 11 — `sizing.py`

```python
# lab11_sizing/sizing.py
# Single-node GPU sizing calculator with EXPLICIT assumptions. Output is an estimate to be validated by measurement.

from dataclasses import dataclass

@dataclass
class Assumptions:
    weight_bytes_per_param: float = 2.0     # FP16/BF16=2, FP8/INT8=1, 4-bit≈0.55 incl. scales (ASSUMPTION)
    kv_bytes_per_elem: float = 2.0          # FP16 KV; 1.0 if FP8 KV (verify support/quality)
    activation_frac_of_weights: float = 0.10  # ASSUMPTION; measure on real engine
    overhead_gib_per_gpu: float = 2.0        # CUDA context etc.; ASSUMPTION
    vram_utilization_cap: float = 0.90       # leave headroom for fragmentation/spikes
    peak_factor: float = 1.5                 # peak concurrency / average concurrency (ASSUMPTION from usage data)

@dataclass
class Model:
    name: str
    params_b: float        # TOTAL parameters in billions (for MoE use total, not active!)
    layers: int
    kv_heads: int
    head_dim: int

@dataclass
class Workload:
    active_users: int
    req_per_user_per_min: float
    avg_request_seconds: float   # measured/benchmarked duration incl. queueing
    avg_ctx_tokens: int          # average prompt+output length held in KV
    max_ctx_tokens: int          # worst case you must support

def concurrency_littles_law(w: Workload, a: Assumptions) -> int:
    arrival_per_s = w.active_users * w.req_per_user_per_min / 60.0
    avg_conc = arrival_per_s * w.avg_request_seconds          # Little's Law
    return int(round(avg_conc * a.peak_factor))

def vram_needed_gib(m: Model, w: Workload, a: Assumptions, conc: int, n_gpus: int = 1) -> dict:
    weights_gib = m.params_b * 1e9 * a.weight_bytes_per_param / 1024**3
    kv_per_tok = 2 * m.layers * m.kv_heads * m.head_dim * a.kv_bytes_per_elem
    kv_gib = kv_per_tok * w.avg_ctx_tokens * conc / 1024**3
    act_gib = weights_gib * a.activation_frac_of_weights
    over_gib = a.overhead_gib_per_gpu * n_gpus
    total = weights_gib + kv_gib + act_gib + over_gib
    return {"weights": weights_gib, "kv": kv_gib, "activations": act_gib,
            "overhead": over_gib, "total": total}

def min_gpus(m, w, a, conc, gpu_vram_gib, max_gpus=8):
    for n in range(1, max_gpus + 1):
        need = vram_needed_gib(m, w, a, conc, n)["total"]
        if need <= gpu_vram_gib * a.vram_utilization_cap * n:
            return n, need
    return None, None

if __name__ == "__main__":
    a = Assumptions()
    # ILLUSTRATIVE numbers only — replace with measured workload and real model config.
    w = Workload(active_users=200, req_per_user_per_min=1.0, avg_request_seconds=12,
                 avg_ctx_tokens=6000, max_ctx_tokens=16000)
    m = Model("example-70B-GQA", params_b=70, layers=80, kv_heads=8, head_dim=128)

    conc = concurrency_littles_law(w, a)
    print("Design concurrency:", conc)

    for label, bpp in (("FP16", 2.0), ("FP8/INT8", 1.0), ("4-bit", 0.55)):
        a.weight_bytes_per_param = bpp
        for gpu_name, vram in (("48GiB-class", 48), ("80GiB-class", 80), ("141GiB-class", 141)):
            n, need = min_gpus(m, w, a, conc, vram)
            print(f"{label:9s} on {gpu_name:12s}: min GPUs = {n}  (needs ≈ {need and round(need,1)} GiB total)")
    # NEXT STEPS (not in code): check bandwidth for the latency SLO, interconnect for tensor parallelism,
    # then validate with a benchmark on rented/pilot hardware.
```

## 11.4 Performance sanity check (decode ceiling for latency SLO)

For a target per-user decode speed `S` tokens/s with batch `B` on `G` GPUs (tensor-parallel, ideal scaling — **optimistic**):

```
step_time ≈ (weight_bytes / G + KV_bytes_read_per_step) / bandwidth_per_GPU
per-user tokens/s ≈ 1 / step_time        (all B users advance one token per step)
total tokens/s    ≈ B × per-user tokens/s
```

Real systems fall short due to communication, kernel efficiency and scheduling. **Always benchmark.**

## 11.5 Infrastructure checklist (links to Track 9)

| Area | Question | Track |
|---|---|---|
| GPU model & count | VRAM, bandwidth, interconnect (NVLink vs PCIe) | 2 / 9 |
| Server | CPU cores, system RAM (≥ model load staging), PCIe lanes, NVMe | 9 |
| Power & cooling | Power per GPU/server, rack power, cooling capacity | 9 |
| Networking | Bandwidth between nodes, clients, storage | 9 |
| Software stack | OS, driver, CUDA, container runtime, engine versions | 2 / 9 |
| Redundancy | N+1, failover, model load time | 7 / 9 |
| Security | Isolation, secrets, model supply chain, physical security | 7 / 9 |
| Monitoring | DCGM/engine metrics, alerting | 7 / 9 |
| Licensing | Driver/data-center terms, NIM/AI Enterprise, model licenses | 2 / 9 |
| Procurement | Lead times, support contracts, budget cycle | 9 |

## 11.6 Deliverable: sizing report template

```markdown
# GPU Sizing Report — <date>
## Workload (measured or assumed — label each)
## Candidate models and why (link to eval results)
## Assumptions table (precision, KV dtype, context, concurrency, overhead, utilization cap, peak factor)
## Memory results per candidate
## Performance estimate vs measured (pilot) numbers
## GPU/server options with current prices and availability [VERIFY date-stamped]
## Redundancy, growth, power/cooling implications
## Risks and open questions
## Recommendation (with the conditions under which it would change)
```

## 11.7 Gate questions

1. Why must MoE be sized by total parameters for memory?
2. Which assumptions in `sizing.py` most strongly change the answer? Perform a sensitivity analysis.
3. When is tensor parallelism necessary versus merely possible?
4. Why validate with a pilot before purchase?

---

# Module 12 — Local vs cloud vs hybrid deployment architectures

## 12.1 Options

```mermaid
flowchart LR
    subgraph A["A. Hosted-only"]
        A1["All traffic → hosted LLM API"]
    end
    subgraph B["B. Local-only"]
        B1["All traffic → own GPUs (open-weight)"]
    end
    subgraph C["C. Hybrid"]
        C1["Gateway + router"] --> C2["Local GPUs"]
        C1 --> C3["Hosted LLM"]
    end
    subgraph D["D. Private cloud GPUs"]
        D1["Rented/dedicated GPUs in cloud tenancy<br/>running open-weight models"]
    end
```

| Option | Pros | Cons | Fit |
|---|---|---|---|
| **A. Hosted-only** | Best quality access, no hardware, fastest start | Data leaves network; per-token cost; provider dependency | Typical starting point; low-sensitivity work |
| **B. Local-only** | Max control/privacy, predictable cost at high utilization | Capex, ops burden, quality ceiling of open models | Strictly confidential environments |
| **C. Hybrid** | Right tool per task; resilience; incremental migration | Routing/policy complexity; two stacks to govern | **A common target for many organisations** |
| **D. Private cloud GPUs** | No capex, elastic | Cost at steady load; data-residency/contract review | Bridge before buying hardware; burst capacity |

## 12.2 Routing policy design

```mermaid
flowchart TD
    R["Request + metadata<br/>(user, dept, data class, task type, tools needed, context size)"] --> P1{"Data class = restricted?"}
    P1 -- Yes --> LOC["Local model (only allowed path)"]
    P1 -- No --> P2{"Task needs frontier reasoning<br/>or long complex agent run?"}
    P2 -- Yes --> HOST["Hosted model"]
    P2 -- No --> P3{"Local capacity available<br/>& quality OK for task type?"}
    P3 -- Yes --> LOC
    P3 -- No --> HOST
    LOC --> F{"Local failure/overload?"}
    F -- "Yes & policy allows" --> HOST
    F -- "Yes & NOT allowed" --> ERR["Queue / degrade / fail explicitly"]
```

**Rule:** failover from local to hosted must **respect data classification**. Never silently fail open for restricted data.

## 12.3 Break-even analysis

```
Hosted monthly cost  = (input_tokens × price_in + output_tokens × price_out) per month   [VERIFY prices]
Local monthly cost   = capex / amortization_months + power + cooling + hosting
                       + staff time (fraction of FTE) + support/licensing + spare capacity
Break-even utilization is where Local ≤ Hosted for the SAME quality tier of work.
```

```python
# lab12_hybrid_routing/breakeven.py
# Illustrative break-even model. ALL numbers are placeholders to be replaced with quotes and measurements.

def hosted_monthly(in_tok_m: float, out_tok_m: float, price_in_per_m: float, price_out_per_m: float) -> float:
    # tokens in MILLIONS per month × price per million tokens
    return in_tok_m * price_in_per_m + out_tok_m * price_out_per_m

def local_monthly(capex: float, amort_months: int, power_kw: float, kwh_price: float,
                  hosting_per_month: float, staff_fte_fraction: float, fte_monthly_cost: float,
                  licensing_per_month: float = 0.0) -> float:
    power = power_kw * 24 * 30 * kwh_price          # assumes continuous draw; refine with utilization
    return (capex / amort_months + power + hosting_per_month
            + staff_fte_fraction * fte_monthly_cost + licensing_per_month)

# Compare at varying token volumes, then ALSO compare quality-adjusted:
# if the local model cannot do the hosted model's work, the cost comparison is meaningless.
```

**What the cost math often misses:** staff time, idle capacity, procurement lead time, model-refresh cadence, evaluation effort, security work, downtime risk, and the *quality gap* (a cheaper model that needs more human rework is not cheaper).

## 12.4 Migration path (incremental, low-risk)

```mermaid
timeline
    title Suggested migration roadmap (adapt to your reality)
    Phase 0 : Gateway with OpenAI-compatible contract : Usage logging and token accounting : Data classification policy
    Phase 1 : Pilot local model on 1 GPU / rented GPU : Evaluate on internal tasks (Module 13)
    Phase 2 : Route low-risk bulk tasks locally : Keep frontier tasks hosted
    Phase 3 : Restricted-data workloads local-only : Hybrid failover rules
    Phase 4 : Scale cluster, add monitoring/SLOs : Fine-tuned/specialized models (Track 6)
```

## 12.5 Gate questions

1. Design a routing policy for three data classifications.
2. What costs are most often omitted from local-vs-hosted comparisons?
3. Why must failover respect data classification?
4. Defend hybrid to (a) a security officer, (b) a finance manager.

---

# Module 13 — Model benchmarking and selection

## 13.1 Fundamentals: three kinds of evaluation

| Kind | Examples | Use | Risk |
|---|---|---|---|
| **Public benchmarks** | General knowledge, reasoning, coding, math, instruction-following suites `[VERIFY current ones]` | Cheap shortlisting | Contamination, saturation, not your domain, can be gamed |
| **Leaderboards / arenas** | Human preference ranking sites | Style/helpfulness signal | Not task-specific; verbosity bias |
| **Internal task evals** | Your own prompts + gold answers/rubrics | **Decision-grade** | Needs effort and good design (Track 6 deepens this) |

> Never invent or recall benchmark numbers from memory in a decision document. Cite the source, date and settings, or run the eval yourself.

## 13.2 Selection scorecard

| Criterion | Weight (example) | Measure |
|---|---|---|
| Task quality on internal eval | 35% | Pass rate / rubric score |
| License fit (commercial use, restrictions) | Gate (pass/fail) | Legal review |
| Hardware fit (VRAM at chosen quant, concurrency) | 15% | Module 11 |
| Latency/throughput vs SLO | 15% | Module 10 |
| Tool-calling / structured-output reliability | 10% | Agent test suite (Track 3) |
| Context length actually usable | 5% | Long-context retrieval test |
| Language coverage | 5% | Eval subset |
| Safety/behavior fit | 5% | Red-team subset |
| Ecosystem/engine support, maintenance | 5% | Engine compatibility check |
| Weights provenance/security | Gate | Source verification |

## 13.3 Selection workflow

```mermaid
flowchart TD
    A["Define tasks & SLOs"] --> B["Build internal eval set<br/>(30–200 representative items, with gold/rubric)"]
    B --> C["Shortlist from public sources<br/>(license + size + engine support)"]
    C --> D["Run each candidate:<br/>same prompts, same params, same harness"]
    D --> E["Score: automatic checks + LLM-judge (calibrated) + human spot-check"]
    E --> F["Measure speed/memory (Modules 10–11)"]
    F --> G["Scorecard → ranked shortlist"]
    G --> H["Pilot with real users"]
    H --> I["Monitor in production; re-evaluate on model/version change"]
```

## 13.4 Lab 13 — `eval_harness.py`

```python
# lab13_eval_harness/eval_harness.py
# Minimal internal evaluation harness. Works against any OpenAI-compatible endpoint.
# Educational baseline. Track 6 teaches rigorous eval design (leakage, judge bias, statistics).
# Requires: pip install openai

import json, re, time
from openai import OpenAI

# ---- Eval set: keep in a JSONL file in real use; inline here for clarity -----------------------
EVAL_SET = [
    {"id": "q1", "prompt": "In AUTOSAR Classic, what does RTE stand for? Answer in one line.",
     "check": {"type": "contains_any", "values": ["runtime environment", "run-time environment"]}},
    {"id": "q2", "prompt": "Return ONLY JSON with keys 'asil' and 'reason' for: a braking function failure.",
     "check": {"type": "json_keys", "keys": ["asil", "reason"]}},
    # Add 30–200 items from REAL internal tasks (anonymized/non-confidential for external testing).
]

def check_output(text: str, check: dict) -> bool:
    """Automatic, deterministic checks (preferred over LLM judging where possible)."""
    t = check["type"]
    if t == "contains_any":
        return any(v.lower() in text.lower() for v in check["values"])
    if t == "regex":
        return re.search(check["pattern"], text) is not None
    if t == "json_keys":
        try:
            obj = json.loads(text)
            return all(k in obj for k in check["keys"])
        except Exception:
            return False
    raise ValueError(f"unknown check type {t}")

def evaluate(base_url: str, api_key: str, model: str, samples_per_item: int = 3) -> dict:
    client = OpenAI(base_url=base_url, api_key=api_key)
    passed, total, latencies = 0, 0, []
    for item in EVAL_SET:
        for _ in range(samples_per_item):             # sample multiple times: outputs are stochastic
            t0 = time.perf_counter()
            r = client.chat.completions.create(
                model=model, temperature=0.2, max_tokens=300,
                messages=[{"role": "user", "content": item["prompt"]}],
            )
            latencies.append(time.perf_counter() - t0)
            ok = check_output(r.choices[0].message.content or "", item["check"])
            passed += ok; total += 1
    return {"model": model, "pass_rate": passed / total, "p50_latency_s": sorted(latencies)[len(latencies)//2]}

if __name__ == "__main__":
    # Compare candidates behind the same API contract (swap base_url/model only).
    candidates = [
        ("http://localhost:8000/v1", "EMPTY", "<local-model-A>"),
        ("http://localhost:8001/v1", "EMPTY", "<local-model-B>"),
    ]
    for url, key, model in candidates:
        print(evaluate(url, key, model))
    # LIMITATIONS to discuss: tiny sample, no confidence intervals, no leakage control, no judge calibration.
```

## 13.5 Pitfalls checklist

- [ ] Chat template mismatch silently lowers scores.
- [ ] Different sampling params between candidates.
- [ ] Contaminated public benchmark (model saw the test data).
- [ ] Tiny eval set → noise mistaken for differences; add confidence intervals (Track 6).
- [ ] LLM-as-judge bias (verbosity/self-preference); calibrate against human labels.
- [ ] Evaluating only the happy path; add adversarial/edge/long-context cases.
- [ ] Not re-evaluating after changing quantization, engine version or model revision.

## 13.6 Gate questions

1. Why are public benchmarks insufficient for selection?
2. How large and how diverse should an internal eval set be, and what are the statistical caveats?
3. Why re-run evals after quantization or engine upgrades?

---

# Capstone: Track 2 integrated project

**Title:** *Private LLM Serving Pilot and Sizing Proposal for the Company*

**Deliverables**

1. **Selection dossier:** 3 candidate open-weight models, licenses reviewed, internal-eval results (Module 13), compared with the hosted baseline.
2. **Running pilot:** one model served by vLLM (or Ollama for Tier A) behind the Lab 8 gateway, called from Open WebUI *(configuration detail → Track 4)*.
3. **Benchmark report:** TTFT/TPOT/throughput vs concurrency curves; identified operating point and bottleneck analysis.
4. **Sizing report:** using `sizing.py` and the template in 11.6, with an assumptions table and sensitivity analysis.
5. **Architecture proposal:** hybrid design with routing policy and failure behavior; break-even analysis.
6. **Handoff spec for other tracks:** the Layer-4 contract (endpoints, models, limits, auth, metrics) that Tracks 3/4/5/8/9 depend on.

**Rubric (self- and instructor-scored, 1–5 each):** correctness of math; clarity of assumptions; reproducibility of benchmarks; security/licensing awareness; trade-off reasoning; honesty about uncertainty.

---

## Cross-track dependency map

| Track 2 output | Used by | How |
|---|---|---|
| OpenAI-compatible endpoint + gateway contract | **Track 3** (agents), **Track 4** (Open WebUI/Hermes), **Track 8** (harness provider adapters) | Configure model providers; tool-calling parser must match the model |
| KV/context/concurrency math | **Track 5** (RAG context budgets), **Track 7** (capacity planning) | Decide chunk counts and max context per request |
| Quantization & serving of adapters | **Track 6** (fine-tuning/eval) | Deploy LoRA/merged models, compare quantized variants |
| Sizing method, GPU fundamentals | **Track 9** (infrastructure) | Extended to multi-GPU/node, networking, power, scaling |
| Benchmark & eval harness | **Track 6**, **Track 7** | Rigorous eval design; regression gates in CI/CD |
| Routing/failover policy | **Track 7** (security/governance), **Track 8** (provider switching) | Enforce data classification at the gateway |
| Model/version registry concept | **Track 7** (change management) | Controlled model rollout |


**Suggested integrated checkpoints**

- After Track 2 + Track 3: run a simple tool-calling agent against your local endpoint; compare with the hosted cloud LLM.
- After Track 2 + Track 5: measure how RAG context length changes TTFT and concurrency.
- After Track 2 + Track 6: serve a LoRA-adapted model and compare it with the base on your eval set.

---

## Embedded-engineering analogies (cheat sheet)

| LLM serving concept | Embedded/automotive analogy |
|---|---|
| Weights in VRAM | Calibration/flash data resident in fast memory |
| KV cache | Per-task runtime state/stack (grows with "history") |
| PagedAttention | MMU paging instead of static contiguous buffers |
| Continuous batching | Scheduler admitting jobs every tick rather than at frame boundaries |
| Memory-bandwidth bound decode | Flash-wait-state-bound DSP loop |
| Prefill vs decode | Burst initialization vs steady-state cyclic task |
| TTFT / TPOT | Response time to first event / cycle time |
| p99 latency | Worst-case execution time mindset |
| Quantization | Fixed-point arithmetic replacing floating point |
| Tensor parallelism | Splitting a computation across cores with sync points |
| Gateway + router | Gateway ECU with routing tables and firewall rules |
| Model/version pinning | Software baseline/release configuration management |
| Chat template mismatch | Signal packing/endianness mismatch in a COM stack |
| Eval regression suite | HIL/SIL regression tests for each software release |
| Safety/data-classification routing | Freedom-from-interference / partitioning policy (ASIL separation mindset) |

---

## Glossary

| Term | Definition |
|---|---|
| **Token** | Sub-word unit the model reads/writes |
| **Parameter / weight** | A learned number in the model |
| **Open-weight** | Weights downloadable under a license |
| **Dense vs MoE** | All params active per token vs a subset of experts |
| **GQA/MQA/MHA** | Attention variants differing in number of K/V heads |
| **KV cache** | Stored attention keys/values of past tokens |
| **Prefill / decode** | Prompt processing / token generation phases |
| **TTFT / TPOT** | Time to first token / time per output token |
| **Quantization** | Representing weights with fewer bits |
| **GGUF / safetensors** | Model file formats |
| **VRAM / HBM / GDDR** | GPU memory types/terms |
| **CUDA** | NVIDIA's GPU programming platform |
| **Tensor Core** | GPU matrix-multiply hardware unit |
| **Tensor/pipeline parallelism** | Splitting model across GPUs by tensor/layers |
| **Continuous batching** | Per-step admission/removal of sequences |
| **PagedAttention** | Paged KV-cache management |
| **Prefix caching** | Reusing KV for identical prompt prefixes |
| **Speculative decoding** | Draft-and-verify token generation |
| **OpenAI-compatible API** | De facto REST schema for chat completions |
| **NIM** | NVIDIA Inference Microservices containers |
| **SLO** | Service-level objective (e.g., p95 TTFT < 2 s) |
| **Goodput** | Throughput that meets the SLO |
| **Little's Law** | L = λ × W (concurrency = arrival rate × time in system) |

---

## Verification checklist and official sources

Before any recommendation, verify (and date-stamp) the following. Prefer **official documentation**:

| Item | Where to verify |
|---|---|
| Model architecture/config, license text | Model card + license file on the publisher's Hugging Face repository / official site |
| Supported models, flags, features of vLLM | vLLM official docs (`docs.vllm.ai`) and release notes |
| Ollama commands, Modelfile syntax, API | Ollama official docs (`ollama.com`, GitHub repository docs) |
| llama.cpp / GGUF quantization types | llama.cpp GitHub repository docs |
| NIM supported models, GPU profiles, licensing | NVIDIA NIM documentation (`docs.nvidia.com/nim`) and NVIDIA AI Enterprise licensing pages |
| GPU specs (VRAM, bandwidth, TDP, interconnect) | Vendor datasheets and whitepapers (NVIDIA product pages) |
| CUDA/driver compatibility | NVIDIA CUDA release notes / compatibility documentation |
| PyTorch/CUDA wheel matrix | PyTorch official install selector |
| Hosted model pricing and data-retention terms | Provider's official pricing page and contract/DPA |
| Benchmarks | Original paper/leaderboard + your own reproduction |

**Fact-labeling convention used in this program**

- **[Confirmed]** verified from an official source on a stated date.
- **[Assumption]** stated engineering assumption.
- **[Recommendation]** reasoned advice, not a fact.
- **[VERIFY]** must be checked before use.

---

## Progress tracker and handoff template

### Track 2 progress record (update after each module)

| Module | Status | Date | Lab done | Gate passed | Weak areas / notes |
|---|---|---|---|---|---|
| Diagnostic | ☐ | | n/a | n/a | |
| 1 Proprietary vs open-weight | ☐ | | ☐ | ☐ | |
| 2 Architectures & params | ☐ | | ☐ | ☐ | |
| 3 Formats & quantization | ☐ | | ☐ | ☐ | |
| 4 GPU/VRAM/CUDA | ☐ | | ☐ | ☐ | |
| 5 Inference internals | ☐ | | ☐ | ☐ | |
| 6 Ollama & local tools | ☐ | | ☐ | ☐ | |
| 7 vLLM & NIM | ☐ | | ☐ | ☐ | |
| 8 Serving architecture | ☐ | | ☐ | ☐ | |
| 9 Context/KV/batching | ☐ | | ☐ | ☐ | |
| 10 Latency/throughput | ☐ | | ☐ | ☐ | |
| 11 GPU sizing | ☐ | | ☐ | ☐ | |
| 12 Local/cloud/hybrid | ☐ | | ☐ | ☐ | |
| 13 Benchmarking/selection | ☐ | | ☐ | ☐ | |
| Capstone | ☐ | | ☐ | ☐ | |

### Environment record (fill once)

```text
Lab tier available: A / B / C
GPU model + VRAM:
OS / driver / CUDA version:
Python version:
Engines installed (versions):
Models downloaded:
Company GPU access status:
```

### Handoff prompt (paste into a new Track 2 chat if the session is lost)

```text
I am an engineer following the AI Systems Engineering program
(9 tracks, five-layer architecture). We are in Track 2: LLM Engineering and Deployment.
The attached Track 2 reference defines the 13-module sequence, labs and gate questions.
Progress so far: <paste the progress table + environment record>.
Please continue with Module <N>, following the methodology
(fundamentals → internals → architecture → practice → real-world application → trade-offs → assessment),
one subject at a time, with explicit assumptions for any hardware numbers, and verified sources for
current facts. Give concise, direct, honest assessments. Start by checking the gate questions of Module <N-1>
if they are not yet recorded as passed.
```

### Cross-track handoff (when finishing Track 2)

```text
Track 2 completion summary:
- Demonstrated competencies: ...
- Weak areas: ...
- Layer-4 contract for other tracks: endpoints, models, context limits, auth, metrics, routing rules.
- Open questions: licensing decisions, GPU procurement status, data-classification policy.
- Recommended next track(s): Track 9 (infrastructure) and/or Track 3 (agents) depending on organisational priority.
```

---

*End of Track 2 Master Reference. Time-sensitive facts marked `[VERIFY]` must be checked at the time of use; they are intentionally not hard-coded so this document does not silently go stale.*
