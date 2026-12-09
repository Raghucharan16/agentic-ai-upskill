# Reviews: langfuse #2208, qdrant-client #1755, llama_index #24792 (2026-12-09)

## 1. langfuse #2208: API keys leaked into traces
https://github.com/langfuse/langfuse-python/pull/2208

**Concept.** Langfuse is an *observability* tool for LLM apps.
- `@observe()` records each function's arguments and outputs as a "trace" you can browse later.
- To store an argument, the serializer turns it into JSON. For an unknown object, it walks the object's `__dict__` and writes out every attribute.

**The bug.** If you pass an `OpenAI` client into a traced function, its `api_key` attribute is written into the trace in plain text, and anyone who can read the trace can see your key.

**The fix.** It adds `OpenAI` and `AsyncOpenAI` to a list of types that are written only as `"<OpenAI>"`. The helper looks in `sys.modules` instead of importing `openai`, so Langfuse doesn't force the package to load.

**How I checked it.** I ran a table of clients against `main` and the PR:
- OpenAI, AsyncOpenAI and AzureOpenAI: fixed. Azure is covered because it is a subclass of `OpenAI`.
- **Anthropic: still leaks.**

**What can be improved.** A blocklist of types means a game of whack-a-mole: every new provider SDK leaks again. Better options are:
- redact by *attribute name* (`api_key`, `secret`, `token`, …), or
- treat any client built on the shared HTTP base class as opaque.

**Lesson.** When you fix a security leak, ask "what is the *class* of the bug?", not just "what is this instance?".

## 2. qdrant-client #1755: a wrong vector name returned an empty result instead of an error
https://github.com/qdrant/qdrant-client/pull/1755

**Concept.** A Qdrant collection can store several *named vectors* per point, for example `"text"` and `"image"`.
- `search_matrix_pairs` samples some points and returns how similar each pair is. It's used for clustering and finding duplicates.
- `using=` picks which vector to compare.
- "Local mode" (`QdrantClient(":memory:")`) is a pure-Python copy of the server, used for tests.

**The bug.** A typo like `using="nope"` matched zero points. Then the check "fewer than 2 samples -> return empty" ran first. So a typo looked like "no data" instead of an error.

**The fix.** Validate the name *before* sampling.

**How I checked it.** The 8 new tests fail on `dev` and pass with the PR.

**What can be improved.**
- The error message differs from `query_points`' message for the same mistake.
- Local mode should match the real server, and the repo has "congruence tests" that run both side by side. The fix should be pinned there.

**Lesson.** An early `return` for an "empty" case can hide invalid input. Validate first.

## 3. llama_index #24792: ReAct retry sent the user's question twice
https://github.com/run-llama/llama_index/pull/24792

**Concept.** A ReAct agent writes `Thought / Action / Action Input` as text, and the framework parses that text.
If the LLM writes broken JSON, the agent *retries*: it sends the conversation again plus an error message so the LLM can correct itself.

**The bug.** The retry input was built as memory + user message + error. But memory *already* held the user message, because `init_run` stores it there first. So the LLM saw the question twice. The extra copy was also text-only, so any images in the original message were lost from it.

**The fix.** Use the memory as it is, and re-add the user message only if memory has no user message at all, for example when token trimming removed everything.

**How I checked it.** The 2 new tests fail on `main` and pass with the PR, and the full workflow tests pass (30).

**What can be improved.** "Any user message in memory" isn't quite the same as "*this run's* message is in memory". Comparing the last user message's text would make the intent exact.

**Lesson.** When building a prompt, know exactly what is already in memory. Duplicated turns waste tokens and can confuse the model.

## Follow-ups on earlier reviews (2026-12-09)
- **mem0 #8249:** the author reframed the PR to say it doesn't fix a real parse error, replaced the fragile test, and filed #8260 for NaN/inf. I re-ran the tests (29 pass) and replied LGTM.
- **chroma #8062:** the author took both suggestions: negative replication now raises, and the single-member shortcut is gone. I re-ran the tests (8 pass) and replied LGTM.
- **haystack #14118:** another reviewer independently confirmed the same thing.
- **crewAI #10298:** merged, after Vidit-Ostwal approved it.
