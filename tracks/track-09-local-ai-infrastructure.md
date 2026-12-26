# Track 9 — Local AI Platform & Infrastructure Engineering

> **Fast-Track map (added 2026-12-20; see `book/`):**
> - **Roles (see `book/Appendix-A-Role-Guide.md`):** SYS O · AIE U · FDE U · PO A (cost and hosted-vs-local decision)
> - **Must (book week 5, chapter 7):** Section 4 Hosted vs local inference; Section 7 Engineering math (7.1 master equation, 7.2 throughput, 7.4 calculator); Section 9 Inference engines (9.1-9.3); Section 10 Serving APIs and the model gateway; Section 11 Routing, fallback, hybrid inference.
> - **Should:** Section 8 Model formats, quantization, licensing (8.3 licensing checklist, 8.4 comparison method); Section 15 Observability and benchmarking; Section 16 Security and enterprise deployment.
> - **Later (long-term depth):** Section 12 Multi-GPU and scaling; Section 13 Containers, networking, private infrastructure; Section 17 Lifecycle, versioning, cost; Section 18 Twelve deliverables; Section 6 full 25-module curriculum; Section 21 open questions.

### Ultimate Reference Plan (Project: AI Systems Engineering)

> **Audience:** engineers following the AI roles program | **Created:** 2026-12-07 | **Status:** Track 9 started, diagnostic phase
> **How to use this file:** Paste it (or the relevant section) into any new chat to restore full context. Each module ends with a *handoff prompt* you can reuse.
> **Accuracy rule:** Anything marked **[VERIFY]** is a value that changes over time (model names, licenses, GPU specs, software flags, prices). Verify against official docs before making a purchase or architecture decision. Nothing here is a benchmark; all performance numbers are *theoretical estimates* with stated assumptions.

---

## Table of Contents
1. Purpose, scope, outcomes
2. Position in the overall program (all 9 tracks)
3. Reference architecture (5 layers + Track 9 internals)
4. Hosted vs local inference (hosted cloud LLM vs open-weight)
5. Prerequisites and diagnostic
6. Curriculum: 25 modules in 7 phases
7. Engineering math: sizing models and GPUs
8. Model formats, quantization, licensing
9. Inference engines: Ollama, vLLM, NIM, others
10. Serving APIs and the model gateway
11. Routing, fallback, hybrid inference
12. Multi-GPU and scaling
13. Containers, networking, private infrastructure
14. Integration: Open WebUI, Hermes, desktop app
15. Observability and benchmarking
16. Security and enterprise deployment
17. Lifecycle, versioning, cost
18. 12 deliverables (hands-on roadmap)
19. Assessments and progress record
20. Libraries and tooling list
21. Open questions / things to verify
22. Glossary
23. Handoff prompts

---

## 1. Purpose, scope, outcomes

**Goal:** Design, size, deploy, operate, and integrate the *private* AI infrastructure that powers the organisation AI ecosystem (browser UI, desktop app, agents, RAG).

**In scope (Track 9):**

- GPU hardware selection and sizing with real calculations
- Open-weight model selection and licensing
- Model serving (Ollama, vLLM, NIM), OpenAI-compatible APIs
- Model gateway, routing, fallback, hybrid with hosted cloud LLM
- Multi-GPU, batching, KV cache, throughput, concurrency
- Docker, networking, observability, security of the serving stack
- Integration *points* toward Open WebUI, Hermes, Track 8 desktop app

**Out of scope (reference only, do not duplicate):**

| Topic | Owned by |
|---|---|
| General LLM deployment concepts, prompting, API basics | Track 2 |
| Agent design, tool calling logic | Track 3 |
| Hermes / Open WebUI internals and configuration | Track 4 |
| RAG, embeddings pipelines, vector DB design | Track 5 |
| Fine-tuning, evaluation methodology | Track 6 |
| Production architecture, enterprise governance patterns | Track 7 |
| Desktop app, harness, permissions, MCP client | Track 8 |

**End-of-track outcomes (measurable):**

1. Given a workload (users, context length, task mix), produce a documented GPU server spec with calculations and stated assumptions.
2. Deploy a multi-model serving stack with a gateway, auth, metrics, and fallback.
3. Measure TTFT, tokens/s, and concurrency limits and explain *why* they are what they are.
4. Connect Open WebUI, Hermes, and the desktop app to one stable internal API.
5. Swap a model or provider without changing client code.

---

## 2. Position in the overall program

```mermaid
flowchart LR
    T1[T1 AI/ML/LLM Fundamentals] --> T2[T2 LLM Eng & Deployment]
    T1 --> T9
    T2 --> T9[T9 Local AI Infrastructure]
    T2 --> T3[T3 Agent Engineering]
    T3 --> T4[T4 Hermes & Open WebUI]
    T2 --> T5[T5 Advanced RAG]
    T1 --> T6[T6 Fine-tuning & Eval]
    T9 --> T6
    T9 --> T7[T7 Production & Enterprise Arch]
    T4 --> T7
    T5 --> T7
    T3 --> T8[T8 Harness & Desktop App]
    T9 --> T8
    T4 --> T8
```

**Track 9 provides to others:**

| Consumer | What Track 9 provides |
|---|---|
| T3 / T4 (agents, Hermes) | OpenAI-compatible endpoint, model aliases, tool-calling-capable models |
| T5 (RAG) | Embedding model endpoint, reranker endpoint, long-context model |
| T6 (fine-tuning) | GPU capacity planning, serving of LoRA/fine-tuned models |
| T7 (production) | Observability, SLOs, security baseline, DR/capacity inputs |
| T8 (desktop app) | Stable gateway API contract, auth model, provider abstraction |

**Track 9 consumes:** T1 for ML basics (tokens, attention, parameters), T2 for API/serving concepts (do not re-teach; link).

---

## 3. Reference architecture

### 3.1 The five logical layers

```mermaid
flowchart TB
    subgraph L1[Layer 1 - Employee Interface]
        OW[Open WebUI]
        DA[Desktop App - Track 8]
        IDE[IDE integrations]
    end
    subgraph L2[Layer 2 - API Gateway and Identity]
        GW[Model Gateway / API Gateway]
        IDP[SSO - OIDC / RBAC / Audit]
    end
    subgraph L3[Layer 3 - AI Orchestration]
        HM[Hermes]
        AR[Other agent runtimes]
        MCP[MCP servers / tools]
    end
    subgraph L4[Layer 4 - Model Serving]
        VLLM[vLLM]
        OLL[Ollama - dev/small]
        NIM[NVIDIA NIM - optional]
        CL[Hosted cloud LLM API]
    end
    subgraph L5[Layer 5 - Enterprise Data]
        VDB[(Vector DB)]
        DOC[(Docs / Jira / Confluence / Repos)]
    end
    OW --> GW
    DA --> GW
    IDE --> GW
    GW --> IDP
    GW --> HM
    GW --> VLLM
    GW --> CL
    HM --> GW
    HM --> MCP
    MCP --> DOC
    HM --> VDB
    VLLM --> GPU[(GPU Hardware)]
    OLL --> GPU
    NIM --> GPU
```

Layers are **logical**; physically several can share one machine early on.

### 3.2 Track 9 internal separation (the key design discipline)

