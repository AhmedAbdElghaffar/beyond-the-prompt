# Lab 03 — tracehub: the Requirements and Traceability API

> Book chapter 3 · **Roles:** AIE, FDE (build) · SYS (run it, read it) · PO (skip, or read the API docs page)
> **Time:** 5-7 h · **Prerequisites:** Lab 00 (`python data/generate.py` done)

## Goal

Build the service every later lab depends on: a small FastAPI service over the fictional Northwind Mobility data (requirements, test cases, trace links, issues). It is deliberately "boring backend": this is what AI systems plug into. Three things matter more than the endpoints themselves:

1. **Contracts:** typed request/response models, so agents and tools get predictable shapes.
2. **Access in the query:** every SQL query filters by the caller's allowed projects. `PRJ-A` users never see `PRJ-B` data, whatever the caller (UI, agent, MCP server) asks for.
3. **Audit trail:** writes are logged with who, what and when.

Reference solution: `services/tracehub/` (`db.py` data access, `api.py` FastAPI app). Try to build your own first, then compare.

## Interface (from `CONTRACT.md` Section 6)

| Method | Path | Notes |
|---|---|---|
| GET | `/healthz` | liveness |
| GET | `/v1/requirements?project=&q=&status=&asil=&limit=` | list, filtered to allowed projects |
| GET | `/v1/requirements/{id}` | detail + linked tests; **404** if it exists but belongs to another project |
| GET | `/v1/tests?req_id=&project=` | tests, optionally for one requirement |
| GET | `/v1/coverage?project=` | `{project,total,covered,uncovered[],failing[]}` |
| GET | `/v1/issues?project=&status=` | issues; links to other projects' requirements are hidden |
| POST | `/v1/test-drafts` | `{req_id, content}` → `201 {id, req_id, status:"needs_review"}` |

Identity for labs 03-07: header `X-User` (`alice` → PRJ-A, `bob` → PRJ-B, `carol` → both), mapped in `data/users.json`. Missing or unknown user → **401**. Explicitly asking for a project you may not see → **403**.

## Steps

1. **Schema first (30 min).** Open `data/northwind.db` (`sqlite3 data/northwind.db .schema`). Draw the four tables and their relations: requirement 1-n trace_link n-1 test_case. Find the planted defects with SQL before writing any API code:
   ```sql
   -- requirements without any test
   SELECT r.id FROM requirements r
   WHERE NOT EXISTS (SELECT 1 FROM trace_links l JOIN test_cases t ON t.id = l.test_id WHERE l.req_id = r.id);
   -- links to requirements that no longer exist
   SELECT * FROM trace_links WHERE req_id NOT IN (SELECT id FROM requirements);
   -- requirements whose linked test last failed
   SELECT l.req_id, t.id, r.asil FROM trace_links l
   JOIN test_cases t ON t.id = l.test_id JOIN requirements r ON r.id = l.req_id
   WHERE t.last_result = 'fail';
   ```
   Expected: 4 untested requirements, 1 dangling link (`PRJ-A-SWR-099`), 1 failing test on an ASIL C requirement.
2. **Contracts (45 min).** Write pydantic models for `Requirement`, `TestCase`, `Coverage`, `Issue`, `TestDraftIn` (validate `req_id` with a regex and bound `content` length). Keep them separate from DB rows.
3. **Identity dependency (30 min).** A FastAPI dependency `get_caller()` that reads `X-User` and returns allowed projects, or raises 401.
4. **Data access (90 min).** One function per query, all taking `allowed_projects` and building `project IN (?, ?)` with parameters. No string formatting of user input into SQL.
5. **Routes (60 min).** Wire them. Return 404 (not 403) for a single requirement from another project, so its existence is not revealed.
6. **Coverage rule (30 min).** A requirement is covered if it has a link to an **existing** test. Dangling links cover nothing. Failing = a linked test's `last_result` is `fail`.
7. **Audit (15 min).** Log every draft creation and every 403 with user and target.
8. **Tests (60 min).** Run the reference tests against your implementation (adjust import path) or write your own: `python -m pytest tests/test_tracehub.py -q`.
9. **Run it:** `uvicorn services.tracehub.api:app --port 8000` and open `http://localhost:8000/docs`. Try:
   ```bash
   curl -s -H "X-User: alice" "localhost:8000/v1/coverage?project=PRJ-A"
   curl -s -o /dev/null -w "%{http_code}\n" -H "X-User: alice" "localhost:8000/v1/requirements/PRJ-B-SWR-001"   # 404
   ```

## Expected result

- All tests in `tests/test_tracehub.py` pass.
- `/docs` shows typed schemas for every endpoint (these schemas become tool definitions in Lab 04).
- `alice` cannot reach any PRJ-B data through any endpoint, including the issue that references a PRJ-B requirement.

## Apply it in a real organisation

Pick one system your engineers use daily (issue tracker, requirements tool, test management). Without touching production:

1. Read its API documentation: authentication method, pagination style, rate limits, webhooks.
2. Write the **contract** your AI assistant would need from it (3-5 read endpoints, typed responses) as a short Markdown spec.
3. Answer: whose identity would the assistant use to call it — a service account or the user's own token? What does each choice mean for access control and audit? (Chapter 3 and Chapter 8 discuss this.)
Use a sandbox or test project if you prototype calls; never use personal tokens in shared code.

## Troubleshooting

| Symptom | Cause / fix |
|---|---|
| `sqlite3.OperationalError: no such table` | Run `python data/generate.py` from `labkit/`, or set `NW_DB` to the generated file. |
| 422 on POST | The body failed validation: check `req_id` format `PRJ-A-SWR-006` and `content` length ≥ 10. |
| Every call returns 401 | Missing `X-User` header, or `NW_USERS` points to a different file. |
| Tests write into your real DB | The fixture copies the DB to a temp folder via `NW_DB`; make sure your code reads `NW_DB` at request time. |

## Stretch

- Add cursor pagination (`?after=<id>&limit=`) and a `next` link.
- Add `ETag` headers to `/v1/requirements/{id}` based on `version`.
- Add a `GET /v1/audit` endpoint for `carol` (admin) that reads the audit log.
- Replace sqlite3 with SQLAlchemy 2.x and compare the code size and what the ORM hides.
