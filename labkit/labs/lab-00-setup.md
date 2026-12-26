# Lab 00 — Setup and the Northwind Mobility Data

**Goal:** a working lab environment, the synthetic dataset, and a clear picture of the data boundaries you will protect in every later lab.
**Roles:** all · **Time:** 1.5-2 h · **Book:** Chapter 0

## Prerequisites

| Need | Minimum | Notes |
|---|---|---|
| Machine | 16 GB RAM; Linux, macOS, or Windows with WSL2 | A GPU is not required. Lab 07 runs a small local model on CPU |
| Python | 3.11+ | |
| Git | any recent | |
| Docker with Compose | any recent | Needed from lab 07. Install from the official documentation only |
| Model provider | One hosted LLM API account **with a monthly spending limit** | Optional until lab 04; the tests run offline |

## Steps

1. **Get the kit and create an environment.**
   ```bash
   git clone https://github.com/AhmedAbdElghaffar/beyond-the-prompt.git
   cd beyond-the-prompt/labkit
   python -m venv .venv && source .venv/bin/activate
   pip install -r requirements.txt
   ```
2. **Generate the data.**
   ```bash
   python data/generate.py
   ```
   Expected output: `{'requirements': 60, 'test_cases': 75, 'trace_links': 76, 'issues': 40} documents: 12`.
3. **Explore the data** with SQLite (any client, or `python -m sqlite3 data/northwind.db` on Python 3.12+):
   ```sql
   SELECT project, COUNT(*) FROM requirements GROUP BY project;
   SELECT id, title, asil, status FROM requirements WHERE project = 'PRJ-A' LIMIT 10;
   -- requirements without any test
   SELECT r.id, r.title FROM requirements r
   WHERE NOT EXISTS (SELECT 1 FROM trace_links l WHERE l.req_id = r.id);
   ```
4. **Find the planted defects** (they become eval cases in lab 06). Write each into `docs/defects.md` with the query or file that shows it:
   - 4 requirements without tests
   - 2 near-duplicate requirements
   - 2 vague requirements
   - 1 trace link to a requirement that does not exist
   - 1 failing test on an ASIL C requirement
   - 1 document containing a prompt-injection line
   - 1 issue that references the other project's requirement
5. **Read the users file** `data/users.json`: `alice` may see `PRJ-A`, `bob` may see `PRJ-B`, `carol` (admin) both. Write two sentences in `docs/defects.md`: why must Alice never receive Bob's data, and in which layer must that rule be enforced (hint: not in the prompt).
6. **Run the tests.** `python -m pytest` must pass offline.
7. **Set the spending limit** on your model provider account, and put the key in `.env` (copy `deploy/env.example`). Never commit `.env`.

## Expected result

- The dataset exists and the tests pass.
- `docs/defects.md` lists all 11 planted defects with evidence.
- You can explain the project boundary in one sentence.

## Apply it in a real organisation

Find out, without copying anything out of the organisation:

- Which AI tools are sanctioned today, and which data classes may be used with them.
- Whether your organisation has data separated by customer or project, and how access is controlled today (groups, repositories, tools).
- Who owns AI decisions (IT, security, an AI team, nobody yet).

Write a half-page note for yourself. It tells you which "apply" variants of later labs you can do for real.

## Troubleshooting

| Symptom | Fix |
|---|---|
| `ModuleNotFoundError` | The virtual environment is not active, or `pip install -r requirements.txt` was not run |
| Different counts after `generate.py` | The generator uses seed 7; an edited generator changes the data. Re-copy it from the kit |
| `sqlite3` command not found | Use any SQLite GUI, or Python: `python -c "import sqlite3; ..."` |

## Stretch

Add a third project `PRJ-C` to the generator with its own user. Later labs should keep working, and every boundary test should cover three projects instead of two.
