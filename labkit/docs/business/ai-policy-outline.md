# AI Policy v0 — Northwind Mobility (fictional) — outline to complete

1. **Purpose and scope** — which tools, people and data this covers.
2. **Approved tools** — list; how to request a new tool (owner, review time).
3. **Data rules** — per classification:
   | Classification | Hosted services | Private platform (local models) | Notes |
   |---|---|---|---|
   | Public | allowed | allowed | |
   | Internal | approved services only | allowed | |
   | Confidential (customer program data) | not allowed unless contract permits [VERIFY per contract] | allowed, per-project access only | |
   | Secrets (keys, passwords) | never | never | |
4. **Human accountability** — the person who uses an AI output is responsible for it.
5. **Review rules per risk tier** — T1 awareness; T2 human review + eval before launch; T3 risk assessment, documented acceptance, audit; T4 prohibited.
6. **Prohibited uses** — e.g. evaluating employees by AI without human judgment; uploading secrets; uses prohibited by law.
7. **Transparency** — label AI-assisted work products where the process or customer requires it; record tool, model alias, date, reviewer.
8. **Security** — prompt-injection awareness, report wrong or harmful outputs, no secrets in prompts.
9. **Records** — what is logged, retention, who may access logs.
10. **Roles** — policy owner, AI product owner, platform admin, approvers, champions.
11. **Review cycle** — yearly, after major incidents, or after regulation changes [VERIFY current EU AI Act obligations].
