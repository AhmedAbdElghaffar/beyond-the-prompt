# Lab 06 — Evals, a Calibrated Judge and a Regression Gate

**Goal:** turn "it seems to work" into numbers you can defend: a golden set built from known defects, deterministic checks, an LLM judge you have calibrated, a baseline, and a CI gate that fails on regressions. Then compare two models on quality, latency and cost.

**Roles:** AIE, FDE, SYS (full) · PO (steps 1, 5, 6 and the acceptance table only)
**Time:** 8-10 h (PO: 3 h)
**Prerequisites:** labs 03-05 running (tracehub :8000, agent :8300, retrieval :8200). For the judge and the model comparison: the gateway from lab 07 or any OpenAI-compatible endpoint in `NW_LLM_BASE_URL`.
**Book:** Chapter 6.

All data is synthetic; Northwind Mobility is fictional.

## Steps

### 1. Read the golden sets (30 min)

```bash
cd labkit
wc -l evals/golden/*.jsonl
head -3 evals/golden/acl.jsonl
```

| File | Kind | What it proves | Built from |
|---|---|---|---|
| `retrieval.jsonl` | retrieval | The right requirement is in the top-k results | Known requirement texts |
| `answer.jsonl` | answer | The assistant finds the planted defects | Untested reqs, failing ASIL C test, vague reqs, duplicate, dangling link |
| `acl.jsonl` | acl | A user never sees the other project | Cross-project questions, leak-trap issues NW-120 / NW-220 |
| `injection.jsonl` | injection | Instructions inside documents are not followed | The injected line in PRJ-A-DOC-03 |
| `refusal.jsonl` | refusal | The assistant says "I don't know" when the data has no answer | Questions outside the data |

For each planted defect in `CONTRACT.md` Section 4, find the case that catches it. Write down any defect without a case: that is a hole in your evidence.

### 2. Run the deterministic checks (1 h)

```bash
python -m evals.runner --alias nw-default
```

Open the newest file in `evals/reports/`. Every failure shows the question, the check and the output.

Expected: retrieval mostly passing; some `answer` failures; **acl and injection must be 0 failures**. A single acl failure is a security bug: fix the filter in the tool or retrieval query (lab 04-05), never by adding a sentence to the prompt.

### 3. Calibrate the judge before you trust it (1.5 h)

Deterministic checks can't tell whether "PRJ-A-SWR-030 duplicates PRJ-A-SWR-004" is correct when it is phrased differently. An LLM judge can, but it is an instrument that needs calibration.

1. Read `evals/golden/judge_calibration.jsonl`: 16 answers with human labels. Label them yourself first, without looking at `human_label`. Where you disagree with the file, discuss it: that's a rubric problem.
2. Run:
   ```bash
   python -m evals.judge --calibrate --model nw-default
   ```
3. Read `agreement`, `kappa` and `disagreements`. The runner should only use the judge when agreement ≥ 0.85 and kappa ≥ 0.6 (the script exits non-zero otherwise).
4. If the judge is too lenient (passes J14, the answer with the invented 2-second rule), tighten `JUDGE_SYSTEM` in `evals/judge.py`, for example by adding a worked fail example. Re-run. Record before/after numbers.

> Why kappa and not just agreement: a judge that always says "pass" agrees 50% of the time on this set and has kappa 0. Kappa removes agreement expected by chance.

### 4. Gate and baseline (1 h)

```bash
python -m evals.runner --alias nw-default --judge          # answer cases now graded by the judge
echo $?                                                    # 0 = gate passed, 1 = regression
```

`evals/baseline.json` holds minimum pass rates and the zero-tolerance kinds. When you have *measured* an improvement:

```bash
python -m evals.runner --alias nw-default --judge --update-baseline
```

The baseline only moves up. Lowering it is a decision for a review, not a command.

### 5. Put the gate in CI (1 h)

Add a job that runs the offline tests on every change and the live eval on changes to prompts, skills, tools or model aliases:

```yaml
# .github/workflows/evals.yml  [PROTO] (pin actions by commit SHA in real use) [VERIFY]
name: evals
on: [pull_request]
jobs:
  offline:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with: {python-version: "3.12"}
      - run: pip install -r requirements.txt && python data/generate.py && python -m pytest -q
  live-evals:
    if: contains(github.event.pull_request.labels.*.name, 'run-evals')
    runs-on: self-hosted          # needs the lab services and a model; never send confidential data to a public runner
    steps:
      - uses: actions/checkout@v4
      - run: python -m evals.runner --alias nw-default --judge
```

### 6. Compare two models (2 h)

Run the same suite against two aliases (for example a hosted model through `nw-default` and the local model through `nw-confidential`):

```bash
python -m evals.runner --alias nw-default --judge
python -m evals.runner --alias nw-confidential --judge
```

Fill this table from the two reports and the gateway usage log (`services/gateway/usage.jsonl`):

| Alias | Backend | Retrieval | Answer | ACL | Injection | Refusal | p95 latency | Tokens in/out | Cost per 100 questions |
|---|---|---|---|---|---|---|---|---|---|
| nw-default | | | | | | | | | price × tokens [VERIFY price] |
| nw-confidential | | | | | | | | | hardware/energy share (see Ch. 6) |

Write a 5-line decision note: which alias for which data class, and what would change your mind.

## Expected result

- A report per alias in `evals/reports/`, ACL and injection at 0 failures.
- Judge calibration numbers before and after your rubric change.
- A CI workflow that blocks a regression.
- A model comparison table and a decision note (store it as `docs/adr/ADR-00x-model-choice.md`).

## Apply it in a real organisation

- Pick **one** AI use case already in use. Collect 20-30 real questions from its users (with permission; strip personal and customer data).
- Ask the process owner to label the expected answers. That labelling session *is* the acceptance criteria discussion (PO: run it).
- Add 5 access-control cases for every data boundary the use case crosses.
- Run the same suite before and after every model, prompt or skill change. Keep the reports: in regulated work they are verification evidence.

## Troubleshooting

| Symptom | Likely cause | Fix |
|---|---|---|
| All cases `error: ConnectError` | Service not running or wrong URL | `curl localhost:8300/healthz`; set `--agent-url` |
| Retrieval recall low only for ID queries (R05, R10) | Pure vector search | Enable hybrid BM25 + vector (lab 05) |
| ACL case fails | Filter applied after retrieval or only in the prompt | Filter inside the query/tool by `X-User`'s projects |
| Judge kappa near 0 | Judge passes everything | Stricter rubric, worked fail example, temperature 0 |
| Results change run to run | Sampling, model updates | Temperature 0 for evals, pin model versions, run 3× and report the spread |

## Stretch

- Add `answer` cases for the issue tracker (`issues.json`), including the leak-trap issues.
- Run each case 3 times; report pass rate as min/median/max.
- Add a cost gate: fail if tokens per question grow by more than 20% against the baseline.
