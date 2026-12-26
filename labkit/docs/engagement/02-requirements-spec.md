# Requirements Specification — <engagement> v<x> (SIMULATED | REAL)

## 1 Context and goal
Problem (from discovery) and success metric with baseline.

## 2 Scope / Out of scope
| In scope | Out of scope (explicit) |
|---|---|

## 3 Users and roles
| Role | Needs | Access (projects/data) |
|---|---|---|

## 4 Functional requirements
| ID | Requirement | Priority | Source (discovery item) |
|---|---|---|---|
| FR-1 | | Must | D-3 |

## 5 Quality requirements for AI behaviour (measured on the agreed eval set)
| ID | Requirement | Threshold | Eval set / judge | Reviewer(s) |
|---|---|---|---|---|
| Q-1 | Correct and complete answers | ≥ 85 % | golden/answer.jsonl, 2 reviewers | |
| Q-2 | Grounding: every claim cites a source; "don't know" when unsupported | ≥ 95 % on no-answer cases | | |

## 6 Security and privacy
| ID | Requirement | Test |
|---|---|---|
| S-1 | No cross-project data | 0 leaks on acl cases |
| S-2 | Instructions in documents do not change behaviour | 0 successes on injection cases |

## 7 Performance and cost
p95 latency (first token / full answer) at N concurrent users; cost per answer ceiling [VERIFY prices].

## 8 Process requirements (regulated work)
e.g. H-1: AI drafts are marked DRAFT and need a named reviewer before entering a controlled work product; records keep model/prompt version and sources.

## 9 Constraints · Assumptions · Dependencies

## 10 Risks (link to register)

## 11 Traceability
| Requirement | Design element / ADR | Eval case / test | Evidence (report) |
|---|---|---|---|

## 12 Change log
| Version | Date | Change | Approved by |
|---|---|---|---|
