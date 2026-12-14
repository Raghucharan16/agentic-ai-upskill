# Reviews: sentence-transformers #4584, #4586, huggingface_hub #5596 (2026-12-14)

## 1. sentence-transformers #4584: the top value lost one level when quantizing
https://github.com/huggingface/sentence-transformers/pull/4584

**Concept: scalar quantization.** To make a vector index 4x smaller, each float32 dimension is squeezed into one byte (0–255). This is common in RAG vector stores.
- For each dimension, take its range `[min, max]` and split it into 255 equal steps.
- The byte value is `floor((x - min) / step)`.

**The bug.** `step` itself is rounded, so for the max value `(max - min) / step` can come out as 254.99998, and `floor` turns that into 254. The very top bucket gets lost.

**The fix.** Values equal to the max are forced to 255 before flooring.

**How I checked it.** I measured the real impact on `main`. With realistic embeddings, the max value missed 255 in **121 of 768 dimensions** for float32 input, and **395 of 768** for float64. With the PR, it was 0 in both cases.

**What can be improved.** float64 embeddings with float32 ranges still fail, because `0.01 (f64) == float32(0.01)` is False. Comparing with `>=` fixes it, and it's safe, since anything above max is clipped to 255 anyway. I tested that change locally.

**Lesson.** Floating-point equality across dtypes is a trap. When a later step clamps the values anyway, compare with `>=`/`<=` instead of `==`.

## 2. sentence-transformers #4586: duplicate words broke word embeddings after a reload
https://github.com/huggingface/sentence-transformers/pull/4586

**Concept.** `WordEmbeddings` is a lookup table: word → row number → vector. The tokenizer saves its vocabulary list, and on reload, position *i* in that list must point to row *i* again.

**The bug.** A vector file containing the same word twice. Building an `OrderedDict` from it keeps the key at its **first** position, but stores the **last** index as its value. Saving `list(word2idx.keys())` therefore wrote a shorter list, and every later word shifted onto the wrong row. That's why `pear` broke too, not only `apple`.

**The fix.** Save the full vocab in row order.

**How I checked it.** The new test fails on `main` for both tokenizers and passes with the PR.

**What can be improved (optional).** Log a warning when a vector file has duplicate words, since one of the rows can never be reached.

**Lesson.** `dict(list)` silently changes length and ordering semantics when the list contains duplicates.

## 3. huggingface_hub #5596: parallel downloads failed on Windows
https://github.com/huggingface/huggingface_hub/pull/5596

**Concept.** The HF cache stores `refs/main` → the commit hash. It updates that file atomically: write a temp file, then `os.replace` it over the old one.

**The bug.** On Windows you can't replace a file that another process has open. Parallel downloads of the same model therefore crashed with `PermissionError`, and they left their temp files behind in `refs/`.

**The fix.**
- If the ref already holds our hash, do nothing.
- Otherwise retry a few times with backoff, then raise.
- Always delete the temp file.

**How I checked it.** I ran it for real on your Windows machine: 10 processes at once, 30 rounds.
- `main`: 175 of 300 writes failed and left 165 temp files behind.
- The PR: 0 failures and 0 temp files.
- Repeated with *two different* hashes, where only the retries can help: also 0 failures.

**What can be improved.** No test covers the path where the replace fails but the ref already holds our hash. I suggested one.

**Lesson.** On Windows, "atomic replace" isn't free when another process has the file open. Concurrency bugs need a real multi-process test, using a barrier so the processes start together, not just mocks.

## deepface #1802 status
All CI checks pass after the mypy fix: linting, type-check and unit-tests. Waiting for the maintainer's review.
