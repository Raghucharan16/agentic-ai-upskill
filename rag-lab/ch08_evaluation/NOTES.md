# Ch08 — Evaluation

## Concept
"It looks good" is not a metric. Evaluate **retrieval** and **generation** separately.

**Retrieval** (needs: question → relevant doc labels; no LLM required)
- **Hit rate@k**: was any relevant chunk in the top k?
- **MRR**: mean of 1/rank of the first relevant chunk.
- **Recall@k / Precision@k**, **nDCG** when you have graded relevance.

**Generation** (usually LLM-as-judge)
- **Faithfulness / groundedness**: is every claim supported by retrieved context?
- **Answer relevance**: does it answer the question?
- **Correctness**: matches the reference answer?
- **Context precision / recall** (Ragas terms).

Frameworks: **Ragas**, **DeepEval**, Phoenix evals, LlamaIndex evaluators. Build the simple harness yourself first so you know what they compute.

## Code snippets

**hit@k and MRR**
```python
for ex in evalset:
    sources = [c["source"] for c in retrieve(ex["question"], k=3)]
    if ex["source"] in sources:
        hits += 1
        rr += 1 / (sources.index(ex["source"]) + 1)
hit_rate, mrr = hits / len(evalset), rr / len(evalset)
```

**LLM-as-judge: binary, with a rubric**
```python
JUDGE = ('Return JSON {"faithful": 0|1, "reason": str}. '
         "faithful = every claim in ANSWER is supported by CONTEXT.")
```

**Ragas**
```python
from ragas import evaluate
from ragas.metrics import faithfulness, answer_relevancy, context_precision
result = evaluate(dataset, metrics=[faithfulness, answer_relevancy, context_precision])
```

## Read
- Ragas docs: "Metrics" overview
- DeepEval docs: "RAG evaluation" quickstart
- Hamel Husain: "Your AI product needs evals"

## Run
`python ch08_evaluation/eval_retrieval.py` (no API key needed)
`python ch08_evaluation/eval_generation.py` (LLM-as-judge)

## Exercises
1. Add 10 harder questions to `data/eval_set.jsonl` (paraphrases, numbers, out-of-scope).
2. Add multi-query / HyDE from ch07 to the retrieval comparison table.
3. Run the same set through Ragas `faithfulness` + `answer_relevancy` and compare with the homemade judge.
4. Contribution link: llama_index #24223 (CorrectnessEvaluator with no reference), deepeval #2396.

## State of the art (2026)
- **Frameworks**: Ragas (context precision/recall, faithfulness), DeepEval (pytest-style, G-Eval), TruLens (RAG triad), Arize Phoenix and Langfuse (tracing + evals), ARES (trained judges).
- **Synthetic test sets**: generate question/answer pairs from your own corpus (Ragas or DeepEval synthesizers), then review a sample by hand.
- **LLM-as-judge done right**: binary or low-cardinality scores, explicit rubrics, a check of judge agreement against ~50 human labels, and swapped order for pairwise comparisons.
- **Retrieval metrics**: nDCG@k, recall@k, MRR. Public benchmarks are BEIR, MTEB, BRIGHT (reasoning-heavy retrieval) and MultiHop-RAG.
- **Online signals**: thumbs up/down, citation clicks, "no answer" rate, latency and cost per answer.
- Run evals in CI so every chunking, model or prompt change gets a score.
