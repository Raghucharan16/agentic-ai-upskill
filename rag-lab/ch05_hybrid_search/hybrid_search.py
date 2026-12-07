# %% [markdown]
# # Ch05 — Dense vs BM25 vs Hybrid (RRF)

# %%
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from common.chunking import chunk_corpus
from common.data import load_corpus
from common.retrievers import BM25Retriever, DenseRetriever, HybridRetriever

chunks = chunk_corpus(load_corpus(), size=300)
retrievers = {
    "dense": DenseRetriever(chunks),
    "bm25": BM25Retriever(chunks),
    "hybrid": HybridRetriever(chunks),
}

queries = [
    "money back if I don't travel",  # paraphrase -> dense should win
    "Gold tier free date change",  # exact terms -> bm25 strong
    "80 km/h",  # number -> bm25
    "is my kid allowed to travel alone",
]

# %%
for q in queries:
    print(f"\nQ: {q}")
    for name, r in retrievers.items():
        print(f"  {name:7s} {[h['id'] for h in r.search(q, k=3)]}")
