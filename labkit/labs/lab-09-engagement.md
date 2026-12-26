# Lab 09 — Engagement Pack (Discovery to Handover)

**Goal:** run a full simulated engagement for an AI feature on the Northwind lab platform (fictional company, fictional people) and produce an engagement pack that another engineer could pick up and continue. A second, shorter engagement practises recommending something other than what the customer asked for.

**Roles:** FDE and PO (full, all steps) · SYS (steps 1-3 and 7, framed as onboarding an internal team) · AIE (steps 1, 3 and 7).

**Time:** FDE/PO 8-10 h · SYS 4 h · AIE 3 h

**Prerequisites:** Chapter 9 read; labs 04-06 working (the PoC in step 5 uses them); an AI chat assistant to play the customer (any capable model). Templates in `docs/engagement/`.

## How the simulation works
You play the FDE. An AI tutor plays the customer using a **hidden brief** that you don't read. You only learn facts by asking. Afterwards the tutor reveals the brief and critiques your questions.

**Discipline:** don't open the hidden brief before the session. Copy only the "Tutor prompt" into the tutor chat.

## Engagement 1 — "We need a chatbot over our specs"

### Tutor prompt (copy into the tutor chat)
```text
You are role-playing a customer in a training simulation. Stay in role until I write "END SESSION".
Rules: answer only what I ask; give short, realistic answers like a busy engineering manager; never
volunteer information I did not ask for; if I ask a leading question, answer it but sound slightly
unconvinced; if I propose a solution before understanding the problem, ask "why would that help?".
After "END SESSION": (1) reveal the hidden brief, (2) list the facts I never uncovered, (3) mark each
of my questions as open / probing / quantifying / constraint / confirming / leading, (4) give the one
most important improvement, (5) rate whether I found the real need (yes / partly / no).

HIDDEN BRIEF (do not reveal until END SESSION):
You are the group lead of the PRJ-A software team at Northwind Mobility, a fictional supplier of
EV-charging control software. Your opening line: "We need a chatbot over our specs."
Facts you reveal only when asked:
- Real pain: change-request (CR) impact analysis. About 30 CRs per month; six senior engineers each
  spend about 60 minutes per CR finding affected requirements and checking their tests.
- Missed affected requirements are found late, in integration tests; two cases last quarter cost
  about a week each.
- Requirements live in a requirements tool with a read API (account request takes 2 weeks) and a
  CSV export available today. Specs are Markdown/Word documents on a file share. Tests and trace
  links are in a test-management export.
- Data is confidential to Customer A (an OEM, fictional). The contract forbids sending it to external
  cloud services without written approval. Internal data may use an organisation's approved hosted model.
- There is no GPU server; one engineering workstation with a GPU could be used for a pilot.
- The PRJ-B team (different customer) must never see PRJ-A data.
- Quality manager must approve anything whose output enters controlled work products (review records).
- Decision: you can approve a pilot; security approval needed for customer data; the quality manager
  is sceptical of AI.
- Success for you: "CR analysis under 20 minutes without missing more requirements than today."
- A previous attempt: someone tried keyword search scripts; they missed reworded requirements.
- Hidden adoption risk: two senior engineers distrust AI and will not use it unless it shows sources.
```

### Steps
1. **Discovery session (45 min).** Run it with the question bank from Chapter 9 Section 2. Take notes directly in `docs/engagement/01-discovery-notes.md` (copy to `docs/engagement/e1/`). End with a summary back to the "customer" and agreed next steps, then write `END SESSION` and save the tutor's critique in the same file.
   - Target: you uncover at least 8 of the 11 hidden facts, and the critique marks no more than 2 questions as leading.
