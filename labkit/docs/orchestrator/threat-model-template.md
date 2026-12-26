# Threat Model — Multi-Tenant Supervisor (STRIDE, template)

Assets: tenant content, shared collections, agent credentials, token signing keys, scoped tokens, outputs, audit log.
Trust boundary: everything model-driven (supervisor, specialist agents) is untrusted for access decisions; API gateway, policy engine, tool gateway and retrieval service are trusted code.

| # | Component | STRIDE category | Threat | Control | Test ID |
|---|---|---|---|---|---|
| T1 | Supervisor | Elevation of privilege | Prompt injection makes it request another tenant's agent | Tool gateway checks token tenant and scope against the deployment | IT-3 |
| T2 | API gateway | Spoofing | User selects a tenant they do not belong to | OIDC sign-in + policy engine decision in UI and API | IT-1 |
| T3 | Tool gateway | Tampering | Modified token claims | Signature check (asymmetric in production), constant-time compare | IT-4 |
| T4 | Retrieval service | Information disclosure | Agent queries another tenant's index | Index scope must be in the token; ABAC filter on metadata | IT-4 |
| T5 | | Repudiation | | | |
| T6 | | Denial of service | Delegation loop burns tokens | Delegation cap in the tool gateway, request timeout | |
| ... | | | | | |
