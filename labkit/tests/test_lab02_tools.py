"""Offline tests for Lab 02 tools. Values are arbitrary test inputs, not real prices or GPU specs."""
import random

import pytest

from tools.sampling import sample, softmax, top_p_filter
from tools.tokcost import Workload, cost_per_request, estimate_tokens, monthly_cost
from tools.vram import (ModelShape, Serving, decode_tokens_per_s_upper_bound, fits, kv_cache_gib,
                        max_concurrent, total_gib, weights_gib)

M8B = ModelShape(params_b=8, layers=32, kv_heads=8, head_dim=128)  # typical 8B shape, for testing only


def test_estimate_tokens_heuristic():
    assert estimate_tokens("") == 0
    assert estimate_tokens("a" * 400) == 100
    with pytest.raises(ValueError):
        estimate_tokens("x", 0)


def test_cost_without_cache():
    w = Workload(100, 1_000_000, 0, price_in_per_m=2.0, price_out_per_m=10.0)
    assert cost_per_request(w) == pytest.approx(2.0)
    assert monthly_cost(w) == pytest.approx(2.0 * 100 * 22)


def test_cache_reduces_input_cost():
    base = Workload(1, 10_000, 500, 3.0, 15.0)
    cached = Workload(1, 10_000, 500, 3.0, 15.0, cache_hit_ratio=0.8, cache_price_factor=0.1)
    assert cost_per_request(cached) < cost_per_request(base)
    with pytest.raises(ValueError):
        cost_per_request(Workload(1, 1, 1, 1, 1, cache_hit_ratio=1.5))


def test_weights_and_kv():
    assert weights_gib(M8B, "fp16") == pytest.approx(8e9 * 2 / 1024**3)
    # 2 * 32 * 8 * 128 * 8192 * 1 * 2 bytes = 1 GiB exactly
    assert kv_cache_gib(M8B, Serving(context=8192, concurrent=1)) == pytest.approx(1.0)
    assert kv_cache_gib(M8B, Serving(8192, 4)) == pytest.approx(4.0)


def test_quantization_changes_fit():
    s = Serving(context=8192, concurrent=4, quant="fp16")
    assert not fits(M8B, s, gpu_gib=16)
    assert fits(M8B, Serving(8192, 4, quant="q4"), gpu_gib=16)
    t = total_gib(M8B, s)
    assert t["total"] == pytest.approx(t["weights"] + t["kv_cache"] + t["overhead"])


def test_max_concurrent_consistent_with_fits():
    s = Serving(context=8192, concurrent=1, quant="q4")
    n = max_concurrent(M8B, s, gpu_gib=24)
    assert n > 0
    assert fits(M8B, Serving(8192, n, "q4"), 24)
    assert not fits(M8B, Serving(8192, n + 1, "q4"), 24)


def test_decode_ceiling():
    assert decode_tokens_per_s_upper_bound(M8B, "fp16", 1000) == pytest.approx(1000e9 / 16e9)


def test_softmax_temperature_and_top_p():
    logits = [3.0, 1.0, 0.0]
    assert softmax(logits, 0) == [1.0, 0.0, 0.0]
    assert sum(softmax(logits, 1.0)) == pytest.approx(1.0)
    assert softmax(logits, 0.5)[0] > softmax(logits, 2.0)[0]   # low T sharpens
    filtered = top_p_filter(softmax(logits, 1.0), 0.5)
    assert filtered[1] == 0.0 and filtered[0] == pytest.approx(1.0)


def test_sampling_is_reproducible_with_seed():
    probs = softmax([1.0, 0.9, 0.8], 1.0)
    a = [sample(probs, random.Random(1)) for _ in range(5)]
    b = [sample(probs, random.Random(1)) for _ in range(5)]
    assert a == b
