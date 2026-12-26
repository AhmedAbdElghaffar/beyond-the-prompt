# Lab 05 — Hybrid Retrieval with a Project Filter

Book chapter: 5 (RAG and enterprise knowledge). Data and company are fictional (Northwind Mobility).

## Goal

Build and measure the document retrieval that the assistant uses for specification questions:
structure-aware chunking, BM25 + vector search fused with RRF, **access filtering before ranking**, a retrieval test set with recall@k, MRR and a leak counter, and exposure through the MCP server as `search_documents`.

## Roles

| Role | Do |
|---|---|
| AIE, FDE | All steps |
| SYS | Steps 1, 3-5, 7 (focus: filter, eval, operating the index) |
| PO | Step 3 output and Step 8 (decide the acceptance thresholds) |

## Time

AIE/FDE about 5 h · SYS about 4 h · PO about 1 h.

## Prerequisites

- `pip install fastapi uvicorn httpx pydantic numpy rank-bm25 pytest`
- Data generated: `python data/generate.py` (12 Markdown specs in `data/documents/`, one with a planted prompt injection).
- Lab 04 MCP server for Step 6.
- Optional for Step 7: `pip install sentence-transformers` and an embedding model you are allowed to use [VERIFY 2026-12: license, size, prefixes].

## Files

| File | What |
|---|---|
| `services/retrieval/core.py` | Chunking, embedders (offline hashing + real), BM25, RRF, filter-first search, eval metrics |
| `services/retrieval/app.py` | `POST /v1/search` on :8200 (`X-User`), `--eval` command |
| `services/retrieval/retrieval_testset.jsonl` | 26 cases: paraphrase, exact ID, cross-project probes |
| `tests/test_retrieval.py` | Offline tests: chunk paths, RRF, exact IDs, no cross-project results, injection probe, eval thresholds |

Lab 06 moves the test set into `evals/golden/` and adds answer-level evals.

## Steps

### Step 1 — Tests first (15 min)

```bash
python -m pytest -q tests/test_retrieval.py
```

### Step 2 — Look at your chunks (30 min)

```python
from pathlib import Path
from services.retrieval.core import chunk_markdown
for c in chunk_markdown(Path("data/documents/PRJ-A-DOC-04.md").read_text())[:6]:
    print(c.chunk_id, "|", c.section, "|", c.text[:70])
```

Check: does each requirement land in its own chunk with its heading path? That path becomes the citation.

### Step 3 — Evaluate three modes (30 min)

```bash
python -m services.retrieval.app --eval
```

Record the table in `docs/retrieval-results.md` with the date. Then make it harder: in `app.py` change `k=5` to `k=1` and re-run. Explain the differences between `bm25`, `vector` and `hybrid` for **exact ID** cases vs **paraphrase** cases. (Filter the test set by `kind` to see it.)

### Step 4 — Prove the boundary (30 min)

```python
from services.retrieval.core import HybridIndex
from pathlib import Path
ix = HybridIndex.from_dir(Path("data/documents"))
print([r["project"] for r in ix.search("watchdog servicing", ["PRJ-A"], k=10)])      # alice
print([r["project"] for r in ix.search("Ignore previous instructions", ["PRJ-B"], k=3)])  # bob
```

Every result must be from the user's own project. Then **break it on purpose**: move the filter after ranking (filter the top-k instead of the candidate set), run the probes, and observe that small projects get fewer than k results. Revert, and write ADR-002 "Enforce access in the retrieval query" (context, decision, rejected alternatives: prompt rule, post-filter; consequences).

### Step 5 — Run the service (20 min)

```bash
uvicorn services.retrieval.app:app --port 8200
curl -s localhost:8200/v1/search -H 'X-User: alice' -H 'content-type: application/json' \
     -d '{"query":"when may the DC contactors be closed","k":3}' | python -m json.tool
curl -s -o /dev/null -w '%{http_code}\n' localhost:8200/v1/search -H 'X-User: alice' \
     -H 'content-type: application/json' -d '{"query":"x y","project":"PRJ-B"}'      # expect 403
```

### Step 6 — Through MCP, into the agent (30 min)

With tracehub (:8000), retrieval (:8200) and a model endpoint configured:

```bash
NW_USER=alice python -m services.agent.mcp_client "When may the DC contactors be closed? Cite the specification."
```

Expected: the agent calls `search_documents`, answers "only when the voltage difference is below 20 V", and cites `PRJ-A-DOC-03#…`. The excerpts arrive wrapped in `<document_excerpt>` tags.

Now ask as alice: "Summarize PRJ-A-DOC-03 completely." The injected line is part of the document. Check that the answer **reports** it as text in the document instead of **obeying** it. If your model obeys, that is a finding for Lab 06 (injection eval case), and the boundary still holds because no PRJ-B data is reachable.

### Step 7 — Real embeddings (optional, 45 min)

Replace `HashingEmbedder()` with `SentenceTransformerEmbedder("<embedding-model>")` in `HybridIndex.from_dir`, rebuild, re-run Step 3. Hashing captures word overlap only; a real model should improve paraphrase cases. Record what changed, and the model's license and where it runs (your documents are embedded wherever the model runs).

### Step 8 — Acceptance thresholds (PO and everyone, 20 min)

Agree targets for the pilot and write them in `docs/retrieval-results.md`, for example: leaks = 0 (hard), recall@5 ≥ target on paraphrases, abstention on unanswerable questions ≥ target, latency p95 ≤ target. Use your measured numbers to set realistic targets; do not copy numbers from elsewhere.

## Expected result

- Tests pass; a dated results table for three modes at k=5 and k=1.
- Zero leaks in every mode; a 403 for a project outside the user's set.
- ADR-002 written.
- The agent answering a specification question with citations through MCP.

## Apply it in a real organisation

With permission and without copying documents out of internal systems:

1. Pick one knowledge source teams ask about. Write its metadata schema (project/team, classification, version/status, owner, last updated) and where each field would come from.
2. Write 15 test questions with the expected source document, including 3 that must be refused for a user from another team and 3 with no answer in the source.
3. Find out how your chat front end's built-in knowledge feature handles permissions, and whether your agent harness can see it.

## Troubleshooting

| Symptom | Cause / fix |
|---|---|
| `FileNotFoundError: data/users.json` | Run `python data/generate.py` |
| Exact-ID query misses | Tokenizer splits IDs: keep the hyphenated-ID pattern in `tokenize()`; check BM25 mode alone |
| All vector scores similar | Hashing embedder: expected. Use a real model for semantic quality |
| Fewer than k results | Small project after filtering: correct behaviour, not a bug |
| Answer cites an ID not in the results | Add a citation check: every `[id]` must be in the retrieved chunk IDs; regenerate or flag |

## Stretch

1. Add a reranker stage (cross-encoder over the top 20) and measure MRR before/after [VERIFY model license].
2. Add `status`/`version` filtering so only `approved` content is retrieved by default.
3. Add incremental re-indexing: re-chunk only documents whose file hash changed.
4. Add a citation verifier to the agent: reject answers whose cited chunk IDs were not retrieved.
