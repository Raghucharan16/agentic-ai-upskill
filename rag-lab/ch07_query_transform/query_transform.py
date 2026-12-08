# %% [markdown]
# # Ch07 — Multi-query and HyDE

# %%
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np

from common.chunking import chunk_corpus
from common.data import load_corpus
from common.llm import chat, embed
from common.retrievers import DenseRetriever, rrf

chunks = chunk_corpus(load_corpus(), size=300)
dense = DenseRetriever(chunks)


# %% Multi-query: paraphrase, retrieve each, fuse with RRF
def multi_query(question, n=3):
    out = chat(
        f"Write {n} different search queries for this question, one per line, no numbering:\n{question}",
        temperature=0.7,
    )
    return [question] + [line.strip("-• ").strip() for line in out.splitlines() if line.strip()][:n]


def multi_query_search(question, k=3):
    queries = multi_query(question)
    print("  queries:", queries)
    return rrf([dense.search(q, k=10) for q in queries])[:k]


# %% HyDE: embed a hypothetical answer instead of the question
def hyde_search(question, k=3):
    fake = chat(f"Write a short passage from a bus company policy that answers: {question}")
    print("  hypothetical doc:", fake[:120].replace("\n", " "), "...")
    scores = dense.vecs @ embed([fake])[0]
    return [chunks[i] for i in np.argsort(-scores)[:k]]


# %%
for q in ["my kid is 3, do I pay for him?", "the electric bus — how far before it needs juice?"]:
    print(f"\nQ: {q}")
    print("  plain :", [c["id"] for c in dense.search(q, 3)])
    print("  multi :", [c["id"] for c in multi_query_search(q)])
    print("  hyde  :", [c["id"] for c in hyde_search(q)])
