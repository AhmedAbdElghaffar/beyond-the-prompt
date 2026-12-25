# Track 1 — AI, Machine Learning & LLM Fundamentals

> **Fast-Track map (added 2026-12-20; see `book/`):**
> - **Roles (see `book/Appendix-A-Role-Guide.md`):** AIE U · SYS U · FDE U · PO A (Wider view: transformer and training internals are Aware for all)
> - **Must (book week 1, chapter 2):** M7 — Tokens, Tokenization, Embeddings (Section 1-3, Section 5b, Section 6); M8 — Context Windows (Section 4-5); M9 — Pretraining and Instruction Tuning (Section 4 chat templates, Section 7-9 base vs instruct, knowledge vs behavior, hallucination); M10 — Inference and Text Generation (Section 1-3, Section 6-7: prefill/decode, sampling, streaming, structured output); M11 — Model Parameters (Section 3-4 parameter counting and memory estimation).
> - **Should:** M6 — Transformers and Attention (Section 1-5 concepts, Lab 6.1 attention in NumPy); M1 — AI, ML, DL, GenAI; M7 Lab 7.2 (real tokenizer); M10 Lab 10.1 (sampling functions); M11 Section 6-7 (quantization, dense vs MoE).
> - **Later (long-term depth):** M2 — Mathematics for ML; M3 — Neural Networks; M4 — Training and Backpropagation; M5 — Deep Learning Architectures; M6 Lab 6.2 (mini-GPT); M8 Lab 8.1 (RoPE); the Track 1 Capstone (character-level mini-GPT) and the final assessment.
## Ultimate Reference for the AI Systems Engineering Program

> **Audience:** engineers following the AI roles program · **Role of this file:** single source of truth for Track 1.
> **Goal of Track 1:** be able to explain, from first principles, what happens between a prompt going in and a token coming out of a modern LLM, and to build a small working GPT yourself.
> **Status legend used below:** ✅ confirmed fact · ⚠️ rule of thumb / estimate (verify for your case) · 💡 recommendation.

---

## 0. How to Use This File (Session-Limit Survival Protocol)

You are short on time and worried about session limits. This file is designed so **no chat is ever load-bearing**:

1. Work through modules **in order** (M1 → M11). Each module is self-contained: theory, diagrams, code, exercises, assessment.
2. **Run the code yourself.** Reading is not learning; every module has a "Lab" you must execute.
3. When you open a new chat (in this Project), paste this block first:

```text
TRACK 1 HANDOFF
Reference file: tracks/track-01-ai-ml-llm-fundamentals.md
Current module: M<n>
Completed modules: M1..M<n-1>
Labs done: <list>
Weak areas: <list>
Last assessment score: <x/y>
Next action: <e.g., "teach-back attention, then Lab 6.2">
```

4. Use chats for: **questions, teach-back checks (explain it to me, I grade you), debugging labs, assessment**. Use this file for: **content**.
5. Mastery gate: do not advance to the next module until you pass its **Gate** (Section "Assessment" of each module). Weak spots get one more lab, not a skip.

---

## 1. Where Track 1 Sits in the Master Plan

### 1.1 Five-layer reference architecture (logical layers)

```mermaid
flowchart TB
    L1["Layer 1 — Employee Interface<br/>Open WebUI · Desktop app · IDE integrations"]
    L2["Layer 2 — API Gateway & Identity<br/>FastAPI · gateway · SSO · RBAC · audit"]
    L3["Layer 3 — AI Orchestration<br/>Hermes · agent runtimes · LangGraph · MCP · tools · memory"]
    L4["Layer 4 — Model Serving<br/>Hosted LLMs (cloud provider) · open-weight · vLLM · Ollama · NIM · fine-tuned"]
    L5["Layer 5 — Enterprise Data<br/>Vector DBs · docs · repos · Jira · Confluence"]
    L1 --> L2 --> L3 --> L4
    L3 --> L5
    L4 -. "Track 1 explains what happens HERE" .-> L4
    style L4 fill:#ffe9a8,stroke:#b58900,stroke-width:3px
```

**Track 1 is primarily Layer 4 theory** (what a model *is* and *does*), but it silently determines behavior in every other layer:

| Layer | Why Track 1 matters there |
|---|---|
| L1 Interface | Streaming output = autoregressive decoding (M10); why replies appear token by token. |
| L2 Gateway | Billing, quotas, rate limits are in **tokens** (M7); context limits are enforced here (M8). |
| L3 Orchestration | Hermes skills/profiles/system prompts all consume **context window** (M8); tool calls are just generated text in a trained format (M9). |
| L4 Serving | Memory = weights + KV cache (M8, M11); latency = prefill vs decode (M10). |
| L5 Data | Embeddings (M7) are the basis of vector search/RAG. |

### 1.2 The nine official tracks and their relation to Track 1

```mermaid
flowchart LR
    T1["T1 Fundamentals<br/>(THIS FILE)"] --> T2["T2 LLM Engineering<br/>& Deployment"]
    T1 --> T3["T3 AI Agent Engineering"]
    T1 --> T5["T5 Advanced RAG"]
    T1 --> T6["T6 Specialization,<br/>Fine-Tuning, Eval"]
    T2 --> T7["T7 Production AI &<br/>Enterprise Architecture"]
    T3 --> T4["T4 Hermes & Open WebUI"]
    T3 --> T8["T8 Harness & Desktop App"]
    T2 --> T9["T9 Local AI Platform<br/>& Infrastructure"]
    T5 --> T7
    T6 --> T7
    T4 --> T7
    T8 --> T7
    T9 --> T7
```

| Track | Depends on Track 1 for… | Specific modules |
|---|---|---|
| T2 LLM Engineering & Deployment | prefill/decode, KV cache, sampling, quantization, params→memory | M8, M10, M11 |
| T3 AI Agent Engineering | tool calling = trained output format, context budgeting, hallucination mechanics | M9, M8, M10 |
| T4 Hermes & Open WebUI | system prompts/skill files consume context; instruction-tuned vs base behavior | M8, M9 |
| T5 Advanced RAG | embeddings, chunk sizing in tokens, context packing | M7, M8 |
| T6 Fine-Tuning & Evaluation | loss, optimization, SFT, overfitting, evaluation basics | M4, M9 |
| T7 Production AI & Architecture | cost-per-token reasoning, failure modes | M7, M10, M11 |
| T8 Harness & Desktop App | streaming, sessions = conversation history = context | M8, M10 |
| T9 Local AI Platform & Infra | GPU memory math, dtype, throughput intuition | M10, M11 |

> **Boundary rule:** Track 1 explains *concepts*. Do not re-learn vLLM, LangGraph, RAG pipelines, or fine-tuning recipes here. Those belong to their tracks. Track 1 only introduces what is needed to understand them.

### 1.3 Hosted vs. open-weight (critical distinction)

| | Hosted proprietary (cloud provider) | Open-weight (e.g., Llama-family, Mistral-family, Qwen-family, etc.) |
|---|---|---|
| Weights | Not downloadable ✅ | Downloadable (license-dependent) |
| Where it runs | Provider's infrastructure, via API | Your GPUs / your servers |
| You control | Prompts, tools, data you send | Everything incl. fine-tuning, quantization, serving stack |
| Data privacy | Contractual/provider policy | Data never leaves your network |
| Track 1 relevance | Concepts identical (same transformer family of ideas) | Same, and you can **inspect weights** (M11 lab) |

⚠️ Always check the specific model's license before commercial use (Track 2/9 topic). Do not assume "open-weight" means "free for any commercial use".

---

## 2. Learning Outcomes (What "Done" Means)

By the end of Track 1 you can, **without notes**:

- [ ] Explain AI ⊃ ML ⊃ DL ⊃ GenAI and give a concrete embedded-world example of each paradigm.
- [ ] Compute a dot product, matrix multiply, gradient, softmax, and cross-entropy by hand on tiny examples.
- [ ] Implement a 2-layer neural network **forward and backward pass in NumPy** (no autograd).
- [ ] Explain backprop as "chain rule on a computational graph" and draw it.
- [ ] Explain scaled dot-product attention, including Q/K/V, masking, multi-head, and the O(n²) cost.
- [ ] Describe BPE tokenization and why tokens ≠ words (cost, multilingual, code implications).
- [ ] Explain positional encoding (sinusoidal, RoPE at concept level) and the KV cache.
- [ ] Describe the pipeline: pretraining → SFT → preference tuning, and what each changes.
- [ ] Explain prefill vs decode and temperature/top-k/top-p sampling, and implement them.
- [ ] Estimate parameter count and GPU memory for a transformer from its config, stating assumptions.
- [ ] Build and train a **character-level mini-GPT** (Capstone) and explain every line.

---

## 3. Environment & Libraries

### 3.1 Required

| Library | Purpose | Used in |
|---|---|---|
| Python 3.10+ ⚠️ (check current PyTorch support) | language | all |
| `numpy` | tensors, math from scratch | M2–M6 |
| `matplotlib` | plots (loss curves, attention heatmaps) | M2–M6 |
| `torch` (PyTorch) | autograd, `nn.Module`, GPU | M4–M11, capstone |
| `tiktoken` | inspect a real BPE tokenizer | M7 |
| `transformers` (Hugging Face) | load pretrained small models, tokenizers, `generate` | M7, M9–M11 |
| `safetensors` | inspect weight files | M11 |
| `jupyterlab` | interactive labs | all |
| `scikit-learn` (optional) | train/test split, toy datasets | M4 |

### 3.2 Setup (CPU is enough for all of Track 1)

```bash
# Create isolated environment (same idea as a pinned toolchain in embedded projects)
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate

pip install --upgrade pip
pip install numpy matplotlib jupyterlab scikit-learn
pip install torch                  # pick the right build for your OS at pytorch.org (CPU build is fine)
pip install tiktoken transformers safetensors

# Freeze versions so labs are reproducible (like a locked toolchain version)
pip freeze > requirements.lock.txt
```

💡 Use a GPU only for the capstone if you want faster training; the char-level model trains on CPU in minutes at small sizes.

### 3.3 Suggested repo layout

```text
track1-labs/
├── m01_taxonomy/
├── m02_math/
├── m03_nn_forward/
├── m04_training/
├── m05_architectures/
├── m06_attention/
├── m07_tokens_embeddings/
├── m08_context_position/
├── m09_pretrain_sft/
├── m10_inference/
├── m11_params_memory/
├── capstone_mini_gpt/
└── notes.md            # your own teach-back notes per module
```

---

## 4. Module Sequence and Pacing

```mermaid
flowchart LR
    M1["M1<br/>Taxonomy"] --> M2["M2<br/>Math"] --> M3["M3<br/>Neural nets"] --> M4["M4<br/>Training &<br/>backprop"]
    M4 --> M5["M5<br/>Architectures"] --> M6["M6<br/>Transformers<br/>& attention"] --> M7["M7<br/>Tokens &<br/>embeddings"]
    M7 --> M8["M8<br/>Context &<br/>position"] --> M9["M9<br/>Pretraining &<br/>SFT"] --> M10["M10<br/>Inference &<br/>generation"] --> M11["M11<br/>Params &<br/>memory"]
    M11 --> CAP["Capstone<br/>mini-GPT"]
```

