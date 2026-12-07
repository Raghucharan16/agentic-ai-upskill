# Ch01 — Embeddings

## Concept
An embedding model maps text to a fixed-length vector so that **similar meaning → nearby vectors**. Retrieval in RAG is "find the chunk vectors closest to the query vector".

- **Cosine similarity** = angle between vectors. If vectors are L2-normalised, cosine == dot product (that's why `common/llm.embed` normalises).
- **Bi-encoder**: query and document are embedded *separately* → fast, precomputable, but less precise (contrast with cross-encoders in ch06).
- **Dimensions**: bge-small = 384, OpenAI text-embedding-3-small = 1536. More dims ≠ always better; check the MTEB leaderboard for retrieval scores.
- **Asymmetric search**: short questions vs long passages. Some models (bge, e5) expect a query prefix like `"query: "` — read the model card.

## Code snippets

**Cosine similarity, by hand**
```python
def cosine(a, b):
    return a @ b / (np.linalg.norm(a) * np.linalg.norm(b))
```

**Normalise once, then cosine is a plain dot product**
```python
vecs = model.encode(texts, normalize_embeddings=True)
scores = vecs @ query_vec            # one score per text
top3 = np.argsort(-scores)[:3]
```

**Query prefix (bge / e5 models expect one)**
```python
q = model.encode("Represent this sentence for searching relevant passages: " + question)
```

**Matryoshka: truncate dims, then re-normalise**
```python
small = vecs[:, :256]
small /= np.linalg.norm(small, axis=1, keepdims=True)
```

**Binary quantization: 32x smaller, Hamming distance**
```python
bits = np.packbits(vecs > 0, axis=1)                 # 384 floats -> 48 bytes
dist = np.unpackbits(bits ^ q_bits, axis=1).sum(1)   # lower = closer
```

## Read
- Sentence-Transformers docs: "Semantic Search" page
- MTEB leaderboard (Hugging Face) — sort by the *Retrieval* column
- Pinecone learn: "What are vector embeddings"

## Run
`python ch01_embeddings/embeddings_basics.py`

## Exercises
1. Implement `cosine(a, b)` yourself with NumPy before using the normalised dot product.
2. Find a pair of sentences with **no shared words** but high similarity, and a pair with **many shared words** but low similarity. What does that say about keyword vs semantic search?
3. Swap `EMBED_MODEL` to `sentence-transformers/all-MiniLM-L6-v2` and compare the scores.

## Check yourself
- Why can't you compare a vector from model A with a vector from model B?
- What happens to cosine scores if you forget to normalise and use dot product?

## State of the art (2026)
- **Instruction-tuned, LLM-based embedders** lead the MTEB retrieval board: Qwen3-Embedding, NV-Embed, gte-Qwen, e5-mistral. Small open models like bge / gte / nomic-embed are still the best value for the cost.
- **Commercial**: OpenAI text-embedding-3, Cohere Embed v3/v4 (multimodal), Voyage (domain models for code, law and finance), Gemini embeddings.
- **Matryoshka (MRL)**: train the model so the first 256 dimensions work on their own. Cut the vector down to save storage and re-score with the full one.
- **Quantization**: int8 or binary vectors give 4-32x less memory. Search with binary, then re-rank the top hits with full-precision vectors.
- **Multilingual and multi-function**: BGE-M3 returns dense, sparse and multi-vector outputs from one model.
- **Long-context embedders (8k+ tokens) and late chunking** (Jina): embed the whole document first, then pool the token vectors per chunk, so every chunk "knows" its document.
- **Fine-tuning** on your own (query, positive, hard-negative) triples, often generated synthetically by an LLM, usually beats switching to a bigger model.
