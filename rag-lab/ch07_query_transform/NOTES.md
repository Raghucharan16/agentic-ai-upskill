# Ch07 — Query transformation

## Concept
User queries are short, vague, or phrased differently from the docs. Fix the *query* instead of the index:

| Technique | How | When |
|---|---|---|
| **Rewrite** | LLM rewrites the question into a clear search query | chatty / conversational input |
| **Multi-query** | LLM generates 3–5 paraphrases, retrieve for each, fuse with RRF | vocabulary mismatch |
| **HyDE** | LLM writes a *hypothetical answer*; embed that instead of the question | question ≠ answer phrasing |
| **Decomposition** | split "compare X and Y" into sub-questions | multi-hop questions |
| **Step-back** | ask a more general question first | needs background |

Cost: each technique adds an LLM call (latency + tokens). Measure it in ch08 before keeping it.

## Code snippets

**Multi-query + RRF (RAG-Fusion)**
```python
queries = [q] + chat(f"Write 3 search queries for: {q}").splitlines()
fused = rrf([dense.search(x, k=10) for x in queries])[:5]
```

**HyDE: search with a fake answer**
```python
fake = chat(f"Write a short policy passage that answers: {q}")
hits = dense.search_by_vector(embed([fake])[0], k=5)
```

**Conversational rewrite**
```python
standalone = chat(f"Chat history:\n{history}\n\nRewrite the last question "
                  f"so it makes sense on its own: {q}")
```

## Read
- Gao et al. 2022, "Precise Zero-Shot Dense Retrieval without Relevance Labels" (HyDE)
- LangChain docs: MultiQueryRetriever
- Zheng et al. 2023, "Take a Step Back" (step-back prompting)

## Run
`python ch07_query_transform/query_transform.py`

## Exercises
1. Implement decomposition for "Compare the luggage and pet rules".
2. For conversational RAG: rewrite a follow-up ("and for kids?") using chat history.

## State of the art (2026)
- **RAG-Fusion**: multi-query + RRF, which is this chapter combined with ch05.
- **HyDE** and query2doc: generate a pseudo-answer and search with that.
- **Decomposition / multi-hop**: least-to-most prompting, IRCoT (retrieve between reasoning steps).
- **Step-back prompting** for questions that need background knowledge.
- **Self-query / filter extraction**: the LLM outputs `{query, filters}`, e.g. `source=loyalty.md`.
- **Conversational rewriting**: turn a follow-up into a standalone question using chat history. This is mandatory for chat RAG.
- **Routing**: pick an index, a tool or no retrieval at all, by intent (the bridge to ch10).
- **Learned rewriters**: small models trained with RL on retrieval reward (e.g. DeepRetrieval-style).
