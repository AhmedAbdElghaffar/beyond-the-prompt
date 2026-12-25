# Northwind Mobility AI Lab Kit

Hands-on companion to the book *Beyond the Prompt — Engineering, Running and Leading AI in Real Organizations: Building Systems People Can Trust*. You play the **AI platform engineer** of **Northwind Mobility**, a fictional supplier of embedded EV-charging and powertrain software with two confidential customer projects. Lab by lab you build and run the company's AI platform and its first AI capabilities.

All company names, people and data here are fictional and synthetic. Interfaces, ports and data schema: [CONTRACT.md](CONTRACT.md).

## Labs

| Lab | Book chapter | What you build or do | Roles |
|---|---|---|---|
| [00 Setup](labs/lab-00-setup.md) | 0 | Tools, data generation, planted defects | all |
| [02 LLM behaviour](labs/lab-02-llm-behaviour.md) | 2 | Token cost, nondeterminism, GPU memory sizing | all (PO: run only) |
| [03 tracehub API](labs/lab-03-tracehub-api.md) | 3 | Traceability API with per-user project access | AIE, FDE (SYS: run) |
| [04 Agent and MCP](labs/lab-04-agent-and-mcp.md) | 4 | Own agent loop; northwind-mcp server | AIE, SYS, FDE |
| [05 RAG](labs/lab-05-rag.md) | 5 | Permission-aware hybrid retrieval with citations | AIE, SYS, FDE |
| [06 Evals](labs/lab-06-evals.md) | 6 | Golden sets, calibrated judge, regression gate | AIE, SYS, FDE (PO: acceptance part) |
| [07 Platform](labs/lab-07-platform.md) | 7 | Open WebUI, Hermes agent instances, gateway, local model | SYS (AIE, FDE: run) |
| [08 Production and security](labs/lab-08-production-security.md) | 8 | TLS proxy, identity, secrets, backups, runbook, attack tests | SYS, FDE (AIE: attack tests) |
| [09 Engagement](labs/lab-09-engagement.md) | 9 | Simulated delivery engagement pack | FDE, PO (SYS: internal-customer variant) |
| [10 Portfolio and business case](labs/lab-10-portfolio-and-business-case.md) | 10 | Use-case scoring, business case, AI policy, 90-day roadmap | PO, SYS |
| [11 Multi-tenant supervisor design](labs/lab-11-orchestrator-design.md) | 11 | ADRs, threat model, scoped-token spike | SYS (AIE, FDE: design part) |

Every lab file has: Goal · Roles · Time · Prerequisites · Steps · Expected result · **Apply it in a real organisation** · Troubleshooting · Stretch.

## Quick start

```bash
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python data/generate.py                                 # synthetic data, seed 7
python -m pytest                                        # all reference-solution tests run offline
```

Then follow [lab 00](labs/lab-00-setup.md).

## Folder layout

```
labs/       instructions, one file per lab
data/       generate.py (+ generated files, not committed)
services/   reference solutions: tracehub, agent, mcp_server, retrieval, gateway, common
evals/      golden sets, runner, judge prompts, reports
deploy/     compose.yaml, proxy, env.example, hermes/ examples
docs/       templates filled in labs 08-11
tests/      pytest for the reference solutions
tools/      small calculators used in lab 02
```

## Rules

- Try each lab before opening the reference solution.
- Never put real internal data, keys or hostnames into this kit. Secrets go in `.env` (git-ignored); `deploy/env.example` lists them.
- Set a monthly spending limit on any hosted model account before lab 02.
- Label your work honestly: this kit is **SIMULATED**; "apply it in a real organisation" work may be **REAL** (with permission).