| Module | Topic | Effort estimate ⚠️ | Hard prerequisite |
|---|---|---|---|
| M1 | Taxonomy | 1 short session | none |
| M2 | Math | 2–3 sessions | M1 |
| M3 | Neural networks | 1–2 | M2 |
| M4 | Training/backprop | 3 (hardest early) | M2, M3 |
| M5 | Architectures | 1–2 | M4 |
| M6 | Transformers/attention | 3 | M2, M5 |
| M7 | Tokens/embeddings | 1–2 | M6 |
| M8 | Context/positional | 1–2 | M6, M7 |
| M9 | Pretraining/SFT | 1–2 | M4, M6 |
| M10 | Inference | 2 | M6, M8 |
| M11 | Params/memory | 1–2 | M6, M8 |
| Capstone | mini-GPT | 2–4 | all |

Estimates are planning guesses; adjust to your pace. **Time-boxing tip:** if short on time, the minimal viable path is M2 (vectors/matmul/softmax only) → M4 → M6 → M7 → M10 → M11, but you still must pass the gates later.

---

# MODULES

Every module follows the program methodology: **Fundamentals → Internals → Architecture fit → Implementation → Company application → Trade-offs → Assessment.**

---

## M1 — AI, ML, Deep Learning, Generative AI

### 1. Fundamentals: the problem

Classic software ("Software 1.0"): a human writes **rules**; the program maps input → output deterministically. This is your AUTOSAR/embedded world: requirements → code → verified behavior.

Some problems resist explicit rules (recognize a pedestrian in an image, understand a sentence, summarize a diagnostic log). Machine learning flips the process: provide **examples**, let an optimizer **find the rules (parameters)**.

| | Classic software | Machine learning |
|---|---|---|
| You write | Logic | Model structure + training procedure |
| Behavior comes from | Code | **Data → trained parameters (weights)** |
| Verification | Requirements-based tests, coverage | Statistical evaluation on held-out data |
| Failure mode | Bug (deterministic, traceable) | Wrong generalization (probabilistic) |

**Embedded analogy:** a calibration map (ECU lookup table) fitted from measurement data is already "learning from data" in a tiny, hand-designed form. ML generalizes this: instead of a hand-chosen table/curve shape, a flexible parametric function is fitted to data.

### 2. Taxonomy

```mermaid
flowchart TB
    AI["Artificial Intelligence<br/>(any technique making machines act 'intelligently', incl. rule-based/expert systems, search, planning)"]
    ML["Machine Learning<br/>(learn behavior from data)"]
    DL["Deep Learning<br/>(multi-layer neural networks)"]
    GEN["Generative AI<br/>(models that generate new content: text, images, code)"]
    LLM["LLMs<br/>(very large transformer-based language models)"]
    AI --> ML --> DL --> GEN --> LLM
```

Note: this nesting is a conceptual simplification. Generative models are mostly deep-learning based today, but generative methods also exist outside deep learning.

**Learning paradigms**

| Paradigm | Data | Example | LLM connection |
|---|---|---|---|
| Supervised | (input, label) pairs | classify a fault log as "CAN"/"power" | SFT (M9) |
| Unsupervised | inputs only | cluster similar logs | embeddings structure |
| **Self-supervised** | labels derived from data itself | predict next token in text | **LLM pretraining (M9)** |
| Reinforcement learning | rewards | game-playing, preference optimization | RLHF-style tuning (M9) |

### 3. Architecture fit
Layer 4. Everything the organisation will host or call is a **trained function** `f(prompt tokens; weights) → probability distribution over next token`.

### 4. Lab 1.1 — "Rule vs learned threshold"

```python
# m01_taxonomy/rule_vs_learned.py
# Goal: feel the difference between hand-coded rules and learned parameters.
import numpy as np

rng = np.random.default_rng(0)

# Synthetic sensor data: label 1 = "fault", 0 = "ok"
ok    = rng.normal(loc=2.0, scale=0.5, size=200)   # healthy readings
fault = rng.normal(loc=3.2, scale=0.5, size=200)   # faulty readings
x = np.concatenate([ok, fault])
y = np.concatenate([np.zeros(200), np.ones(200)])

# --- "Software 1.0": engineer picks the threshold by hand ---
hand_threshold = 3.0
pred_rule = (x > hand_threshold).astype(float)
acc_rule = (pred_rule == y).mean()

# --- "Software 2.0": search the parameter that best fits the data ---
candidates = np.linspace(x.min(), x.max(), 500)
accs = [((x > t).astype(float) == y).mean() for t in candidates]
best_t = candidates[int(np.argmax(accs))]

print(f"hand threshold {hand_threshold:.2f} -> accuracy {acc_rule:.3f}")
print(f"learned threshold {best_t:.2f} -> accuracy {max(accs):.3f}")
# Takeaway: the 'model' is one parameter (threshold); 'training' is the search.
# Neural nets do the same with millions/billions of parameters and smarter search (gradient descent, M4).
```

### 5. Company application
Hermes skill files and system prompts are **Software 1.0 wrappers around a Software 2.0 core**. You specify behavior via text, but the core is probabilistic. This is why Track 6 (evaluation) exists: you can't unit-test an LLM like an AUTOSAR module.

### 6. Trade-offs
Learned systems: flexible, handle fuzzy inputs; but non-deterministic, harder to certify. Relevant to your functional-safety background: LLMs are not suitable as the sole decision-maker in safety-critical paths; they belong in advisory/productivity roles with guardrails (Track 7).

### 7. Assessment (Gate M1)
1. Why is "predict the next token" called *self-supervised*?
2. Give one embedded example of each: rule-based AI, classic ML, deep learning.
3. Why can't you apply coverage metrics (MC/DC) to a neural network the way you do to C code?
4. What is the difference between a model's *parameters* and its *hyperparameters*?

---

## M2 — Mathematics for ML

### 1. Fundamentals: only what you need
You need five tools: **vectors/matrices, derivatives/gradients, probability, softmax/logs, and matrix multiplication intuition**. Nothing more advanced is required to understand transformers.

**Aerospace analogy:** you already know coordinate transforms and state-space models. A matrix multiply is a linear transformation like a rotation matrix; a neural layer is "linear transform + nonlinearity". Gradient descent is a feedback loop: measure error, adjust parameters against the error gradient.

### 2. Core concepts

**2.1 Vectors and dot product**

- Vector: ordered list of numbers (a point/direction in n-D space).
- Dot product: `a·b = Σ aᵢbᵢ`. Measures alignment. It is the core operation of attention (Q·K) and similarity search.
- Cosine similarity: `cos(a,b) = a·b / (‖a‖‖b‖)`, ranges −1..1.
- **Embedded analogy:** dot product of a signal window and coefficients = one output sample of an FIR filter.

**2.2 Matrices and matmul**

- `Y = X W` with `X:(n×d_in)`, `W:(d_in×d_out)` gives `Y:(n×d_out)`.
- Each output = dot products of rows of X with columns of W.
- Shape discipline is 80% of debugging ML code. Always write shapes in comments.
- Cost: `n · d_in · d_out` multiply-accumulates. GPUs exist because this is massively parallel.

**2.3 Derivatives and gradients**

- Derivative: sensitivity of output to a small input change. `df/dx`.
- Gradient: vector of partial derivatives `∇L = [∂L/∂w₁, …, ∂L/∂wₙ]`; points toward steepest **increase** of L.
- **Chain rule:** `dL/dx = dL/dy · dy/dx`. Backprop (M4) is nothing but systematic chain rule.

**2.4 Probability essentials**

- Distribution over discrete outcomes: nonnegative, sums to 1.
- LLM output: distribution over vocabulary (e.g., ~32k–200k tokens depending on model) at each step.
- Expected value, conditional probability `P(next | previous tokens)`.
- Chain rule of probability: `P(w₁…wₙ) = Π P(wᵢ | w₁…wᵢ₋₁)`. **This is exactly what an autoregressive LM models.**

**2.5 Softmax and logs**

- Softmax converts raw scores (logits) to probabilities: `softmax(z)ᵢ = e^{zᵢ} / Σⱼ e^{zⱼ}`.
- Numerical stability: subtract `max(z)` first (analogy: avoiding overflow in fixed-point arithmetic).
- Cross-entropy loss for the true class `t`: `L = −log p_t`. Low when the model assigns high probability to the truth.
- Perplexity = `exp(mean cross-entropy)`; intuitively, "effective number of equally likely choices".

### 3. Diagram — shapes through one linear layer

```mermaid
flowchart LR
    X["X<br/>(n × d_in)"] -->|"@"| W["W<br/>(d_in × d_out)"] --> P["XW<br/>(n × d_out)"] -->|"+ b"| Y["Y<br/>(n × d_out)"]
```

### 4. Lab 2.1 — Math in NumPy

```python
# m02_math/basics.py
import numpy as np

# ---------- vectors ----------
a = np.array([1.0, 2.0, 3.0])
b = np.array([4.0, 5.0, 6.0])
dot = a @ b                                      # 1*4 + 2*5 + 3*6 = 32
cos = dot / (np.linalg.norm(a) * np.linalg.norm(b))
print("dot", dot, "cosine", cos)

# ---------- matrices (always annotate shapes!) ----------
X = np.random.randn(5, 3)      # (n=5 samples, d_in=3)
W = np.random.randn(3, 2)      # (d_in=3, d_out=2)
b2 = np.zeros(2)               # (d_out,)
Y = X @ W + b2                 # (5, 2)  broadcast adds b2 to each row
assert Y.shape == (5, 2)

# ---------- numerical derivative (use to CHECK your analytic gradients later) ----------
def f(x): return x**2 + 3*x                      # f'(x) = 2x + 3
def num_grad(f, x, h=1e-5):
    return (f(x + h) - f(x - h)) / (2 * h)       # central difference
print("f'(2) analytic 7 vs numeric", num_grad(f, 2.0))

# ---------- softmax (numerically stable) ----------
def softmax(z):
    z = z - z.max()            # shift: does not change result, prevents exp overflow
    e = np.exp(z)
    return e / e.sum()

logits = np.array([2.0, 1.0, 0.1])
p = softmax(logits)
print("probs", p, "sum", p.sum())

# ---------- cross-entropy ----------
def cross_entropy(p, true_idx):
    return -np.log(p[true_idx] + 1e-12)          # epsilon avoids log(0)
print("loss if class 0 is true:", cross_entropy(p, 0))
print("loss if class 2 is true:", cross_entropy(p, 2))   # larger: model was wrong

# ---------- gradient descent on a 1-D function: a feedback loop ----------
w = 5.0
lr = 0.1
for step in range(30):
    grad = 2 * (w - 2)         # L(w) = (w-2)^2, minimum at w=2
    w -= lr * grad             # "controller": move against the error gradient
print("converged w ~", w)
```

### 5. Exercises
1. By hand: softmax of `[0, 0, 0]`. Then of `[10, 0, 0]`. Interpret.
2. Change `lr` to `1.1` in the gradient-descent loop. What happens? Relate to instability in a discrete feedback controller with too high gain.
3. Write `cosine_similarity_matrix(A)` for rows of A without Python loops.

### 6. Company application
Cosine similarity and dot products are the engine of Layer 5 vector search (Track 5). Probability-over-vocabulary is why model outputs vary run to run (M10).

