# rag-lab — RAG study chapters (Weeks 1–3)

Each chapter is a folder with two things:

- `NOTES.md` — the concept: what to read, what to understand, questions to answer in your own words.
- one or more `.py` scripts — the implementation. They use `# %%` cell markers, so VS Code / PyCharm / Jupyter (via Jupytext) open them as **notebooks** you can run cell by cell, while git still diffs them as plain Python.

- `chXX_*.pdf` — the same notes as a PDF, with short code snippets, for reading and revision. `NOTES.md` is the source; after editing it, run `python tools/build_pdfs.py` to rebuild the PDFs (the chapters you build are also combined into `pdf/RAG_Study_Notes.pdf`, one handbook for revision).

Workflow per chapter: **read NOTES.md → run the script → do the exercises → write 3–5 lines in `LEARNING_LOG.md`.**

## Chapter map

| # | Chapter | Concept | You build | Week |
|---|---|---|---|---|
| 01 | [Embeddings](ch01_embeddings/) | vectors, cosine similarity, embedding models | similarity search over sentences | 1 |
| 02 | [Chunking](ch02_chunking/) | fixed, overlap, recursive, semantic | 3 chunkers + comparison | 1 |
| 03 | [Vector stores](ch03_vector_store/) | brute-force vs ANN, metadata | NumPy store, then Chroma | 1 |
| 04 | [Naive RAG](ch04_naive_rag/) | retrieve → augment → generate, citations | end-to-end Q&A | 1 |
| 05 | [Hybrid search](ch05_hybrid_search/) | BM25 vs dense, Reciprocal Rank Fusion | hybrid retriever | 2 |
| 06 | [Reranking](ch06_reranking/) | bi-encoder vs cross-encoder | retrieve-50 → rerank-5 | 2 |
| 07 | [Query transformation](ch07_query_transform/) | multi-query, HyDE, rewriting | query rewriters | 2 |
| 08 | [Evaluation](ch08_evaluation/) | hit@k, MRR, faithfulness, Ragas/DeepEval | eval harness comparing ch04–07 | 2–3 |
| 09 | [Advanced retrieval](ch09_advanced_retrieval/) | parent-child, contextual headers, metadata filters | small-to-big retriever | 3 |
| 10 | [Agentic RAG](ch10_agentic_rag/) | grade → rewrite → retry loop | self-correcting RAG (bridge to `agents/`) | 3 |

## Setup

```powershell
cd rag-lab
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env   # then put your Groq / OpenAI key in .env
```

Run any chapter from the `rag-lab` folder:

```powershell
python ch01_embeddings/embeddings_basics.py
```

- Embeddings, BM25 and reranking run **locally** (sentence-transformers) — free.
- Generation uses any **OpenAI-compatible** API (Groq by default). Set `LLM_BASE_URL`, `LLM_API_KEY`, `LLM_MODEL` in `.env`.

## Shared code

- `common/` — helpers you "graduate" code into once a chapter is done (`llm.py`, `data.py`, `chunking.py`, `retrievers.py`). Try writing each piece yourself in the chapter first, then compare.
- `data/corpus/` — a small fictional handbook (Acme Transit) so results are easy to reason about. Swap in your own docs once things work.
- `data/eval_set.jsonl` — question / expected source / reference answer, used from ch08 onward.
