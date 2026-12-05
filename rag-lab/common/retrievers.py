"""Reference retrievers (graduated from ch03, ch05, ch06). Each returns a ranked list of chunk dicts."""
import os
from functools import lru_cache

import numpy as np

from common.llm import embed


class DenseRetriever:
    def __init__(self, chunks):
        self.chunks = chunks
        self.vecs = embed(c["text"] for c in chunks)

    def search(self, query, k=5):
        scores = self.vecs @ embed([query])[0]
        return [self.chunks[i] for i in np.argsort(-scores)[:k]]


class BM25Retriever:
    def __init__(self, chunks):
        from rank_bm25 import BM25Okapi

        self.chunks = chunks
        self.bm25 = BM25Okapi([_tok(c["text"]) for c in chunks])

    def search(self, query, k=5):
        scores = self.bm25.get_scores(_tok(query))
        return [self.chunks[i] for i in np.argsort(-scores)[:k]]


def _tok(text):
    return [w.strip(".,:;!?()\"'").lower() for w in text.split() if w.strip(".,:;!?()\"'")]


def rrf(rankings, k=60):
    """Reciprocal Rank Fusion: score(d) = sum over lists of 1 / (k + rank)."""
    scores, by_id = {}, {}
    for ranking in rankings:
        for rank, c in enumerate(ranking, start=1):
            scores[c["id"]] = scores.get(c["id"], 0) + 1 / (k + rank)
            by_id[c["id"]] = c
    return [by_id[i] for i in sorted(scores, key=scores.get, reverse=True)]


class HybridRetriever:
    def __init__(self, chunks):
        self.dense, self.sparse = DenseRetriever(chunks), BM25Retriever(chunks)

    def search(self, query, k=5, fetch=20):
        return rrf([self.dense.search(query, fetch), self.sparse.search(query, fetch)])[:k]


@lru_cache
def _cross_encoder():
    from sentence_transformers import CrossEncoder

    return CrossEncoder(os.getenv("RERANK_MODEL", "cross-encoder/ms-marco-MiniLM-L-6-v2"))


def rerank(query, chunks, k=5):
    scores = _cross_encoder().predict([(query, c["text"]) for c in chunks])
    return [chunks[i] for i in np.argsort(-scores)[:k]]
