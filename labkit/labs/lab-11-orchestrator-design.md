# Lab 11 — Design a Multi-Tenant Supervisor Architecture

> Book chapter 11 · **Roles:** SYS (core) · AIE (design + spike) · FDE (design steps 1-3) · PO (read the ADRs only)
> **Time:** design 4-5 h · optional spike 2-3 h · **Prerequisites:** Labs 04 (MCP), 05 (retrieval), 08 (security) recommended

## Goal

Produce the design artifacts a platform lead brings to an architecture review before anything is built:

1. Three **ADRs** with alternatives and consequences.
2. A **threat model** for API gateway, policy engine, tool gateway, supervisor and retrieval service.
3. An **isolation test specification** that can be automated.
4. Optional **spike**: scoped-token issuance, narrowing and tool-gateway checks in code, with offline tests.

The design is a proposal for Northwind Mobility (fictional). Nothing here is deployed to the lab platform by default.

## Steps

1. **Map the current state (30 min).** List the assistants you configured in Lab 07 (or imagine five: coding and research assistants for PRJ-A, a coding assistant for PRJ-B, a reporting assistant, a general assistant on a local model). For each: purpose, tenant, model, data mounts, key, highest data classification. Mark what is generic method (agent definition or shared collection) and what is tenant content.
2. **ADRs (90 min).** Use `docs/orchestrator/adr-template.md`. Write:
   - **ADR-1 Tenancy model by data classification** (pool, bridge, silo; selection rule; who may raise it; consequences for onboarding effort).
   - **ADR-2 Authorization at enforcement points with scoped tokens** (OIDC sign-in, policy engine, token exchange to a short-lived tenant/user/scope token, narrowed per agent call, verified by the tool gateway and the retrieval service; rejected alternative: tenant instructions in the prompt).
   - **ADR-3 Files-first retrieval with content governance** (shared collections and per-tenant storage first; triggers for a retrieval service; draft → sanitize → owner review → publish with provenance).
   Each ADR needs at least one rejected alternative with a reason.
3. **Threat model (60 min).** Complete `docs/orchestrator/threat-model-template.md` with at least one threat per STRIDE category. Link each control to a test ID.
4. **Isolation tests (45 min).** Complete `docs/orchestrator/isolation-tests-spec.md`. For each test: precondition, action, expected denial, automated or manual.
5. **Sequence diagram (30 min).** Draw the request flow for "CR NW-114 changes the CAN timeout; find affected requirements and draft updated tests" in Mermaid, including the policy decision, the token exchange and the tool-gateway checks.
6. **Spike (optional, 2-3 h).** Read `services/tenant_isolation/scoped_token.py` and `tool_gateway.py` (classes `ToolGateway`, `AgentDeployment`, `RetrievalGuard`). Then:
   ```bash
   python -m pytest tests/test_tenant_isolation.py -q
   ```
   Extend it:
   - Add key rotation: tokens carry a key id (`kid`); the verifier accepts the current and the previous key.
   - Add a `bridge` deployment and a test that its per-tenant storage path comes from the verified tenant, never from the task.
   - Wrap `ToolGateway.invoke` as an MCP tool in a copy of `services/mcp_server/` (stdio transport) and call it from the Lab 04 agent with a valid, an expired and a forged token.
7. **Assumptions to validate (30 min).** For your lab harness, write how you would check each assumption in chapter 11 section 10 (what to try, what result means pass, fallback if it fails). Check two of them if you have time **[VERIFY against your harness version]**.

## Expected result

- `docs/orchestrator/` contains ADR-1..3, a filled threat model and an isolation test spec with 7+ tests.
- A Mermaid sequence diagram of the delegated request with the token checks.
- (Spike) `pytest tests/test_tenant_isolation.py` passes, including your new tests for key rotation and the bridge deployment.

## Apply it in a real organisation

- Inventory the organisation's AI assistants and the projects they serve (names stay internal). Classify each project's data and pick the minimum tenancy model.
- Write which isolation tests from the spec you could run today and run one with your platform admin's permission.
- Turn ADR-2 into a short proposal for the platform team. Label it REAL in your own notes once it is reviewed.

## Troubleshooting

| Problem | Fix |
|---|---|
| ADRs read like feature lists | Each ADR is one decision: context → decision → rejected alternatives → consequences |
| Threat model only lists prompt injection | Walk each component through all six STRIDE letters |
| Tests say "should be secure" | Every test needs an action and an observable expected denial |
| Spike import errors | Run pytest from the `labkit/` folder so `services` is importable |

## Stretch

- Measure delegation overhead: run the same question directly against one agent and via a supervisor; compare tokens and latency.
- Design the content-publishing workflow as a pull-request template: provenance fields, sanitizing checklist, collection-owner approval, checks for tenant names.
- Write the onboarding checklist for a new silo tenant as a script outline (`onboarding/new-tenant.sh` steps, no secrets).