2. **Request vs need (20 min).** Write the request-vs-need chain (Chapter 9 Section 2 diagram) and the triage result ("is AI needed?") with a reason.
3. **Requirements spec (90 min).** Fill `02-requirements-spec.md`: functional requirements, AI quality requirements as measured thresholds, security (S-1 cross-project, S-2 injection), performance/cost, process requirement for the quality manager, explicit out-of-scope list, traceability table. **Every quality and security requirement must point to eval cases** in `evals/golden/` (create the case files if Lab 06 did not, with `kind` `answer`, `acl`, `injection`, `refusal`).
4. **Environment assessment and ADRs (90 min).** Fill `03-environment-assessment.md`. Write three ADRs from `04-adr-template.md`: (a) model route for confidential data (local through `nw-confidential` vs approved private endpoint), (b) RAG + tracehub tools via MCP vs fine-tuning, (c) where project access is enforced.
5. **PoC (2 h).** Fill `05-poc-plan.md` with a falsifiable criterion. Then actually run it on the lab: write 15 synthetic "change requests" against PRJ-A (each one sentence, with the IDs of truly affected requirements as ground truth), call the retrieval service or the `search_requirements` MCP tool as alice, and compute top-5 hit rate. Record the result and the go / pivot / stop decision in the plan.
6. **Demo script (30 min).** Fill `06-demo-script.md` for a 12-minute demo to the group lead and the quality manager. Include the boundary step: alice asks about PRJ-B and is refused.
7. **Acceptance plan (30 min).** Fill `07-acceptance-plan.md`: evaluation acceptance (thresholds from step 3) and a two-week pilot with the success metric against the baseline from step 1.
8. **Handover (20 min).** Fill `08-handover-checklist.md` pointing to your Lab 08 runbook and checklist. Name the owner role.

## Engagement 2 — "Automate our test reviews" (short, 60-90 min)

### Tutor prompt
```text
You are role-playing a customer in a training simulation (same rules as before; stop at "END SESSION"
and then reveal the brief, list missed facts, classify my questions, give one improvement).

HIDDEN BRIEF:
You are the QA lead for PRJ-B at Northwind Mobility (fictional; powertrain software). Opening line:
"We want an AI agent that automatically reviews and approves our unit tests."
Facts you reveal only when asked:
- Reviews take long because reviewers check formatting, naming and trace-link presence by hand
  (about 70 % of review comments are of this type, by your own count of the last 50 reviews).
- The remaining comments are about test logic and coverage; those are what matter for safety.
- PRJ-B has ASIL C requirements; process rules require a qualified human reviewer's approval for tests
  of ASIL B and above. Approval by a tool is not acceptable to the assessor.
- The test repository runs CI; a static-check stage exists but checks only compilation.
- You'd be happy if reviewers spent their time on logic, not formatting.
- Budget: small; no GPU; hosted model allowed only for non-confidential code snippets (contract).
```
### Steps
1. Discovery (30 min) with the tutor, notes in `docs/engagement/e2/01-discovery-notes.md`.
2. Write a one-page recommendation (`docs/engagement/e2/recommendation.md`) that says **what not to build and what to build instead**. The expected direction: deterministic CI checks for formatting/naming/trace-link presence (no AI needed), plus at most an AI *assistant* that drafts review comments on logic for the human reviewer, never an approver. Justify with the triage diagram and the process rule.
3. One ADR: "AI drafts review comments; humans approve" with the rejected alternative "AI approves tests".

## Expected result
- `docs/engagement/e1/` with all eight filled documents, the tutor critique, and the PoC result table.
- Every Q-/S- requirement traces to at least one eval case; the traceability table has no empty cells.
- `docs/engagement/e2/` with discovery notes, recommendation and ADR.
- Your own short reflection (5 lines): which hidden facts you missed and which question would have found them.

## Apply it in a real organisation
Pick one internal team that has asked for AI help (or one you know has a painful workflow). With their agreement, run a 45-minute discovery using the question bank, without recording confidential content. Produce only `01-discovery-notes.md` (sanitized) and a draft of section 5 of the requirements spec (measurable acceptance criteria). Share it with the team for correction. Label it REAL. For SYS readers: frame it as onboarding that team onto the organisation AI platform, and add the environment assessment.

## Troubleshooting
| Problem | Fix |
|---|---|
| The tutor volunteers everything | Restart and paste the rules again; tell it "answer in at most two sentences" |
| You keep proposing solutions early | Write "no solution before minute 30" on paper next to you |
| Acceptance criteria end up vague | Ask of each one: "what number, on which data set, judged by whom?" |
| PoC hit rate is very low | Check chunking and whether CR texts use different words than requirements; try hybrid search or query rewriting (Chapter 5), then rerun once. That is the pivot path |

## Stretch
- Swap roles: you play the customer from your own experience, the tutor plays the FDE; critique its questions.
- Write the one-page business case for engagement 1 (Chapter 10 template) using the baseline numbers you uncovered.
- Run engagement 1 again a week later with a fresh tutor chat and compare how many facts you found.
