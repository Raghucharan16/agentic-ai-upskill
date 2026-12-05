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

## Read
- Lewis et al. 2020, "Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks" (abstract + fig 1)
- Anthropic docs: "Reduce hallucinations" / long-context prompting tips

## Run
`python ch04_naive_rag/naive_rag.py "Can I bring my dog?"`

## Exercises
1. Ask an out-of-scope question ("What's the Wi-Fi password?") — does it refuse?
2. Change k from 3 → 1 → 8. When does quality drop?
3. Remove the "only from context" rule and compare answers.
