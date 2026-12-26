"""[PROTO] GPU memory (VRAM) sizing calculator for serving an LLM (Lab 02, reused in Lab 07).

Memory model (explicit assumptions, all estimates; measure on real hardware):
  total = weights + KV cache + overhead
  weights  = parameters x bytes per parameter (quantization)
  KV cache = 2 (K and V) x layers x kv_heads x head_dim x tokens_in_flight x bytes per element
  tokens_in_flight = context length x concurrent sequences
  overhead = runtime, activations, CUDA context: a fixed allowance (default 1.5 GiB) plus a
             percentage of weights (default 10 %). [VERIFY] per inference engine.
Usable VRAM = GPU memory x utilization cap (default 0.90).

Decode speed upper bound (one sequence, memory-bandwidth bound):
  tokens/s <= memory bandwidth / bytes read per token (about the weight size).

CLI:
  python -m tools.vram --params-b 8 --layers 32 --kv-heads 8 --head-dim 128 \
      --context 8192 --concurrent 8 --quant q4 --gpu-gib 24 --bandwidth-gbs 1000
Model shapes come from the model's config.json (num_hidden_layers, num_key_value_heads,
head_dim or hidden_size / num_attention_heads). [VERIFY] per model.
"""
from __future__ import annotations

import argparse
from dataclasses import dataclass

GIB = 1024 ** 3

# Bytes per parameter. q8/q4 include a small allowance for scales/zero-points (assumption). [VERIFY]
BYTES_PER_PARAM = {"fp32": 4.0, "fp16": 2.0, "bf16": 2.0, "fp8": 1.0, "q8": 1.06, "q4": 0.56}


@dataclass(frozen=True)
class ModelShape:
    params_b: float      # parameters in billions
    layers: int
    kv_heads: int        # key/value heads (fewer than attention heads with grouped-query attention)
    head_dim: int


@dataclass(frozen=True)
class Serving:
    context: int                 # tokens per sequence (prompt + output)
    concurrent: int              # sequences in flight at the same time
    quant: str = "fp16"          # weight format
    kv_bytes: float = 2.0        # KV cache element size (fp16 = 2; fp8 KV cache = 1)
    overhead_gib: float = 1.5
    overhead_pct: float = 0.10


def weights_gib(m: ModelShape, quant: str) -> float:
    if quant not in BYTES_PER_PARAM:
        raise ValueError(f"unknown quant {quant!r}; choose from {sorted(BYTES_PER_PARAM)}")
    return m.params_b * 1e9 * BYTES_PER_PARAM[quant] / GIB


def kv_cache_gib(m: ModelShape, s: Serving) -> float:
    return 2 * m.layers * m.kv_heads * m.head_dim * s.context * s.concurrent * s.kv_bytes / GIB


def total_gib(m: ModelShape, s: Serving) -> dict[str, float]:
    w = weights_gib(m, s.quant)
    kv = kv_cache_gib(m, s)
    ov = s.overhead_gib + s.overhead_pct * w
    return {"weights": w, "kv_cache": kv, "overhead": ov, "total": w + kv + ov}


def fits(m: ModelShape, s: Serving, gpu_gib: float, utilization: float = 0.90) -> bool:
    return total_gib(m, s)["total"] <= gpu_gib * utilization


def max_concurrent(m: ModelShape, s: Serving, gpu_gib: float, utilization: float = 0.90) -> int:
    """Largest number of concurrent sequences at this context that still fits."""
    usable = gpu_gib * utilization
    w = weights_gib(m, s.quant)
    free = usable - w - (s.overhead_gib + s.overhead_pct * w)
    per_seq = kv_cache_gib(m, Serving(s.context, 1, s.quant, s.kv_bytes))
    return max(0, int(free // per_seq)) if per_seq > 0 else 0


def decode_tokens_per_s_upper_bound(m: ModelShape, quant: str, bandwidth_gbs: float) -> float:
    """Single-stream decode ceiling: each new token reads (about) all weights once."""
    bytes_per_token = m.params_b * 1e9 * BYTES_PER_PARAM[quant]
    return bandwidth_gbs * 1e9 / bytes_per_token


def main(argv: list[str] | None = None) -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--params-b", type=float, required=True)
    p.add_argument("--layers", type=int, required=True)
    p.add_argument("--kv-heads", type=int, required=True)
    p.add_argument("--head-dim", type=int, required=True)
    p.add_argument("--context", type=int, default=8192)
    p.add_argument("--concurrent", type=int, default=1)
    p.add_argument("--quant", default="fp16", choices=sorted(BYTES_PER_PARAM))
    p.add_argument("--kv-bytes", type=float, default=2.0)
    p.add_argument("--gpu-gib", type=float, default=24.0)
    p.add_argument("--bandwidth-gbs", type=float, default=0.0, help="GPU memory bandwidth in GB/s [VERIFY]")
    a = p.parse_args(argv)
    m = ModelShape(a.params_b, a.layers, a.kv_heads, a.head_dim)
    s = Serving(a.context, a.concurrent, a.quant, a.kv_bytes)
    t = total_gib(m, s)
    for k, v in t.items():
        print(f"{k:9s} {v:7.2f} GiB")
    print(f"fits on {a.gpu_gib} GiB at 90 %: {fits(m, s, a.gpu_gib)}")
    print(f"max concurrent sequences at {a.context} tokens: {max_concurrent(m, s, a.gpu_gib)}")
    if a.bandwidth_gbs:
        print(f"decode ceiling (1 stream): {decode_tokens_per_s_upper_bound(m, a.quant, a.bandwidth_gbs):.0f} tokens/s")


if __name__ == "__main__":
    main()
