# Ch05 — Hybrid search

Hybrid search = run **two or more retrievers of different kinds** and **fuse** their results. There are two separate questions:

1. **Which retrievers?** (lexical, learned sparse, dense, late interaction)
2. **How to fuse?** (RRF, score fusion, learned fusion)

---

## 1. The retrievers

### 1a. Lexical: BM25
BM25 scores a document D for a query Q by summing, over each query term t:

```
score(D,Q) = Σ_t  IDF(t) · f(t,D)·(k1+1) / ( f(t,D) + k1·(1 − b + b·|D|/avgdl) )
IDF(t)     = ln( (N − n(t) + 0.5) / (n(t) + 0.5) + 1 )
```

| Piece | Meaning | Effect |
|---|---|---|
| `f(t,D)` | how often t appears in D | more matches → higher, but **saturates** (10 mentions ≠ 10× score) |
| `k1` (≈1.2–2.0) | saturation speed | higher k1 → repeated terms keep counting |
| `b` (≈0.75) | length normalisation | long docs are penalised; b=0 turns it off |
| `IDF` | rarity across the N docs | "refund" counts more than "the" |

- **Strengths:** exact tokens (IDs, error codes, product names, numbers), no training, explainable, cheap, runs on an inverted index.
- **Weaknesses:** no synonyms ("kid" ≠ "child"), sensitive to tokenisation, stemming and language.
- **Variants:** **BM25F** (separate weights per field, e.g. title × 3), **BM25+** (fixes the long-document penalty), plus stemming, stop words and n-grams in the analyser.

### 1b. Learned sparse: SPLADE, ELSER, BGE-M3 sparse
A transformer predicts a **weight for every vocabulary term**, including terms that *aren't in the text* (term expansion: "kid" also activates "child" and "minor"). The output is still a sparse vector, so it uses the same inverted index as BM25.
- **SPLADE / SPLADE++**: the reference models, much stronger than BM25 on BEIR.
- **Elastic ELSER**, **OpenSearch neural sparse**: built-in versions in those search engines.
- **BGE-M3**: one model outputs dense + sparse + multi-vector at once.
- The trade-off: the model has to run at ingest time, and it can be weaker on rare or unseen tokens than raw BM25.

### 1c. Dense: bi-encoders (ch01)
One vector per chunk, and nearest-neighbour search finds the closest ones. Best at paraphrase and meaning. Weak at exact rare tokens, numbers and negation, and weak on topics far from its training data.

### 1d. Late interaction: ColBERT, ColBERTv2/PLAID, ColPali
One vector **per token**. Score = for each query token, take the best similarity against any doc token, then sum those (MaxSim). This is close to a cross-encoder in quality while documents can still be pre-indexed.
- The cost is storage: one vector per token. ColBERTv2 compresses it, PLAID makes search fast.
- **ColPali / ColQwen** apply the same idea to page **images**, so PDFs can be searched without OCR.
- Late interaction is also often used as a second-stage reranker.

**The intuition behind hybrid:** lexical and dense retrievers make *different* mistakes. Fusing them catches what either one misses alone.

---

## 2. Fusion methods

