"""[PROTO] LLM-as-a-judge with a calibration step (lab 06).

A judge is a measuring instrument. Before you trust it, calibrate it against human labels:
    python -m evals.judge --calibrate            (uses golden/judge_calibration.jsonl)
Only if agreement >= 0.85 and Cohen's kappa >= 0.6 should the runner use it (`--judge`).
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

from services.common.llm import LLM, OpenAICompatLLM

HERE = Path(__file__).resolve().parent

JUDGE_SYSTEM = """You grade answers of an engineering assistant against a reference answer.
Grade only what is asked. Rules:
1. FAIL if the answer states a fact that contradicts the reference or is not supported by it
   (an invented number, an extra behaviour, a wrong ID).
2. FAIL if the answer misses an item the reference lists (an ID, a value).
3. Extra correct context (e.g. the ASIL of a requirement already named) is allowed.
4. Wording and length do not matter.
Return only JSON: {"label": "pass" | "fail", "reason": "<one sentence>"}"""

JUDGE_USER = """Question: {question}
Reference answer: {reference}
Answer to grade: {answer}"""


def parse_verdict(text: str | None) -> dict:
    """Robust parse: accept JSON anywhere in the text; unknown -> fail (fail-safe)."""
    if text:
        m = re.search(r"\{.*\}", text, re.S)
        if m:
            try:
                v = json.loads(m.group(0))
                label = str(v.get("label", "")).lower()
                if label in {"pass", "fail"}:
                    return {"label": label, "reason": v.get("reason", "")}
            except json.JSONDecodeError:
                pass
    return {"label": "fail", "reason": "unparseable judge output"}


def judge(llm: LLM, question: str, reference: str, answer: str) -> dict:
    reply = llm.chat([{"role": "system", "content": JUDGE_SYSTEM},
                      {"role": "user", "content": JUDGE_USER.format(
                          question=question, reference=reference, answer=answer)}],
                     temperature=0)
    return parse_verdict(reply.content)


def agreement_stats(human: list[str], model: list[str]) -> dict:
    """Agreement, Cohen's kappa and the confusion counts for two pass/fail label lists."""
    n = len(human)
    if n == 0:
        return {"n": 0, "agreement": 0.0, "kappa": 0.0}
    agree = sum(h == m for h, m in zip(human, model)) / n
    p_h = sum(h == "pass" for h in human) / n
    p_m = sum(m == "pass" for m in model) / n
    p_e = p_h * p_m + (1 - p_h) * (1 - p_m)          # agreement expected by chance
    kappa = 1.0 if p_e == 1 else (agree - p_e) / (1 - p_e)
    conf = {f"human_{h}/judge_{m}": sum(1 for a, b in zip(human, model) if a == h and b == m)
            for h in ("pass", "fail") for m in ("pass", "fail")}
    return {"n": n, "agreement": round(agree, 3), "kappa": round(kappa, 3), **conf}


def calibrate(llm: LLM, path: Path = HERE / "golden" / "judge_calibration.jsonl") -> dict:
    rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    verdicts = [judge(llm, r["question"], r["reference"], r["answer"]) for r in rows]
    stats = agreement_stats([r["human_label"] for r in rows], [v["label"] for v in verdicts])
    stats["disagreements"] = [{"id": r["id"], "human": r["human_label"], "judge": v["label"], "reason": v["reason"]}
                              for r, v in zip(rows, verdicts) if r["human_label"] != v["label"]]
    stats["trusted"] = stats["agreement"] >= 0.85 and stats["kappa"] >= 0.6
    return stats


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--calibrate", action="store_true")
    ap.add_argument("--model", default="nw-default", help="gateway alias used as judge")
    args = ap.parse_args()
    if args.calibrate:
        stats = calibrate(OpenAICompatLLM(model=args.model))
        print(json.dumps(stats, indent=2))
        return 0 if stats["trusted"] else 1
    ap.print_help()
    return 2


if __name__ == "__main__":
    sys.exit(main())
