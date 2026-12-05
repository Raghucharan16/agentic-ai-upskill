# Ch03 — Vector stores

## Concept
A vector store holds `(id, vector, text, metadata)` and answers "top-k nearest to this vector".

- **Brute force (flat)**: compare against every vector. Exact, fine up to ~100k vectors with NumPy.
- **ANN (approximate nearest neighbour)**: HNSW (graph), IVF (clusters), PQ (compression). Trade a little recall for big speed. Chroma, Qdrant, pgvector, FAISS all use these.
- **Metadata filtering**: `where={"source": "refunds.md"}` — pre-filter vs post-filter matters for recall.
- **Persistence & upserts**: re-ingesting the same doc must update, not duplicate → stable chunk ids.

## Read
- Chroma docs: "Getting started", "Querying collections"
- Pinecone learn: "HNSW explained"
- Optional: pgvector README (you already use Postgres)

## Run
`python ch03_vector_store/vector_store.py`

## Exercises
1. Finish `NumpyStore.add` / `search` yourself, then compare results with Chroma — they should match on this small corpus.
2. Add a `where` metadata filter to `NumpyStore.search`.
3. Time both stores on 10k random vectors (`np.random.randn`) — when does brute force get slow?
4. Contribution link: chroma #1770 (Azure embedding `azure_deployment`).