### 2a. Reciprocal Rank Fusion (RRF) — the default
```
RRF(d) = Σ_over each result list   1 / (k + rank(d))      k ≈ 60
```
- Uses **ranks only**, so BM25 scores (0–30+) and cosine scores (0–1) never need to be made comparable.
- `k` flattens the curve. With a large k, a doc ranked #1 in one list and missing from the other can lose to a doc ranked #5 in both lists.
- **Weighted RRF**: multiply each list's term by a weight (e.g. trust dense 0.7).
- **Downside:** it throws away *how much better* #1 was than #2.
- ("RRR" isn't a standard term. You most likely mean RRF.)

### 2b. Score fusion (convex combination)
```
score(d) = α · norm(dense(d)) + (1 − α) · norm(bm25(d))
```
Normalisation is the hard part, because the two score scales differ:
- **min-max** per query (Weaviate's `relativeScoreFusion`): sensitive to outliers.
- **z-score**, or **Distribution-Based Score Fusion (DBSF)** (Qdrant): normalises using each retriever's score distribution, e.g. mean ± 3σ.
- **Tuning α:** with a labelled eval set (ch08), a tuned score fusion usually **beats RRF**. Without one, RRF is the safer choice. Bruch et al. 2023, "An Analysis of Fusion Functions for Hybrid Retrieval", is the reference.

### 2c. Query-adaptive and learned fusion
- **Adaptive α**: choose the weight per query. Keyword-like queries (codes, quotes, short queries) lean BM25; natural-language questions lean dense. A small classifier or an LLM router can decide.
- **Learning-to-rank**: features = each retriever's score and rank plus metadata, trained with a model like LambdaMART.
- **Rerank instead of fuse**: union the candidates from all retrievers, then let a cross-encoder (ch06) decide. In practice, **hybrid retrieval → cross-encoder rerank** is the strongest common setup.

---

## 3. How the tools do it (2026)

| Engine | Hybrid support |
|---|---|
| Elasticsearch / OpenSearch | `rrf` retriever, normalization processor (min-max / z-score), ELSER or neural sparse |
| Qdrant | Query API: prefetch dense + sparse, then `fusion: rrf` or `dbsf` |
| Weaviate | `hybrid(alpha=…)` with `rankedFusion` or `relativeScoreFusion` |
| Postgres | pgvector + `tsvector` full-text, fused with RRF in SQL |
| Vespa | any ranking expression, plus native ColBERT support |
| Milvus | sparse + dense fields, `RRFRanker` / `WeightedRanker` |

**Practical recipe:** BM25 (or SPLADE) top-50 + dense top-50 → RRF → cross-encoder → top-5. Measure each step with ch08.

## Code snippets

**BM25 from scratch**
```python
def bm25(query_terms, doc, docs, k1=1.5, b=0.75):
    N, avgdl = len(docs), sum(map(len, docs)) / len(docs)
    score = 0.0
    for t in query_terms:
        n_t = sum(t in d for d in docs)
        idf = math.log((N - n_t + 0.5) / (n_t + 0.5) + 1)
        f = doc.count(t)
        score += idf * f * (k1 + 1) / (f + k1 * (1 - b + b * len(doc) / avgdl))
    return score
```

**Reciprocal Rank Fusion**
```python
def rrf(rankings, k=60):
    scores = defaultdict(float)
    for ranking in rankings:
        for rank, doc_id in enumerate(ranking, start=1):
            scores[doc_id] += 1 / (k + rank)
    return sorted(scores, key=scores.get, reverse=True)

fused = rrf([bm25_ids, dense_ids])
```

**Score fusion (min-max or z-score), tuned with alpha**
```python
def minmax(s): return (s - s.min()) / (s.max() - s.min() + 1e-9)
def zscore(s): return (s - s.mean()) / (s.std() + 1e-9)

final = alpha * minmax(dense_scores) + (1 - alpha) * minmax(bm25_scores)
```

**Qdrant: hybrid in one query**
```python
client.query_points(
    "acme",
    prefetch=[
        models.Prefetch(query=dense_vec, using="dense", limit=50),
        models.Prefetch(query=sparse_vec, using="sparse", limit=50),
    ],
    query=models.FusionQuery(fusion=models.Fusion.RRF),   # or Fusion.DBSF
    limit=5,
)
```

## Read
- Robertson & Zaragoza, "The Probabilistic Relevance Framework: BM25 and Beyond"
- Cormack et al. 2009, RRF paper (2 pages)
- Formal et al., SPLADE v2 · Santhanam et al., ColBERTv2 · Faysse et al., ColPali
- Bruch et al. 2023, "An Analysis of Fusion Functions for Hybrid Retrieval"
- Qdrant docs "Hybrid Queries"; Weaviate blog "Hybrid search fusion algorithms"

## Run
`python ch05_hybrid_search/hybrid_search.py`

## Exercises
1. Implement BM25 from the formula (k1=1.5, b=0.75) and check it matches `rank_bm25`. Then try b=0 and b=1.
2. Implement `rrf` yourself. Try k=1, 60 and 1000 and see how the rankings change.
3. Implement score fusion with min-max and z-score normalisation. Sweep α from 0 to 1 using the ch08 eval and plot hit@3 against α.
4. Find one query where BM25 wins and one where dense wins.
5. Stretch: add BGE-M3 sparse vectors (via `FlagEmbedding`) as a third retriever.
