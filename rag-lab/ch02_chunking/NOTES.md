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

## Code snippets

**Fixed size with overlap**
```python
def fixed_chunks(text, size=400, overlap=50):
    step = size - overlap
    return [text[i:i + size] for i in range(0, len(text), step)]
```

**Recursive: try the coarsest separator first**
```python
SEPARATORS = ["\n## ", "\n\n", "\n", ". ", " "]
# split on the first separator present; any piece still > size is
# split again with the next separator; small pieces are merged back
```

**Semantic: break where meaning shifts**
```python
vecs = embed(sentences)
for i in range(1, len(sentences)):
    if vecs[i] @ vecs[i - 1] < 0.6:      # similarity drop -> new chunk
        chunks.append(current); current = []
    current.append(sentences[i])
```

**Count tokens, not characters**
```python
import tiktoken
enc = tiktoken.get_encoding("cl100k_base")
n_tokens = len(enc.encode(chunk))
```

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

## State of the art (2026)
- **Layout-aware parsing first**: Docling, Unstructured, LlamaParse or Marker turn PDFs into Markdown with tables and headings kept intact. Bad parsing breaks every chunker after it.
- **Structure-aware chunking**: split on headings, tables and code blocks, and attach the section path as metadata.
- **Contextual chunking** (Anthropic, Contextual Retrieval): an LLM adds 1-2 sentences of document context to each chunk (more in ch09).
- **Late chunking** (Jina): embed first, chunk afterwards (see ch01).
- **Proposition chunking** ("Dense X Retrieval"): an LLM rewrites the text into atomic, self-contained facts.
- **Agentic / LLM chunking**: the LLM picks the boundaries. Better quality, but costly at ingest time.
- Rule of thumb: chunks of about 256-512 tokens with 10-20% overlap as the baseline, then let ch08 evals decide.
