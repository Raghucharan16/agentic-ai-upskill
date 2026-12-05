# %% [markdown]
# # Ch03 — Build a vector store, then use Chroma

# %%
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np

from common.chunking import chunk_corpus
from common.data import load_corpus
from common.llm import embed

chunks = chunk_corpus(load_corpus(), size=300)
print(f"{len(chunks)} chunks")


# %% 1. Minimal brute-force store
class NumpyStore:
    def __init__(self):
        self.vecs, self.items = None, []

    def add(self, items):
        v = embed(i["text"] for i in items)
        self.vecs = v if self.vecs is None else np.vstack([self.vecs, v])
        self.items += items

    def search(self, query, k=3, where=None):
        scores = self.vecs @ embed([query])[0]
        order = np.argsort(-scores)
        hits = [(self.items[i], float(scores[i])) for i in order]
        if where:  # post-filter on metadata
            hits = [h for h in hits if all(h[0].get(key) == val for key, val in where.items())]
        return hits[:k]


store = NumpyStore()
store.add(chunks)
q = "what if my bus gets cancelled by the company"
for item, score in store.search(q):
    print(f"{score:.3f}  {item['id']}")

# %% 2. Same thing with Chroma (persistent, HNSW index)
import chromadb

client = chromadb.PersistentClient(path=str(Path(__file__).parent / ".chroma"))
col = client.get_or_create_collection("acme", metadata={"hnsw:space": "cosine"})
col.upsert(  # upsert + stable ids => re-running doesn't duplicate
    ids=[c["id"] for c in chunks],
    documents=[c["text"] for c in chunks],
    embeddings=embed(c["text"] for c in chunks).tolist(),
    metadatas=[{"source": c["source"]} for c in chunks],
)
res = col.query(query_embeddings=embed([q]).tolist(), n_results=3)
for id_, dist in zip(res["ids"][0], res["distances"][0]):
    print(f"{1 - dist:.3f}  {id_}")  # cosine distance -> similarity

# %% 3. Metadata filter
res = col.query(query_embeddings=embed(["points"]).tolist(), n_results=2, where={"source": "loyalty.md"})
print(res["ids"][0])
