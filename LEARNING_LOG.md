# Learning Log

## 2026-12-01
- Set up the repo and the 12-week plan.
- Pulled good first issues from 19 agentic AI and RAG repos.
- Next: pick one issue to claim (crewAI #8009 Groq routing or MCP python-sdk #226).

## 2026-12-02
- crewAI #8009 already had 8+ open PRs, so I reviewed one instead of opening another.
- Reviewed crewAIInc/crewAI#8013. Learned how crewAI routes models to providers (SUPPORTED_NATIVE_PROVIDERS, the ProviderConfig registry, `_resolve_route`).
- Found that its context-window override changes results for ~160 non-Groq models. Posted a review asking about scope.
- Lesson: on Windows, compare test failures against a `main` baseline before blaming the PR.
- Lesson: popular repos' good first issues get swarmed. Check open PRs before claiming one.

## 2026-12-05
Reviewed 3 PRs, each with a local repro and a test run compared against `main`:
- modelcontextprotocol/python-sdk#3970: `Client.__aexit__` now clears the session in a `finally`. Checked it on exception, cancellation and ExceptionGroup exits. Learned anyio cancel scopes and why `try/finally` matters in async context managers.
- run-llama/llama_index#24696: QueryFusionRetriever shared one `QueryBundle` across retrievers, so an embedding cached by one leaked into the next (shape mismatch). Learned how fusion retrieval works and why a shallow copy is enough.
- huggingface/smolagents#3386: task images were re-sent on every step, so the count grew 1, 2, 3, 4. Flagged that it duplicates #3373. Learned how agent memory turns into model messages.
- Lesson: count what the model actually receives with a fake model. That's a cheap, exact way to test agents.

## 2026-12-07 (review outcomes)
- crewAI#8013: the author agreed and limited the context-window lookup to Groq (989177e), with a test asserting cerebras and deepinfra keep the base behavior. The wider change moves to its own PR.
- llama_index#24696: the author changed the title and description to cover the async paths, as I suggested.
- MCP#3970: a second reviewer independently reached the same result, including the cancellation case.
- smolagents#3386: no response yet.
- Possible next contribution: the follow-up PR applying the provider-qualified context-window lookup to all OpenAI-compatible providers (~162 models). Check with the crewAI maintainers first.

## 2026-12-07 (my first PR)
- Filed crewAIInc/crewAI#10295: OpenAI-compatible providers ignore their own catalog context window (157 of 289 models wrong).
- Opened crewAIInc/crewAI#10298 to fix it. The independent cross-check review made me narrow the fix to exact `provider/model` entries, so self-hosted vLLM and Ollama models are unchanged.
- Full explainer: notes/crewai-10298-context-window.md

## 2026-12-08
Reviewed 3 PRs in 3 new projects. Each one: reproduced locally, cross-checked the key claim myself, then posted:
- mem0ai/mem0#8249 (Milvus boolean filters): the claimed bug doesn't exist, since Milvus's grammar accepts `True`. Asked for a reframe and a less fragile test. notes/mem0-8249-milvus-booleans.md
- stanfordnlp/dspy#11043 (BootstrapFinetune): right idea, but it crashes when `teacher=None`, and its signature fallback merges different predictors. notes/dspy-11043-bootstrapfinetune.md
- langchain-ai/langgraph#10031 (cache key ignores message ids): fixes the cache misses, but `RemoveMessage`s now collide. notes/langgraph-10031-cache-key.md
- Lessons: identity vs equality; a cache key must hold everything that affects the output; check the claim against the source of truth.

## 2026-12-08 (afternoon)
- Tried MCP python-sdk #3990 and haystack #14113 as issues to fix. Both reporters already had fixes ready, so I backed off instead of sniping them.
- Reviewed 3 more PRs in 3 new projects, each reproduced against `main` first:
  - deepset-ai/haystack#14118 (CRLF line breaks lost by DocumentCleaner): correct; verified with a differential LF-vs-CRLF check.
  - agno-agi/agno#12245 (Loop gets stale step output): correct. Root cause is that `dict.update()` keeps the old key order. Checked that the sibling groups don't need the same change.
  - chroma-core/chroma#8062 (rendezvous hash fast path skipped validation): correct and now matches Rust. Suggested raising an error on negative replication.
- Notes: notes/reviews-2026-12-08-haystack-agno-chroma.md

## 2026-12-09
- Follow-ups: mem0 #8249 and chroma #8062 both took my suggestions. I re-ran their tests and replied LGTM. crewAI #10298 is merged.
- Reviewed 3 new PRs, each reproduced against main first:
  - langfuse/langfuse-python#2208 (OpenAI api_key leaks into traces): fixed for OpenAI and Azure, but Anthropic clients still leak. Suggested redacting by attribute name.
  - qdrant/qdrant-client#1755 (an unknown `using` name returns empty instead of raising): correct. Noted the error message differs from query_points and suggested a congruence test.
  - run-llama/llama_index#24792 (ReAct retry duplicates the user message): correct, and it also stops the duplicate copy from being text-only.
- Notes: notes/reviews-2026-12-09-langfuse-qdrant-llamaindex.md

## 2026-12-12 (second feature PR)
- Searched about 30 popular agentic and AI repos for issues to fix. Every recent bug was already claimed, so I switched to finding *gaps* myself, the way buffalo_l went into deepface.
- Filed serengil/deepface#1801 and opened serengil/deepface#1802: an SCRFD face detector backend (det_10g from InsightFace buffalo_l), the partner to my Buffalo_L recognizer.
- Proof: an exact match (0.0 difference) with insightface's own SCRFD code on 69 images and 82 faces; 11 new tests; 120 detection tests pass, the same as master; an independent review found no bugs.
- Notes: notes/deepface-1802-scrfd-detector.md

## 2026-12-14
- deepface #1802: fixed the CI type check (mypy 1.14.1). All checks are green now.
- Reviewed 3 PRs in Hugging Face libraries, each reproduced locally:
  - sentence-transformers #4584 (int8/uint8 quantization drops the top bucket): correct. The real impact on main was 121/768 dims (float32) and 395/768 (float64). Suggested `>=` so mixed float64/float32 ranges also work.
  - sentence-transformers #4586 (duplicate words shift embeddings after reload): correct; explained the OrderedDict first-position/last-value cause.
  - huggingface_hub #5596 (concurrent Windows downloads): reproduced on Windows, 175/300 failures on main vs 0/300 with the PR, also 0 with mixed hashes; pointed out an untested path.
- Notes: notes/reviews-2026-12-14-sentence-transformers-hfhub.md

## 2026-12-16
- **deepface #1802 (SCRFD) merged.** That's my second merged feature in deepface.
- Follow-ups: sentence-transformers #4586 was merged via the maintainer's #4590; #4584 adopted my `>=` suggestion (re-verified, LGTM). huggingface_hub #5596 was closed by the maintainer as out of scope.
- Reviewed transformers #52118 (`$ref` in tool schemas), peft #4331 (NaN on an empty rank-dropout mask: 196/400 on main) and accelerate #4651 (shard length: 182/3120 configs wrong on main). Each was reproduced locally.
- Profile README: SCRFD moved to Merged, and ML-library reviews added.
- Notes: notes/reviews-2026-12-16-transformers-peft-accelerate.md
