# Runbook — <platform or service name>

> Owner: <name/role> · Last reviewed: <date> · Applies to version/tag: <tag>
> Fictional example values are for the Northwind lab platform. Replace them for a real system.

## 1. Overview
- Purpose (one paragraph): who uses it, for what.
- Architecture diagram (link) and component table:

| Component | Runs as / where | Port (internal) | Owner | Depends on |
|---|---|---|---|---|
| Reverse proxy (Caddy) | container `caddy` | 443 | platform admin | identity, open-webui |
| Chat front end | container `open-webui` | 8080 | platform admin | gateway, agent harness |
| Model gateway | container `gateway` | 4000 | platform admin | hosted API, ollama |
| Agent harness | host service | 8642 | platform admin | gateway, MCP |
| MCP server | container `mcp` | 8100 | platform admin | tracehub, retrieval |
| tracehub API | container `tracehub` | 8000 | dev team | database |
| Retrieval service | container `retrieval` | 8200 | dev team | index |

## 2. Start / stop / status
```bash
docker compose -f deploy/compose.yaml -f deploy/compose.prod.yaml up -d      # start
docker compose -f deploy/compose.yaml -f deploy/compose.prod.yaml ps         # status
docker compose -f deploy/compose.yaml -f deploy/compose.prod.yaml logs -f <service>
```
Health checks and expected output:

| Check | Command | Expected |
|---|---|---|
| Proxy + TLS | `curl -sI https://<site>` | `HTTP/2 200` (or 302 to login) |
| tracehub | `docker compose exec tracehub curl -s localhost:8000/healthz` | `{"ok":true}` |
| Harness | `<harness status command>` | running, profiles listed |

Start order if starting by hand: database/index → tracehub, retrieval → MCP → gateway → harness → front end → proxy.

## 3. Deploy and rollback
- Deploy: `<script or commands>`; smoke test: `<commands>`; eval gate passed: link to report.
- Rollback: redeploy previous image tag **and** previous config (aliases, prompts/persona files, skills).
- Change log: date, change, who, ticket.

## 4. Common alerts (symptom → check → fix)

| Symptom | Check | Fix |
|---|---|---|
| Answers arrive all at once / cut off | Proxy buffering, read timeout | `flush_interval -1`, raise read timeout |
| 401 from the gateway | Key in front-end connection vs `keys:` in aliases | Correct key, restart front end connection |
| Download links 404 although files exist | `docker exec <files> ls <mount>` vs host folder | Recreate missing mount point, restart file server, add to cleanup exclusions |
| Local model slow / timeouts | GPU/CPU load, queue depth, model size | Smaller model or quantization, limit concurrency, route to fallback |
| Cost spike | gateway usage log by user/alias | Find the user/agent, rate-limit, check for loops |

## 5. Known issues
- <e.g. "Stop in the chat UI does not cancel a running agent run in harness version X: advise users to open a new chat; check after upgrades.">
- <e.g. "Front end stores connection settings in its DB after first start: env changes are ignored; change them in the admin UI.">

## 6. Backup and restore
- What is backed up, where, schedule, retention: `<deploy/backup.sh, daily 02:00, 14 days, off-host target>`
- Restore procedure (step by step): `<...>`
- **Last successful restore test:** `<date, by whom, result>`

## 7. Secrets
| Secret | Where it lives | Consumer(s) | Owner | Last rotated | Next rotation | Rotation procedure |
|---|---|---|---|---|---|---|
| Hosted model API key | `.env` (600) | gateway | admin | <date> | <date> | new key → deploy → verify → revoke old → log |
| Harness API key | harness env + front-end connection | front end | admin | | | |
| Token signing secret | `.env` | identity shim, services | admin | | | |

Rotation log: date, secret, reason (scheduled / exposed), done by.

## 8. Tenants (multi-customer platforms)
Checklist for **adding a tenant/agent/project** (every item, every time):
- [ ] Own agent profile/config, persona, skills, memory setting, API key
- [ ] Own upload and output folders; mounted only into its own sandbox
- [ ] File server mount + proxy route (if downloads)
- [ ] Cleanup job and backup job include (or exclude) its folders correctly
- [ ] Identity group + model/agent visibility in the front end
- [ ] Security eval cases for the new tenant added and passing

## 9. Access
Who has SSH/admin; how to add/remove admins; break-glass account and where its credentials are kept.

## 10. Escalation
Contacts (role, not personal phone numbers in shared docs), provider status pages, support contracts, security incident procedure.
