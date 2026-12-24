# Lab 11 — Design an Orchestrator with Project Isolation

> Book chapter 11 · **Roles:** SYS (core) · AIE (design + spike) · FDE (design steps 1-3) · PO (read the ADRs only)
> **Time:** design 4-5 h · optional spike 2-3 h · **Prerequisites:** Labs 04 (MCP), 05 (retrieval), 08 (security) recommended

## Goal

Produce the design artifacts a platform lead brings to a review before anything is built:

1. Three **ADRs** with alternatives and consequences.
2. A **threat model** for gateway, broker, orchestrator and hub.
3. An **isolation test specification** that can be automated.
4. Optional **spike**: run-token signing and broker checks in code, with offline tests.

The design is a proposal for Northwind Mobility (fictional). Nothing here is deployed to the lab platform by default.

## Steps

1. **Map the current state (30 min).** List the assistants you configured in Lab 07 (or imagine five: requirements and test assistants for PRJ-A, a test assistant for PRJ-B, a delivery assistant, a general assistant on a local model). For each: role, project, model, data mounts, key. Mark what is generic method and what is customer-specific knowledge.
2. **ADRs (90 min).** Use `docs/orchestrator/adr-template.md`. Write:
   - **ADR-1 Isolation level per project type** (logical vs dedicated; selection rule; consequences for onboarding effort).
   - **ADR-2 Access decided by deterministic code** (signed run token verified by broker and hub; rejected alternative: project instructions in the prompt).
   - **ADR-3 Knowledge hub files first** (L0/L1/L2/candidates; triggers for a hub service; promotion with two approvals).
   Each ADR needs at least one rejected alternative with a reason.
3. **Threat model (60 min).** Complete `docs/orchestrator/threat-model-template.md` with at least one threat per STRIDE category. Link each control to a test ID.
4. **Isolation tests (45 min).** Complete `docs/orchestrator/isolation-tests-spec.md`. For each test: precondition, action, expected refusal, automated or manual.
5. **Sequence diagram (30 min).** Draw the request flow for "CR NW-114 changes the CAN timeout; find affected requirements and draft updated tests" in Mermaid, including the broker checks.
6. **Spike (optional, 2-3 h).** Read `services/orchestrator_spike/run_token.py` and `broker.py`. Then:
   ```bash
   python -m pytest tests/test_orchestrator_spike.py -q
   ```
   Extend it:
   - Add an audience claim so a token issued for the broker is refused by the hub.
   - Add key rotation: tokens carry a key id; the verifier accepts the current and previous key.
   - Wrap `Broker.call_agent` as an MCP tool in a copy of `services/mcp_server/` (stdio transport) and call it from the Lab 04 agent with a valid and a forged token.
7. **Spike questions (30 min).** For your lab harness, write how you would answer spikes S1-S8 from chapter 11 (what to try, what result means pass). Run S4 or S6 if you have time **[VERIFY against your harness version]**.

## Expected result

- `docs/orchestrator/` contains ADR-1..3, a filled threat model and an isolation test spec with 7+ tests.
- A Mermaid sequence diagram of the delegated request with the token checks.
- (Spike) `pytest tests/test_orchestrator_spike.py` passes, including your new tests for audience and key rotation.

## Apply at your company

- Inventory your AI platform's assistants and projects (names stay internal). Mark which need dedicated isolation according to customer contracts.
- Write which isolation tests from the spec you could run today and run one with your platform admin's permission.
- Turn ADR-2 into a short proposal for your platform team. Label it REAL in your own notes once it is reviewed.

## Troubleshooting

| Problem | Fix |
|---|---|
| ADRs read like feature lists | Each ADR is one decision: context → decision → rejected alternatives → consequences |
| Threat model only lists prompt injection | Walk each component through all six STRIDE letters |
| Tests say "should be secure" | Every test needs an action and an observable expected refusal |
| Spike import errors | Run pytest from the `labkit/` folder so `services` is importable |

## Stretch

- Measure delegation overhead: run the same question directly against one agent and via an orchestrator profile; compare tokens and latency (spike S7).
- Design the promotion workflow as a pull-request template: provenance fields, the two approvals, checks for customer names.
- Write the onboarding checklist for a new dedicated project as a script outline (`onboarding/new-project.sh` steps, no secrets).