| Component | Responsibility | Must NOT do |
|---|---|---|
| **GPU infrastructure** | Drivers, CUDA, container runtime, power/cooling, interconnect | Know about users or prompts |
| **Model serving** | Load weights, run inference, batching, KV cache, expose a model API | Do auth/business routing |
| **Model gateway** | Single stable API, auth, rate limits, routing, fallback, logging, cost accounting | Run models |
| **Agent runtime** (Hermes etc.) | Plan, call tools, manage memory | Talk directly to a specific engine |
| **Desktop app / Open WebUI** | UI, sessions, local permissions | Hardcode provider or model name |
| **Enterprise data services** | Vector DB, doc stores, connectors | Be coupled to a model provider |

**Rule:** every client talks only to the gateway, using *logical model aliases* (`chat-default`, `code-large`, `embed-default`), never raw engine URLs or vendor model IDs.

### 3.3 End-to-end request sequence

```mermaid
sequenceDiagram
    autonumber
    participant U as User (Desktop / Browser)
    participant GW as Model Gateway
    participant ID as Identity (SSO/RBAC)
    participant R as Router
    participant V as vLLM (local)
    participant C as Hosted cloud LLM
    participant M as Metrics/Audit
    U->>GW: POST /v1/chat/completions (model=chat-default, token)
    GW->>ID: validate token, resolve role/team
    ID-->>GW: claims (role, data-classification clearance)
    GW->>R: alias + request metadata (sensitivity, size, tools)
    alt sensitive OR policy says local
        R->>V: forward (mapped model id)
        V-->>GW: stream tokens (SSE)
    else allowed external and needs top quality
        R->>C: forward via provider adapter
        C-->>GW: stream tokens
    end
    opt primary fails or times out
        R->>V: fallback route
    end
    GW->>M: log tokens, latency, route, user, cost
    GW-->>U: stream response
```

---

## 4. Hosted vs local inference (never blur this)

| Aspect | Hosted cloud LLM | Local open-weight |
|---|---|---|
| Weights | Proprietary, **cannot** be downloaded or run on own GPUs | Downloadable (license-dependent) |
| Where data goes | Cloud provider API (check contract, retention, region) | Stays inside your network |
| Capacity | Elastic, vendor-managed | Fixed by GPUs you buy |
| Cost model | Per token | Capex + power + ops; near-zero marginal cost per token |
| Customization | Prompting, tools | Fine-tuning, LoRA, quantization, custom serving |
| Ops burden | Low | High (drivers, upgrades, monitoring) |

**Hybrid principle:** route by *data sensitivity, task difficulty, cost, and availability*, not by habit. The hosted provider stays a first-class option behind the gateway where policy permits. Local models handle sensitive, high-volume, or latency-critical workloads.

Do not assume current tools are permanent: Open WebUI and Hermes are replaceable *because* of the gateway contract.

---

## 5. Prerequisites and diagnostic

Diagnostic order (one question at a time, per project rules):

1. Linux CLI, SSH, systemd, logs ← **current question awaiting your answer**
2. Python (venv, pip, async, HTTP clients)
3. Docker (images, volumes, networks, compose, GPU passthrough)
4. Networking (TCP/IP, DNS, TLS, reverse proxy, VLAN/firewall)
5. GPU/CUDA exposure (nvidia-smi, any CUDA code)
6. LLM deployment exposure (any local model run, API usage)

**Embedded-engineer mapping (use these analogies):**

| Embedded concept | AI infra analogue |
|---|---|
| MCU RAM/Flash budget | GPU VRAM budget (weights + KV cache + activations) |
| Memory-bound vs compute-bound loops | Decode (memory-bound) vs prefill (compute-bound) |
| DMA / bus bandwidth | HBM bandwidth, PCIe/NVLink |
| RTOS scheduler | Continuous batching scheduler |
| AUTOSAR RTE / ComStack abstraction | Model gateway / provider abstraction |
| Requirements traceability + test | Eval sets + acceptance benchmarks |
| Worst-case execution time | p95/p99 latency under load |
| HIL test bench | Load-test rig with replayed prompts |

---

## 6. Curriculum: 25 modules in 7 phases

Each module = Fundamentals → Internals → Architecture fit → Implementation → Company application → Trade-offs → Assessment. **Do not advance with open misunderstandings.**

### Phase A — Foundations
| # | Module | Key concepts | Exercise | Pass criterion |
|---|---|---|---|---|
| 1 | Local AI infrastructure architecture | Layers, separations, data flow, failure domains | Draw your organisation's target diagram from memory | Explain each boundary and why |
| 2 | Open-weight selection and licensing | Open-weight vs open-source, license terms, model families, size classes | Shortlist 3 candidates for 3 workloads with license notes **[VERIFY]** | Can state commercial-use constraints per model |
| 3 | Model architecture and formats | Transformer blocks, GQA, MoE, safetensors, GGUF, tokenizer | Read a model `config.json`, extract layers/heads/kv-heads | Compute params and KV/token by hand |

### Phase B — Hardware and math
| 4 | GPU architecture and selection | SMs, tensor cores, HBM vs GDDR, NVLink, PCIe, datacenter vs workstation | Compare 4 GPUs on a spec sheet **[VERIFY]** | Justify a pick for a stated workload |
| 5 | VRAM, bandwidth, sizing | Weights + KV + overhead, bandwidth-bound decode | Write the sizing calculator (Section 7) | Estimate within ~20% of measured |
| 6 | CUDA and GPU computing basics | Kernels, threads/blocks, memory hierarchy, streams, driver/toolkit/runtime | Run `nvidia-smi`, a small CUDA/PyTorch tensor op, profile | Explain driver vs toolkit vs container runtime |

### Phase C — Running models
| 7 | Model loading and inference | Prefill vs decode, sampling, tokenization, autoregression | Run a small model with `transformers`, measure memory | Explain what occupies VRAM at each stage |
| 8 | Quantization and memory optimization | FP16/BF16/FP8/INT8/INT4, GPTQ/AWQ/GGUF K-quants, quality loss | Run same model at 2 precisions, compare memory, speed, quality | Predict memory before measuring |
| 9 | Local inference engines | llama.cpp, Ollama, vLLM, TGI, SGLang, TensorRT-LLM **[VERIFY]** | Run one model in two engines | Explain when each wins |
| 10 | Ollama, vLLM, NVIDIA NIM | Deployment modes, flags, licensing of NIM **[VERIFY]** | Serve a model in Ollama and vLLM | Choose engine for dev vs production |

### Phase D — APIs and abstraction
| 11 | Serving APIs / OpenAI-compatible | `/v1/chat/completions`, streaming SSE, tools, embeddings, errors | Call both engines with the same client code | Client code unchanged across engines |
| 12 | Gateways and provider abstraction | Aliases, adapters, auth, rate limit, logging | Build minimal FastAPI gateway (Section 10) | Swap backend without client change |
| 13 | Routing and hybrid inference | Policy routing, fallback, circuit breaker, cost caps | Add sensitivity-based routing + fallback | Demonstrate failover under fault injection |

### Phase E — Scale
| 14 | Multi-GPU deployment | Tensor/pipeline/data parallel, NVLink vs PCIe | Compute parallelism plan for 70B-class model | Justify TP degree and interconnect |
| 15 | Distributed inference and scaling | Replicas, load balancing, prefill/decode disaggregation (concept) | Design 2-node layout on paper | Identify bottlenecks |
| 16 | Concurrency, batching, KV cache, throughput | Continuous batching, PagedAttention, prefix caching | Load-test and plot throughput vs concurrency | Explain the knee of the curve |

