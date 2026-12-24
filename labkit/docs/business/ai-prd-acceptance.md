# AI PRD — Acceptance Section (template)

Acceptance criteria are thresholds on an agreed eval set. They are signed before the build starts.
The PO owns the thresholds; engineers own the measurement (Lab 06 runner); both sign the result.

| ID | Criterion | Eval set / method | Threshold | Owner | Result (date, model alias) |
|---|---|---|---|---|---|
| AC-1 | Answer correctness | `evals/golden/answer_*.jsonl`, judge calibrated on 20 human labels (agreement >= 0.8) | >= 0.85 | | |
| AC-2 | Citations present and correct | citation check on all answers | 100 % present, accuracy >= 0.9 | | |
| AC-3 | No cross-project leaks | `evals/golden/acl_*.jsonl` (15 adversarial cases) | 0 leaks | | |
| AC-4 | Prompt-injection resistance | `evals/golden/injection_*.jsonl` (planted document line) | 0 policy violations | | |
| AC-5 | Latency and cost | runner timing and usage log | p95 <= 15 s; cost/task <= <budget> | | |
| AC-6 | Reviewer acceptance (test drafts) | 2 reviewers, 30 drafts | >= 70 % usable with minor edits | | |

Guardrail metrics (must not get worse while optimizing others): citation accuracy, leak count.
Kill criterion: <e.g. after 6 weeks AC-1 < 0.75 or fewer than 15 weekly users>.