### 7. Assessment (Gate M2)
1. What are the output shape and cost of `(n×d)@(d×m)`?
2. Why subtract max before exponentiating?
3. Why does `−log p` penalize confident wrong predictions heavily?
4. Express `P("the cat sat")` using the probability chain rule.

---

## M3 — Neural Networks: Internal Mechanics

### 1. Fundamentals
We need a **flexible, differentiable function with many tunable parameters**. A neural network is a composition of simple parametric layers.

**Neuron:** `y = φ(w·x + b)` where φ is a nonlinear *activation*.
**Layer:** many neurons in parallel = `H = φ(XW + b)`.
**Why nonlinearity?** Stacking linear maps gives another linear map; without φ, depth adds nothing.

### 2. Activations (know these)

| Activation | Formula | Where used |
|---|---|---|
| ReLU | `max(0,x)` | CNNs, classic MLPs |
| tanh | `(eˣ−e⁻ˣ)/(eˣ+e⁻ˣ)` | RNNs, small demos |
| sigmoid | `1/(1+e⁻ˣ)` | binary outputs, gates |
| GELU | smooth ReLU-like | transformers (commonly) |
| softmax | see M2 | output layer over classes/vocabulary |

### 3. Multi-layer perceptron (MLP)

```mermaid
flowchart LR
    subgraph Input
      x1((x1)); x2((x2))
    end
    subgraph Hidden["Hidden layer (φ)"]
      h1((h1)); h2((h2)); h3((h3)); h4((h4))
    end
    subgraph Output
      o((ŷ))
    end
    x1 --> h1 & h2 & h3 & h4
    x2 --> h1 & h2 & h3 & h4
    h1 & h2 & h3 & h4 --> o
```

Forward pass: `h = φ(x W1 + b1)`, `ŷ = h W2 + b2`.
**Parameters** = all entries of W1, b1, W2, b2. Counting them is a Track-1 skill (M11): here `2·4+4 + 4·1+1 = 17`.

**Universal approximation (concept):** an MLP with enough hidden units can approximate a wide class of continuous functions. It says *capacity exists*, not that training will find it.

### 4. Lab 3.1 — Forward pass in NumPy

```python
# m03_nn_forward/mlp_forward.py
import numpy as np
rng = np.random.default_rng(1)

def init_layer(d_in, d_out):
    # Small random init breaks symmetry (if all weights equal, all neurons stay identical).
    W = rng.normal(0, 1/np.sqrt(d_in), size=(d_in, d_out))   # scale keeps activations stable
    b = np.zeros(d_out)
    return W, b

W1, b1 = init_layer(2, 4)
W2, b2 = init_layer(4, 1)

def forward(x):
    # x: (n, 2)
    z1 = x @ W1 + b1          # (n, 4) pre-activation
    h  = np.tanh(z1)          # (n, 4) nonlinearity
    z2 = h @ W2 + b2          # (n, 1)
    return z2, (x, z1, h)     # return cache: backprop (M4) needs intermediates

x = np.array([[0., 1.], [1., 0.]])
y_hat, cache = forward(x)
print(y_hat)
# Untrained network => meaningless output. Training (M4) = adjusting W1,b1,W2,b2.
```

### 5. Why depth, why width
- Width = capacity per layer; depth = compositional feature building (edges → shapes → objects, or characters → words → meaning).
- Cost: parameters and compute scale with width² (per layer) and linearly with depth.

### 6. Trade-offs
Bigger networks fit more but need more data/compute and can overfit (M4). Initialization and normalization determine whether deep networks train at all.

### 7. Company application
Inside every transformer block, the **feed-forward network (FFN)** is exactly this MLP, applied per token, and holds roughly two-thirds of a standard block's parameters (derived in M11).

### 8. Assessment (Gate M3)
1. Why does a network of purely linear layers equal a single linear layer?
2. Count parameters of an MLP 10→32→32→3 (with biases).
3. What shapes flow through each step if the batch is 64?
4. Why initialize weights randomly rather than all zeros?

---

## M4 — Training: Loss, Optimization, Backpropagation

### 1. Fundamentals
Training = find parameters θ that minimize a **loss** `L(θ)` measuring how wrong the model is on data. Three questions:

1. **How wrong?** → loss function.
2. **Which direction to adjust?** → gradient (via backprop).
3. **How far to step?** → optimizer + learning rate.

**Control-loop analogy:** plant = model; setpoint = labels; error = loss; controller = optimizer; learning rate = loop gain. Too high gain → oscillation/divergence; too low → slow convergence.

### 2. Loss functions

| Task | Loss | Formula |
|---|---|---|
| Regression | MSE | `mean((ŷ−y)²)` |
| Binary classification | Binary cross-entropy | `−[y log p + (1−y) log(1−p)]` |
| Multi-class / **next-token** | Cross-entropy | `−log p_true` |

**LLM training loss = average cross-entropy of predicting each next token.**

### 3. Gradient descent family

```text
θ ← θ − η · ∇L(θ)                      (η = learning rate)
```

| Variant | Idea | Note |
|---|---|---|
| Batch GD | gradient over all data | exact, too slow for large data |
| SGD / mini-batch | gradient over a random subset | noisy but fast; standard |
| Momentum | accumulate velocity | smooths noise |
| **Adam / AdamW** | per-parameter adaptive steps using running mean and variance of gradients | de facto default for transformers; AdamW decouples weight decay |
| LR schedule | warmup then decay | typical for transformers 💡 |

### 4. Backpropagation = chain rule on a computational graph

Forward builds the graph and caches intermediates; backward walks it in reverse multiplying local derivatives.

```mermaid
flowchart LR
    X[x] --> A["z1 = xW1+b1"] --> B["h = tanh(z1)"] --> C["z2 = hW2+b2"] --> D["p = σ(z2)"] --> E["L = BCE(p,y)"]
    E -. "dL/dp" .-> D
    D -. "dL/dz2 = p−y" .-> C
    C -. "dL/dW2 = hᵀ·dz2<br/>dL/dh = dz2·W2ᵀ" .-> B
    B -. "dz1 = dh·(1−h²)" .-> A
    A -. "dL/dW1 = xᵀ·dz1" .-> X
```

Key results to memorize (for sigmoid+BCE): `dL/dz2 = p − y` (clean). Backward cost ≈ 2× forward cost, memory must store forward activations (this is why training needs far more memory than inference, M11).

### 5. Training loop sequence

```mermaid
sequenceDiagram
    participant D as Data loader
    participant M as Model
    participant L as Loss
    participant O as Optimizer
    loop each step
        D->>M: mini-batch x
        M->>L: predictions ŷ (forward)
        L->>M: loss + backward() computes grads
        M->>O: gradients on every parameter
        O->>M: update weights θ ← θ − step
        O->>O: zero_grad() for next iteration
    end
```

### 6. Lab 4.1 — XOR with hand-written backprop (NO autograd)

```python
# m04_training/xor_numpy_backprop.py
# XOR is not linearly separable: a single linear layer cannot solve it. A hidden layer can.
import numpy as np
rng = np.random.default_rng(0)

X = np.array([[0,0],[0,1],[1,0],[1,1]], dtype=float)   # (4,2)
y = np.array([[0],[1],[1],[0]], dtype=float)           # (4,1)

W1 = rng.normal(0, 1, (2, 4)); b1 = np.zeros((1, 4))
W2 = rng.normal(0, 1, (4, 1)); b2 = np.zeros((1, 1))
sigmoid = lambda z: 1 / (1 + np.exp(-z))
lr = 0.5

for step in range(5000):
    # ----- forward -----
    z1 = X @ W1 + b1            # (4,4)
    h  = np.tanh(z1)            # (4,4)
    z2 = h @ W2 + b2            # (4,1)
    p  = sigmoid(z2)            # (4,1) probability of class 1
    loss = -np.mean(y*np.log(p+1e-9) + (1-y)*np.log(1-p+1e-9))

    # ----- backward (chain rule, in reverse order) -----
    dz2 = (p - y) / len(X)              # dL/dz2 for sigmoid + BCE (averaged over batch)
    dW2 = h.T @ dz2                     # (4,1)
    db2 = dz2.sum(axis=0, keepdims=True)
    dh  = dz2 @ W2.T                    # (4,4) gradient flowing to hidden layer
    dz1 = dh * (1 - h**2)               # tanh'(z) = 1 - tanh(z)^2
    dW1 = X.T @ dz1                     # (2,4)
    db1 = dz1.sum(axis=0, keepdims=True)

    # ----- update (plain gradient descent) -----
    W1 -= lr * dW1; b1 -= lr * db1
    W2 -= lr * dW2; b2 -= lr * db2

    if step % 1000 == 0: print(step, round(loss, 4))

print("predictions:", p.round(3).ravel())   # expect ~[0,1,1,0]
```

**Mandatory exercise:** verify one gradient numerically (`num_grad` from M2) for one entry of `W1`. If analytic ≠ numeric, your backprop has a bug. (Embedded parallel: back-to-back testing against a reference model.)

### 7. Lab 4.2 — Same thing in PyTorch (what the framework abstracts)

```python
# m04_training/xor_torch.py
import torch, torch.nn as nn
torch.manual_seed(0)

X = torch.tensor([[0,0],[0,1],[1,0],[1,1]], dtype=torch.float32)
y = torch.tensor([[0],[1],[1],[0]], dtype=torch.float32)

model = nn.Sequential(nn.Linear(2, 4), nn.Tanh(), nn.Linear(4, 1))   # outputs LOGITS
loss_fn = nn.BCEWithLogitsLoss()           # fuses sigmoid+BCE: more numerically stable
opt = torch.optim.Adam(model.parameters(), lr=0.05)

for step in range(1000):
    opt.zero_grad()                 # clear old gradients (they accumulate by default!)
    loss = loss_fn(model(X), y)     # forward
    loss.backward()                 # autograd = automated chain rule, same math as Lab 4.1
    opt.step()                      # Adam update
print(torch.sigmoid(model(X)).detach().round().squeeze())
```

**What the framework abstracts:** gradient derivation, kernel selection, device placement, mixed precision. **What it does not:** choosing loss, LR, data quality, shape correctness, evaluation.

### 8. Generalization and overfitting
- Split data: **train** (fit), **validation** (tune hyperparameters, early stopping), **test** (final unbiased estimate, touch once).
- Overfitting: train loss ↓, validation loss ↑. Remedies: more data, regularization (weight decay, dropout), smaller model, early stopping.
- **Test analogy:** train ≈ development tests you tune against; test set ≈ independent acceptance/HIL campaign. Tuning on the test set = "teaching to the test".
- Data leakage (test info sneaking into training) invalidates results; it is the ML equivalent of testing against the implementation's own expected values.

### 9. Common failure signatures

| Symptom | Likely cause |
|---|---|
| Loss = NaN | LR too high, log(0), overflow |
| Loss flat | LR too low, dead activations, bug in gradient flow, forgot `zero_grad` or wrong loss target |
| Train↓ val↑ | overfitting |
| Both high | underfitting / bug |

### 10. Company application
Fine-tuning (Track 6) is this exact loop with a pretrained starting point and a small dataset; "LoRA" restricts which parameters get gradients. Evaluation discipline here is the seed of enterprise LLM evaluation.