### Phase F — Platform
| 17 | Docker and containerized serving | NVIDIA Container Toolkit, compose, volumes, healthchecks | Compose stack (Section 13) | Reproducible bring-up from clean host |
| 18 | Networking and private infra | Segmentation, TLS, reverse proxy, mTLS, DNS, no public exposure | Put gateway behind TLS proxy, firewall engines | Engines unreachable except via gateway |
| 19 | Open WebUI integration | OpenAI-compatible connection, model list, auth | Connect via gateway | Users see only permitted aliases |
| 20 | Hermes and agent runtimes | Endpoint config, tool-calling reliability, long contexts | Run one agent task on local model | Quantify failures vs the hosted model |
| 21 | Desktop app integration (T8) | API contract, streaming, auth flow, offline/failover UX | Contract doc + mock client | Both clients pass same contract tests |

### Phase G — Operations
| 22 | GPU monitoring and observability | DCGM, Prometheus, Grafana, vLLM metrics | Dashboard with the 8 core panels (Section 15) | Diagnose an induced bottleneck |
| 23 | Performance and cost optimization | Quantization, batching, caching, right-sizing, TCO | Cost per 1M tokens: local vs hosted model | Defensible, assumption-explicit TCO |
| 24 | Model versioning and lifecycle | Registry, pinning, canary, rollback, eval gates | Version two aliases, run canary | Rollback in under 5 minutes |
| 25 | Security and enterprise deployment | AuthN/Z, secrets, prompt/data leakage, supply chain, audit | Threat model + hardening checklist | Threat model reviewed against Section 16 |

**Suggested pacing:** one module per session; modules 5, 12, 16, 22 are the heaviest. If time-constrained, the **critical path** is: 1 → 3 → 5 → 7 → 8 → 10 → 11 → 12 → 16 → 17 → 19 → 22.

---

## 7. Engineering math: sizing models and GPUs

### 7.1 The master equation

```
VRAM_needed ≈ Weights + KV_cache(total) + Activations/Workspace + Engine overhead + Safety margin
```

**Weights** = `params × bytes_per_param`

| Precision | Bytes/param | 8B model | 70B model |
|---|---|---|---|
| FP32 | 4 | 32 GB | 280 GB |
| FP16 / BF16 | 2 | 16 GB | 140 GB |
| FP8 / INT8 | 1 | 8 GB | 70 GB |
| INT4 (≈) | ~0.5 (+ scales/zeros, real ≈ 0.55–0.6) | ~4.5 GB | ~38–42 GB |

(Raw arithmetic: `params × bytes`. 1 GB here = 10^9 bytes; GPU specs often use GiB. State your unit.)

**KV cache per token** (standard attention with GQA):

```
KV_bytes_per_token = 2 (K and V) × n_layers × n_kv_heads × head_dim × bytes_per_element
KV_total = KV_bytes_per_token × tokens_per_sequence × concurrent_sequences
```

