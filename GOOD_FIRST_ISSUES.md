# Good First Issues — Agentic AI & RAG

Snapshot pulled 2026-12-01 (open, unassigned). Before starting: re-check the issue, comment to claim it, read CONTRIBUTING.md.

Status legend: `[ ]` todo · `[~]` claimed/in progress · `[x]` PR merged

## Easiest wins (docs / examples)

### crewAIInc/crewAI
- [ ] [#8070](https://github.com/crewAIInc/crewAI/issues/8070) [docs] Runnable conversational Flow persistence and restart example
- [ ] [#8071](https://github.com/crewAIInc/crewAI/issues/8071) [docs] Demonstrate a custom input provider for Flow.ask()
- [ ] [#8003](https://github.com/crewAIInc/crewAI/issues/8003) [docs] Runnable offline custom LLM quick-start example
- [ ] [#8002](https://github.com/crewAIInc/crewAI/issues/8002) [docs] Fix custom LLM stop-word example to stop at the earliest match
- [~] [#8009](https://github.com/crewAIInc/crewAI/issues/8009) [FEATURE] Add Groq to native OpenAI-compatible provider routing ← you've used Groq — taken (8+ PRs); reviewed #8013 instead
- [ ] [#8010](https://github.com/crewAIInc/crewAI/issues/8010) [FEATURE] Add Fireworks AI to OpenAI-compatible provider routing
- [ ] [#8069](https://github.com/crewAIInc/crewAI/issues/8069) [BUG] Restore Flow.chat() configuration when trace finalization fails

### run-llama/llama_index
- [ ] [#24223](https://github.com/run-llama/llama_index/issues/24223) [Bug] CorrectnessEvaluator scores an answer with no reference ← good RAG-eval learning
- [ ] [#23683](https://github.com/run-llama/llama_index/issues/23683) [Bug] Disabled metadata still consumes splitter budget and can block ingestion ← chunking internals
- [ ] [#23679](https://github.com/run-llama/llama_index/issues/23679) [Bug] SimplePropertyGraphStore relation upserts ignore updated properties ← graph RAG
- [ ] [#24043](https://github.com/run-llama/llama_index/issues/24043) [Docs] Local OpenAILike recipe with explicit capabilities and model discovery

### Unstructured-IO/unstructured
- [ ] [#2513](https://github.com/Unstructured-IO/unstructured/issues/2513) feat/clean_newline

## Medium (code + tests)

### modelcontextprotocol/python-sdk
- [ ] [#226](https://github.com/modelcontextprotocol/python-sdk/issues/226) Improve docstring → tool JSON schema conversion in FastMCP ← great MCP learning
- [ ] [#156](https://github.com/modelcontextprotocol/python-sdk/issues/156) Support logging to stderr in Jupyter environments
- [ ] [#1401](https://github.com/modelcontextprotocol/python-sdk/issues/1401) ClientSession error handling
- [ ] [#1933](https://github.com/modelcontextprotocol/python-sdk/issues/1933) transport="stdio" closes real stdio, causing ValueError after server exits

### chroma-core/chroma
- [ ] [#1770](https://github.com/chroma-core/chroma/issues/1770) AzureOpenAI embedding needs `azure_deployment`
- [ ] [#2054](https://github.com/chroma-core/chroma/issues/2054) Enable mypy lint in CI
- [ ] [#2524](https://github.com/chroma-core/chroma/issues/2524) Client/server versioning compatibility

### confident-ai/deepeval (help wanted)
- [ ] [#2396](https://github.com/confident-ai/deepeval/issues/2396) Optional user-defined prompt builder for synthesizer
- [ ] [#508](https://github.com/confident-ai/deepeval/issues/508) Support popular benchmarks

### Arize-ai/phoenix (help wanted)
- [ ] [#9294](https://github.com/Arize-ai/phoenix/issues/9294) Export experiments for integration with other dashboards

## Harder (core framework)

### langchain-ai/langgraph (help wanted)
- [ ] [#5225](https://github.com/langchain-ai/langgraph/issues/5225) Default value of state variable not working with reducer function
- [ ] [#2555](https://github.com/langchain-ai/langgraph/issues/2555) Pydantic state with aliased fields
- [ ] [#5077](https://github.com/langchain-ai/langgraph/issues/5077) Pandas serialization with msgpack
- [ ] [#6412](https://github.com/langchain-ai/langgraph/issues/6412) ToolNode ainvoke freezes on sse_read_timeout

## Unclaimed bugs found 2026-12-08 (no PR, no "I'll take it" comment)
- [x] ~~[python-sdk#3990](https://github.com/modelcontextprotocol/python-sdk/issues/3990) 1.x: request timeout never sends `notifications/cancelled` (confirmed on `origin/v1.x` session.py:293; backport of 2.x #2838)~~ reporter has a fix ready (reporter gets first call)
- [x] ~~[haystack#14113](https://github.com/deepset-ai/haystack/issues/14113) Component fed by a loop exit runs before the loop finishes (P2, pipeline scheduler)~~ reporter has a fix ready and asked to be assigned
- [ ] [haystack#14114](https://github.com/deepset-ai/haystack/issues/14114) LLMRanker/QueryExpander default to `gpt-4.1-mini` (P1, tiny, but maintainers pick the replacement)
- [ ] [llama_index#24786](https://github.com/run-llama/llama_index/issues/24786) multi-modal program/evaluators hard-code `gpt-4.1`

Skipped: most bugs from the last 2 weeks in langchain, smolagents, mem0, agno and langgraph already have a claim comment or a PR.

## No labelled beginner issues right now
ragas, langfuse, vanna, pydantic-ai, smolagents, MCP servers, qdrant-client, docling, LightRAG, graphrag, dspy.
Browse their recent issues manually or watch for new labels.

## Refresh this list
```bash
gh issue list -R <owner/repo> --state open --label "good first issue" --search "no:assignee"
```
