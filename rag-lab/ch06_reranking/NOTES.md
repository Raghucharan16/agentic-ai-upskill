# Ch06 — Reranking

## Concept
- **Bi-encoder** (ch01): embeds query and doc separately → fast, can search millions, but no word-level interaction.
- **Cross-encoder**: feeds `(query, doc)` together through one transformer → much more accurate relevance score, but must run per pair → too slow for the whole corpus.
- **Two-stage retrieval**: cheap retriever gets top 20–50 (high *recall*), cross-encoder reorders and keeps top 3–5 (high *precision*).
- Options: `ms-marco-MiniLM` (local, small), `BAAI/bge-reranker-v2-m3`, Cohere Rerank, Jina reranker, or an LLM as reranker (expensive).

## Code snippets

**Two-stage: retrieve wide, rerank narrow**
```python
from sentence_transformers import CrossEncoder
ce = CrossEncoder("cross-encoder/ms-marco-MiniLM-L-6-v2")

candidates = hybrid.search(q, k=50)
scores = ce.predict([(q, c["text"]) for c in candidates])
top5 = [candidates[i] for i in np.argsort(-scores)[:5]]
```

**LLM listwise rerank (RankGPT-style prompt)**
```python
prompt = ("Rank these passages by relevance to the question. "
          "Reply with ids only, best first, e.g. [3] > [1] > [2].\n"
          + "\n".join(f"[{i}] {c['text']}" for i, c in enumerate(candidates)))
```

## Read
- Sentence-Transformers docs: "Retrieve & Re-Rank"
- Pinecone learn: "Rerankers and two-stage retrieval"

## Run
`python ch06_reranking/rerank.py`

## Exercises
1. Print the cross-encoder scores next to the dense scores — how often does the order change?
2. Measure latency of reranking 10 vs 50 candidates.
3. Try `BAAI/bge-reranker-base` via `RERANK_MODEL` in `.env`.

## State of the art (2026)
- **Cross-encoders**: bge-reranker-v2-m3 / gemma variants, mxbai-rerank, Jina Reranker v2, and hosted **Cohere Rerank 3.5** / **Voyage rerank**.
- **LLM rerankers**: pointwise ("score 0-10"), pairwise, or **listwise** (RankGPT, RankZephyr, FIRST). Best quality, but highest latency and cost.
- **Late interaction as a reranker**: ColBERT MaxSim over the candidates (see ch05).
- **Instruction-following rerankers**: they accept "prefer recent docs" or "prefer official policy" as instructions.
- Typical setup: retrieve 50-100 -> cross-encoder -> 5-10. Add an LLM reranker only if evals show a gain worth the cost.
