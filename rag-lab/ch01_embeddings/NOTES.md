# Ch01 — Embeddings

## Concept
An embedding model maps text to a fixed-length vector so that **similar meaning ⇒ nearby vectors**. Retrieval in RAG is "find the chunk vectors closest to the query vector".

- **Cosine similarity** = angle between vectors. If vectors are L2-normalised, cosine == dot product (that's why `common/llm.embed` normalises).
- **Bi-encoder**: query and document are embedded *separately* → fast, precomputable, but less precise (contrast with cross-encoders in ch06).
- **Dimensions**: bge-small = 384, OpenAI text-embedding-3-small = 1536. More dims ≠ always better; check the MTEB leaderboard for retrieval scores.
- **Asymmetric search**: short questions vs long passages. Some models (bge, e5) expect a query prefix like `"query: "` — read the model card.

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
