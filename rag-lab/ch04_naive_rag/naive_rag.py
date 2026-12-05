# %% [markdown]
# # Ch04 — Naive RAG: retrieve -> augment -> generate

# %%
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from common.chunking import chunk_corpus
from common.data import load_corpus
from common.llm import chat
from common.retrievers import DenseRetriever

SYSTEM = (
    "You answer questions about Acme Transit using ONLY the provided context. "
    "Cite the chunk ids you used in square brackets, e.g. [refunds.md#1]. "
    "If the context does not contain the answer, say \"I don't know\"."
)


def build_prompt(question, hits):
    context = "\n\n".join(f"[{h['id']}]\n{h['text']}" for h in hits)
    return f"<context>\n{context}\n</context>\n\nQuestion: {question}"


def answer(question, retriever, k=3, verbose=True):
    hits = retriever.search(question, k=k)
    if verbose:
        print("retrieved:", [h["id"] for h in hits])
    return chat(build_prompt(question, hits), system=SYSTEM)


# %%
if __name__ == "__main__":
    retriever = DenseRetriever(chunk_corpus(load_corpus(), size=300))
    q = " ".join(sys.argv[1:]) or "Can I bring my dog on the bus?"
    print("Q:", q)
    print("A:", answer(q, retriever))
