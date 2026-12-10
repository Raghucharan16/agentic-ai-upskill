# %% [markdown]
# # Ch10 — Self-correcting RAG loop (retrieve -> grade -> rewrite -> retry)

# %%
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from common.chunking import chunk_corpus
from common.data import load_corpus
from common.llm import chat
from common.retrievers import HybridRetriever, rerank

MAX_TRIES = 3
retriever = HybridRetriever(chunk_corpus(load_corpus(), size=300))


def grade(question, chunk):
    verdict = chat(
        f"Does this passage help answer the question? Reply only 'yes' or 'no'.\n\n"
        f"Question: {question}\nPassage: {chunk['text']}"
    )
    return verdict.strip().lower().startswith("yes")


def rewrite(question, attempt):
    return chat(
        f"The search query below found no useful documents in a bus company's policy handbook. "
        f"Rewrite it as a better keyword search query (attempt {attempt}). Return only the query.\n\n{question}"
    ).strip()


def agentic_answer(question):
    query = question
    for attempt in range(1, MAX_TRIES + 1):
        hits = rerank(query, retriever.search(query, k=20), k=4)
        relevant = [h for h in hits if grade(question, h)]
        print(f"  try {attempt}: query={query!r} relevant={[h['id'] for h in relevant]}")
        if relevant:
            context = "\n\n".join(f"[{h['id']}] {h['text']}" for h in relevant)
            return chat(
                f"<context>\n{context}\n</context>\n\nQuestion: {question}",
                system="Answer only from the context and cite chunk ids in [brackets].",
            )
        query = rewrite(query, attempt)
    return "I couldn't find this in the handbook."


# %%
if __name__ == "__main__":
    q = " ".join(sys.argv[1:]) or "my toddler is 4, does she need her own ticket?"
    print("Q:", q)
    print("A:", agentic_answer(q))
