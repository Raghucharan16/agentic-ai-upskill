# Ch09 — Advanced retrieval

## Concept
- **Parent-child / small-to-big**: index *small* chunks (sharp embeddings), but return their *parent* section to the LLM (full context). LlamaIndex: `AutoMergingRetriever`, LangChain: `ParentDocumentRetriever`.
- **Contextual chunk headers**: prepend doc title + section heading to every chunk before embedding, so "Vouchers expire after 90 days" knows it is about *Acme-cancelled trips*.
- **Contextual retrieval** (Anthropic, 2024): an LLM writes a 1–2 sentence context for each chunk; embed `context + chunk` for both dense and BM25. Reported large drops in retrieval failures, especially combined with reranking.
- **Metadata filtering / self-query**: LLM extracts filters ("loyalty docs only") from the question.
- **Sentence-window retrieval**: embed single sentences, return ±N neighbours.
- Beyond this: **GraphRAG / LightRAG** (entity graphs for global questions), **ColBERT** (late interaction).

## Code snippets

**Contextual chunk header**
```python
text_to_embed = f"{doc_title} > {section}: {chunk}"
```

**Small-to-big: search children, return parents**
```python
child_hits = search(children, q, k=10)
parent_ids = list(dict.fromkeys(c["parent"] for c in child_hits))[:2]
context = [parents[p] for p in parent_ids]
```

**Contextual Retrieval (LLM writes the context once per chunk)**
```python
ctx = chat(f"<document>{doc}</document>\nHere is a chunk: <chunk>{chunk}</chunk>\n"
           "Give 1-2 sentences situating this chunk in the document.")
index(ctx + "\n" + chunk)     # for BOTH the dense and the BM25 index
```

## Read
- Anthropic engineering blog: "Introducing Contextual Retrieval"
- LlamaIndex docs: Auto-Merging Retriever, Sentence Window Retriever
- Microsoft GraphRAG paper intro (for awareness)

## Run
`python ch09_advanced_retrieval/parent_child.py`

## Exercises
1. Implement LLM-generated contextual retrieval (one `chat` call per chunk, cache results to JSON) and score it in ch08.
2. Implement sentence-window retrieval.
3. Contribution link: llama_index #23679 (property graph upserts).

## State of the art (2026)
- **Contextual Retrieval** (Anthropic): contextual embeddings + contextual BM25 + reranking. The combination gives large reported drops in retrieval failures. Use prompt caching to keep ingest cost low.
- **RAPTOR**: recursively cluster and summarise chunks into a tree, then retrieve at any level. Good for "summarise the whole doc" questions.
- **GraphRAG** (Microsoft) / **LightRAG** / LlamaIndex PropertyGraph: extract entities and relations, then answer global questions using community summaries.
- **Visual document retrieval**: ColPali / ColQwen over page images for slides, scans and charts.
- **Multi-vector per doc**: index summaries, hypothetical questions and the raw chunk, all pointing to the same parent.
- **Sentence-window and auto-merging** retrievers (LlamaIndex).
