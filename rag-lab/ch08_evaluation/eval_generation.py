# %% [markdown]
# # Ch08b — LLM-as-judge: faithfulness and correctness

# %%
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from common.chunking import chunk_corpus
from common.data import load_corpus, load_eval_set
from common.llm import chat
from common.retrievers import HybridRetriever, rerank

ANSWER_SYSTEM = "Answer using ONLY the context. If it is not there, say \"I don't know\"."
JUDGE = """You are grading a RAG answer. Return JSON only:
{{"faithful": 0 or 1, "correct": 0 or 1, "reason": "..."}}
faithful = every claim in ANSWER is supported by CONTEXT.
correct  = ANSWER agrees with REFERENCE.

CONTEXT:
{context}

QUESTION: {question}
REFERENCE: {reference}
ANSWER: {answer}"""

chunks = chunk_corpus(load_corpus(), size=300)
hybrid = HybridRetriever(chunks)

# %%
results = []
for ex in load_eval_set():
    hits = rerank(ex["question"], hybrid.search(ex["question"], 20), 3)
    context = "\n\n".join(h["text"] for h in hits)
    ans = chat(f"<context>\n{context}\n</context>\n\nQuestion: {ex['question']}", system=ANSWER_SYSTEM)
    raw = chat(JUDGE.format(context=context, question=ex["question"], reference=ex["answer"], answer=ans))
    try:
        verdict = json.loads(raw[raw.find("{") : raw.rfind("}") + 1])
    except json.JSONDecodeError:
        verdict = {"faithful": 0, "correct": 0, "reason": f"unparseable judge output: {raw[:80]}"}
    results.append(verdict)
    print(f"{verdict['faithful']} {verdict['correct']}  {ex['question'][:50]:50s} -> {ans[:60]!r}")

n = len(results)
print(f"\nfaithfulness {sum(r['faithful'] for r in results) / n:.2f}   correctness {sum(r['correct'] for r in results) / n:.2f}")
