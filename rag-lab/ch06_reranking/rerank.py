# %% [markdown]
# # Ch06 — Two-stage retrieval: hybrid top-20 -> cross-encoder top-3

# %%
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from common.chunking import chunk_corpus
from common.data import load_corpus
from common.retrievers import HybridRetriever, _cross_encoder, rerank

chunks = chunk_corpus(load_corpus(), size=300)
hybrid = HybridRetriever(chunks)

# %%
for q in ["what do I get if Acme cancels the trip", "is my small dog ok on board", "kid ticket rules"]:
    candidates = hybrid.search(q, k=20)
    t = time.perf_counter()
    top = rerank(q, candidates, k=3)
    ms = (time.perf_counter() - t) * 1000
    print(f"\nQ: {q}")
    print("  before:", [c["id"] for c in candidates[:3]])
    print(f"  after : {[c['id'] for c in top]}  ({ms:.0f} ms for {len(candidates)} pairs)")

# %% Look at raw cross-encoder scores
q = "is my small dog ok on board"
pairs = [(q, c["text"]) for c in chunks]
for score, c in sorted(zip(_cross_encoder().predict(pairs), chunks), key=lambda x: -x[0])[:5]:
    print(f"{score:7.2f}  {c['id']}")
