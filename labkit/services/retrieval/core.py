"""[PROTO] Hybrid retrieval for the fictional Northwind specification documents.

Pipeline:  parse front matter -> chunk by headings -> index (BM25 + vectors) -> search with project filter
           -> reciprocal rank fusion (RRF) -> top-k with doc_id/section for citations.

Key design decision (ADR in lab 05): the access filter is applied to the CANDIDATE SET before ranking.
A chunk the user may not see is never scored, never returned, never sent to a model.
"""
from __future__ import annotations

import hashlib
import json
import math
import re
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Protocol

import numpy as np
from rank_bm25 import BM25Okapi

TOKEN = re.compile(r"[A-Za-z0-9]+(?:-[A-Za-z0-9]+)*")


def tokenize(text: str) -> list[str]:
    # keep IDs like PRJ-A-SWR-004 as one token (keyword search must match them exactly)
    return [t.lower() for t in TOKEN.findall(text)]


# ---------------------------------------------------------------------------------------------
# Chunking
# ---------------------------------------------------------------------------------------------
@dataclass
class Chunk:
    chunk_id: str
    doc_id: str
    project: str
    section: str
    text: str
    classification: str = "confidential"
    version: str = "1"


def parse_front_matter(md: str) -> tuple[dict, str]:
    if not md.startswith("---"):
        return {}, md
    _, fm, body = md.split("---", 2)
    meta = {}
    for line in fm.strip().splitlines():
        k, _, v = line.partition(":")
        meta[k.strip()] = v.strip()
    return meta, body


def chunk_markdown(md: str, max_chars: int = 1200) -> list[Chunk]:
    """Split on headings (structure-aware). Each chunk keeps its heading path for citation."""
    meta, body = parse_front_matter(md)
    doc_id, project = meta.get("doc_id", "unknown"), meta.get("project", "unknown")
    chunks: list[Chunk] = []
    path: list[str] = []
    buf: list[str] = []

    def flush() -> None:
        text = "\n".join(buf).strip()
        if text:
            section = " > ".join(path) or "(top)"
            for i in range(0, len(text), max_chars):        # hard cap for very long sections
                part = text[i:i + max_chars]
                n = len(chunks)
                chunks.append(Chunk(f"{doc_id}#{n:03d}", doc_id, project, section, part,
                                    meta.get("classification", "confidential"), meta.get("version", "1")))
        buf.clear()

    for line in body.splitlines():
        m = re.match(r"^(#{1,6})\s+(.*)", line)
        if m:
            flush()
            level = len(m.group(1))
            path[:] = path[: level - 1] + [m.group(2).strip()]
        else:
            buf.append(line)
    flush()
    return chunks


# ---------------------------------------------------------------------------------------------
# Embeddings (pluggable)
# ---------------------------------------------------------------------------------------------
class Embedder(Protocol):
    def embed(self, texts: list[str]) -> np.ndarray: ...


class HashingEmbedder:
    """Offline, deterministic stand-in for a real embedding model (tests and first runs).
    It captures word overlap, not meaning: good enough to wire the pipeline, NOT for quality claims."""

    def __init__(self, dim: int = 512):
        self.dim = dim

    def embed(self, texts: list[str]) -> np.ndarray:
        out = np.zeros((len(texts), self.dim), dtype=np.float32)
        for i, t in enumerate(texts):
            for tok in tokenize(t):
                h = int(hashlib.md5(tok.encode()).hexdigest(), 16)
                out[i, h % self.dim] += 1.0 if (h >> 8) % 2 else -1.0
        norms = np.linalg.norm(out, axis=1, keepdims=True)
        return out / np.where(norms == 0, 1, norms)


class SentenceTransformerEmbedder:
    """Real semantic embeddings. pip install sentence-transformers.
    [VERIFY 2026-12] model id, license, max input length and required query/passage prefixes."""

    def __init__(self, model_id: str = "<embedding-model>"):
        from sentence_transformers import SentenceTransformer
        self.model = SentenceTransformer(model_id)

    def embed(self, texts: list[str]) -> np.ndarray:
        return np.asarray(self.model.encode(texts, normalize_embeddings=True), dtype=np.float32)


