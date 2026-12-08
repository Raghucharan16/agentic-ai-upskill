# Reviews: haystack #14118, agno #12245, chroma #8062 (2026-12-08)

## 1. haystack #14118: CRLF line breaks were lost by DocumentCleaner
https://github.com/deepset-ai/haystack/pull/14118

**Where it sits in RAG.** Load files -> **clean text** -> split into chunks -> embed -> retrieve.
`DocumentCleaner` runs before the splitter, so whatever it does to line breaks decides how the chunks come out.

**The bug.** `remove_extra_whitespaces` runs `re.sub(r"\s\s+", " ", text)`, which turns any run of 2 or more whitespace characters into one space.
- On Linux and Mac a line break is `\n`, which is **one** character, so it survives.
- On Windows a line break is `\r\n`, which is **two** characters, so every line break became a space.

The result: a Windows `.txt` file turned into one long line, and `DocumentSplitter(split_by="line")` returned a single chunk.

**The fix.** `re.sub` can take a function instead of a replacement string. The function sees each matched run and returns `"\r\n"` unchanged if the run is exactly that, and `" "` for anything else.

**How I checked it.**
- The new test fails on `main` and passes with the PR.
- I compared LF and CRLF versions of six tricky inputs: a trailing space, a blank line, a tab, a leading space, and page breaks (`\f`). They gave identical results.

**Lesson.** "Same data, different line endings" is a classic cross-platform bug. A good test runs both versions and asserts they give the same result, which is a *differential* test.

## 2. agno #12245: a Loop step received stale input
https://github.com/agno-agi/agno/pull/12245

**Concept.** An agno workflow `Loop` repeats its steps, for example draft -> critique -> draft -> critique.
With `forward_iteration_output=True`, each iteration sees the previous outputs. Those outputs are stored in a dict keyed by step name, and "the last step's content" means **the last entry in that dict**.

**The bug.** A Python dict keeps **insertion order**, and `dict.update()` does *not* move a key that already exists.
1. After iteration 1 the dict is `{draft: v1, critique: v1}`.
2. In iteration 2, `draft` is updated to v2 but stays in first position.
3. So critique gets "last entry" = `critique-v1`, its own old output, instead of `draft-v2`.

**The fix.** Pop each key and insert it again (`d.pop(k); d[k] = v`), so the newest step moves to the end.

**How I checked it.**
- The tests fail on `main` and pass with the PR.
- The same `update()` pattern also appears in `Steps`, `Condition` and `Router`. I checked those: a Loop wrapping a `Steps` or `Condition` group already works on `main`, so changing only `Loop` is correctly scoped.

**Lesson.** Using dict order as a hidden "recency" signal is fragile. One `update()` call breaks it silently.

## 3. chroma #8062: an edge case in rendezvous hashing
https://github.com/chroma-core/chroma/pull/8062

**Concept.** Distributed Chroma decides which server node holds a collection by using **rendezvous hashing**:
1. Score every (node, key) pair with a hash.
2. Pick the top `replication` nodes.

When a node is added or removed, only the keys on that node move.

**The bug.** There was a shortcut for "only one node -> return it". It ran *before* the input checks, so:
- an empty key was accepted instead of raising an error;
- `replication=0` returned one node instead of none.

**The fix.** Run the input checks first, then return `[]` when `replication=0`.

**How I checked it.**
- I loaded `main` and the PR side by side and ran the same calls through both, then put the results in a table in the review.
- The Rust version of the same function already returns empty for `k=0`. The PR brings Python in line with Rust.

**What can be improved.**
- Negative replication still returns `[]` silently. It should raise an error instead; Rust's `usize` type can't even represent a negative number.
- The single-node shortcut is no longer needed, because the general path gives the same answer.

**Lesson.** Fast paths that skip validation are a common source of bugs. Validate first, optimise second.
