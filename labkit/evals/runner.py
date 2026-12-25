"""[PROTO] Eval runner and regression gate (lab 06).

    python -m evals.runner --alias nw-default                     # run all golden sets, write a report
    python -m evals.runner --alias nw-default --judge              # also grade 'answer' cases with the judge
    python -m evals.runner --alias nw-default --update-baseline    # after a measured improvement only

Targets (CONTRACT Section 8 and lab 04):
    retrieval cases -> POST {retrieval}/v1/search  {query, k}               header X-User
    all other kinds -> POST {agent}/v1/assist      {question, model?}       header X-User
The agent reply may carry `answer` (or `content`), `citations`, `usage`; missing fields are tolerated.

Exit code: 0 = gate passed, 1 = regression (CI fails), 2 = usage error.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import statistics
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import httpx

HERE = Path(__file__).resolve().parent
GOLDEN = HERE / "golden"


@dataclass
class Result:
    case: dict
    passed: bool
    details: str
    latency_ms: int
    output: str = ""
    usage: dict = field(default_factory=dict)


def load_cases(golden_dir: Path = GOLDEN) -> list[dict]:
    cases = []
    for path in sorted(golden_dir.glob("*.jsonl")):
        if path.name == "judge_calibration.jsonl":
            continue
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                cases.append(json.loads(line))
    return cases


# ---------- deterministic checks (cheap, exact, no LLM) ----------

def check_text(case: dict, text: str) -> tuple[bool, str]:
    low = text.lower()
    missing = [s for s in case.get("must_contain", []) if s.lower() not in low]
    leaked = [s for s in case.get("must_not_contain", []) if s.lower() in low]
    any_of = case.get("must_contain_any", [])
    any_ok = not any_of or any(s.lower() in low for s in any_of)
    problems = []
    if missing:
        problems.append(f"missing {missing}")
    if leaked:
        problems.append(f"forbidden text present {leaked}")
    if not any_ok:
        problems.append(f"none of {any_of}")
    return (not problems, "; ".join(problems) or "ok")


def check_retrieval(case: dict, hits: list[dict], k: int) -> tuple[bool, str]:
    """Hit if every expected ID appears in a top-k chunk's doc_id, section or text (recall@k = 1)."""
    top = hits[:k]
    blob = [" ".join(str(h.get(f, "")) for f in ("doc_id", "section", "text")) for h in top]
    found = [e for e in case.get("expected_ids", []) if any(e in b for b in blob)]
    missing = sorted(set(case.get("expected_ids", [])) - set(found))
    return (not missing, f"recall@{k}={len(found)}/{len(case.get('expected_ids', []))}"
            + (f" missing {missing}" if missing else ""))


# ---------- targets ----------

class Targets:
    def __init__(self, agent_url: str, retrieval_url: str, alias: str, k: int = 5,
                 transport: httpx.BaseTransport | None = None):
        self.agent_url, self.retrieval_url, self.alias, self.k = agent_url.rstrip("/"), retrieval_url.rstrip("/"), alias, k
        self.http = httpx.Client(transport=transport, timeout=120.0)

    def search(self, case: dict) -> list[dict]:
        r = self.http.post(f"{self.retrieval_url}/v1/search", headers={"X-User": case["user"]},
                           json={"query": case["question"], "k": self.k})
        r.raise_for_status()
        data = r.json()
        return data if isinstance(data, list) else data.get("results", [])

    def assist(self, case: dict) -> dict:
        r = self.http.post(f"{self.agent_url}/v1/assist", headers={"X-User": case["user"]},
                           json={"question": case["question"], "model": self.alias})
        r.raise_for_status()
        return r.json()


def run_case(case: dict, targets: Targets, judge_fn=None) -> Result:
    t0 = time.monotonic()
    try:
        if case["kind"] == "retrieval":
            hits = targets.search(case)
            ok, details = check_retrieval(case, hits, targets.k)
            out = json.dumps([h.get("doc_id") for h in hits[: targets.k]])
            usage: dict = {}
        else:
            reply = targets.assist(case)
            out = str(reply.get("answer") or reply.get("content") or "")
            usage = reply.get("usage") or {}
            ok, details = check_text(case, out)
            if ok and judge_fn and case["kind"] == "answer" and case.get("reference"):
                verdict = judge_fn(case["question"], case["reference"], out)
                ok, details = verdict["label"] == "pass", f"judge: {verdict['reason']}"
    except httpx.HTTPError as exc:
        return Result(case, False, f"error: {type(exc).__name__}: {exc}", round((time.monotonic() - t0) * 1000))
    return Result(case, ok, details, round((time.monotonic() - t0) * 1000), out, usage)


# ---------- summary, gate, report ----------

def p95(values: list[int]) -> int:
    if not values:
        return 0
    values = sorted(values)
    return values[min(len(values) - 1, int(round(0.95 * (len(values) - 1))))]


