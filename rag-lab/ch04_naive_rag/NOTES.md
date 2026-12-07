# Ch04 — Naive RAG end to end

## Concept
**R**etrieve top-k chunks → **A**ugment the prompt with them → **G**enerate an answer grounded in them.

Prompt essentials:
- Put context in clearly delimited blocks with ids (`[refunds.md#1]`).
- Instruct: *answer only from context; say "I don't know" otherwise; cite ids*.
- Temperature 0 for factual Q&A.

Common failure modes (you'll fix them in later chapters):
| Failure | Example | Fixed in |
|---|---|---|
| Right doc not retrieved (keyword mismatch) | "kid" vs "children" | ch05, ch07 |
| Right doc ranked 6th, k=5 | — | ch06 |
| Chunk lacks context | "It expires after 90 days" — what does? | ch09 |
| Model ignores context / hallucinates | — | ch08 (measure), ch10 (self-check) |

## Code snippets

**The whole pipeline in 6 lines**
```python
hits = retriever.search(question, k=3)
context = "\n\n".join(f"[{h['id']}]\n{h['text']}" for h in hits)
answer = chat(
    f"<context>\n{context}\n</context>\n\nQuestion: {question}",
    system="Answer ONLY from the context. Cite ids like [refunds.md#1]. "
           "If the answer is not there, say \"I don't know\".",
)
```

**Structured answer you can check in code**
```python
system = 'Reply as JSON: {"answer": str, "citations": [str], "found": bool}'
```

## Read
- Lewis et al. 2020, "Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks" (abstract + fig 1)
- Anthropic docs: "Reduce hallucinations" / long-context prompting tips

## Run
`python ch04_naive_rag/naive_rag.py "Can I bring my dog?"`

## Exercises
1. Ask an out-of-scope question ("What's the Wi-Fi password?") — does it refuse?
2. Change k from 3 → 1 → 8. When does quality drop?
3. Remove the "only from context" rule and compare answers.

## State of the art (2026)
- **Long context vs RAG**: 200k-1M-token models can sometimes "just read everything". RAG still wins on cost, latency, freshness and access control. **Prompt caching** makes repeated big contexts cheap.
- **Native citations**: some APIs (for example Anthropic's citations) return grounded spans instead of relying on "please cite" prompts.
- **Structured outputs**: return `{answer, citations[], confidence}` as JSON so the result can be checked automatically.
- **Context ordering**: put the most relevant chunks first or last, because models attend less to the middle ("lost in the middle").
- **Context compression**: drop irrelevant sentences before generating (LLMLingua, extractive filtering).