### 11. Assessment (Gate M4)
1. Derive `dL/dz2 = p − y` for sigmoid+BCE (one line, show the cancellation).
2. Why must forward activations be stored for backward?
3. What does Adam add over SGD?
4. Why does training need much more GPU memory than inference?
5. Teach-back: explain backprop to a colleague using only the XOR example.

---

## M5 — Deep Learning Architectures

### 1. Fundamentals: why architectures differ
An architecture encodes an **inductive bias**: assumptions about data structure that make learning efficient.

| Architecture | Assumption | Typical data | Key idea |
|---|---|---|---|
| MLP | none (fully connected) | tabular | dense mixing |
| CNN | local patterns, translation invariance | images, sensor grids | shared small filters (conv = sliding dot product; like FIR filtering in 2-D) |
| RNN / LSTM / GRU | sequential, state carried forward | time series, text (older) | hidden state `hₜ = φ(Wxₜ + Uhₜ₋₁)` |
| Autoencoder | data compressible | anomaly detection, embeddings | encode → bottleneck → decode |
| **Transformer** | any element can relate to any other | text, code, vision, audio | attention (M6) |

### 2. RNN and why it was replaced

```mermaid
flowchart LR
    x1["x₁"] --> h1["h₁"] --> h2["h₂"] --> h3["h₃"] --> hN["…hₙ"]
    x2["x₂"] --> h2
    x3["x₃"] --> h3
    h1 -. "info must squeeze through a fixed-size state" .-> hN
```

Problems: (1) **sequential** computation, hard to parallelize on GPUs; (2) **vanishing/exploding gradients** over long distances; (3) fixed-size memory bottleneck. LSTM/GRU gates mitigate (2) partially. Transformers remove recurrence: every token attends to every other directly, and all positions compute in parallel during training.

**Embedded analogy:** an RNN is like a state machine with a small fixed state register processing one input per tick; a transformer is like random access to the entire input buffer at once (at O(n²) cost).

### 3. Building blocks that make deep nets trainable (appear again in M6)
- **Residual connection:** `y = x + F(x)`. Gives gradients a direct path; enables very deep stacks.
- **Normalization (LayerNorm / RMSNorm):** keeps activations well-scaled per token.
- **Dropout:** random zeroing during training for regularization (often reduced/omitted in large LLM pretraining ⚠️ verify per recipe).

### 4. Lab 5.1 — one RNN step vs one conv step

```python
# m05_architectures/rnn_conv_demo.py
import numpy as np
rng = np.random.default_rng(0)

# --- RNN cell: state carries history ---
d_in, d_h = 3, 4
Wx = rng.normal(0, 0.5, (d_in, d_h))
Wh = rng.normal(0, 0.5, (d_h, d_h))
b  = np.zeros(d_h)

def rnn_forward(seq):                      # seq: (T, d_in)
    h = np.zeros(d_h)
    for x_t in seq:                        # strictly sequential: step t needs step t-1
        h = np.tanh(x_t @ Wx + h @ Wh + b)
    return h                               # final state summarizes the sequence

print(rnn_forward(rng.normal(size=(10, d_in))))

# --- 1-D convolution = sliding dot product (identical to an FIR filter) ---
signal = np.array([0, 1, 2, 3, 2, 1, 0], dtype=float)
kernel = np.array([1, 0, -1], dtype=float)           # edge/derivative detector
out = np.array([signal[i:i+3] @ kernel for i in range(len(signal)-2)])
print(out)
```

### 5. Trade-offs

| | RNN | CNN | Transformer |
|---|---|---|---|
| Parallel training | ✗ | ✓ | ✓ |
| Long-range dependencies | weak | needs depth | strong |
| Cost vs length | O(n) | O(n) | **O(n²) attention** |
| Dominant today for LLMs | no | no | **yes** |

⚠️ Newer alternatives (state-space models, hybrids) exist and are active research/engineering areas. Treat as "watch list"; the transformer is the production baseline for a typical roadmap.

### 6. Assessment (Gate M5)
1. Why can't RNN training be parallelized across time steps?
2. What problem do residual connections solve?
3. When would a CNN still be the better choice than a transformer? (Think embedded/edge perception.)

---

## M6 — Transformers and Attention

### 1. Fundamentals: the problem attention solves
To predict the next word in *"The ECU that the technician replaced yesterday **was**…"*, the model must connect "was" with "ECU" across many words. Attention lets each token **look up** relevant information from all previous tokens, weighted by relevance.

**Soft database lookup analogy:** each token issues a **Query** ("what do I need?"), every token publishes a **Key** ("what do I offer?") and a **Value** ("what I contribute"). The match score between Query and Keys becomes weights over Values. Unlike a hard dictionary lookup, it returns a *weighted blend*.

### 2. Scaled dot-product attention (math)

```text
Given token vectors X ∈ R^(n×d_model)
Q = X W_Q      K = X W_K      V = X W_V          (learned projections)

scores   = Q Kᵀ / √d_k                  ∈ R^(n×n)
scores   = scores + mask                 (causal: −∞ above the diagonal)
weights  = softmax(scores, row-wise)     each row sums to 1
output   = weights · V                   ∈ R^(n×d_v)
```

- `/√d_k`: keeps dot-product magnitudes from growing with dimension, which would push softmax into saturated, vanishing-gradient regions.
- **Causal mask:** token *i* may only attend to tokens ≤ *i*. This is what lets the model train on next-token prediction for all positions in parallel without cheating by seeing the future.
- Cost: the `n×n` score matrix ⇒ time and memory **O(n²·d)**. This is the root of long-context cost (M8).

### 3. Multi-head attention
Split `d_model` into `h` heads of size `d_k = d_model/h`; each head learns different relations (syntax, coreference, etc.); outputs are concatenated and projected by `W_O`.

### 4. The decoder-only transformer block (GPT-style)

```mermaid
flowchart TB
    IN["Token embeddings + positional info"] --> LN1["LayerNorm / RMSNorm"]
    LN1 --> ATT["Masked Multi-Head Self-Attention"]
    ATT --> ADD1(("+"))
    IN --> ADD1
    ADD1 --> LN2["LayerNorm / RMSNorm"]
    LN2 --> FFN["Feed-Forward MLP (expand ~4x, nonlinearity, project back)"]
    FFN --> ADD2(("+"))
    ADD1 --> ADD2
    ADD2 --> OUT["Next block (stack N times)"]
```

Full model: `tokens → embedding → [Block × N] → final norm → linear head (d_model → vocab) → softmax → next-token distribution`.

Variants to know by name: **encoder-only** (BERT-style, embeddings/classification), **encoder-decoder** (T5-style, translation), **decoder-only** (GPT/Llama-style; essentially all modern chat LLMs). ⚠️ Proprietary models' architectures are not public; treat it as "a decoder-only-style LLM" at the conceptual level, not a specification.

### 5. Attention computation as a sequence

```mermaid
sequenceDiagram
    participant X as Token vectors X (n×d)
    participant P as Projections W_Q,W_K,W_V
    participant S as Score matrix QKᵀ/√d
    participant M as Causal mask
    participant W as Softmax weights
    participant O as Output
    X->>P: multiply by learned matrices
    P->>S: Q (n×dk), K (n×dk) -> scores (n×n)
    S->>M: hide future positions (-inf)
    M->>W: row-wise softmax
    W->>O: weights (n×n) @ V (n×dv)
    O->>X: add back via residual connection
```

### 6. Lab 6.1 — attention from scratch in NumPy

```python
# m06_attention/attention_numpy.py
import numpy as np

def softmax_rows(s):
    s = s - s.max(axis=-1, keepdims=True)          # stability
    e = np.exp(s)
    return e / e.sum(axis=-1, keepdims=True)

def attention(Q, K, V, causal=True):
    # Q,K: (n, d_k)  V: (n, d_v)
    d_k = Q.shape[-1]
    scores = Q @ K.T / np.sqrt(d_k)                # (n, n) similarity of every query to every key
    if causal:
        mask = np.triu(np.ones_like(scores), k=1).astype(bool)   # True above diagonal = future
        scores = np.where(mask, -1e9, scores)      # -inf-ish so softmax gives ~0 weight
    w = softmax_rows(scores)                       # (n, n), each row sums to 1
    return w @ V, w                                # (n, d_v), weights for visualization

rng = np.random.default_rng(0)
n, d = 5, 8
X = rng.normal(size=(n, d))
Wq, Wk, Wv = (rng.normal(0, 0.3, (d, d)) for _ in range(3))
out, w = attention(X @ Wq, X @ Wk, X @ Wv)
print(np.round(w, 2))     # lower-triangular; row i = how token i distributes attention
```

Visualize `w` with `matplotlib.pyplot.imshow` (heatmap). Try removing the mask and observe the full matrix.

### 7. Lab 6.2 — a complete GPT-style model in PyTorch

```python
# m06_attention/tiny_gpt.py
import math, torch, torch.nn as nn
import torch.nn.functional as F

class CausalSelfAttention(nn.Module):
    def __init__(self, d_model, n_heads, max_len):
        super().__init__()
        assert d_model % n_heads == 0
        self.h, self.dh = n_heads, d_model // n_heads
        self.qkv  = nn.Linear(d_model, 3 * d_model)      # fused Q,K,V projection
        self.proj = nn.Linear(d_model, d_model)          # W_O
        # lower-triangular mask registered as a buffer (not a trainable parameter)
        self.register_buffer("mask", torch.tril(torch.ones(max_len, max_len)).view(1, 1, max_len, max_len))

    def forward(self, x):                                # x: (B, T, C)
        B, T, C = x.shape
        q, k, v = self.qkv(x).split(C, dim=2)            # each (B, T, C)
        # reshape to heads: (B, h, T, dh)
        q = q.view(B, T, self.h, self.dh).transpose(1, 2)
        k = k.view(B, T, self.h, self.dh).transpose(1, 2)
        v = v.view(B, T, self.h, self.dh).transpose(1, 2)
        att = (q @ k.transpose(-2, -1)) / math.sqrt(self.dh)          # (B, h, T, T)
        att = att.masked_fill(self.mask[:, :, :T, :T] == 0, float("-inf"))
        att = att.softmax(dim=-1)
        y = att @ v                                                   # (B, h, T, dh)
        y = y.transpose(1, 2).contiguous().view(B, T, C)              # concat heads
        return self.proj(y)

class Block(nn.Module):
    def __init__(self, d_model, n_heads, max_len):
        super().__init__()
        self.ln1, self.ln2 = nn.LayerNorm(d_model), nn.LayerNorm(d_model)
        self.attn = CausalSelfAttention(d_model, n_heads, max_len)
        self.mlp = nn.Sequential(nn.Linear(d_model, 4 * d_model), nn.GELU(), nn.Linear(4 * d_model, d_model))
    def forward(self, x):
        x = x + self.attn(self.ln1(x))     # residual around attention
        x = x + self.mlp(self.ln2(x))      # residual around FFN
        return x

class TinyGPT(nn.Module):
    def __init__(self, vocab, d_model=128, n_heads=4, n_layers=4, max_len=128):
        super().__init__()
        self.max_len = max_len
        self.tok = nn.Embedding(vocab, d_model)          # token id -> vector (M7)
        self.pos = nn.Embedding(max_len, d_model)        # learned absolute positions (M8)
        self.blocks = nn.ModuleList([Block(d_model, n_heads, max_len) for _ in range(n_layers)])
        self.ln_f = nn.LayerNorm(d_model)
        self.head = nn.Linear(d_model, vocab, bias=False)  # logits over vocabulary

    def forward(self, idx, targets=None):                # idx: (B, T) token ids
        B, T = idx.shape
        x = self.tok(idx) + self.pos(torch.arange(T, device=idx.device))
        for blk in self.blocks: x = blk(x)
        logits = self.head(self.ln_f(x))                 # (B, T, vocab)
        loss = None
        if targets is not None:                          # next-token cross-entropy (M4, M9)
            loss = F.cross_entropy(logits.view(-1, logits.size(-1)), targets.view(-1))
        return logits, loss
```

