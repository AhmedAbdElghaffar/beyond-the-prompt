# Lab 10 — Use-Case Portfolio, Business Case, Policy and Roadmap

> Book chapter 10 · **Roles:** PO (core) · SYS (core) · FDE (steps 1, 2, 4) · AIE (optional: step 4)
> **Time:** PO 8-10 h · SYS 6-8 h · FDE 4 h · **Prerequisites:** Lab 06 (eval runner) helps for step 4; no code needed otherwise

## Goal

Make the leadership decisions for Northwind Mobility's (fictional) AI program and write them down so that a steering group could approve them:

1. A scored **use-case portfolio** with decisions and kill criteria.
2. A one-page **business case** for the top use case, with a sensitivity table and an honest hosted / private / hybrid comparison.
3. **AI policy v0** with risk tiers.
4. **Acceptance criteria** as eval thresholds that the Lab 06 runner can check.
5. A **90-day roadmap** with exit criteria.

Everything is labelled **SIMULATED**. Templates: `docs/business/`.

## Steps

1. **Intake (60 min).** Write one intake card (`docs/business/use-case-intake-card.md`) for each of the six ideas in `docs/business/use-case-scoring.csv`. Invent plausible workflows from the dataset: e.g. for requirement Q&A, count how many requirements and documents an engineer must open to answer "which requirements does NW-114 affect?" using only `data/`.
2. **Score (45 min).** Re-score the six use cases yourself before looking at the provided scores. Write who would score each dimension in a real company. Compute `V × F × (6 − R)`. Where your result differs from the CSV by more than 15 points, write one sentence why. Pick one quick win and one strategic item; write a kill criterion for each.
3. **Business case (2-3 h).** Fill `docs/business/business-case-one-pager.md` for the top use case:
   - Value with low / expected / high assumptions.
   - Hosted cost: measure tokens per task from your Lab 04-06 runs (gateway `usage.jsonl` or eval reports). If you have no runs, assume 12,000 input and 1,000 output tokens per task and say so.
   - Private cost: use the placeholder structure from chapter 10 and Track 9 Section 7; label every number as a placeholder.
   - Compute the break-even tokens per year.
   - Sensitivity table: three assumptions, does the decision flip?
   - State the deciding non-cost factor (Northwind's contracts forbid external processing of confidential specs).
4. **Acceptance (60 min).** Fill `docs/business/ai-prd-acceptance.md`. Each criterion must point to an eval file and a metric the Lab 06 runner produces. If you did Lab 06: run it once and record the result with date and model alias.
5. **Policy (60 min).** Complete `docs/business/ai-policy-outline.md`: data rules per classification, review rules per risk tier, roles. Assign a risk tier to each use case in the CSV.
6. **Roadmap (45 min).** Fill `docs/business/roadmap-90-days.md` with owners and exit criteria. Add the steering group dates.
7. **Pitch (30 min).** Write a 5-sentence summary for an executive: problem, top two use cases, cost range, key risk and control, decision requested.

## Expected result

- `docs/business/` contains a filled portfolio CSV (your scores), six intake cards (or one file with six cards), a business case with sensitivity table and break-even, a policy outline, an acceptance table linked to eval files, and a roadmap.
- The business case states which numbers are placeholders and what the pilot will measure.
- The executive summary fits on a phone screen.

## Apply it in a real organisation

- Collect three real ideas from colleagues (10-minute conversations). Fill intake cards **without** confidential numbers or customer names leaving the organisation.
- Score them with the people who own data and risk, not alone.
- Write the business case for the top one using your organization's real cost structure (internal rates), stored inside the organisation.
- Ask your manager to review the portfolio. This is a real deliverable: label it REAL in your own notes.

## Troubleshooting

| Problem | Fix |
|---|---|
| Every use case scores high | Your risk scores are too optimistic; ask "who is accountable if this is wrong?" |
| Value is dominated by one huge assumption | Show it as a range and mark it "to measure in pilot" |
| Hosted cost looks negligible | Check tokens per *task* including agent steps and retries; add platform and people cost |
| Policy becomes 10 pages | Cut to two pages; move details into platform configuration and runbooks |

## Stretch

- Add a fourth layer to the business case: cost of errors (rework time × error rate after review).
- Model a hybrid router: share of requests that must stay local vs hosted, and the blended cost.
- Write the operating model RACI (Track 13 Section 10.2) for Northwind and name the platform admin's duties.
