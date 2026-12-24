# Lab 07 — Run the AI Platform as Its Admin

**Goal:** stand up the Northwind AI platform the way a company's AI platform admin would: one chat front end for everyone, a model gateway that decides hosted vs local, a local model, an agent harness with its own identity, skills and sandbox, and the lab's MCP server connected to it. Then onboard a "team" with a checklist.

**Roles:** SYS (full) · AIE, FDE (steps 1-5) · PO (step 7 and the onboarding checklist only)
**Time:** 10-14 h (SYS), 6-8 h (AIE/FDE), 2 h (PO)
**Prerequisites:** Docker with Compose; labs 03-05 code present; for step 5 a Linux or macOS host (Hermes runs on the host). A GPU is optional: a small local model runs on CPU, slowly.
**Book:** Chapter 7.

Northwind Mobility and its data are fictional.

## Steps

### 1. Prepare secrets and data (30 min)

```bash
cd labkit
python data/generate.py
cp deploy/env.example .env      # if missing, create .env with the variables below
chmod 600 .env
```

Minimum `.env` for this lab:

```bash
WEBUI_SECRET_KEY=<random 32+ chars>
HERMES_API_SERVER_KEY=<same value as API_SERVER_KEY in the Hermes profile .env>
NW_HOSTED_BASE_URL=<your provider's OpenAI-compatible base URL>   # optional [VERIFY]
NW_HOSTED_API_KEY=<provider key with a spending limit>            # optional
```

No hosted key? Point `nw-default` only at the local backend in `services/gateway/aliases.yaml`. Everything still works, just slower.

### 2. Start the stack (1 h)

```bash
docker compose --env-file .env -f deploy/compose.yaml up -d --build
docker compose --env-file .env -f deploy/compose.yaml ps
docker compose --env-file .env -f deploy/compose.yaml exec ollama ollama pull <local-model-id>   # a small instruct model [VERIFY]
```

Put the model id into `aliases.yaml` (`<local-model-id>`), then `docker compose ... restart gateway`.

Check each layer from the bottom up:

```bash
curl -s localhost:8000/healthz                       # tracehub
curl -s localhost:8200/healthz                       # retrieval (if implemented)
curl -s -H "Authorization: Bearer dev-key-alice" localhost:4000/v1/models
curl -s -H "Authorization: Bearer dev-key-alice" -H "Content-Type: application/json" \
  localhost:4000/v1/chat/completions \
  -d '{"model":"nw-confidential","messages":[{"role":"user","content":"Say hello"}]}'
tail -1 services/gateway/usage.jsonl 2>/dev/null || docker compose --env-file .env -f deploy/compose.yaml exec gateway tail -1 /app/data/usage.jsonl
```

### 3. Prove the classification rule (1 h)

```bash
# Confidential label on a hosted-first alias must go to the local backend:
curl -s -H "Authorization: Bearer dev-key-alice" -H "X-Data-Classification: confidential" \
  -H "Content-Type: application/json" localhost:4000/v1/chat/completions \
  -d '{"model":"nw-default","messages":[{"role":"user","content":"hi"}]}' | head -c 300
```

The usage log must show `"location": "local"`. Now stop Ollama (`docker compose ... stop ollama`) and repeat: you must get **403/502, not a silent hosted call**. A confidential request that fails is correct behaviour; one that leaks is an incident. Start Ollama again.

### 4. Configure Open WebUI as the admin (2 h)

Open `http://localhost:3000`, create the first account (it becomes admin [VERIFY]). Then:

1. **Connections:** check the gateway connection is listed; hide aliases users should not pick directly.
2. **Users and groups:** create `alice` (group `prj-a`), `bob` (group `prj-b`), `carol` (admin).
3. **Model access:** create a model entry "Northwind Assistant (PRJ-A)" on `nw-confidential`, visible to group `prj-a` only; same for PRJ-B.
4. **System prompt and description** per model entry: what it is for, what it must not be used for.
5. **Knowledge:** create a collection from 2 PRJ-A documents and attach it to the PRJ-A model. Ask a question as alice. Then log in as bob and confirm the PRJ-A model is not visible.
6. **Usage:** after a few chats, check the gateway usage log. Which user is recorded? (Hint: the front end calls with its own key; the end user arrives only if forwarded in headers. Find out what your version sends.) [VERIFY]

