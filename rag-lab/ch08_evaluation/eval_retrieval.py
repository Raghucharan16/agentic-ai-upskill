# %% [markdown]
# # Ch08a — Retrieval metrics: hit@k and MRR across retrievers

# %%
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from common.chunking import chunk_corpus
from common.data import load_corpus, load_eval_set
from common.retrievers import BM25Retriever, DenseRetriever, HybridRetriever, rerank

K = 3
chunks = chunk_corpus(load_corpus(), size=300)
evalset = load_eval_set()

dense, bm25, hybrid = DenseRetriever(chunks), BM25Retriever(chunks), HybridRetriever(chunks)
systems = {
    "dense": lambda q: dense.search(q, K),
    "bm25": lambda q: bm25.search(q, K),
    "hybrid": lambda q: hybrid.search(q, K),
    "hybrid+rerank": lambda q: rerank(q, hybrid.search(q, 20), K),
}


# %%
def score(system):
    hits, rr = 0, 0.0
    for ex in evalset:
        sources = [c["source"] for c in system(ex["question"])]
        if ex["source"] in sources:
            hits += 1
            rr += 1 / (sources.index(ex["source"]) + 1)
    return hits / len(evalset), rr / len(evalset)


print(f"{'system':15s} hit@{K}   MRR")
for name, fn in systems.items():
    hit, mrr = score(fn)
    print(f"{name:15s} {hit:.2f}   {mrr:.2f}")
