# %% [markdown]
# # Ch02 — Chunking strategies compared

# %%
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from common.chunking import fixed_chunks, recursive_chunks
from common.data import load_corpus
from common.llm import embed

doc = next(d for d in load_corpus() if d["source"] == "refunds.md")["text"]


def show(name, chunks):
    print(f"\n=== {name}: {len(chunks)} chunks ===")
    for c in chunks:
        print(f"[{len(c):3d}] {c[:90].replace(chr(10), ' | ')}...")


# %% 1. Fixed size, no overlap — watch sentences get cut
show("fixed 200", fixed_chunks(doc, 200))

# %% 2. Fixed size with overlap
show("fixed 200 / overlap 50", fixed_chunks(doc, 200, overlap=50))

# %% 3. Recursive (respects headings / paragraphs)
show("recursive 300", recursive_chunks(doc, 300))


# %% 4. Semantic chunking — YOUR TURN
def semantic_chunks(text, threshold=0.6):
    """Split into sentences, start a new chunk when adjacent similarity < threshold."""
    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+|\n+", text) if s.strip()]
    vecs = embed(sentences)
    chunks, current = [], [sentences[0]]
    for i in range(1, len(sentences)):
        if float(vecs[i] @ vecs[i - 1]) < threshold:
            chunks.append(" ".join(current))
            current = []
        current.append(sentences[i])
    chunks.append(" ".join(current))
    return chunks


show("semantic 0.6", semantic_chunks(doc))
# Try thresholds 0.4 / 0.7 and see how chunk count changes.
