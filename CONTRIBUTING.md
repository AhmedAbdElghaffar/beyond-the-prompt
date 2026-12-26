# Contributing to *Beyond the Prompt*

Thank you for helping. Corrections, clearer explanations, lab fixes and new examples are welcome.

## How to contribute

1. **Small fix** (typo, broken link, wrong command): open a pull request directly.
2. **Content change** (a section, a lab step, a new topic): open an issue first with the template that fits, so we agree on the change before you write it.
3. Every pull request runs the checks: lab tests, build-script tests, leak scan, a test build of the website and PDF, and a link check. A pull request is merged only when they pass. The test build is attached to the check run, so you can download and look at the result.
4. After the merge the website and PDF update automatically. Frozen editions are published as GitHub Releases (`v1.0`, `v1.1`, ...) and listed in [CHANGELOG.md](CHANGELOG.md).

## Hard rules

- **No confidential or personal data.** No real customer, employer, colleague, internal host name, IP address, ticket key, credential or prompt. Examples use the fictional company **Northwind Mobility** or placeholders. The leak scan blocks keys, private IP addresses and e-mail addresses, but it cannot know every name: you are responsible for what you submit.
- **No invented facts.** Model names, prices, versions and regulation dates change. Mark them `[VERIFY yyyy-mm]` and never make up numbers.
- **Keep the appendix table formats.** Appendices A, B and E are read by `meta/scripts/extract_data.py` to build the study map and the self-assessment. If you change a table there, run `pytest meta/tests`.
- Text is licensed CC BY-NC-SA 4.0 and code MIT (see [LICENSE](LICENSE)). By contributing you agree your contribution is published under the same licences.

## Readers

- **Primary:** experienced software engineers (about 4-10 years), any domain, many from regulated industries (automotive, aerospace, rail, medical, energy). They know requirements, testing, debugging and team delivery.
- **Secondary:** juniors (1-3 years) and people from other backgrounds (QA, systems engineering, project management). A short "If you are newer" note per chapter.
- Readers **know Python** and can read code using common libraries. Do not teach Python syntax or idioms.
- **Never** mention the author, any real person, real employer, real customer or real internal system. Never write "I" as the author.

## Three threads in every technical chapter

1. **Harness-general text, Hermes as lab.** Concepts are explained for AI harnesses and agent runtimes in general. **Hermes Agent** (Nous Research, open source) is the runtime used in the labs, introduced as "the lab harness". Its specifics stay in boxes titled `> Lab harness (Hermes):` and in the lab kit, with `[VERIFY yyyy-mm]` for version-specific facts.
2. **Regulated engineering lens.** One box per chapter: `> Regulated engineering:` with what changes when outputs feed safety- or compliance-relevant work (traceability, verification evidence, human review, confidentiality between customers, audit, tool qualification). Keep the rest of the chapter generic.
3. **Simulated + real ("mix both").** Each lab has a **Simulated** version (fictional company **Northwind Mobility**, synthetic data) and an **Apply it in a real organisation** variant (what to do with a real organisation's platform, with permission and without confidential data leaving it). Evidence labels when relevant: REAL, REAL-SANITIZED, SIMULATED, PLANNED.

## Weighting

Each chapter has two content parts:

- **Core** — needed by the roles marked "core" for this chapter; tied to interview and job expectations.
- **Wider view** — shorter, lighter: flat knowledge so the reader can follow conversations (e.g. training internals, CUDA, Kubernetes, LoRA math). Aware level only.

## Depth levels and role badges

Levels: **A** Aware (explain it and its limits) · **U** Use (with docs) · **B** Build (from scratch, debug it) · **O** Operate (run it for real users) · **L** Lead (decide, estimate, defend).

Every chapter starts with a role table:

```
> **Roles and depth:** AIE B · SYS U · FDE B · PO A
> **Hours:** AIE 14 · SYS 10 · FDE 14 · PO 5
> **Labs:** Lab N (AIE, FDE, SYS) · Lab N-variant (all)
```

The full matrix is Appendix A (role guide). A chapter's badges must match it; the website reads Appendix A, B and E directly, so keep their table formats.

## Chapter template

```
# Chapter N — Title
<role/hours/labs block from Section 5>

## Why it matters for the roles      <- what each role is expected to do with this topic (short table AIE/SYS/FDE/PO)
## Core
### <concept sections, with at least one Mermaid diagram>
## Worked example                     <- Northwind Mobility; code or artifact
## Regulated engineering              <- the lens box, can be a short section
## Lab harness (Hermes)               <- only where relevant; generic first
## Lab                                <- pointer: `labkit/labs/lab-NN-<name>.md` + 5-line summary + expected result
## Wider view                         <- lighter flat knowledge
## Common mistakes
## What interviewers ask              <- 6-10 questions with short model answers; no scoring
## If you are newer                   <- short note for juniors / other backgrounds
## Go deeper                          <- table: topic | track file | section
```

No gates, no scores, no rubrics, no personal plans, no CV advice in chapters (the Interviews chapter may cover how to answer and how to talk about lab work honestly).

## Style

- English, plain, direct. No hype, no filler. Concept before terminology or command.
- Engineering analogies (V-model, traceability, layered architectures, watchdogs, HIL) where they help; say where they break.
- Mermaid for diagrams. Python 3.11+ for code. Label code `[EDU]`, `[PROTO]`, `[PROD-NOTE]`.
- Volatile facts (model names, prices, versions, regulation dates): `[VERIFY yyyy-mm]`; never invent numbers; placeholders like `<model-id>`.
- 25-40 KB per chapter. Dense, not padded. Summarize and link the 13 track files instead of copying them.
- Mark every Northwind item as fictional on first use in a chapter.

## Labs

All labs live in `labkit/` and follow `labkit/CONTRACT.md` (data schema, services, ports, folder names). A chapter only summarizes its lab and links it. Reference solutions are `[PROTO]` quality and must run; add or update tests in `labkit/tests/` with any code change (`pytest` in `labkit/` runs offline).

## Building locally

See "Building the book" in [README.md](README.md). You need Quarto and Python 3.11+.
