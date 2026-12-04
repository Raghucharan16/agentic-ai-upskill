# %% [markdown]
# # Ch01 — Embeddings and cosine similarity

# %%
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np

from common.llm import embed

# %% Implement cosine similarity yourself
def cosine(a, b):
    return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)))


sentences = [
    "How do I get my money back for a cancelled ticket?",
    "Refund policy for ticket cancellations",
    "The coach has USB-C chargers at every seat",
    "Can I charge my phone on the bus?",
    "The bank cancelled my card",  # shares words with #0, different meaning
]
vecs = embed(sentences)
print("vector shape:", vecs.shape)

# %% Similarity matrix
sim = vecs @ vecs.T  # normalised => dot product == cosine
print("\nsimilarity matrix:")
for i, s in enumerate(sentences):
    print(f"{i}: " + " ".join(f"{x:5.2f}" for x in sim[i]) + f"   {s[:45]}")

assert abs(cosine(vecs[0], vecs[1]) - sim[0, 1]) < 1e-5

# %% Tiny semantic search
query = "phone charging on board"
scores = vecs @ embed([query])[0]
print(f"\nquery: {query!r}")
for i in np.argsort(-scores):
    print(f"  {scores[i]:.3f}  {sentences[i]}")