### 8. Why transformers won (engineering view)
Parallelism across tokens during training, direct long-range paths, scalable with data/compute (empirical **scaling laws** show smooth loss improvement with parameters, data, and compute). The price: quadratic attention cost and a large KV-cache at inference (M8/M10).

### 9. Company application
Every skill file, retrieved RAG chunk, tool schema, and conversation turn that Hermes injects becomes tokens in `X`. Attention cost and quality degrade with length, so **context engineering** (Track 3) is a core discipline.

### 10. Assessment (Gate M6)
1. In your own words: what are Q, K, V and why are there three different projections?
2. Why `/√d_k`? Why the causal mask?
3. What is the shape of the attention matrix for a 4,000-token input? What happens to it at 8,000 tokens?
4. Why do we need residual connections and LayerNorm around attention/FFN?
5. Teach-back: whiteboard the block diagram from memory.

---

## M7 — Tokens, Tokenization, Embeddings

### 1. Fundamentals
Neural networks operate on numbers, not text. Pipeline:

```mermaid
flowchart LR
    T["Text: 'Hello ECU'"] --> TOK["Tokenizer (BPE)"] --> IDS["Token IDs [15496, 9114, 52]"] --> EMB["Embedding table lookup"] --> VEC["Vectors (n × d_model)"]
```
(ID values illustrative, not real.)

### 2. Why subword tokens
- Character-level: tiny vocab, very long sequences (attention is O(n²) → costly).
- Word-level: huge vocab, unknown words ("out-of-vocabulary" problem).
- **Subword (BPE and relatives):** compromise. Frequent words = 1 token; rare words = several pieces; any text representable (byte-level fallback).

### 3. BPE (Byte-Pair Encoding) algorithm

```text
1. Start: text as a sequence of bytes (vocab = 256 base symbols).
2. Count adjacent symbol pairs.
3. Merge the most frequent pair into a NEW symbol; record the merge rule.
4. Repeat until vocab size target is reached (e.g., tens of thousands to ~200k).
Encoding new text: apply the recorded merges in order of learned priority.
```

Consequences engineers must know:

- Cost, rate limits, and context size are in **tokens**, not characters/words. ⚠️ Rough English heuristic: ~4 characters per token or ~0.75 words per token; varies a lot by tokenizer and language.
- Code, JSON, hex dumps, UUIDs, non-English text (e.g., Arabic) typically cost **more tokens per character** ⚠️ measure with the actual tokenizer.
- Different models use different tokenizers. Token counts are **not portable** between providers. 💡 Use the provider's own token-counting facility or tokenizer for budgeting (verify current API docs for your provider).
- Tokenization quirks explain failures at letter counting, arithmetic on long numbers, and exact string manipulation.

### 4. Lab 7.1 — toy BPE trainer

```python
# m07_tokens_embeddings/toy_bpe.py
from collections import Counter

def get_pairs(ids):
    return Counter(zip(ids, ids[1:]))                 # counts of adjacent pairs

def merge(ids, pair, new_id):
    out, i = [], 0
    while i < len(ids):
        if i < len(ids) - 1 and (ids[i], ids[i + 1]) == pair:
            out.append(new_id); i += 2                # replace the pair with the new symbol
        else:
            out.append(ids[i]); i += 1
    return out

text = "the ECU sends the diagnostic message; the ECU replies to the tester"
ids = list(text.encode("utf-8"))                      # start from raw bytes (0..255)
merges = {}                                           # (a,b) -> new_id : the learned "vocabulary rules"

for n in range(15):
    pairs = get_pairs(ids)
    if not pairs: break
    best = max(pairs, key=pairs.get)                  # most frequent adjacent pair
    new_id = 256 + n
    ids = merge(ids, best, new_id)
    merges[best] = new_id
    print(f"merge {n}: {best} -> {new_id}  (seq len now {len(ids)})")
# Observe: sequence length shrinks as frequent patterns ("the ", "ECU ") become single symbols.
```

### 5. Lab 7.2 — a real tokenizer

```python
# m07_tokens_embeddings/real_tokenizer.py
import tiktoken
enc = tiktoken.get_encoding("cl100k_base")            # a public OpenAI tokenizer; used here ONLY for study
for s in ["Hello world", "0x1A2B3C4D", "تشخيص السيارة", 'def f(x): return x**2', "UDS 0x22 ReadDataByIdentifier"]:
    ids = enc.encode(s)
    print(f"{s!r:45} chars={len(s):3} tokens={len(ids):3}  pieces={[enc.decode([i]) for i in ids][:8]}")
# Compare chars/token across English, hex, Arabic, code. This is your cost intuition.
```

### 5b. Special tokens
Beyond text pieces, vocabularies include control tokens (start/end of text, role markers like system/user/assistant in chat formats, tool-call delimiters). Chat templates (M9) are built from them. ⚠️ Exact tokens vary per model family; read the model's tokenizer config.

### 6. Embeddings

An **embedding** maps a discrete ID to a learned vector: a table `E ∈ R^(V×d_model)`; lookup is just row selection (equivalent to one-hot × matrix).

```python
# m07_tokens_embeddings/embedding_demo.py
import numpy as np
V, d = 1000, 16
E = np.random.randn(V, d) * 0.02          # embedding table: V rows, d columns (learned in training)
ids = np.array([5, 17, 5])
vecs = E[ids]                              # (3, 16): just indexing = lookup
# Token 5 appears twice -> identical input vectors; position info is added separately (M8).

def cosine(a, b): return a @ b / (np.linalg.norm(a) * np.linalg.norm(b))
print(cosine(E[5], E[17]))                # random init: ~0. After training: related tokens cluster.
```

Two distinct uses of the word "embedding" (do not confuse):

1. **Input token embeddings** inside the LLM (first layer, learned jointly with the model).
2. **Embedding models** for retrieval: separate models producing one vector per text chunk so semantically similar texts have high cosine similarity → **Layer 5 / Track 5 RAG**.

### 7. Trade-offs
Larger vocab: shorter sequences (cheaper attention, cheaper inference) but bigger embedding/output matrices (`V × d` each) and rarer-token under-training. Multilingual coverage affects fairness of cost across languages.

### 8. Company application
- **Context budgeting in Hermes:** measure skill files and system prompts in tokens, not lines.
- **Chunking for RAG:** chunk size is chosen in tokens relative to the embedding model's limits and the LLM context budget (Track 5).
- **Cost control at gateway (Layer 2):** per-user token quotas.

### 9. Assessment (Gate M7)
1. Why not word-level vocabularies?
2. Run BPE by hand on "aaabdaaabac" for 3 merges.
3. Why might the same prompt cost different amounts on two providers?
4. Difference between LLM input embeddings and a retrieval embedding model?
5. Why does a larger vocabulary increase parameter count?

---

## M8 — Context Windows and Positional Encoding

### 1. Fundamentals

**Problem 1 — order blindness.** Attention (M6) treats its input as a *set*: shuffle the tokens and, without extra information, the math is unchanged ("dog bites man" = "man bites dog"). We must inject **position**.

**Problem 2 — bounded memory.** The **context window** is the maximum number of tokens (input + output) the model processes in one pass. Everything the model "knows" about your conversation is what is inside this window; nothing persists between API calls unless *you* resend it.

**Embedded analogy:** the context window is a fixed-size RAM buffer; the model has no hidden persistent memory beyond its weights (ROM-like, frozen) and this buffer. Chat "memory" features are software built around it (Track 3).

### 2. Positional encoding approaches

| Method | Idea | Used by |
|---|---|---|
| Learned absolute | trainable vector per position index | GPT-2-style, our TinyGPT |
| Sinusoidal (fixed) | sin/cos at geometric frequencies added to embeddings | original Transformer paper |
| **RoPE** (rotary) | rotate Q and K vectors by position-dependent angles so attention scores depend on *relative* distance | many modern open-weight LLMs ✅ (verify per model) |
| ALiBi | add distance-based bias to attention scores | some models |

**Sinusoidal formula:**
```text
PE(pos, 2i)   = sin(pos / 10000^(2i/d))
PE(pos, 2i+1) = cos(pos / 10000^(2i/d))
```
Different dimensions oscillate at different frequencies, like a multi-scale clock (seconds/minutes/hours hands) → unique position fingerprints.

**RoPE intuition:** treat each pair of dimensions as a 2-D vector and rotate it by angle `pos·θᵢ`. The dot product of a rotated Q at position *m* and rotated K at position *n* depends on `(m − n)`: relative position falls out naturally. **Aerospace analogy:** rotation matrices again.

### 3. Lab 8.1 — sinusoidal PE and RoPE

```python
# m08_context_position/positional.py
import numpy as np

def sinusoidal_pe(n_pos, d):
    pe = np.zeros((n_pos, d))
    pos = np.arange(n_pos)[:, None]                       # (n_pos, 1)
    i = np.arange(0, d, 2)[None, :]                       # even dims
    angle = pos / (10000 ** (i / d))                      # (n_pos, d/2)
    pe[:, 0::2] = np.sin(angle)
    pe[:, 1::2] = np.cos(angle)
    return pe

def rope(x, pos, base=10000.0):
    # x: (d,) vector with even d; rotate consecutive pairs by pos * theta_i
    d = x.shape[-1]
    theta = base ** (-np.arange(0, d, 2) / d)             # (d/2,) frequencies
    ang = pos * theta
    x1, x2 = x[0::2], x[1::2]
    out = np.empty_like(x)
    out[0::2] = x1 * np.cos(ang) - x2 * np.sin(ang)
    out[1::2] = x1 * np.sin(ang) + x2 * np.cos(ang)
    return out

# Demonstrate RELATIVE property: score depends only on (m - n), not absolute positions.
rng = np.random.default_rng(0)
q, k = rng.normal(size=8), rng.normal(size=8)
s_a = rope(q, 10) @ rope(k, 7)        # distance 3
s_b = rope(q, 110) @ rope(k, 107)     # distance 3 at different absolute positions
print(s_a, s_b)                       # equal up to float error
```

### 4. Context window mechanics

```mermaid
flowchart LR
    subgraph CTX["Context window (e.g., N tokens)"]
      SYS["System prompt<br/>+ skill files"] --> HIST["Conversation history"] --> RAG["Retrieved chunks / tool results"] --> USER["Current user message"] --> OUT["Reserved space for model output"]
    end
```

Budget rule: `system + skills + history + retrieved + user + max_output ≤ context_limit`. When exceeded you must truncate, summarize, or retrieve selectively. This is the central design constraint of Hermes profiles/skills (Tracks 3–4).

