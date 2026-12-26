"""[EDU] Sampling and nondeterminism experiment (Lab 02).

Part 1 (offline): how temperature and top-p reshape a next-token distribution.
Part 2 (online, optional): send the same prompt N times to a real model through any
OpenAI-compatible endpoint and count how many distinct answers come back.

  python -m tools.sampling offline
  python -m tools.sampling online --n 10 --temperature 0      # needs NW_LLM_BASE_URL etc.
"""
from __future__ import annotations

import argparse
import math
import random
from collections import Counter


def softmax(logits: list[float], temperature: float = 1.0) -> list[float]:
    if temperature <= 0:  # temperature 0 = greedy: all mass on the argmax
        best = max(range(len(logits)), key=lambda i: logits[i])
        return [1.0 if i == best else 0.0 for i in range(len(logits))]
    scaled = [x / temperature for x in logits]
    m = max(scaled)
    exps = [math.exp(x - m) for x in scaled]  # subtract max for numerical stability
    total = sum(exps)
    return [e / total for e in exps]


def top_p_filter(probs: list[float], p: float) -> list[float]:
    """Keep the smallest set of tokens whose cumulative probability reaches p; renormalize."""
    order = sorted(range(len(probs)), key=lambda i: probs[i], reverse=True)
    keep, cum = set(), 0.0
    for i in order:
        keep.add(i)
        cum += probs[i]
        if cum >= p:
            break
    kept = [probs[i] if i in keep else 0.0 for i in range(len(probs))]
    s = sum(kept)
    return [x / s for x in kept]


def sample(probs: list[float], rng: random.Random) -> int:
    return rng.choices(range(len(probs)), weights=probs, k=1)[0]


VOCAB = ["shall", "must", "should", "may", "will"]
LOGITS = [3.0, 2.2, 1.0, 0.2, -0.5]  # made-up scores for the word after "The software ..."


def offline(seed: int = 7, draws: int = 1000) -> None:
    rng = random.Random(seed)
    for t in (0.0, 0.3, 1.0, 1.5):
        for p in (1.0, 0.9):
            probs = top_p_filter(softmax(LOGITS, t), p)
            counts = Counter(VOCAB[sample(probs, rng)] for _ in range(draws))
            dist = " ".join(f"{w}:{counts[w] / draws:.2f}" for w in VOCAB)
            print(f"T={t:<4} top_p={p:<4} {dist}")


def online(n: int, temperature: float) -> None:
    from services.common.llm import OpenAICompatLLM
    llm = OpenAICompatLLM()
    prompt = [{"role": "user", "content": "In one sentence: what does an insulation check before "
                                          "closing DC contactors protect against?"}]
    answers = Counter()
    for _ in range(n):
        answers[(llm.chat(prompt, temperature=temperature).content or "").strip()] += 1
    print(f"{len(answers)} distinct answers out of {n} at temperature {temperature}")
    for text, k in answers.most_common(3):
        print(f"  x{k}: {text[:120]}")


def main(argv: list[str] | None = None) -> None:
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("offline")
    o = sub.add_parser("online")
    o.add_argument("--n", type=int, default=10)
    o.add_argument("--temperature", type=float, default=0.0)
    a = p.parse_args(argv)
    offline() if a.cmd == "offline" else online(a.n, a.temperature)


if __name__ == "__main__":
    main()
