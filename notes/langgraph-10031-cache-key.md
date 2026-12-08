# langgraph #10031: message ids in the node cache key (reviewed 2026-12-08)

PR: langchain-ai/langgraph#10031 · My review: one blocking request (a RemoveMessage collision)

## Background concepts

- **LangGraph** runs an agent as a graph of **nodes** (steps) that read and update shared **state**, usually a list of chat messages.
- **Node caching:** a node can have a `CachePolicy`. Before running it, LangGraph turns the node's input into a **cache key**. It "freezes" the input into a hashable form and pickles it into bytes. If the key was seen before, the stored result is returned and the node, often an LLM call, is skipped. That saves cost and time.
- **Message ids:** since `langchain-core` 1.9, each `HumanMessage("hi")` gets a **random id** (`lc_...`) when it's created.

## The bug (before)

The ids went into the key. Two identical prompts therefore had different keys, so **the cache never hit** and every run paid for the LLM call again.

## The PR (after)

In `_freeze`, each message is copied with `id=None` (`model_copy`, so the caller's object isn't modified) before it goes into the key. Content, role, `tool_call_id`, tool calls and `name` still count. The PR also checks hashability by actually calling `hash()`, because a tuple can contain lists.

## What the review found

1. **False hit with `RemoveMessage` (blocking).** A `RemoveMessage(id="a")` means "delete message a". Its id *is* its meaning. With ids stripped, deleting a and deleting b produce the same key. A false hit is worse than a miss: you silently get the wrong cached result. I verified this myself: `k([RemoveMessage(id='a')]) == k([RemoveMessage(id='b')])` returns `True`.
2. **Too broad.** User-assigned ids are dropped too. Only stripping auto-generated `lc_` ids would fix exactly the bug.
3. **Incomplete.** Messages inside Pydantic `BaseModel` state keep their ids, so those graphs still never hit the cache.
4. **Cost.** Building a key for 5,000 messages went from about 9.5 ms to about 29 ms. That's small next to an LLM call.

## The main lesson

**A cache key must include everything that affects the output, and nothing else.** Dropping a field is safe only when that field never changes the result. The same field (`id`) is noise on a `HumanMessage` but the whole payload on a `RemoveMessage`.

## Practical notes

- On Windows, `uv sync` for langgraph fails because `uvloop` won't build. Use a plain venv with `uv pip install -e`.
- Run the tests with `NO_DOCKER=true`, or they hang waiting for Docker services.
