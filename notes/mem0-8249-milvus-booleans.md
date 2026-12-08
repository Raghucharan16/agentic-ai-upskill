# mem0 #8249: Milvus boolean filter literals (reviewed 2026-12-08)

PR: mem0ai/mem0#8249 · Issue: #8248 · My review: requested a reframe and a test fix

## Background concepts

- **mem0** is a memory layer for AI agents. Facts like "Alice prefers Python" are turned into embeddings (lists of numbers that capture meaning) and stored in a **vector store**, a database optimized for "find the nearest meanings". Milvus is one of the supported backends.
- **Metadata filters.** Similarity search alone isn't enough. You usually want "memories similar to this question, *but only Alice's, only active ones*". mem0 takes a Python dict like `{"user_id": "alice", "active": True}`, and each backend translates it into its own query language.
- **Milvus filter expressions** are strings such as `metadata["active"] == true and metadata["user_id"] == "alice"`, parsed by an ANTLR grammar (`Plan.g4`).

## What the PR claims and does

- **Claim:** Python's `str(True)` produces `True`, which Milvus supposedly doesn't accept, so boolean filters break.
- **Change:** `MilvusDB._create_filter` now writes `true`/`false` in lowercase.
- **Python detail:** `bool` is a subclass of `int` (`isinstance(True, int)` is `True`), so the bool check must come *before* the int/float check. Otherwise `True` would be written as the number `1`. The PR gets the order right.

## What the review found

1. **The bug doesn't exist.** Milvus's grammar has accepted `True` since at least v2.2: `BooleanConstant: 'true' | 'True' | 'TRUE' | 'false' | 'False' | 'FALSE'`. So this is a style cleanup, not a crash fix. Lesson: check the claim against the source of truth (the parser), not the issue text.
2. **The test is fragile.** `assert "True" not in result` scans the whole expression, so a legitimate value like `user_id="TrueNorth"` would make it fail. Tests should assert the exact output you expect, not the absence of a substring that user data could contain.
3. **Possible follow-up:** NaN and infinity floats become bare `nan`/`inf`, which Milvus probably can't parse.

## How it was verified

- Called `_create_filter` directly, with no Milvus server needed: main gives `== True`, the PR gives `== true`.
- `tests/vector_stores/test_milvus.py`: 29 pass on the PR. Two of the new tests fail against main's code, so they do pin the change.
- Read `Plan.g4` at v2.2.0, v2.4.0 and master on GitHub.
