# Hermes Agent as the lab harness (lab 07)

Hermes Agent (Nous Research, open source) runs **on the host**, not in the lab compose file. It is used here as an example of an agent harness: profiles, identity file, skills, memory, sandbox, MCP and an OpenAI-compatible API. The book explains the concepts in general; this folder holds the lab-specific files.

> **Everything below is version-dependent.** Commands, file names and config keys were taken from the public Hermes documentation and from operating a real deployment. Check them against `hermes --version`, `hermes --help` and the official docs on the day you install. [VERIFY 2026-12]

## Files

| File | Goes to | Purpose |
|---|---|---|
| `env.example` | `~/.hermes/profiles/northwind-eng/.env` | API server switch, key, model name, provider key |
| `config-snippets.yaml` | merge into `~/.hermes/profiles/northwind-eng/config.yaml` | model via the lab gateway, Docker sandbox, memory off, MCP server |
| `SOUL.md` | `~/.hermes/profiles/northwind-eng/SOUL.md` | identity and operating rules of the assistant |
| `skills/engineering/requirement-coverage-review/SKILL.md` | `~/.hermes/profiles/northwind-eng/skills/engineering/requirement-coverage-review/` | one procedure the agent loads on demand |

## Steps (summary; full steps in `labs/lab-07-platform.md`)

```bash
# 1. Install Hermes from the official instructions (do not pipe random scripts into a shell).
hermes --version

# 2. Create a fresh profile (not a clone: clones copy the source's memory, skills and settings).
hermes profile create northwind-eng
ls ~/.hermes/profiles/northwind-eng/

# 3. Copy the files from this folder (see table), then edit .env (chmod 600).
chmod 600 ~/.hermes/profiles/northwind-eng/.env

# 4. Start the gateway that serves the API (one process can serve several profiles). [VERIFY]
hermes -p northwind-eng gateway          # or the systemd user service your install created
curl -s -o /dev/null -w "%{http_code}\n" http://127.0.0.1:8642/v1/models   # 401 without key = route alive
```

Then add the connection in Open WebUI (Admin Settings > Connections): URL `http://host.docker.internal:8642/v1` (Hermes on the host, Open WebUI in Docker), key = `API_SERVER_KEY`.

## Admin rules learned the hard way (patterns, not one deployment)

- One profile per team or engagement whose data must not mix. Shared memory or shared skills = shared knowledge.
- Prefer creating a profile fresh over cloning; if you clone, inventory and remove inherited memory, skills, MCP servers and keys.
- Decide per profile who may change skills and memory. Unlocked = users can train it **for everyone**. Lock reference material read-only at the file-system level, not just in the instructions.
- Give each profile its own API key and provider key, so usage is attributable and one leak does not expose all.
- Every new profile touches shared plumbing (upload folders, download mounts, cleanup jobs, backups): keep a checklist (book Chapter 7, "Onboarding a team").
