# Ch02 — Chunking

## Concept
Documents are too long to embed or stuff into a prompt whole, so we split them into **chunks**. Chunking is the most underrated lever in RAG quality.

| Strategy | Idea | Good for | Weakness |
|---|---|---|---|
| Fixed-size | every N chars/tokens | quick baseline | cuts sentences mid-way |
| Fixed + overlap | windows overlap by M | keeps boundary context | duplicate text, more vectors |
| Recursive | split on `## ` → paragraph → line → sentence | structured docs (markdown, code) | still size-driven |
| Semantic | split where embedding similarity between adjacent sentences drops | topic shifts | slower, needs tuning |
| Document-aware | use headings, tables, pages (e.g. Unstructured, Docling) | PDFs, HTML | needs parsers |

Trade-off: **small chunks** = precise retrieval but missing context; **big chunks** = context but diluted embeddings and more tokens. Ch09 (parent-child) gets you both.

## Read
- Pinecone: "Chunking strategies for LLM applications"
- LangChain `RecursiveCharacterTextSplitter` source — short and readable
- Greg Kamradt: "5 levels of text splitting" (video/notebook)

## Run
`python ch02_chunking/chunking_strategies.py`

## Exercises
1. Write your own `fixed_chunks` and `recursive_chunks` before reading `common/chunking.py`.
2. Implement `semantic_chunks` (stub in the script): split into sentences, embed, start a new chunk when similarity to the previous sentence < threshold.
3. Count tokens instead of characters (`tiktoken` or the model's tokenizer).
4. Related open issue: llama_index #23683 (metadata consumes splitter budget) — you'll understand it after this chapter.