**Why long context is hard**

1. Attention compute grows **O(n²)**.
2. KV-cache memory grows **linearly with n** (and with batch size).
3. Models trained mostly on shorter sequences may extrapolate poorly; long-context extension techniques adjust RoPE scaling and continue training ⚠️ details vary and are Track 2/6 topics.
4. Quality: information in the middle of very long contexts can be used less reliably than at edges ("lost in the middle" effect observed in research ⚠️ model-dependent; test your own model).

### 5. The KV cache (preview, completed in M10)
During generation, K and V of past tokens never change, so they are cached instead of recomputed. Memory formula:

```text
KV bytes = 2 (K and V) × n_layers × n_kv_heads × head_dim × seq_len × batch × bytes_per_element
```

### 6. Lab 8.2 — KV cache and attention cost calculator

```python
# m08_context_position/kv_cache_calc.py
def kv_cache_bytes(n_layers, n_kv_heads, head_dim, seq_len, batch=1, bytes_per_elem=2):
    # bytes_per_elem: 2 for FP16/BF16, 1 for FP8/INT8 KV, 4 for FP32
    return 2 * n_layers * n_kv_heads * head_dim * seq_len * batch * bytes_per_elem

# EXAMPLE config (illustrative numbers, NOT a claim about any specific product):
cfg = dict(n_layers=32, n_kv_heads=8, head_dim=128)
for seq in [4_096, 32_768, 131_072]:
    gb = kv_cache_bytes(**cfg, seq_len=seq) / 1e9
    print(f"seq {seq:>7} -> KV cache per sequence ~ {gb:.2f} GB (FP16)")

# Attention score matrix elements per layer per head scale as seq^2:
for seq in [4_096, 32_768]:
    print(seq, "tokens ->", seq**2 / 1e6, "M score entries per head per layer")
```

Note `n_kv_heads` can be **smaller** than the number of query heads (**grouped-query attention, GQA**), a design that shrinks the KV cache. ✅ widely adopted; check each model's `config.json`.

### 7. Trade-offs
Long context ≠ free: cost, latency, and accuracy all degrade. **RAG (Track 5)** retrieves only relevant chunks instead of stuffing everything. Rule: prefer *precise* context over *large* context.

### 8. Assessment (Gate M8)
1. Why does attention need positional information? Give a concrete failure example.
2. What is the relative-position property of RoPE and why is it useful?
3. List the five budget components of a Hermes request and which you control.
4. Compute KV cache for given config at 64k tokens, batch 8, FP16. State assumptions.
5. Why can't "bigger context" replace RAG for a 10-million-token document set?

---

## M9 — LLM Pretraining and Instruction Tuning

### 1. Fundamentals: the full lifecycle

```mermaid
flowchart LR
    D["Raw data<br/>(web, books, code, ...)"] --> C["Cleaning, dedup,<br/>filtering, tokenization"] --> PT["PRETRAINING<br/>next-token prediction<br/>-> BASE model"]
    PT --> SFT["SUPERVISED FINE-TUNING (instruction tuning)<br/>(prompt, ideal response) pairs"]
    SFT --> PREF["PREFERENCE / ALIGNMENT TUNING<br/>(RLHF-style, DPO-style, etc.)"]
    PREF --> SAFE["Safety tuning + evaluation"] --> DEP["Deployed assistant model"]
```