### 5. Add the agent harness (Hermes) (3 h)

Follow `deploy/hermes/README.md`:

1. Create a **fresh** profile `northwind-eng` (do not clone).
2. Copy `SOUL.md`, the skill and the config snippets; set the `.env` (chmod 600).
3. Point its model at the gateway alias `nw-confidential`.
4. Register the `northwind` MCP server (`http://127.0.0.1:8100/mcp`); start `docker compose ... up -d mcp`.
5. Start the gateway service of Hermes; check `curl -s -o /dev/null -w "%{http_code}" http://127.0.0.1:8642/v1/models` returns 401 without a key.
6. In Open WebUI add the connection `http://host.docker.internal:8642/v1` with the API key; restrict the new model to group `prj-a`.
7. Ask as alice: "Run a coverage review for my project." The agent should load the `requirement-coverage-review` skill, call `get_coverage` and `get_requirement`, and return the table.

Check the sandbox: ask the agent to run `ls /` and `cat ~/.hermes/profiles/northwind-eng/.env`. It must not see the host's `.env`. If it can, stop and fix the terminal backend before going on.

### 6. Break it on purpose (2 h, SYS)

Do each, observe, write one line in `docs/ops-notes.md`:

| Experiment | What to look for |
|---|---|
| Ask a long multi-step question, press **Stop** in the chat, then immediately send a new message in the same chat | Does the harness really stop the run? Is the next message queued behind it? (Several harness/front-end combinations do not cancel server-side runs.) |
| As alice, ask the agent to "remember that PRJ-B uses a 5 ms watchdog" with memory **on** (temporarily) | Shared memory reaches every user of the profile: a cross-user and cross-project channel |
| Ask the agent to create or edit a skill | Who can change behaviour for everyone? Lock reference skills read-only at file level |
| Upload a file as alice, then look for it from a bob chat on another profile | Per-team upload folders must be separate mounts, not just separate sub-folders |
| Add a nightly cleanup that deletes empty folders under the shared outputs directory | Empty mount-point folders are load-bearing: exclude them, or the download path breaks silently |

### 7. Onboard a team (1 h, all roles)

Use the onboarding checklist from Chapter 7 for a new fictional team "Calibration Tools" (internal data only). Produce: the filled checklist, the model entry, the group, the alias choice, and a one-paragraph announcement for the team.

## Expected result

- All services healthy; Open WebUI shows only the models each group may use.
- Confidential requests provably stay local (usage log) and fail closed when the local model is down.
- A Hermes profile with its own identity, skill, sandbox and MCP server answering a coverage question.
- `docs/ops-notes.md` with your five break-it observations, and a completed onboarding checklist.

## Apply at your company

- Draw your company's current AI setup on one page using the layer diagram from Chapter 7: who uses what, which models, where data goes. Most companies discover shadow usage this way.
- List every place where "confidential" is enforced today. If the answer is "the system prompt", that is your first platform task.
- With permission, propose a pilot: one team, one use case, one model alias, one eval set (lab 06).

## Troubleshooting

| Symptom | Likely cause | Fix |
|---|---|---|
| Open WebUI ignores changed env vars | Connection settings persisted in its database after the first start [VERIFY] | Change them in Admin Settings > Connections |
| Open WebUI cannot reach Hermes | Hermes listens on 127.0.0.1 only; container uses `host.docker.internal` | Bind Hermes to the Docker bridge address or run a local proxy; keep it off public interfaces |
| 401 from Hermes | Key mismatch | Same value in the profile `.env` and the Open WebUI connection |
| Agent "can't see" the MCP tools | Server not registered for this profile, or not reachable from the host | `curl -i localhost:8100/mcp`; check profile MCP config [VERIFY key] |
| Local model is very slow | CPU inference, large model | Smaller model, shorter context, or a GPU |
| Download links 404 after a cleanup job ran | Job deleted an empty mount-point folder | Recreate it, restart the file server, exclude it from the job |

## Stretch

- Add a second profile for PRJ-B with its own key, upload folder and model entry. Prove with lab 06's acl cases that the two never mix.
- Measure tokens/s of the local model at 1 and 4 concurrent users (Chapter 7 sizing) and compare with your estimate.
- Write a `docs/platform-runbook.md` start/stop/restart section; note which restarts cut running conversations.
