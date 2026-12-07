# Ch03 — Vector stores

## Concept
A vector store holds `(id, vector, text, metadata)` and answers "top-k nearest to this vector".

- **Brute force (flat)**: compare against every vector. Exact, fine up to ~100k vectors with NumPy.
- **ANN (approximate nearest neighbour)**: HNSW (graph), IVF (clusters), PQ (compression). Trade a little recall for big speed. Chroma, Qdrant, pgvector, FAISS all use these.
- **Metadata filtering**: `where={"source": "refunds.md"}` — pre-filter vs post-filter matters for recall.
- **Persistence & upserts**: re-ingesting the same doc must update, not duplicate → stable chunk ids.

## Code snippets

**Brute-force top-k (exact)**
```python
scores = matrix @ q                          # (N,)
idx = np.argpartition(-scores, k)[:k]        # O(N), not a full sort
idx = idx[np.argsort(-scores[idx])]
```

**Chroma: upsert with stable ids, then query with a filter**
```python
col = client.get_or_create_collection("acme", metadata={"hnsw:space": "cosine"})
col.upsert(ids=ids, documents=texts, embeddings=vecs, metadatas=metas)
res = col.query(query_embeddings=[q], n_results=5, where={"source": "refunds.md"})
```

**pgvector equivalent**
```sql
CREATE INDEX ON chunks USING hnsw (embedding vector_cosine_ops);
SELECT id, text FROM chunks
WHERE source = 'refunds.md'
ORDER BY embedding <=> $1 LIMIT 5;
```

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

## State of the art (2026)
- **HNSW** is the default index. Tune `M` (graph degree) and `ef_construction` / `ef_search` to trade recall against latency.
- **Quantization in the index**: scalar (int8), product (PQ) or binary quantization, plus **rescoring** with the original vectors.
- **Disk-based ANN**: DiskANN / Vamana, and Milvus or Qdrant on-disk modes, for billions of vectors.
- **Filtered search**: plain post-filtering loses recall. Payload indexes plus filter-aware HNSW (Qdrant, ACORN, Weaviate) fix that.
- **Postgres**: pgvector with HNSW, `halfvec` (float16) and binary vectors; the pgvectorscale extension (StreamingDiskANN) for scale.
- **Multi-tenancy**: one collection with tenant partitions or per-tenant shards, not one index per user.
- **Serverless / object-storage-backed** stores such as LanceDB and turbopuffer: cheap storage, slightly higher latency.