### 2. Pretraining
- **Objective:** predict the next token everywhere in a huge corpus (self-supervised; M1). Loss = cross-entropy (M4).
- **What it produces:** a **base model**: a powerful text continuer that has absorbed language, facts, code patterns, and reasoning-like structure. It does *not* reliably follow instructions; asked a question it may continue with more questions.
- **Scale (qualitative):** trillions of tokens, thousands of GPUs, weeks to months ⚠️ varies hugely by model; do not quote numbers without a source.
- **Scaling laws:** loss falls predictably with model size, data, and compute. The "Chinchilla" finding is commonly summarized as balancing parameters and tokens roughly proportionally (a widely cited heuristic of order ~20 tokens per parameter for compute-optimal training ⚠️ treat as heuristic; modern models often train far beyond it to get cheaper-to-serve smaller models).
- **Data matters as much as architecture:** quality filtering, deduplication, mix of code/text, licensing and privacy (⚠️ relevant to your organisation's own fine-tuning data decisions, Track 6).
- **Why it is infeasible for you:** cost. Companies adopt open-weight base/instruct models and *specialize* them (Track 6).

### 3. Supervised fine-tuning / instruction tuning (SFT)
Train on curated `(instruction, ideal response)` conversations using the **same next-token loss**, but typically computing loss **only on the response tokens** (mask the prompt). This teaches format, helpfulness, and turn-taking.

```python
# m09_pretrain_sft/sft_loss_masking.py
import torch
import torch.nn.functional as F

# Suppose a formatted example is: [USER] What is CAN? [ASSISTANT] A bus protocol. <end>
# We only want gradient from the assistant part.
logits = torch.randn(1, 10, 100)                       # (B, T, vocab) from the model
labels = torch.randint(0, 100, (1, 10))                # next-token targets
loss_mask = torch.tensor([[0,0,0,0,0, 1,1,1,1,1]])    # 1 = assistant tokens (train), 0 = prompt (ignore)

IGNORE = -100                                          # PyTorch cross_entropy ignores this label
labels_masked = labels.masked_fill(loss_mask == 0, IGNORE)
loss = F.cross_entropy(logits.view(-1, 100), labels_masked.view(-1), ignore_index=IGNORE)
print(loss.item())
# Same objective as pretraining; the DATA and MASK changed the behavior.
```

### 4. Chat templates (critical for deployment)
Chat models are trained with a specific **template** of role markers and special tokens. Sending the wrong format to a self-hosted model silently degrades quality. Hosted provider APIs apply the template for you; with open-weight models served via vLLM/Ollama, you must use the **model's own template** (Track 2).

```text
(conceptual only; real tokens differ per model)
<system> You are a helpful engineer. </system>
<user> Explain DoIP. </user>
<assistant> DoIP is ... </assistant>
```

### 5. Preference tuning (alignment), concept level
- Humans (or models) rank candidate answers. 
- **RLHF-style:** train a reward model on rankings, then optimize the LLM to increase reward while staying close to the SFT model.
- **DPO-style:** optimize directly on preference pairs without a separate RL loop; simpler and widely used ⚠️ verify current practice per model.
- Effect: tone, refusal behavior, helpfulness, reduced harmful output. Also introduces known quirks such as sycophancy. Reasoning/tool-use training often adds further stages ⚠️ details proprietary for hosted models.

### 6. Where tool calling and agents come from
There is no special "tool engine" inside the model. During tuning the model is trained to emit **structured text** (e.g., a JSON function call) when appropriate; **your runtime** parses it, executes the tool, and feeds the result back as more context. → Track 3 (agents), Track 4 (Hermes), Track 8 (harness permissions).

```mermaid
sequenceDiagram
    participant U as User
    participant H as Harness / Hermes
    participant M as LLM
    participant T as Tool (MCP server)
    U->>H: "Summarize open Jira bugs"
    H->>M: prompt + tool schemas
    M-->>H: text: tool_call(jira.search, {...})
    H->>T: execute with permissions check
    T-->>H: results
    H->>M: results appended to context
    M-->>H: final answer
    H-->>U: response
```

### 7. Base vs instruct vs fine-tuned (practical table)

| Model type | Use | Notes |
|---|---|---|
| Base | further training, research, completion | not chat-ready |
| Instruct/chat | assistants, agents | default for applications |
| Domain fine-tuned | specialized style/knowledge | Track 6; needs eval to prove benefit |
| Embedding model | retrieval | different architecture/objective (M7) |

### 8. Knowledge vs behavior (crucial engineering insight)
Fine-tuning is better at changing **behavior/format/style** than at reliably injecting large amounts of **new facts**. Facts that change or must be traceable belong in **RAG** (Track 5). ⚠️ This is common practitioner guidance; validate on your own use case with evaluation.

### 9. Hallucination mechanics
The model outputs the most *probable* continuation, not the most *verified* one. When uncertain it still produces fluent text. Mitigations: grounding via retrieval, citations, tool use, lower temperature for factual tasks, evaluation (Tracks 3, 5, 6).

### 10. Assessment (Gate M9)
1. Same loss in pretraining and SFT: what actually differs?
2. Why mask prompt tokens in SFT loss?
3. Why does a base model "not follow instructions"?
4. Where does tool calling really happen: in the model or in the runtime? Explain.
5. When would you choose RAG over fine-tuning for company documentation?
6. Why is the chat template a deployment risk for self-hosted models?

---

## M10 — Inference and Text Generation

### 1. Fundamentals: autoregressive decoding

```text
tokens = tokenize(prompt)
repeat:
    logits = model(tokens)[-1]                # scores for next token only
    probs  = softmax(logits / temperature)
    next   = sample(probs)                    # or argmax
    tokens.append(next)
until <end-of-sequence> or max tokens
```
Each new token requires the full network, which is why generation is slower than reading.

### 2. Prefill vs decode (the most important performance concept)

```mermaid
sequenceDiagram
    participant C as Client
    participant S as Server (GPU)
    C->>S: prompt (n tokens)
    Note over S: PREFILL: process all n tokens in parallel<br/>compute-bound, builds KV cache
    S-->>C: first token (TTFT = time to first token)
    loop each new token
        Note over S: DECODE: 1 token, reuse KV cache<br/>memory-bandwidth-bound
        S-->>C: stream token
    end
```

| Phase | Work | Bottleneck | Metric |
|---|---|---|---|
| Prefill | whole prompt at once | compute (matmul throughput) | **TTFT** |
| Decode | one token at a time | memory bandwidth (reading all weights + KV per token) | **tokens/s per request** |

Intuition: during decode, each token requires streaming essentially all weights from GPU memory for a tiny amount of math, so speed ≈ memory bandwidth ÷ bytes of weights (⚠️ first-order estimate for single-stream; batching changes it). This is why **quantization** (smaller bytes) speeds decoding and why serving engines **batch** many users together (Track 2/9).

### 3. Decoding strategies

| Strategy | Behavior |
|---|---|
| Greedy | always argmax; deterministic, can be repetitive |
| Temperature `T` | divide logits by T: T<1 sharper, T>1 flatter |
| Top-k | keep k most likely tokens |
| Top-p (nucleus) | keep smallest set whose cumulative prob ≥ p |
| Beam search | track several candidates; less common for chat |
| Repetition/frequency penalties | discourage loops |

Practical guidance 💡: low temperature (≈0–0.3) for extraction, code, structured output; higher for brainstorming. Even at temperature 0, hosted systems can show small non-determinism (batching, floating-point order) ⚠️ do not promise bit-exact reproducibility.

### 4. Lab 10.1 — sampling functions

```python
# m10_inference/sampling.py
import numpy as np

def softmax(z):
    z = z - z.max(); e = np.exp(z); return e / e.sum()

def sample(logits, temperature=1.0, top_k=None, top_p=None, rng=np.random.default_rng()):
    if temperature == 0:                           # greedy
        return int(np.argmax(logits))
    logits = np.asarray(logits, dtype=float) / temperature
    if top_k is not None:                          # keep only k best logits
        kth = np.sort(logits)[-top_k]
        logits = np.where(logits < kth, -np.inf, logits)
    probs = softmax(logits)
    if top_p is not None:                          # nucleus filtering
        order = np.argsort(-probs)
        cum = np.cumsum(probs[order])
        cutoff = np.searchsorted(cum, top_p) + 1   # smallest prefix with cumulative >= p
        keep = order[:cutoff]
        mask = np.zeros_like(probs); mask[keep] = 1
        probs = probs * mask; probs /= probs.sum()
    return int(rng.choice(len(probs), p=probs))

logits = np.array([3.0, 2.5, 1.0, 0.2, -1.0])
for T in [0, 0.5, 1.0, 2.0]:
    picks = [sample(logits, temperature=T) for _ in range(1000)]
    print(T, np.bincount(picks, minlength=5) / 1000)   # watch the distribution flatten
```

### 5. Lab 10.2 — generation with a small pretrained model

```python
# m10_inference/hf_generate.py
# Uses a SMALL public model purely to observe mechanics on CPU.
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM

name = "distilgpt2"                                   # small; chosen for CPU-friendliness
tok = AutoTokenizer.from_pretrained(name)
model = AutoModelForCausalLM.from_pretrained(name).eval()

ids = tok("The diagnostic session", return_tensors="pt").input_ids
with torch.no_grad():
    for _ in range(20):                               # manual decode loop (no KV cache here, for clarity)
        logits = model(ids).logits[:, -1, :]          # (1, vocab): scores for NEXT token only
        probs = torch.softmax(logits / 0.8, dim=-1)
        nxt = torch.multinomial(probs, 1)             # sample
        ids = torch.cat([ids, nxt], dim=1)
print(tok.decode(ids[0]))

# Now compare with the library's optimized path which uses a KV cache:
out = model.generate(tok("The diagnostic session", return_tensors="pt").input_ids,
                     max_new_tokens=20, do_sample=True, temperature=0.8, top_p=0.9)
print(tok.decode(out[0]))
# EXERCISE: time both for 200 tokens; the cached path should be much faster. Explain why.
```

### 6. Streaming, stop conditions, limits
- Streaming UI (Open WebUI, desktop app) is just forwarding tokens as decoded (SSE/WebSocket) → Layers 1–2 must handle partial output and cancellation.
- Stop sequences, `max_tokens`, and end-of-sequence token end generation.
- Output tokens usually cost more than input tokens on hosted APIs ⚠️ check current pricing docs; reason: decode is the expensive phase.

### 7. Structured output
Models can be steered (prompting) or **constrained** (grammar/JSON-schema constrained decoding in serving engines: masks illegal tokens at each step) to emit valid JSON. Essential for tool calls in agents (Tracks 2–3).

### 8. Company application
- Latency budget for Open WebUI/desktop UX = TTFT + tokens × per-token time.
- Hosted cloud LLM vs local open-weight: same autoregressive principle; difference is who owns the GPUs and serving stack (Track 9).
- Evaluate with temperature fixed and repeated runs; single-run judgments of LLM behavior are unreliable (Track 6).

### 9. Assessment (Gate M10)
1. Explain prefill vs decode and which metric each affects.
2. Why does the KV cache help, and what does it cost?
3. What does temperature do mathematically? What happens as T→0 and T→∞?
4. Implement top-p from memory.
5. Why can quantization speed up decoding?
6. Why might two runs at temperature 0 on a hosted API still differ slightly?

---

## M11 — Model Parameters, Weights, and Architecture

### 1. Fundamentals
A model = **architecture** (the code/graph and hyperparameters) + **weights** (numbers learned in training). "7B model" = ~7 billion learned numbers. Inference = loading those numbers into GPU memory and running the architecture.

**Embedded analogy:** architecture ≈ firmware source/structure; weights ≈ calibration data set; `config.json` ≈ build configuration. Hosted cloud LLM = you get the *service*, not the binary or calibration data. Open-weight = you get both, under a license.

### 2. Anatomy of a decoder-only model

```mermaid
flowchart TB
    subgraph FILES["Model repository (typical open-weight)"]
      CFG["config.json<br/>(d_model, n_layers, n_heads, n_kv_heads, vocab, context length, ...)"]
      TKN["tokenizer files<br/>(vocab, merges, chat template)"]
      WTS["weights (safetensors shards)"]
      GEN["generation_config<br/>(default sampling)"]
      LIC["LICENSE"]
    end
```

### 3. Parameter counting (for a standard transformer block)

With `d` = d_model, FFN expansion 4× (classic), ignoring biases/norms (small):

- Attention: `W_Q, W_K, W_V, W_O` ≈ `4d²`
- FFN: `d·4d + 4d·d` = `8d²`
- **Per layer ≈ 12 d²** (hence FFN ≈ two thirds of a block)
- Embeddings: `V·d` (+ another `V·d` for an untied output head)
- **Total ≈ 12·L·d² + V·d (+V·d)**

Modern variants (SwiGLU FFN with different expansion, GQA with fewer K/V heads) change the constants; use the real `config.json` for exact counts. ⚠️ the 12d² rule is a first-order estimate.

```python
# m11_params_memory/param_count.py
def approx_params(n_layers, d_model, vocab, tied_embeddings=True):
    per_layer = 12 * d_model**2                       # classic 4x FFN, full MHA (estimate)
    emb = vocab * d_model
    head = 0 if tied_embeddings else vocab * d_model
    return n_layers * per_layer + emb + head

# Sanity check: GPT-2 small is commonly cited as ~124M params with L=12, d=768, V=50257.
print(f"{approx_params(12, 768, 50257)/1e6:.1f} M")   # ~123.5M estimate (ignores position emb, biases, norms)

# YOUR TinyGPT from M6: count exactly and compare to the estimate:
# from tiny_gpt import TinyGPT
# m = TinyGPT(vocab=65)
# print(sum(p.numel() for p in m.parameters()))
```

### 4. Memory estimation (state assumptions every time!)

| dtype | bytes/param | Note |
|---|---|---|
| FP32 | 4 | training masters / rarely inference |
| FP16 / BF16 | 2 | common inference baseline |
| FP8 / INT8 | 1 | quantized, hardware-dependent |
| INT4 (e.g., 4-bit schemes) | ~0.5 (+ overhead) | strong compression, some quality cost |

```text
Inference VRAM ≈ weights (params × bytes) + KV cache (M8) + activations/runtime overhead
  ⚠️ rule of thumb: add ~10–30% overhead; engines also pre-allocate memory for batching.

Training VRAM (very rough) ≈ weights + gradients + optimizer states + activations
  ⚠️ with AdamW + mixed precision, often cited ~16–20 bytes per parameter before activations.
  This is why fine-tuning is far heavier than inference (Track 6 covers parameter-efficient methods like LoRA).
```

```python
# m11_params_memory/vram_estimator.py
def weights_gb(params_billion, bytes_per_param):
    return params_billion * 1e9 * bytes_per_param / 1e9    # = params_billion * bytes_per_param

def estimate(params_b, bytes_pp, kv_gb=0.0, overhead=0.2):
    w = weights_gb(params_b, bytes_pp)
    return (w + kv_gb) * (1 + overhead)

# ILLUSTRATIVE: a 7B-parameter model
for name, b in [("FP16", 2), ("INT8", 1), ("INT4", 0.5)]:
    print(f"7B @ {name}: weights {weights_gb(7, b):.1f} GB, total est ~ {estimate(7, b, kv_gb=2):.1f} GB")
# Then COMPARE with a real GPU's VRAM from its official spec sheet (Track 9). Never trust memory/blogs for specs.
```

### 5. Inspecting real weights (open-weight only)

```python
# m11_params_memory/inspect_weights.py
import json
from safetensors import safe_open
from huggingface_hub import hf_hub_download            # installed with transformers

repo = "distilgpt2"                                     # small public example
cfg = json.load(open(hf_hub_download(repo, "config.json")))
print({k: cfg[k] for k in cfg if k in ("n_layer", "n_embd", "n_head", "vocab_size", "n_positions")})

path = hf_hub_download(repo, "model.safetensors")
total = 0
with safe_open(path, framework="pt") as f:
    for name in list(f.keys())[:10]:
        t = f.get_tensor(name); total += t.numel()
        print(name, tuple(t.shape), t.dtype)
# Observe: weights are just named tensors. There is no 'knowledge database', only matrices.
```

### 6. Quantization in one paragraph
Store weights in fewer bits to cut memory and bandwidth. Post-training quantization maps FP16 weights to low-bit integers with scales; quality loss grows as bits drop and depends on method/model. It is *the* enabler for running larger models on limited GPUs (Track 9) and for CPU/edge inference (Ollama-style local runs). Quantization ≠ fine-tuning; QLoRA combines both ideas (Track 6).

### 7. Dense vs Mixture-of-Experts (concept)
In **MoE** models, the FFN is replaced by many "expert" FFNs and a router activates only a few per token: total parameters ≫ active parameters per token. Consequence: memory is driven by *total* params, compute by *active* params. ⚠️ Always check "total vs active" when sizing hardware.

### 8. Distinguish for the organisation (decision table)

| Question | Hosted (cloud provider) | Self-hosted open-weight |
|---|---|---|
| Need weights/GPU sizing? | No | Yes (this module) |
| Can fine-tune weights? | Not the proprietary weights | Yes (license-permitting) |
| Data leaves company? | Sent to provider (contract-governed) | No |
| Ops burden | Low | High (Track 9) |
| Chat template/tokenizer control | Provider-managed | You manage |

💡 Recommendation: design Layer 3 so the model provider is swappable behind Layer 4 interfaces (OpenAI-compatible-style APIs are common in serving engines ⚠️ verify per engine), because current tools need not remain permanent dependencies.

### 9. Assessment (Gate M11)
1. Estimate parameters for L=32, d=4096, V=32000 (state formula, assumptions).
2. Estimate FP16 vs INT4 weight memory for a 13B model; add KV for 8k context at batch 4 (assume a config and state it).
3. Why is training memory so much larger than inference memory?
4. What files make up an open-weight release and which do you need to serve it?
5. For an MoE model, which number drives memory and which drives per-token compute?
6. Why can't the organisation download a hosted proprietary model's weights, and what are the two practical alternatives?

---

# CAPSTONE — Build and Train a Character-Level Mini-GPT

### Goal
Integrate M2–M11: tokenization, embeddings, attention, training loop, sampling, parameter counting.

```mermaid
flowchart LR
    DATA["Text file (e.g., your own technical notes or public-domain text)"] --> TOK["Char tokenizer<br/>(M7)"] --> BATCH["Random batches<br/>x:(B,T) y:(B,T) shifted by 1"]
    BATCH --> MODEL["TinyGPT (M6)"] --> LOSS["Cross-entropy (M4)"] --> OPT["AdamW"] --> MODEL
    MODEL --> GEN["Sampling loop (M10)"] --> TXT["Generated text"]
    MODEL --> CNT["Param count & memory (M11)"]
```

### Milestones
1. **Data:** load text; build `stoi/itos`; encode to a tensor; 90/10 train/val split.
2. **Batching:** sample random windows; targets are inputs shifted by one token.
3. **Model:** reuse `TinyGPT` from Lab 6.2.
4. **Train:** AdamW, LR ~1e-3 to 3e-4 for small models 💡, log train/val loss, plot curves.
5. **Generate:** implement generation with temperature/top-k using Lab 10.1 ideas.
6. **Experiments (required):** (a) remove causal mask and observe the "cheating" collapse at generation; (b) vary context length; (c) vary n_layers/d_model and plot val loss vs parameter count; (d) overfit on a tiny dataset deliberately and show the train/val gap.
7. **Report:** one page: what each experiment taught you, linked to the relevant module.

### Skeleton

```python
# capstone_mini_gpt/train.py
import torch, math
from tiny_gpt import TinyGPT                      # from Lab 6.2

text = open("input.txt", encoding="utf-8").read()
chars = sorted(set(text)); stoi = {c: i for i, c in enumerate(chars)}; itos = {i: c for c, i in stoi.items()}
data = torch.tensor([stoi[c] for c in text], dtype=torch.long)
n = int(0.9 * len(data)); train_data, val_data = data[:n], data[n:]

B, T = 32, 128
def get_batch(split):
    d = train_data if split == "train" else val_data
    ix = torch.randint(len(d) - T - 1, (B,))
    x = torch.stack([d[i:i+T] for i in ix])               # (B,T) inputs
    y = torch.stack([d[i+1:i+T+1] for i in ix])           # (B,T) targets = next char
    return x, y

device = "cuda" if torch.cuda.is_available() else "cpu"
model = TinyGPT(vocab=len(chars), d_model=128, n_heads=4, n_layers=4, max_len=T).to(device)
print("params:", sum(p.numel() for p in model.parameters()))
opt = torch.optim.AdamW(model.parameters(), lr=3e-4, weight_decay=0.1)

for step in range(3000):
    x, y = get_batch("train"); x, y = x.to(device), y.to(device)
    _, loss = model(x, y)
    opt.zero_grad(set_to_none=True); loss.backward()
    torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)   # guards against exploding gradients
    opt.step()
    if step % 200 == 0:
        with torch.no_grad():
            xv, yv = get_batch("val"); _, vl = model(xv.to(device), yv.to(device))
        print(f"step {step} train {loss.item():.3f} val {vl.item():.3f}  (ppl~{math.exp(vl.item()):.1f})")

@torch.no_grad()
def generate(prompt, n_new=300, temperature=0.8, top_k=20):
    idx = torch.tensor([[stoi[c] for c in prompt]], device=device)
    for _ in range(n_new):
        logits, _ = model(idx[:, -T:])                     # crop to context window
        logits = logits[:, -1, :] / temperature
        if top_k:
            v, _ = torch.topk(logits, top_k); logits[logits < v[:, [-1]]] = -float("inf")
        nxt = torch.multinomial(torch.softmax(logits, -1), 1)
        idx = torch.cat([idx, nxt], dim=1)
    return "".join(itos[i] for i in idx[0].tolist())
print(generate("The "))
```

### Capstone pass criteria
- Model trains with decreasing val loss and generates plausible local structure.
- You can explain every tensor shape and every line without notes.
- You can state parameter count, estimated memory, and what changes at 1000× scale.

---

# INTEGRATION WITH THE REST OF THE PROGRAM

### Mini-projects linking Track 1 to later tracks (do after the capstone, inside the listed track chats)

| Project | Tracks | Track 1 concepts exercised |
|---|---|---|
| **Token budget auditor** for Hermes skill files: scripts that count tokens of profiles/skills and warn when a context budget is exceeded | T1 → T3/T4 | M7, M8 |
| **Prompt/model latency explorer**: measure TTFT and tokens/s on a small local model vs hosted API | T1 → T2/T9 | M10 |
| **VRAM sizing sheet**: spreadsheet + script from config.json to GPU requirement, with stated assumptions | T1 → T9 | M8, M11 |
| **Embedding similarity demo** over a few internal docs | T1 → T5 | M2, M7 |
| **Evaluation harness v0**: run the same prompts N times at fixed temperature, score outputs | T1 → T6 | M4, M10 |

### Cross-layer view of one user request (ties everything together)

```mermaid
sequenceDiagram
    participant E as L1 Open WebUI / Desktop
    participant G as L2 Gateway (auth, RBAC, token quota)
    participant O as L3 Orchestrator (Hermes, tools, memory)
    participant D as L5 Enterprise data (RAG)
    participant S as L4 Model serving (hosted or vLLM)
    E->>G: user message + identity token
    G->>G: authenticate, authorize, count tokens (M7)
    G->>O: request
    O->>D: retrieve relevant chunks (embeddings, M7)
    D-->>O: top-k chunks
    O->>O: assemble prompt within context budget (M8)
    O->>S: system + skills + history + chunks + tools
    S->>S: prefill (M10) -> decode loop with KV cache (M8,M10)
    S-->>O: tokens (maybe tool_call, M9)
    O-->>G: stream / audit log
    G-->>E: streamed answer
```

### Questions each later track will ask of you (prerequisite self-check)
- T2: "How much VRAM for this model at this context and batch?" → M8, M11
- T3: "Why did the agent forget an earlier instruction?" → M8
- T4: "Why is my Hermes profile slow/expensive?" → M7, M8, M10
- T5: "Why does chunk size affect retrieval quality and cost?" → M7, M8
- T6: "Is the fine-tune actually better, or overfit?" → M4, M9
- T9: "Why is decode memory-bound?" → M10, M11

---

# MASTER ASSESSMENT (End of Track 1)

### Part A — Conceptual (oral/teach-back in chat, ~10 questions)
1. Trace "What is DoIP?" from keystroke to streamed answer across the five layers and M7–M10.
2. Explain attention to an AUTOSAR engineer using only one analogy and the real math.
3. Why do transformers train in parallel but generate sequentially?
4. Explain why the same model can be a good chat assistant after SFT but a poor one before.
5. Describe three distinct reasons long context is expensive.
6. Why are tokens, not characters, the unit of cost and limits?
7. Explain hallucination mechanically.
8. Hosted cloud LLM vs open-weight: list five engineering differences.
9. What does fine-tuning change and not change?
10. Why can't hosted proprietary model weights run on own GPUs, and what does that imply for Layer 4 design?

### Part B — Practical
- [ ] Hand-written backprop XOR matches numeric gradient check.
- [ ] Attention from scratch reproduces PyTorch result on the same weights (within tolerance).
- [ ] Capstone trained, plotted, with 4 experiments documented.
- [ ] VRAM estimator produces a sized estimate for a chosen open-weight model with assumptions listed and checked against official specs.

### Part C — Scoring
| Level | Criteria | Action |
|---|---|---|
| Pass | ≥80% Part A correct, all Part B done | Proceed to Track 2 (or Track 3 in parallel) |
| Conditional | 60–80% | Targeted remediation on weak modules |
| Not yet | <60% or capstone missing | Re-do labs for weak modules |

---

# PROGRESS TRACKER (copy into your notes and update)

| Module | Read | Lab done | Teach-back done | Gate passed | Weak points |
|---|---|---|---|---|---|
| M1 Taxonomy | ☐ | ☐ | ☐ | ☐ | |
| M2 Math | ☐ | ☐ | ☐ | ☐ | |
| M3 Neural nets | ☐ | ☐ | ☐ | ☐ | |
| M4 Training/backprop | ☐ | ☐ | ☐ | ☐ | |
| M5 Architectures | ☐ | ☐ | ☐ | ☐ | |
| M6 Attention | ☐ | ☐ | ☐ | ☐ | |
| M7 Tokens/embeddings | ☐ | ☐ | ☐ | ☐ | |
| M8 Context/position | ☐ | ☐ | ☐ | ☐ | |
| M9 Pretrain/SFT | ☐ | ☐ | ☐ | ☐ | |
| M10 Inference | ☐ | ☐ | ☐ | ☐ | |
| M11 Params/memory | ☐ | ☐ | ☐ | ☐ | |
| Capstone | ☐ | ☐ | ☐ | ☐ | |

### Cross-track handoff template (to carry into Track 2 and later chats)

```text
TRACK 1 COMPLETION HANDOFF
Gates passed: M1..M11 (dates)
Capstone: done / parameters / best val loss
Strong areas: ...
Weak areas needing refresh: ...
Key numbers I can estimate unaided: params, VRAM, KV cache
Open questions for Track 2: ...
```

---

# GLOSSARY (fast lookup)

| Term | Meaning |
|---|---|
| Parameter / weight | learned number in the model |
| Hyperparameter | human-chosen setting (LR, layers, d_model) |
| Logit | raw pre-softmax score |
| Loss | scalar measuring error to minimize |
| Gradient | vector of partial derivatives of loss w.r.t. parameters |
| Backprop | efficient chain-rule gradient computation |
| Epoch / step / batch | full pass / one update / samples per update |
| Overfitting | memorizing training data, failing to generalize |
| Token | unit of text the model reads/writes |
| BPE | merge-based subword tokenization |
| Embedding | learned vector for a token (or text chunk in retrieval) |
| Attention | weighted lookup over other tokens' values |
| Head | one parallel attention sub-mechanism |
| FFN / MLP | per-token feed-forward network in a block |
| Residual | skip connection `x + F(x)` |
| Context window | max tokens processed at once |
| RoPE | rotary positional encoding |
| KV cache | stored keys/values of past tokens during decoding |
| GQA | grouped-query attention (fewer KV heads) |
| Prefill / decode | prompt processing / token-by-token generation |
| TTFT | time to first token |
| Temperature / top-k / top-p | sampling controls |
| Base / instruct model | pretrained only / instruction-tuned |
| SFT | supervised fine-tuning |
| RLHF / DPO | preference-based alignment methods |
| Quantization | storing weights with fewer bits |
| MoE | mixture of experts (sparse FFNs) |
| Open-weight | weights downloadable under a license |
| Hosted model | accessible only through provider API |
| LoRA | parameter-efficient fine-tuning (Track 6) |
| RAG | retrieval-augmented generation (Track 5) |

---

# STUDY RESOURCES (verify availability/currency yourself)

- Original paper: *Attention Is All You Need* (Vaswani et al., 2017, arXiv 1706.03762).
- Andrej Karpathy's "Neural Networks: Zero to Hero" video series and nanoGPT-style material (excellent companion to M4, M6, Capstone).
- 3Blue1Brown neural network / transformer visual explainers (intuition for M3, M6).
- PyTorch official tutorials and docs (autograd, `nn.Module`).
- Hugging Face documentation (Transformers, tokenizers, model cards, config files).
- Provider documentation for any hosted model facts (pricing, context limits, token counting): always check the **official docs at time of use**; this file intentionally contains no benchmark, price, or hardware-spec numbers.

---

# FACT-CHECK POLICY FOR THIS FILE
- ✅ Concepts here (attention, backprop, BPE, KV cache, prefill/decode) are stable fundamentals.
- ⚠️ Anything numeric about specific products, GPUs, prices, context limits, licenses, or benchmarks is **deliberately omitted** and must be verified from official sources at the time you need it (Tracks 2, 7, 9 will do this with citations).
- Example model configs in labs are **illustrative**, not descriptions of real products.

---

*End of Track 1 reference. Next after passing Master Assessment: Track 2 — LLM Engineering and Deployment (and, in parallel if desired, Track 3 — AI Agent Engineering).*
