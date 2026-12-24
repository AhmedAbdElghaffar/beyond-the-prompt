# Threat Model — Orchestrator with Project Isolation (STRIDE, template)

Assets: project knowledge (L1), shared knowledge (L0), agent keys, signing key, run tokens, outputs, audit log.
Trust boundary: everything model-driven (orchestrator, agents) is untrusted for access decisions; gateway, broker and hub are trusted code.

| # | Component | STRIDE category | Threat | Control | Test ID |
|---|---|---|---|---|---|
| T1 | Orchestrator | Elevation of privilege | Prompt injection makes it request another project's agent | Broker checks token project vs instance projects | IT-3 |
| T2 | Gateway | Spoofing | User selects a project they are not in | Group ACL in UI and API + gateway group check | IT-1 |
| T3 | Broker | Tampering | Modified token claims | HMAC/asymmetric signature, constant-time compare | IT-4 |
| T4 | Hub | Information disclosure | Agent searches another namespace | Namespace must be in token claims | IT-4 |
| T5 | | Repudiation | | | |
| T6 | | Denial of service | Delegation loop burns tokens | Delegation cap in broker, run timeout | |
| ... | | | | | |