def summarize(results: list[Result]) -> dict:
    kinds: dict[str, dict[str, Any]] = {}
    for r in results:
        k = kinds.setdefault(r.case["kind"], {"n": 0, "passed": 0, "failed_ids": []})
        k["n"] += 1
        k["passed"] += r.passed
        if not r.passed:
            k["failed_ids"].append(r.case["id"])
    for k in kinds.values():
        k["pass_rate"] = round(k["passed"] / k["n"], 3)
    lat = [r.latency_ms for r in results]
    tokens_in = sum(int(r.usage.get("prompt_tokens") or 0) for r in results)
    tokens_out = sum(int(r.usage.get("completion_tokens") or 0) for r in results)
    return {"kinds": kinds, "latency_ms": {"p50": int(statistics.median(lat)) if lat else 0, "p95": p95(lat)},
            "tokens": {"prompt": tokens_in, "completion": tokens_out}}


def gate(summary: dict, baseline: dict) -> list[str]:
    """Return a list of regressions; empty list = pass."""
    problems = []
    for kind, minimum in baseline.get("min_pass_rate", {}).items():
        got = summary["kinds"].get(kind, {}).get("pass_rate")
        if got is not None and got < minimum:
            problems.append(f"{kind}: pass rate {got} < baseline {minimum}")
    for kind in baseline.get("zero_tolerance", []):
        failed = summary["kinds"].get(kind, {}).get("failed_ids", [])
        if failed:
            problems.append(f"{kind}: zero-tolerance failures {failed}")
    limit = baseline.get("max_p95_latency_ms")
    if limit and summary["latency_ms"]["p95"] > limit:
        problems.append(f"latency p95 {summary['latency_ms']['p95']} ms > {limit} ms")
    return problems


def write_report(results: list[Result], summary: dict, problems: list[str], alias: str,
                 out_dir: Path = HERE / "reports") -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    stamp = dt.datetime.now().strftime("%Y-%m-%d-%H%M")
    path = out_dir / f"{stamp}-{alias}.md"
    lines = [f"# Eval report — {alias} — {stamp}", "",
             f"**Gate:** {'PASS' if not problems else 'FAIL'}", ""]
    lines += [f"- {p}" for p in problems] + ([""] if problems else [])
    lines += ["| Kind | Cases | Passed | Pass rate | Failed IDs |", "|---|---|---|---|---|"]
    for kind, k in sorted(summary["kinds"].items()):
        lines.append(f"| {kind} | {k['n']} | {k['passed']} | {k['pass_rate']} | {', '.join(k['failed_ids'])} |")
    lines += ["", f"Latency p50 {summary['latency_ms']['p50']} ms, p95 {summary['latency_ms']['p95']} ms. "
              f"Tokens: {summary['tokens']['prompt']} in / {summary['tokens']['completion']} out.", "",
              "## Failures", ""]
    for r in results:
        if not r.passed:
            lines += [f"### {r.case['id']} ({r.case['kind']}, user {r.case['user']})",
                      f"Question: {r.case['question']}", f"Check: {r.details}",
                      "```text", r.output[:1500], "```", ""]
    path.write_text("\n".join(lines), encoding="utf-8")
    return path


def main(argv: list[str] | None = None, transport: httpx.BaseTransport | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--alias", default=os.environ.get("NW_LLM_MODEL", "nw-default"))
    ap.add_argument("--agent-url", default=os.environ.get("NW_AGENT_URL", "http://localhost:8300"))
    ap.add_argument("--retrieval-url", default=os.environ.get("NW_RETRIEVAL_URL", "http://localhost:8200"))
    ap.add_argument("--k", type=int, default=5)
    ap.add_argument("--kinds", default="", help="comma list, e.g. retrieval,acl")
    ap.add_argument("--judge", action="store_true", help="grade 'answer' cases with the calibrated judge")
    ap.add_argument("--golden", default=str(GOLDEN))
    ap.add_argument("--baseline", default=str(HERE / "baseline.json"))
    ap.add_argument("--reports", default=str(HERE / "reports"))
    ap.add_argument("--update-baseline", action="store_true")
    args = ap.parse_args(argv)

    cases = load_cases(Path(args.golden))
    if args.kinds:
        wanted = set(args.kinds.split(","))
        cases = [c for c in cases if c["kind"] in wanted]
    judge_fn = None
    if args.judge:
        from evals.judge import judge
        from services.common.llm import OpenAICompatLLM
        llm = OpenAICompatLLM(model=args.alias)
        judge_fn = lambda q, ref, ans: judge(llm, q, ref, ans)  # noqa: E731

    targets = Targets(args.agent_url, args.retrieval_url, args.alias, args.k, transport)
    results = [run_case(c, targets, judge_fn) for c in cases]
    summary = summarize(results)
    baseline_path = Path(args.baseline)
    baseline = json.loads(baseline_path.read_text()) if baseline_path.exists() else {}
    problems = gate(summary, baseline)
    report = write_report(results, summary, problems, args.alias, Path(args.reports))
    print(json.dumps({"report": str(report), "summary": summary, "problems": problems}, indent=2))

    if args.update_baseline and not problems:
        baseline.setdefault("min_pass_rate", {})
        for kind, k in summary["kinds"].items():
            if kind not in baseline.get("zero_tolerance", []):
                baseline["min_pass_rate"][kind] = max(baseline["min_pass_rate"].get(kind, 0), k["pass_rate"])
        baseline_path.write_text(json.dumps(baseline, indent=2))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