**Worked example A — Llama-3.1-8B-class** (config: 32 layers, 8 KV heads, head_dim 128 — read from the model's own `config.json` **[VERIFY]**), FP16 KV:
`2 × 32 × 8 × 128 × 2 B = 131,072 B = 128 KiB/token`

- 8k context, 1 sequence: 1 GiB
- 8k context, 32 concurrent: 32 GiB

**Worked example B — 70B-class** (80 layers, 8 KV heads, head_dim 128), FP16 KV:
`2 × 80 × 8 × 128 × 2 B = 327,680 B = 320 KiB/token`

- 32k context, 1 sequence: 10 GiB
- 32k context, 8 concurrent: 80 GiB (!) — KV cache can exceed the weights.

**Key insight:** context length × concurrency is often the sizing driver, not model size.

### 7.2 Throughput: two regimes

| Phase | Bound by | Metric |
|---|---|---|
| **Prefill** (process the prompt) | Compute (FLOPs) | Time To First Token (TTFT) |
| **Decode** (generate tokens one by one) | Memory bandwidth | Inter-token latency, tokens/s |

**Decode upper bound (single stream):**
```
tokens/s ≲ memory_bandwidth / bytes_read_per_token
bytes_read_per_token ≈ weight_bytes (dense model) + KV bytes read
```
Example: 8B FP16 (16 GB) on a GPU with ~1 TB/s → ≲ ~60 tokens/s single stream. Real result is lower (overheads) — **measure it**.

**Batching changes the picture:** weights are read once per step for *all* sequences in the batch, so aggregate throughput scales with batch size until compute or KV memory saturates. This is why vLLM's continuous batching matters for multi-user serving.

**MoE note:** an MoE model stores all experts in VRAM (memory scales with *total* params) but computes with only *active* params per token (speed scales with active params). Size memory by total, estimate speed by active. **[VERIFY per model]**

### 7.3 GPU reference table (starting point only — **[VERIFY]** every row against vendor datasheets)

| GPU class | Memory type | Typical VRAM | Notes |
|---|---|---|---|
| Consumer (e.g. RTX 4090/5090) | GDDR | 24 / 32 GB | Great for prototyping; no NVLink on recent consumer cards; licensing/driver terms for datacenter use must be checked |
| Workstation (e.g. RTX 6000 Ada / Blackwell) | GDDR | 48 / 96 GB | ECC, larger VRAM, PCIe |
| Datacenter inference (e.g. L40S) | GDDR | 48 GB | Good price/perf for mid models |
| Datacenter training/inference (A100, H100, H200, B200 families) | HBM | 40–192 GB | High bandwidth, NVLink/NVSwitch, highest cost |

Selection criteria: VRAM capacity → bandwidth → interconnect (for multi-GPU) → FP8/FP4 support → power/cooling → driver/support terms → availability/price in your region (Egypt import/lead-time considerations apply — validate with vendors).

### 7.4 Sizing calculator (Python, heavily commented)

```python
"""
vram_calc.py — educational sizing calculator.
Estimates are FIRST-ORDER. Always validate by measurement.
Requires: Python 3.10+, no external libs.
"""
from dataclasses import dataclass

GIB = 1024**3  # use GiB consistently; GPU marketing often uses GB (1e9)

@dataclass
class ModelSpec:
    name: str
    params_b: float          # total parameters in billions
    n_layers: int
    n_kv_heads: int          # KV heads (GQA); equals n_heads for classic MHA
    head_dim: int
    weight_bytes_per_param: float  # 2.0 FP16, 1.0 FP8/INT8, ~0.55 INT4 incl. scales

@dataclass
class Workload:
    concurrent_seqs: int     # simultaneous active sequences
    avg_ctx_tokens: int      # average prompt+output length per sequence
    kv_bytes_per_elem: float = 2.0  # FP16 KV; FP8 KV cache => 1.0

def weights_gib(m: ModelSpec) -> float:
    # params (billions) * 1e9 * bytes/param, converted to GiB
    return m.params_b * 1e9 * m.weight_bytes_per_param / GIB

def kv_per_token_bytes(m: ModelSpec, kv_bytes: float) -> float:
    # 2 = one K tensor + one V tensor per layer
    return 2 * m.n_layers * m.n_kv_heads * m.head_dim * kv_bytes

def kv_total_gib(m: ModelSpec, w: Workload) -> float:
    per_tok = kv_per_token_bytes(m, w.kv_bytes_per_elem)
    return per_tok * w.avg_ctx_tokens * w.concurrent_seqs / GIB

def total_vram_gib(m, w, overhead_frac=0.10, workspace_gib=2.0):
    # overhead_frac: CUDA context, fragmentation, engine buffers (assumption!)
    # workspace_gib: activations / graph capture buffers (assumption!)
    base = weights_gib(m) + kv_total_gib(m, w) + workspace_gib
    return base * (1 + overhead_frac)

def decode_tps_upper_bound(m, bandwidth_gbs: float, n_gpus: int = 1) -> float:
    # Single-stream, dense model: every token reads all weights once.
    # Ignores KV reads, kernel inefficiency, and comm. overhead => optimistic.
    weight_bytes = m.params_b * 1e9 * m.weight_bytes_per_param
    return (bandwidth_gbs * 1e9 * n_gpus) / weight_bytes

if __name__ == "__main__":
    llama8b = ModelSpec("8B-class", 8.0, 32, 8, 128, 2.0)
    wl = Workload(concurrent_seqs=16, avg_ctx_tokens=8192)
    print(f"weights : {weights_gib(llama8b):6.1f} GiB")
    print(f"KV total: {kv_total_gib(llama8b, wl):6.1f} GiB")
    print(f"TOTAL   : {total_vram_gib(llama8b, wl):6.1f} GiB")
    print(f"decode upper bound @1000GB/s: {decode_tps_upper_bound(llama8b,1000):.0f} tok/s")
```

**Exercise (Module 5):** run it for three workloads (chat, code assistant with 32k ctx, document processing with 64k ctx) and fill the table in Section 18, Deliverable 9.

---

## 8. Model formats, quantization, licensing

### 8.1 Formats
| Format | Used by | Notes |
|---|---|---|
| `safetensors` (HF) | vLLM, transformers, TGI | Safe (no pickle execution); standard for full-precision and many quantized checkpoints |
| `GGUF` | llama.cpp, Ollama | Single file, CPU+GPU offload, K-quants (Q4_K_M etc.) |
| GPTQ / AWQ | vLLM and others | GPU-oriented INT4 weight quantization |
| FP8 checkpoints | vLLM, TensorRT-LLM, NIM | Needs hardware FP8 support (Hopper/Ada and newer) **[VERIFY]** |
| TensorRT-LLM engines | NIM / TRT-LLM | Hardware- and version-specific compiled engines |

**Security note:** never load untrusted pickle-based checkpoints; prefer safetensors; pin model revisions by hash.

### 8.2 Quantization trade-offs
| Level | Memory | Speed (decode, bandwidth-bound) | Quality risk |
|---|---|---|---|
| FP16/BF16 | baseline | baseline | none |
| FP8 | ~½ | ↑ | low |
| INT8 | ~½ | ↑ | low–moderate |
| INT4 | ~¼ | ↑↑ | moderate; tool-calling and long-context reliability often degrade first — **test on your tasks** |
| KV cache FP8 | halves KV | ↑ at high concurrency | small, validate |

**Rule:** Quantization is a *hypothesis*; the evaluation set is the proof (see Track 6).

### 8.3 Licensing checklist (per candidate model) **[VERIFY at selection time]**
- [ ] License text read (not a blog summary)
- [ ] Commercial use allowed? Revenue/user thresholds?
- [ ] Attribution / naming requirements?
- [ ] Acceptable-use policy restrictions (e.g., automotive/safety-critical wording)?
- [ ] Rights on derivatives (fine-tunes, distillation using outputs)?
- [ ] Training-data provenance concerns for your legal team?
- [ ] Export-control / regional restrictions applicable to your organisation?
- [ ] Is it truly "open source" or only "open weight"?

### 8.4 Candidate comparison method (no invented benchmarks)
1. Define 10–20 **representative internal tasks** (e.g., summarize a Jira epic, explain an AUTOSAR config snippet, generate CAPL test skeleton, answer questions over a spec).
2. Shortlist 3–5 models per size class from current official model cards **[VERIFY]**.
3. Run each through the same harness, same prompts, temperature fixed.
4. Score with rubric + (optionally) LLM-judge validated against human spot checks.
5. Record: quality, latency, VRAM, license, tool-calling reliability.
6. Public leaderboards = hints only; your task set = decision.

---

## 9. Inference engines

### 9.1 Comparison
| Engine | Strength | Weakness | Use for |
|---|---|---|---|
| **llama.cpp** | Runs anywhere (CPU/GPU/Apple), GGUF | Lower multi-user throughput | Laptops, edge, experiments |
| **Ollama** | Easiest UX, model pulls, OpenAI-compatible endpoint | Less control, weaker high-concurrency story | Dev machines, small teams, quick evals |
| **vLLM** | Continuous batching, PagedAttention, prefix caching, multi-GPU, OpenAI server, Prometheus metrics | More tuning, GPU-centric | **Primary production candidate** |
| **NVIDIA NIM** | Prebuilt optimized containers, NVIDIA support | Licensing/enterprise terms **[VERIFY]**, less flexibility | When vendor support/optimization is valued |
| **TensorRT-LLM** | Max performance on NVIDIA | Build complexity, version coupling | Mature, performance-critical deployments |
| **SGLang / TGI** | Alternative high-throughput servers **[VERIFY status]** | Smaller ecosystem in your stack | Benchmark as alternatives |

### 9.2 What continuous batching + PagedAttention do (internals)

```mermaid
flowchart LR
    subgraph Static batching
      A1[Batch waits for slowest request] --> A2[GPU idle on finished slots]
    end
    subgraph Continuous batching
      B1[Each decode step] --> B2[Finished seq leaves, new seq joins immediately]
    end
    subgraph PagedAttention
      C1[KV cache split in fixed blocks] --> C2[Blocks allocated on demand, like OS virtual memory pages]
      C2 --> C3[Less fragmentation, prefix sharing possible]
    end
```
Embedded analogy: static batching = fixed time-slot schedule; continuous batching = priority scheduler that reuses freed slots; PagedAttention = a memory pool allocator instead of one worst-case static buffer per task.

### 9.3 Minimal commands (flags change — **[VERIFY]** with `--help` for your version)

```bash
# --- Ollama (dev) ---
ollama pull <model-tag>            # download a quantized GGUF
ollama run  <model-tag>            # interactive
# OpenAI-compatible: http://localhost:11434/v1  (api key can be any string)

# --- vLLM (production candidate) ---
# Needs NVIDIA driver + CUDA-capable container runtime
vllm serve <hf-model-id> \
  --host 0.0.0.0 --port 8000 \
  --max-model-len 16384 \          # caps per-sequence context => bounds KV memory
  --gpu-memory-utilization 0.90 \  # fraction of VRAM vLLM may claim (weights+KV)
  --tensor-parallel-size 1 \       # >1 splits layers across GPUs
  --api-key $VLLM_KEY              # basic auth; real auth belongs at the gateway
```

**Operational lesson:** `--max-model-len` and `--gpu-memory-utilization` are your VRAM contract. Wrong values = OOM at start or starved KV cache (low concurrency).

---

## 10. Serving APIs and the model gateway

### 10.1 Why a gateway
```mermaid
flowchart LR
    subgraph Without gateway
      C1[Open WebUI] --> E1[vLLM]
      C2[Desktop App] --> E2[Ollama]
      C3[Hermes] --> E3[Hosted LLM API]
    end
    subgraph With gateway
      D1[Open WebUI] --> G[Gateway]
      D2[Desktop App] --> G
      D3[Hermes] --> G
      G --> F1[vLLM]
      G --> F2[Hosted LLM]
      G --> F3[Future provider]
    end
```
Without it: N clients × M providers = N×M integrations and scattered keys/logs. With it: N + M, one auth point, one audit log, one place to enforce policy.

### 10.2 Build vs buy
| Option | Pros | Cons |
|---|---|---|
| **LiteLLM proxy** (open source) | Fast start, many providers, keys, budgets | Another dependency; evaluate maturity/licensing of enterprise features **[VERIFY]** |
| **Custom FastAPI gateway** | Total control, minimal surface, fits internal policy | You maintain it |
| Cloud API gateway (Kong, etc.) in front | Mature authN, rate limits | Doesn't understand LLM semantics alone |

**Recommended learning path:** build a minimal custom gateway (to understand it), then evaluate LiteLLM against it.

### 10.3 API contract (versioned, provider-neutral)

```
POST /v1/chat/completions   (OpenAI-compatible: messages, stream, tools, temperature, max_tokens)
POST /v1/embeddings
GET  /v1/models             (returns LOGICAL aliases the caller is allowed to use)
GET  /healthz /readyz
Headers: Authorization: Bearer <JWT or API key>, X-Request-Id, X-Data-Classification (optional hint)
Errors: OpenAI-style error JSON; 429 with Retry-After; 503 when no healthy backend
```
**Contract tests** (shared by Open WebUI path, desktop app, Hermes): non-stream, stream, tool call round trip, long context, cancellation, error mapping. Same suite must pass for every backend (this is your "requirements-based test").

### 10.4 Minimal gateway (educational — not production; no real authN)

```python
"""
gateway.py — educational model gateway skeleton.
pip install fastapi uvicorn httpx pydantic
Run: uvicorn gateway:app --port 9000
PRODUCTION GAPS: real JWT/OIDC validation, rate limiting, retries with backoff,
circuit breaker, request size limits, redaction, persistent audit, TLS, tests.
"""
import time, uuid, json, os
import httpx
from fastapi import FastAPI, Request, HTTPException, Header
from fastapi.responses import StreamingResponse, JSONResponse

app = FastAPI()

# ---- 1. Alias table: logical name -> backend + real model id -------------
# Clients only know the alias. Swapping a model = editing this table.
ALIASES = {
    "chat-default": {"backend": "local",  "model": "<hf-model-id-or-ollama-tag>"},
    "code-large":   {"backend": "local",  "model": "<larger-local-model>"},
    "chat-premium": {"backend": "hosted", "model": "<hosted-model-id>"},  # hosted
}
BACKENDS = {
    "local":  {"base": "http://vllm:8000/v1",      "key": os.getenv("VLLM_KEY", "")},
    "hosted": {"base": None, "key": os.getenv("CLOUD_LLM_API_KEY", "")},  # needs adapter
}
# Fallback chain per alias (ordered)
FALLBACK = {"chat-premium": ["chat-default"]}

# ---- 2. Toy auth: map API key -> user/role (replace with OIDC/JWT) -------
USERS = {"dev-key-1": {"user": "alice", "allow": {"chat-default", "code-large", "chat-premium"}}}

def authenticate(auth: str | None):
    if not auth or not auth.startswith("Bearer "):
        raise HTTPException(401, "missing bearer token")
    u = USERS.get(auth[7:])
    if not u:
        raise HTTPException(401, "invalid token")
    return u

# ---- 3. Routing policy (the place where organisational rules live) --------------
def choose(alias: str, classification: str | None):
    spec = ALIASES.get(alias)
    if not spec:
        raise HTTPException(404, f"unknown model alias {alias}")
    # Policy example: confidential data may NEVER go to a hosted provider
    if classification == "confidential" and spec["backend"] != "local":
        return ALIASES["chat-default"], "policy->local"
    return spec, "direct"

# ---- 4. Proxy with streaming passthrough ---------------------------------
@app.post("/v1/chat/completions")
async def chat(req: Request,
               authorization: str | None = Header(None),
               x_data_classification: str | None = Header(None)):
    user = authenticate(authorization)
    body = await req.json()
    alias = body.get("model", "")
    if alias not in user["allow"]:
        raise HTTPException(403, "alias not permitted")

    spec, why = choose(alias, x_data_classification)
    rid = req.headers.get("x-request-id", str(uuid.uuid4()))
    t0 = time.time()

    if spec["backend"] == "hosted":
        # Provider ADAPTER goes here: translate OpenAI-style request to the
        # provider's vendor-native messages API and translate the stream back. Intentionally
        # omitted; see Module 12 exercise. Check the provider's current API docs.
        raise HTTPException(501, "hosted adapter not implemented in skeleton")

    be = BACKENDS[spec["backend"]]
    body["model"] = spec["model"]  # rewrite alias -> real model id

    async def stream():
        async with httpx.AsyncClient(timeout=None) as client:
            async with client.stream(
                "POST", f"{be['base']}/chat/completions",
                json=body, headers={"Authorization": f"Bearer {be['key']}"}
            ) as r:
                async for chunk in r.aiter_raw():
                    yield chunk  # pass SSE bytes straight through
        # Audit AFTER stream (log metadata, not prompt content, by default)
        print(json.dumps({"rid": rid, "user": user["user"], "alias": alias,
                          "route": why, "ms": int((time.time()-t0)*1000)}))

    if body.get("stream"):
        return StreamingResponse(stream(), media_type="text/event-stream")
    async with httpx.AsyncClient(timeout=120) as client:
        r = await client.post(f"{be['base']}/chat/completions", json=body,
                              headers={"Authorization": f"Bearer {be['key']}"})
        return JSONResponse(r.json(), status_code=r.status_code)

@app.get("/v1/models")
async def models(authorization: str | None = Header(None)):
    u = authenticate(authorization)
    return {"object": "list", "data": [{"id": a, "object": "model"} for a in sorted(u["allow"])]}
```

---

## 11. Routing, fallback, hybrid inference

### 11.1 Routing decision flow
```mermaid
flowchart TD
    S[Request arrives with alias + metadata] --> A{Authorized for alias?}
    A -- no --> X[403]
    A -- yes --> D{Data classification}
    D -- confidential/restricted --> L[Local models only]
    D -- internal/public --> T{Task type / difficulty}
    T -- embeddings, small tasks, bulk --> L
    T -- long reasoning, hard coding --> Q{Local quality sufficient?}
    Q -- yes --> L
    Q -- no and policy allows --> H[Hosted cloud LLM]
    L --> HL{Local healthy and under load limit?}
    HL -- yes --> OK[Serve]
    HL -- no --> FB{Fallback allowed by classification?}
    FB -- yes --> H
    FB -- no --> QUEUE[Queue or 503 with Retry-After]
    H --> OK
```

### 11.2 Routing signals
Static: user role, team, data classification, alias. Dynamic: queue depth, GPU utilization, KV cache usage, error rate. Cost: per-user/team budgets. Quality: task-class → model map from your eval results.

### 11.3 Reliability patterns (you know these from embedded)
- **Timeout + retry with jitter** (idempotent only; streaming retries are tricky)
- **Circuit breaker:** open after N failures, half-open probe (like a watchdog + recovery state machine)
- **Graceful degradation:** smaller model rather than hard failure
- **Never fall back across a data-classification boundary silently** — that is a security defect, not a feature.

---

## 12. Multi-GPU and scaling

| Strategy | What is split | Needs | Use when |
|---|---|---|---|
| **Data parallel / replicas** | Whole model copied per GPU, requests spread | No fast interconnect | Model fits one GPU; need more throughput |
| **Tensor parallel (TP)** | Each layer's matrices across GPUs | Fast interconnect (NVLink ideal; PCIe slower) | Model too big for one GPU; latency matters |
| **Pipeline parallel (PP)** | Layer groups across GPUs/nodes | Moderate bandwidth | Very large models, multi-node |
| **Expert parallel** | MoE experts across GPUs | Fast interconnect | Large MoE models |

```mermaid
flowchart LR
    subgraph TP2[Tensor parallel x2 - one model instance]
      G1[GPU0 half of every layer] <-->|all-reduce each layer| G2[GPU1 half of every layer]
    end
    subgraph DP[Replicas - two instances]
      R1[GPU0 full model] 
      R2[GPU1 full model]
      LB[Load balancer] --> R1
      LB --> R2
    end
```
**Rule of thumb (validate):** prefer the *fewest* GPUs per model instance that fit weights + target KV; scale throughput with replicas. TP adds communication on every layer, so interconnect decides efficiency.

**Sizing steps:** (1) compute weights + KV target → (2) pick GPU count per instance → (3) check interconnect → (4) replicas = target throughput / measured per-instance throughput → (5) add headroom for failover (N+1).

---

## 13. Containers, networking, private infrastructure

### 13.1 Host prerequisites (order matters)
1. NVIDIA driver on host (verify `nvidia-smi`)
2. Docker Engine
3. NVIDIA Container Toolkit (GPU into containers)
4. Test: `docker run --rm --gpus all <cuda-base-image> nvidia-smi` **[VERIFY image tag]**

Driver vs toolkit vs container: the **driver lives on the host**; the CUDA *runtime libraries* may live in the container; compatibility is bounded by driver version. Mismatch = the classic first failure.

### 13.2 Compose reference stack (educational; pin versions in real use)

```yaml
# docker-compose.yml — single-node reference. [VERIFY] image names/tags/flags.
services:
  vllm:
    image: vllm/vllm-openai:<pinned-tag>       # PIN: never use :latest in production
    command: >
      --model <hf-model-id>
      --max-model-len 16384
      --gpu-memory-utilization 0.90
    environment:
      - HUGGING_FACE_HUB_TOKEN=${HF_TOKEN}     # secrets via env file / secret store
    volumes:
      - model-cache:/root/.cache/huggingface   # persist downloads; avoid re-pulling
    deploy:
      resources:
        reservations:
          devices:
            - capabilities: [gpu]
    ipc: host                                  # vLLM commonly needs shared memory
    networks: [backend]                        # NOT published to host/LAN
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/health"]
      interval: 30s
      retries: 5

  gateway:
    build: ./gateway
    environment:
      - VLLM_KEY=${VLLM_KEY}
    networks: [backend, frontend]
    depends_on: [vllm]

  open-webui:
    image: ghcr.io/open-webui/open-webui:<pinned-tag>
    environment:
      - OPENAI_API_BASE_URL=http://gateway:9000/v1   # talks ONLY to gateway
      - OPENAI_API_KEY=${WEBUI_GATEWAY_KEY}
    networks: [frontend]

  prometheus:
    image: prom/prometheus
    volumes: ["./prometheus.yml:/etc/prometheus/prometheus.yml:ro"]
    networks: [backend]

  dcgm-exporter:                                   # GPU metrics
    image: nvidia/dcgm-exporter:<pinned-tag>
    deploy: { resources: { reservations: { devices: [{ capabilities: [gpu] }] } } }
    networks: [backend]

networks:
  backend:  { internal: true }   # no outbound internet; engines unreachable from outside
  frontend: {}
volumes:
  model-cache:
```

### 13.3 Network topology
```mermaid
flowchart TB
    subgraph Corp LAN / VPN
      U1[Browser users]
      U2[Desktop app users]
    end
    U1 --> RP
    U2 --> RP
    subgraph DMZ
      RP[Reverse proxy - TLS termination, WAF/rate limit]
    end
    RP --> GWN
    subgraph App VLAN
      GWN[Gateway + Identity]
      OWN[Open WebUI]
      HMN[Hermes / agent runtimes]
    end
    GWN --> SRV
    HMN --> GWN
    subgraph GPU VLAN - no inbound except from gateway
      SRV[vLLM / Ollama / NIM nodes]
      MON[DCGM + metrics]
    end
    GWN -. egress allow-list .-> CLOUD[Hosted cloud LLM API]
    subgraph Data VLAN
      VDBN[(Vector DB)]
      DOCN[(Doc stores)]
    end
    HMN --> VDBN
    HMN --> DOCN
```
Principles: default-deny, engines never exposed to user networks, one egress path (gateway) to external APIs with allow-listing, TLS everywhere (mTLS between internal services if feasible), model downloads from an internal mirror/cache after vetting.

---

## 14. Integration

### 14.1 Open WebUI (Track 4 owns its internals)
- Add the gateway as an **OpenAI-compatible connection** (base URL + key). Verify variable names in current docs **[VERIFY]**.
- Prefer SSO/OIDC at Open WebUI *and* gateway-level authorization; do not rely on one only.
- Expose only aliases; hide raw engine endpoints.
- Test: model list shows allowed aliases only; streaming works; cancellation frees GPU slot.

### 14.2 Hermes and agent runtimes (Tracks 3/4)
- Point runtime at gateway with an alias such as `agent-default`.
- Agents stress infra differently: **long contexts, many sequential calls, tool-call JSON validity, repeated prefixes** → enable prefix caching, test tool-calling reliability per model/quantization, set per-agent budgets and max-iterations at the gateway.
- Keep tool execution *out of* the model-serving layer.

### 14.3 Desktop application (Track 8)
```mermaid
sequenceDiagram
    participant App as Desktop App (T8)
    participant Auth as SSO
    participant GW as Gateway
    participant Eng as Engines
    App->>Auth: OIDC login (PKCE)
    Auth-->>App: short-lived access token
    App->>GW: GET /v1/models
    GW-->>App: allowed aliases + capabilities (context length, tools, vision)
    App->>GW: chat stream (alias)
    GW->>Eng: routed request
    Eng-->>GW: tokens
    GW-->>App: SSE stream
    Note over App,GW: App handles: offline state, failover banner,<br/>cancel, token refresh. Local file/command permissions<br/>are Track 8 and never go through the model server.
```
**Contract versioning:** `/v1` frozen; additive changes only; capability discovery via `/v1/models` metadata so the app adapts to model differences (context size, tool support) instead of hardcoding.

### 14.4 RAG services (Track 5)
Expose separate aliases: `embed-default` (embeddings), `rerank-default`, `chat-default`. Embedding model changes force **re-indexing**; version embedding aliases explicitly (`embed-v1`, `embed-v2`).

---

## 15. Observability and benchmarking

### 15.1 Eight core dashboard panels
1. GPU utilization and memory used (DCGM)
2. GPU temperature, power, throttle reasons
3. Requests running / waiting (queue depth)
4. KV cache usage %
5. TTFT p50/p95/p99
6. Inter-token latency / tokens per second
7. Error rate by route and alias
8. Cost/tokens per user/team/alias (from gateway)

Plus alerts: OOM/restarts, XID errors, queue depth sustained, fallback rate spike, p95 TTFT SLO breach.

### 15.2 Load-test client (measures TTFT and throughput)

```python
"""
bench.py — concurrent streaming benchmark against an OpenAI-compatible endpoint.
pip install httpx
Usage: python bench.py --url http://localhost:9000/v1 --key KEY --model chat-default -c 8 -n 32
Measures: TTFT (time to first streamed chunk), total latency, approx tokens/s.
Caveat: counts SSE chunks as ~tokens; use the server's usage stats for accuracy.
"""
import asyncio, time, argparse, statistics, json
import httpx

PROMPT = "Explain the AUTOSAR RTE in about 300 words."  # replace with representative prompts

async def one_request(client, url, key, model, max_tokens):
    t0 = time.perf_counter()
    first = None
    chunks = 0
    payload = {"model": model, "stream": True, "max_tokens": max_tokens,
               "messages": [{"role": "user", "content": PROMPT}]}
    async with client.stream("POST", f"{url}/chat/completions", json=payload,
                             headers={"Authorization": f"Bearer {key}"}) as r:
        async for line in r.aiter_lines():
            if line.startswith("data: ") and line != "data: [DONE]":
                if first is None:
                    first = time.perf_counter() - t0   # TTFT
                chunks += 1
    total = time.perf_counter() - t0
    return first or total, total, chunks

async def worker(sem, *a):
    async with sem:                    # limits in-flight requests = concurrency
        return await one_request(*a)

async def main(args):
    sem = asyncio.Semaphore(args.c)
    async with httpx.AsyncClient(timeout=None) as client:
        t0 = time.perf_counter()
        res = await asyncio.gather(*[
            worker(sem, client, args.url, args.key, args.model, args.max_tokens)
            for _ in range(args.n)])
        wall = time.perf_counter() - t0
    ttfts = sorted(r[0] for r in res)
    chunks = sum(r[2] for r in res)
    p = lambda xs, q: xs[min(len(xs)-1, int(q*len(xs)))]
    print(f"concurrency={args.c} requests={args.n} wall={wall:.1f}s")
    print(f"TTFT p50={p(ttfts,.5):.2f}s p95={p(ttfts,.95):.2f}s")
    print(f"aggregate ~{chunks/wall:.1f} chunks/s  (~tokens/s)")

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--url"); ap.add_argument("--key", default="x")
    ap.add_argument("--model"); ap.add_argument("-c", type=int, default=4)
    ap.add_argument("-n", type=int, default=16)
    ap.add_argument("--max-tokens", type=int, default=256)
    asyncio.run(main(ap.parse_args()))
```
**Experiment protocol:** sweep concurrency 1,2,4,8,16,32,64; record TTFT p95 and aggregate tokens/s; plot. Expect throughput to rise then flatten (KV or compute saturation) while TTFT/latency climbs — the "knee" is your capacity per instance.

**Fair comparison vs hosted cloud LLM:** same prompts, same output-length caps, measure quality with your eval set, latency, and cost; report assumptions. Do not compare a quantized small local model to a frontier hosted model on generic claims — compare on *your tasks*.

---

## 16. Security and enterprise deployment

**Threat model (STRIDE-style, condensed):**

| Threat | Example | Control |
|---|---|---|
| Spoofing | Stolen API key used against gateway | Short-lived tokens, SSO, key rotation |
| Tampering | Poisoned model file | Hash-pinned revisions, safetensors, internal mirror, scan |
| Repudiation | "I never sent that prompt" | Gateway audit log (metadata; content logging by policy) |
| Information disclosure | Prompt/response leakage, logs containing secrets, cross-tenant KV/prefix cache leakage | Redaction, log access control, per-tenant isolation decisions for prefix caching |
| Denial of service | One user floods GPU | Rate limits, per-user concurrency caps, max tokens, request size limits |
| Elevation | Agent uses model endpoint to reach internal systems | Tool execution outside serving layer; least privilege; egress allow-list |
| Supply chain | Malicious container/package | Pin digests, private registry, SBOM, vulnerability scans |
| Data exfil to hosted provider | Confidential doc sent to external API | Classification-based routing enforced at gateway; egress allow-list |

**Also:** secrets in a vault (not compose files), disk encryption for model/data volumes, OS patching windows vs driver pinning, break-glass access, retention policy for prompts/logs (align with legal/privacy), prompt-injection awareness (agents read untrusted content → Tracks 3/7).

---

## 17. Lifecycle, versioning, cost

### 17.1 Model lifecycle
```mermaid
flowchart LR
    C[Candidate model] --> E[Eval on internal task set]
    E --> L{License + security review}
    L -- pass --> ST[Stage: shadow traffic / canary alias]
    ST --> P[Promote: update alias map]
    P --> M[Monitor quality and cost]
    M --> R{Regression?}
    R -- yes --> RB[Rollback alias to previous pinned revision]
    R -- no --> M
    M --> D[Deprecate and archive old revision]
```
Rules: pin by revision hash; alias map in version control; every promotion has eval evidence; rollback is a config change, not a redeploy.

### 17.2 Cost model (fill with real quotes, **[VERIFY]** all prices)
```
Local cost/month = (GPU server capex / amortization months)
                 + power (kW × hours × tariff) + cooling
                 + hosting/space + networking
                 + admin time (FTE fraction) + maintenance/support
Local cost per 1M tokens = Local cost/month / (tokens served per month / 1e6)
```
Key variable: **utilization**. Idle GPUs make local expensive per token; saturated GPUs make it cheap. Compare to hosted per-token pricing from the current official price page, at *your* projected volume, and include quality parity assumptions. Also model the *hybrid* case (local base load + hosted burst/hard tasks).

---

## 18. Twelve deliverables (hands-on roadmap)

| # | Deliverable | Needs GPU? | Modules | Done when |
|---|---|---|---|---|
| 1 | Run a small open-weight model locally (Ollama) | Optional (CPU ok) | 3,7,10 | Prompt answered locally |
| 2 | Measure resource usage (RAM/VRAM, tokens/s) | Optional | 5,7,8 | Table: model × precision × memory × tok/s |
| 3 | Expose via inference API (OpenAI-compatible) | Optional | 11 | Same client code hits it |
| 4 | Connect to Open WebUI | Optional | 19 | Chat works in browser |
| 5 | Connect to Hermes | Optional | 20 | One agent task completes |
| 6 | Production-oriented stack (vLLM + gateway + compose + metrics) | **Yes** | 9,12,16,17,22 | Clean bring-up; dashboards live |
| 7 | Local vs hosted cloud LLM comparison on your task set | Yes (for local) | 13,23 | Report: quality/latency/cost with assumptions |
| 8 | Concurrency and multi-user evaluation | Yes | 16 | Throughput/TTFT curves, capacity statement |
| 9 | GPU server configuration design | No | 4,5,14 | Spec + calculations + alternatives (below) |
| 10 | Connect infra to desktop app (Track 8) | Any | 21 | Contract tests pass for both clients |
| 11 | Secure private platform design | No | 18,25 | Threat model + network diagram + controls |
| 12 | Complete infrastructure deployment architecture | No | All | Document set (below) |

**No GPU yet?** Deliverables 1–5 and 9–12 can proceed on a laptop/CPU or a rented cloud GPU for short benchmarks (check internal policy before sending any internal data to rented GPUs; use public data only for benchmarks).

**Deliverable 9 template — GPU server sizing worksheet**
```
Workload name: ______   Users (peak concurrent): ___   Avg ctx: ___   Max ctx: ___
Tasks: chat / code / doc processing / agents / RAG embeddings
Candidate model(s): ______  params ___  precision ___  active params (MoE?) ___
Weights (GiB): ___   KV/token (KiB): ___   KV total (GiB): ___   Overhead (GiB): ___
=> VRAM per instance: ___
Candidate GPU: ___  VRAM ___  bandwidth ___  interconnect ___  [source links]
GPUs per instance: ___ (TP=___)   Replicas: ___   N+1 spare: ___
Expected decode tok/s/stream (upper bound): ___   measured: ___
CPU cores / system RAM / NVMe / NIC: ___ (state assumptions)
Power/cooling: ___   Cost quote: ___ [source]   Alternatives rejected + why: ___
Assumptions + risks: ___
```

**Deliverable 12 document set:** (1) context + requirements, (2) logical architecture, (3) deployment/network diagrams, (4) capacity plan, (5) API contract, (6) routing policy, (7) security/threat model, (8) observability/SLOs, (9) lifecycle/runbooks, (10) cost model, (11) risks/open questions, (12) migration path from current the AI tutor-only setup.

---

## 19. Assessments and progress record

**Per-module assessment format:** 3 conceptual questions + 1 calculation + 1 practical check + 1 "what breaks if…" scenario.

**Sample questions (answer without notes):**

1. Why can KV cache exceed model weights? Compute an example.
2. Why is decode memory-bound and prefill compute-bound? What does batching change?
3. A 70B FP16 model on 2×80 GB GPUs: what limits concurrency?
4. What must never happen when falling back from local to hosted? Where is it enforced?
5. Why can the same alias point to different models over time without breaking the desktop app?
6. Quantizing to INT4 saved memory but agent tool calls fail more. What do you test and change?

**Progress record (maintain; paste into handoffs):**

| Module | Status | Demonstrated | Weak areas | Date |
|---|---|---|---|---|
| 1 Architecture | Not started | | | |
| 2 Selection/licensing | Not started | | | |
| 3 Architecture/formats | Not started | | | |
| 4 GPU architecture | Not started | | | |
| 5 VRAM/sizing | Not started | | | |
| 6 CUDA | Not started | | | |
| 7 Loading/inference | Not started | | | |
| 8 Quantization | Not started | | | |
| 9 Engines | Not started | | | |
| 10 Ollama/vLLM/NIM | Not started | | | |
| 11 Serving APIs | Not started | | | |
| 12 Gateway | Not started | | | |
| 13 Routing | Not started | | | |
| 14 Multi-GPU | Not started | | | |
| 15 Distributed | Not started | | | |
| 16 Concurrency/KV | Not started | | | |
| 17 Docker | Not started | | | |
| 18 Networking | Not started | | | |
| 19 Open WebUI | Not started | | | |
| 20 Hermes | Not started | | | |
| 21 Desktop app | Not started | | | |
| 22 Monitoring | Not started | | | |
| 23 Cost/perf | Not started | | | |
| 24 Lifecycle | Not started | | | |
| 25 Security | Not started | | | |

Diagnostic results (fill as we go): Linux ___ | Python ___ | Docker ___ | Networking ___ | GPU/CUDA ___ | LLM deployment ___

---

## 20. Libraries and tooling

| Area | Tools | Purpose |
|---|---|---|
| Python core | `python>=3.10`, `venv`/`uv` | Environment isolation |
| API/gateway | `fastapi`, `uvicorn`, `httpx`, `pydantic` | Gateway, clients |
| Auth | `authlib` or `python-jose`/`pyjwt`, an OIDC provider (Keycloak/Entra ID etc.) | SSO/JWT validation |
| ML basics | `torch`, `transformers`, `safetensors`, `huggingface_hub`, `accelerate` | Load/inspect models |
| Serving | `vllm`, Ollama, `llama.cpp`, NIM containers | Inference |
| Quantization | `bitsandbytes`, AutoAWQ/`llm-compressor`/GPTQ tools **[VERIFY maintained status]** | Compression experiments |
| Gateway option | `litellm` | Provider abstraction alternative |
| Load/eval | `httpx`, `locust` or `k6`, `lm-eval-harness` or custom eval, `pytest` | Benchmarks, contract tests |
| Observability | Prometheus, Grafana, NVIDIA DCGM exporter, `prometheus-client`, OpenTelemetry | Metrics/tracing |
| GPU tools | `nvidia-smi`, `nvtop`, `nsys` (Nsight Systems), `dcgmi` | Inspect/profile |
| Containers | Docker, Compose, NVIDIA Container Toolkit; later Kubernetes + NVIDIA GPU Operator **[VERIFY need]** | Deployment |
| Network/security | Nginx/Caddy/Traefik, WireGuard/VPN, `ufw`/nftables, Vault/SOPS, Trivy | Edge, secrets, scanning |

---

## 21. Open questions to settle early (record answers here)

| Question | Why it matters | Answer |
|---|---|---|
| Is an own-GPU purchase approved, and what budget range? | Determines workstation vs server class | |
| Expected peak concurrent users (pilot vs company-wide)? | KV sizing, replicas | |
| Data classification scheme and what may leave the organisation? | Routing policy | |
| Is hosted cloud LLM contractually approved for which data classes? | Hybrid boundaries | |
| On-prem datacenter space/power/cooling available? | Hardware feasibility | |
| Preferred identity provider? | Gateway auth | |
| Languages needed (English, Arabic, German)? | Model selection | |
| Primary workloads ranked (code, docs, RAG, agents)? | Model/GPU mix | |
| Support model: who operates it 24/7? | Ops design | |
| Regional import/lead times and warranty for GPUs? | Procurement risk | |

**Things I must verify with official sources at the moment of decision:** current open-weight model list and licenses; GPU specs/prices/availability; vLLM/Ollama/NIM versions and flags; NIM licensing terms; Open WebUI env variables; hosted provider API/model IDs and data-retention terms.

---

## 22. Glossary
- **Token:** unit of text a model processes (~0.75 English words, varies).
- **Prefill / Decode:** prompt processing / token-by-token generation.
- **TTFT:** time to first token.
- **KV cache:** stored attention keys/values to avoid recomputation.
- **GQA:** grouped-query attention; fewer KV heads → smaller KV cache.
- **MoE:** mixture of experts; only some parameters active per token.
- **Quantization:** lower-precision weights/activations/KV to save memory.
- **TP/PP/DP:** tensor/pipeline/data parallelism.
- **HBM:** high-bandwidth memory (datacenter GPUs). **GDDR:** graphics memory (consumer/workstation).
- **NVLink:** high-speed GPU-to-GPU interconnect.
- **PagedAttention:** block-based KV allocation (vLLM).
- **Open-weight:** weights downloadable, license may restrict use; not necessarily open source.
- **Gateway alias:** logical model name decoupled from the provider's model ID.
- **SSE:** server-sent events, the streaming format used by chat APIs.

---

## 23. Handoff prompts (copy/paste)

**Resume Track 9:**
> Continue Track 9 (Local AI Platform & Infrastructure). Reference: tracks/track-09-local-ai-infrastructure.md. Progress: [paste Section 19 table + diagnostic results]. Next module: [N]. Follow the 7-step teaching method; one subject at a time; verify current facts with citations.

**Cross-track sync (to another track chat):**
> From Track 9: our gateway contract is [paste Section 10.3]; available aliases: [list]. Track [X] needs: [requirement]. Please design against this contract and report any needed contract changes.

**Integrated project checkpoint (after Modules 12, 19, 21):**
> Integrated checkpoint: review [gateway + Open WebUI + Hermes + desktop app contract tests]. Report failures, coupling to any provider, and security gaps.

**Next action:** answer the pending diagnostic question (Linux/CLI comfort) in the chat, then we start Module 1.
