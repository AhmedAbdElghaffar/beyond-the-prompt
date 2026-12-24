---
name: requirement-coverage-review
description: Review test coverage of a project's requirements and report gaps, failing tests on safety-relevant requirements, and trace-link problems. Use when asked about coverage, untested requirements, or readiness for a review.
tags: [engineering, traceability, testing]
---
# Requirement coverage review

## When to use
The user asks which requirements are untested, whether a project is ready for a review, or for a coverage summary.

## Steps
1. Call `get_coverage` for the user's project. If the user names no project, use the one their tools return.
2. For each ID in `uncovered`, call `get_requirement` and note title and ASIL.
3. For each ID in `failing`, call `get_requirement`; flag ASIL B, C or D as **safety-relevant**.
4. Look for trace links to requirements that do not exist (the coverage result or `get_requirement` returns not-found).
5. Optional, only if asked: draft GTest skeletons for uncovered requirements with `draft_unit_test` (never save without confirmation).

## Output format
| Finding | ID | Title | ASIL | Action |
|---|---|---|---|---|
One line per finding, sorted: failing safety-relevant first, then untested by ASIL (D to QM), then trace-link problems.
End with: totals (requirements, covered, uncovered, failing) and "Source: get_coverage at <time>".

## Never
- Report coverage you did not get from the tool.
- Include requirements of another project.
- Mark a requirement as covered because a test "probably exists".