# ---------------------------------------------------------------------------------------------
# Index and search
# ---------------------------------------------------------------------------------------------
def rrf(rankings: list[list[int]], k: int = 60) -> dict[int, float]:
    """Reciprocal rank fusion: score = sum 1/(k + rank). Robust because it ignores raw score scales."""
    scores: dict[int, float] = {}
    for ranking in rankings:
        for rank, idx in enumerate(ranking, start=1):
            scores[idx] = scores.get(idx, 0.0) + 1.0 / (k + rank)
    return scores


class HybridIndex:
    def __init__(self, chunks: list[Chunk], embedder: Embedder):
        self.chunks = chunks
        self.embedder = embedder
        self.bm25 = BM25Okapi([tokenize(c.section + " " + c.text) for c in chunks])
        self.vectors = embedder.embed([c.section + "\n" + c.text for c in chunks])

    @classmethod
    def from_dir(cls, docs_dir: Path, embedder: Embedder | None = None) -> "HybridIndex":
        chunks: list[Chunk] = []
        for p in sorted(docs_dir.glob("*.md")):
            chunks += chunk_markdown(p.read_text(encoding="utf-8"))
        return cls(chunks, embedder or HashingEmbedder())

    def save(self, out_dir: Path) -> None:
        out_dir.mkdir(parents=True, exist_ok=True)
        (out_dir / "chunks.json").write_text(json.dumps([asdict(c) for c in self.chunks], indent=1))
        np.save(out_dir / "vectors.npy", self.vectors)

    def search(self, query: str, allowed_projects: list[str], k: int = 5, candidates: int = 30,
               mode: str = "hybrid") -> list[dict]:
        # 1. ACCESS FILTER FIRST: candidate set = only chunks the user may see
        allowed = [i for i, c in enumerate(self.chunks) if c.project in allowed_projects]
        if not allowed:
            return []
        # 2. keyword ranking (BM25) inside the allowed set
        bm = self.bm25.get_scores(tokenize(query))
        kw_rank = sorted(allowed, key=lambda i: bm[i], reverse=True)[:candidates]
        kw_rank = [i for i in kw_rank if bm[i] > 0]
        # 3. vector ranking inside the allowed set
        qv = self.embedder.embed([query])[0]
        sims = self.vectors @ qv
        vec_rank = sorted(allowed, key=lambda i: sims[i], reverse=True)[:candidates]
        # 4. fuse
        if mode == "bm25":
            fused = {i: 1.0 / (60 + r) for r, i in enumerate(kw_rank, 1)}
        elif mode == "vector":
            fused = {i: 1.0 / (60 + r) for r, i in enumerate(vec_rank, 1)}
        else:
            fused = rrf([kw_rank, vec_rank])
        top = sorted(fused, key=fused.get, reverse=True)[:k]
        return [{**asdict(self.chunks[i]), "score": round(fused[i], 5)} for i in top]


# ---------------------------------------------------------------------------------------------
# Retrieval evaluation (recall@k, MRR)
# ---------------------------------------------------------------------------------------------
def recall_at_k(results: list[dict], relevant_docs: set[str]) -> float:
    found = {r["doc_id"] for r in results} & relevant_docs
    return len(found) / len(relevant_docs) if relevant_docs else 1.0


def mrr(results: list[dict], relevant_docs: set[str]) -> float:
    for rank, r in enumerate(results, start=1):
        if r["doc_id"] in relevant_docs:
            return 1.0 / rank
    return 0.0


def evaluate(index: HybridIndex, testset: list[dict], users: dict[str, dict], k: int = 5,
             mode: str = "hybrid") -> dict:
    rec, rr, leaks = [], [], 0
    for case in testset:
        allowed = users[case["user"]]["projects"]
        res = index.search(case["query"], allowed, k=k, mode=mode)
        leaks += sum(1 for r in res if r["project"] not in allowed)
        if case.get("relevant_docs"):
            rel = set(case["relevant_docs"])
            rec.append(recall_at_k(res, rel))
            rr.append(mrr(res, rel))
    n = max(1, len(rec))
    return {"mode": mode, "k": k, "cases": len(testset), "recall_at_k": round(sum(rec) / n, 3),
            "mrr": round(sum(rr) / n, 3), "leaks": leaks}
