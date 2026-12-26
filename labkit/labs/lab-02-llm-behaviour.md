# Lab 02 — LLM Behaviour: Tokens, Cost, Sampling and GPU Memory

> Book chapter 2 · **Roles:** AIE, SYS, FDE (full) · PO (Parts A and B only)
> **Time:** 3-4 h (PO: 1.5 h) · **Prerequisites:** Lab 00 (Python venv, data generated)

## Goal

Turn three abstract ideas into numbers you can defend in a meeting:

1. **Tokens drive cost and limits** → estimate the monthly cost of a real workload.
2. **Outputs are sampled, not looked up** → see how temperature and top-p change answers, and why "same prompt, same answer" is not guaranteed.
3. **Serving a model is a memory problem** → size the GPU for an open-weight model at two quantization levels.

All data is the fictional Northwind Mobility dataset.

## Files

| File | What it is |
|---|---|
| `tools/tokcost.py` | Token counter (exact if `tiktoken` is installed, heuristic otherwise) + workload cost model |
| `tools/sampling.py` | Offline sampling simulator + optional online repeatability test |
| `tools/vram.py` | VRAM sizing: weights + KV cache + overhead, max concurrency, decode ceiling |
| `tests/test_lab02_tools.py` | Offline tests for all three |

Run the tests first: `python -m pytest tests/test_lab02_tools.py -q` (from `labkit/`).

## Part A — Tokens and cost (all roles, 60 min)

1. Count tokens of the specs:
   ```bash
   python -m tools.tokcost estimate data/documents/*.md
   ```
   Note the method shown. The heuristic assumes 4 characters per token. If you can install `tiktoken`, run it again and compare; then paste a requirement ID list (`PRJ-A-SWR-001, PRJ-A-SWR-002, ...`) and a hex dump into a file and count those too. IDs, code and hex usually cost **more** tokens per character than prose. [VERIFY] with your model's own tokenizer: each model family tokenizes differently.

2. Model the Northwind assistant workload. Assumptions (write them down; they are the real deliverable):
   - 40 engineers × 10 questions/day = 400 requests/day, 22 working days.
   - Input per request: system prompt 1,500 + retrieved context 4,000 + history 500 = **6,000 tokens**.
   - Output per request: **500 tokens**.
   - Prices: take the current list price of one hosted model you could use. [VERIFY yyyy-mm] Write the date next to it.
   ```bash
   python -m tools.tokcost cost --requests 400 --in-tokens 6000 --out-tokens 500 \
       --price-in <price-in-per-1M> --price-out <price-out-per-1M>
   ```
3. Add prompt caching: assume the system prompt and stable context (about 60 % of input) are cached and cached input costs 10 % of normal input. [VERIFY] your provider's caching model and price.
   ```bash
   python -m tools.tokcost cost ... --cache-hit 0.6 --cache-factor 0.1
   ```
4. Answer in `docs/lab02-notes.md`:
   - Which part dominates cost: input or output? What does that mean for retrieval size (how many chunks you stuff into context)?
   - What happens to the monthly cost if retrieved context doubles to 8,000 tokens?
   - What happens if the team uses a model with 5x lower prices but needs 2 attempts per question on average?

**Expected result:** a one-paragraph cost estimate with explicit assumptions, a sensitivity line ("context size is the main cost driver"), and a dated price source.

## Part B — Sampling and nondeterminism (all roles, 45 min)

1. Offline: `python -m tools.sampling offline`. It samples the next word after "The software ..." from made-up scores for `shall, must, should, may, will` at temperatures 0, 0.3, 1.0, 1.5 and top-p 1.0 / 0.9. Observe:
   - T = 0 → always `shall` (greedy).
   - Higher T → flatter distribution, rare words appear.
   - top-p 0.9 cuts the long tail (`will` disappears).
2. Online (needs a model endpoint; skip if you have none yet, do it after Lab 07). Set `NW_LLM_BASE_URL`, `NW_LLM_API_KEY`, `NW_LLM_MODEL` for any OpenAI-compatible endpoint, then:
   ```bash
   python -m tools.sampling online --n 10 --temperature 0
   python -m tools.sampling online --n 10 --temperature 1
   ```
   Count distinct answers. Even at temperature 0 you may get more than one: batching, floating-point order and server changes can alter results, and some hosted models ignore or restrict sampling parameters. [VERIFY] your provider's documentation.
3. Write down what this means for **evidence**: if an assistant's output becomes part of a review record, what do you store so that the result can be explained later? (Expected: model id and version, prompt/template version, retrieved sources, parameters, timestamp, the output itself. Not "we can regenerate it".)

## Part C — GPU memory sizing (AIE, SYS, FDE; 60 min)

Northwind's IT asks: "Can we run an 8B-parameter open-weight model on one 24 GB GPU for 40 engineers, with 8k context?"

1. Get the shape of a real model of that size from its `config.json` on its model card (`num_hidden_layers`, `num_key_value_heads`, `head_dim` or `hidden_size / num_attention_heads`). The test values below are a typical shape, not a specific model. [VERIFY]
2. Run:
   ```bash
   python -m tools.vram --params-b 8 --layers 32 --kv-heads 8 --head-dim 128 \
       --context 8192 --concurrent 8 --quant fp16 --gpu-gib 24 --bandwidth-gbs <your-gpu-GB/s>
   python -m tools.vram ... --quant q4
   ```
3. Fill the table in your notes:

   | Quant | Weights | KV cache (8 seqs) | Total | Fits 24 GB? | Max concurrent at 8k |
   |---|---|---|---|---|---|
   | fp16 | | | | | |
   | q4 | | | | | |

4. Concurrency check: 40 engineers do not all type at once. If at peak 10 % are generating, how many concurrent sequences do you need? Does the q4 configuration cover it? What if users paste long specs and context goes to 32k?
5. Decode ceiling: the tool prints an upper bound for one stream (bandwidth ÷ weight bytes). Real throughput is lower for one user and higher in aggregate with batching. Write one sentence on why.

**Expected result:** a sizing note: "fp16 does not fit with 8 concurrent 8k sequences; q4 fits with headroom for about N sequences; long contexts are the risk; quantization costs some quality, to be measured in Lab 06."

## Apply it in a real organisation

- **Cost:** pull one week of real usage from your chat front end or gateway (token counts per request, if logged) and replace the assumptions in Part A with measured averages. Share only aggregates.
- **Evidence:** check what your current AI tools store per answer. Could you reconstruct which model and which sources produced an answer last month? Write the gap down.
- **Sizing:** if your organisation considers private models, run Part C for the candidate model and your real GPU, and compare with what the vendor or team claims.

Do not paste confidential documents into a hosted tokenizer website to count tokens; count locally.

## Troubleshooting

| Symptom | Cause / fix |
|---|---|
| `heuristic` shown although tiktoken installed | The encoding file could not be downloaded (offline). The heuristic is fine for this lab. |
| Online sampling: 401/404 | Check `NW_LLM_BASE_URL` ends with `/v1` and the model id exists (`GET /v1/models`). |
| `temperature` rejected | Some hosted models restrict sampling parameters. Remove it and note the behaviour. [VERIFY] |
| VRAM numbers differ from what the inference engine reports | Engines pre-allocate KV cache to a utilization target and add their own overhead. The calculator is a planning estimate. |

## Stretch

- Add a `--output-share` sensitivity table to `tokcost.py` (cost vs output length 100-2,000 tokens).
- Extend `vram.py` with an fp8 KV cache option (`--kv-bytes 1`) and see how concurrency changes.
- Plot distinct-answer counts vs temperature from the online test.
