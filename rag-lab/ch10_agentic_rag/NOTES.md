# Ch10 — Agentic RAG (bridge to Weeks 4–6)

## Concept
Naive RAG retrieves once, blindly. **Agentic RAG** lets the LLM make decisions in a loop:

```
question → [route: need retrieval?] → retrieve → [grade: are docs relevant?]
                                         ↑                 │ no
                                         └── rewrite query ┘
                                                           │ yes
                                       generate → [check: grounded?] → answer
```

Named patterns:
- **Corrective RAG (CRAG)**: grade retrieved docs; if poor, rewrite query or fall back to web search.
- **Self-RAG**: model reflects on whether to retrieve and whether its output is supported.
- **Adaptive RAG**: route by question complexity (no retrieval / single-shot / multi-step).
- **RAG as a tool**: give an agent a `search_docs` tool and let it call it as needed — this is where `agents/` (Week 4) starts.

Always cap iterations — loops cost tokens and latency.

## Code snippets

**Corrective loop**
```python
for attempt in range(MAX_TRIES):
    docs = [d for d in retrieve(query) if grade(question, d)]   # LLM yes/no
    if docs:
        return generate(question, docs)
    query = rewrite(query)
return "I couldn't find this."
```

**RAG as a tool for an agent**
```python
search_tool = {
    "name": "search_handbook",
    "description": "Search the Acme Transit policy handbook.",
    "input_schema": {"type": "object",
                     "properties": {"query": {"type": "string"}},
                     "required": ["query"]},
}
```

## Read
- Yan et al. 2024, "Corrective Retrieval Augmented Generation"
- Asai et al. 2023, "Self-RAG"
- LangGraph tutorials: "Agentic RAG", "Corrective RAG"

## Run
`python ch10_agentic_rag/self_correcting_rag.py "my toddler is 4, ticket?"`

## Exercises
1. Add a router step: answer small-talk without retrieval.
2. Add a final groundedness check; regenerate once if it fails.
3. Re-implement this loop as a LangGraph `StateGraph` in `agents/` — that's your Week 4 kick-off.
4. Score it with ch08 harness vs naive RAG; note the extra latency/cost.

## State of the art (2026)
- **Tool-calling agents** with `search` as a tool (ReAct-style) are now the default "agentic RAG", often exposed over **MCP**.
- **Corrective RAG / Self-RAG / Adaptive RAG**, usually built as LangGraph state machines.
- **Deep-research agents**: plan, then run many searches in parallel, read, reflect, and write a cited report. Usually an orchestrator with sub-agents.
- **RL-trained search agents** (Search-R1, ReSearch-style): models learn *when* and *what* to search.
- **Memory**: long-term user memory as another retrieval source (Week 7-9 topic).
- **Guardrails**: cap the number of steps and tokens, set a cost budget, and trace everything (Langfuse/Phoenix).
