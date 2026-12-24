"""[PROTO] Token and cost calculator for an LLM workload (Lab 02).

Two parts:
1. Token estimation: exact with a tokenizer if one is installed (tiktoken), otherwise a
   characters-per-token heuristic. The heuristic is an ESTIMATE: measure your own text.
2. Workload cost: requests/day x tokens/request x price per million tokens, with an optional
   prompt-cache hit ratio. Prices are INPUTS, never hard-coded facts. [VERIFY] current prices.

CLI examples:
  python -m tools.tokcost estimate data/documents/PRJ-A-DOC-01.md
  python -m tools.tokcost cost --requests 400 --in-tokens 6000 --out-tokens 500 \
         --price-in 3 --price-out 15 --cache-hit 0.6 --cache-factor 0.1
"""
from __future__ import annotations

import argparse
from dataclasses import dataclass
from pathlib import Path


def estimate_tokens(text: str, chars_per_token: float = 4.0) -> int:
    """Heuristic token count. English prose is often around 3-4 characters per token;
    code, IDs, hex and non-Latin scripts are usually worse (more tokens). [VERIFY] by measuring."""
    if chars_per_token <= 0:
        raise ValueError("chars_per_token must be > 0")
    return max(1, round(len(text) / chars_per_token)) if text else 0


def count_tokens(text: str, encoding: str = "cl100k_base") -> tuple[int, str]:
    """Exact count if tiktoken (and its encoding file) is available, else the heuristic.
    Returns (count, method). Note: each model family has its own tokenizer; tiktoken encodings
    only match some providers. For other models use that model's tokenizer."""
    try:
        import tiktoken  # optional dependency; downloads the encoding on first use
        enc = tiktoken.get_encoding(encoding)
        return len(enc.encode(text)), f"tiktoken:{encoding}"
    except Exception:  # not installed, offline, or unknown encoding
        return estimate_tokens(text), "heuristic:4.0 chars/token"


@dataclass(frozen=True)
class Workload:
    requests_per_day: float
    in_tokens: float          # average input tokens per request (system prompt + history + context + question)
    out_tokens: float         # average output tokens per request
    price_in_per_m: float     # price per 1M input tokens (your currency)
    price_out_per_m: float    # price per 1M output tokens
    cache_hit_ratio: float = 0.0   # share of input tokens served from a prompt cache (0..1)
    cache_price_factor: float = 1.0  # cached input price as a fraction of the normal input price
    working_days: int = 22


def cost_per_request(w: Workload) -> float:
    if not 0.0 <= w.cache_hit_ratio <= 1.0:
        raise ValueError("cache_hit_ratio must be within 0..1")
    cached = w.in_tokens * w.cache_hit_ratio
    fresh = w.in_tokens - cached
    cost_in = (fresh + cached * w.cache_price_factor) * w.price_in_per_m / 1_000_000
    cost_out = w.out_tokens * w.price_out_per_m / 1_000_000
    return cost_in + cost_out


def monthly_cost(w: Workload) -> float:
    return cost_per_request(w) * w.requests_per_day * w.working_days


def report(w: Workload) -> str:
    per_req = cost_per_request(w)
    share_out = (w.out_tokens * w.price_out_per_m / 1_000_000) / per_req if per_req else 0.0
    return (f"cost/request = {per_req:.5f}\n"
            f"cost/day     = {per_req * w.requests_per_day:.2f}\n"
            f"cost/month   = {monthly_cost(w):.2f}  ({w.working_days} working days)\n"
            f"output share = {share_out:.0%} of the cost")


def main(argv: list[str] | None = None) -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    e = sub.add_parser("estimate", help="count tokens of one or more files")
    e.add_argument("files", nargs="+")
    c = sub.add_parser("cost", help="estimate the cost of a workload")
    c.add_argument("--requests", type=float, required=True)
    c.add_argument("--in-tokens", type=float, required=True)
    c.add_argument("--out-tokens", type=float, required=True)
    c.add_argument("--price-in", type=float, required=True, help="per 1M input tokens [VERIFY]")
    c.add_argument("--price-out", type=float, required=True, help="per 1M output tokens [VERIFY]")
    c.add_argument("--cache-hit", type=float, default=0.0)
    c.add_argument("--cache-factor", type=float, default=1.0)
    c.add_argument("--days", type=int, default=22)
    a = p.parse_args(argv)
    if a.cmd == "estimate":
        for f in a.files:
            text = Path(f).read_text(encoding="utf-8")
            n, method = count_tokens(text)
            print(f"{f}: {len(text)} chars, {n} tokens ({method}), {len(text) / max(n, 1):.2f} chars/token")
    else:
        print(report(Workload(a.requests, a.in_tokens, a.out_tokens, a.price_in, a.price_out,
                              a.cache_hit, a.cache_factor, a.days)))


if __name__ == "__main__":
    main()
