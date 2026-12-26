# AI Security and Governance Checklist

> System: <name> · Reviewer(s): <names/roles> · Date: <date> · Version/tag: <tag>
> Mark each item **yes / no / n.a.**, add evidence (file, report, screenshot) and, for every "no", an owner and a date.
> An honest "no" with an owner is better than a "yes" nobody can prove. Source: Book Chapter 8 Section 13.

| # | Item | Status | Evidence | Owner / due (if no) |
|---|---|---|---|---|
| **A** | **Architecture and tenancy** | | | |
| A1 | Data flow diagram: which data goes to which model (hosted/local), tools and stores | | | |
| A2 | Data classes mapped to allowed model routes (e.g. confidential → local only) | | | |
| A3 | Tenant isolation level chosen and documented per project | | | |
| A4 | Every data path enforces tenancy: API, retrieval, MCP, uploads, downloads, memory, skills | | | |
| **B** | **Identity and access** | | | |
| B1 | SSO via OIDC; no shared accounts; separate admin accounts | | | |
| B2 | User identity reaches tools and data services (trusted internal header or signed token) | | | |
| B3 | Model/agent visibility restricted by group | | | |
| B4 | Tested with real non-admin accounts per tenant | | | |
| **C** | **Agent and tool safety** | | | |
| C1 | Minimal tool list per agent; write tools require confirmation | | | |
| C2 | Tool arguments validated in code (schemas, allow-lists, path checks) | | | |
| C3 | Sandbox: no secrets, no host home, no Docker socket, no harness config/skills unless needed | | | |
| C4 | Sandbox network default-deny or allow-listed | | | |
| C5 | Step, time, token and cost budgets per run | | | |
| C6 | Untrusted content marked; high-risk flows use reader/actor split or drop a trifecta leg | | | |
| **D** | **Output and exfiltration** | | | |
| D1 | External images/links in answers not auto-rendered (or allow-listed domains only) | | | |
| D2 | Download route serves only output folders; unguessable paths; expiry; attachment header | | | |
| D3 | Agents cannot write to shared/public locations without review | | | |
| **E** | **Memory, skills, reference data** | | | |
| E1 | Memory setting decided per agent and enforced | | | |
| E2 | User skill creation/editing decided per agent; user-made skills versioned and reviewed | | | |
| E3 | Reference data read-only for the agent at file-system level | | | |
| E4 | New agents built from a clean template; no personal tokens or copied memory in their configuration | | | |
| **F** | **Secrets and supply chain** | | | |
| F1 | No secrets in Git, images, prompts or chat; secret files 600; one key per consumer | | | |
| F2 | Rotation procedure written and tested; exposed keys rotated; old backups with old keys removed | | | |
| F3 | Images and CI actions pinned; dependency audit and secret scan in CI | | | |
| **G** | **Operations** | | | |
| G1 | Logs, metrics, traces, audit trail in place; prompt/answer logging policy decided | | | |
| G2 | Alerts on errors, latency, cost, quota | | | |
| G3 | Backups of DB, index, harness state, front-end DB; restore tested (date) | | | |
| G4 | Scheduled jobs (backup, retention, key rotation) read targets from the tenant registry; tested on fake data | | | |
| G5 | Runbook current; rollback tested including config, prompts, aliases | | | |
| **H** | **Evaluation and governance** | | | |
| H1 | Eval suite includes cross-tenant leak, injection, exfiltration, refusal cases | | | |
| H2 | Eval results recorded per release (model, prompt, index version) | | | |
| H3 | Use case registered with risk tier, owner, approval | | | |
| H4 | AI policy published; users informed of limits; human review defined for high-tier outputs | | | |
| H5 | Regulatory check done (EU AI Act category, data protection) [VERIFY with legal] | | | |
| **R** | **Regulated engineering (if outputs enter controlled work products)** | | | |
| R1 | AI outputs carry model/prompt version, sources and reviewer record | | | |
| R2 | Human review is an explicit, logged process step | | | |
| R3 | Tool confidence argument documented with the safety/quality manager | | | |
| R4 | Prompts, skills, aliases, reference data under configuration management | | | |
| R5 | Customer contract restrictions (tools, cloud, data location) checked per project | | | |

**Release decision:** go / go with conditions (list) / no-go — decided by <role>, <date>.
