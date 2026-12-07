# crewAI #10298: context windows for OpenAI-compatible providers

Issue: crewAIInc/crewAI#10295 · PR: crewAIInc/crewAI#10298 · Related: #8013 (Groq)

## 1. Background concepts

**Context window.** This is the maximum number of tokens a model can read in one request: system prompt, conversation history, tool results and the new question together. Llama-3.1-70B has about 128k tokens. Old MythoMax-13B has 4k.

**Why an agent framework cares.** A crewAI agent keeps adding messages to memory as it calls tools. Before each call it asks `llm.get_context_window_size()` to decide whether the history still fits. If it doesn't, the agent *compacts* it by summarizing older messages. CrewAI only plans to use 85% of the window (`CONTEXT_WINDOW_USAGE_RATIO = 0.85`) to leave room for the answer.

- **Number too small:** the agent summarizes far too early and forgets useful details. It's wasteful, but nothing crashes.
- **Number too big:** the agent sends more tokens than the model accepts, and the provider rejects the request with a "context length exceeded" error. This is the dangerous case.

**OpenAI-compatible providers.** Many hosts (DeepInfra, OpenRouter, Cerebras, DashScope, DeepSeek, Ollama, vLLM) expose the same HTTP API as OpenAI. CrewAI reuses its OpenAI client for all of them through `OpenAICompatibleCompletion`, a subclass of `OpenAICompletion`. Each provider is a `ProviderConfig` entry: base URL, API-key env var and so on.

**The catalog.** CrewAI ships LiteLLM's `model_prices_and_context_window.json`, a big dictionary of model id → limits. The keys are provider-qualified:

```
"deepinfra/NousResearch/Hermes-3-Llama-3.1-70B": {"max_input_tokens": 131072, ...}
"cerebras/qwen-3-32b":                             {"max_input_tokens": 128000, ...}
```

The same model can have different limits on different hosts, because each host picks its own maximum length.

## 2. What was wrong (the "before")

`OpenAICompatibleCompletion` had no `get_context_window_size()` of its own, so it inherited OpenAI's version:

```python
# OpenAICompletion.get_context_window_size
resolve_context_window_size(self.model, OPENAI_CONTEXT_WINDOWS, ...)
```

Two problems:
1. `OPENAI_CONTEXT_WINDOWS` contains only OpenAI's own models, so `NousResearch/Hermes-3-Llama-3.1-70B` is never found there.
2. On a miss, it falls back to `BARE_CONTEXT_WINDOWS`. That index strips the model id down to a "bare" family name and takes a **majority vote** across every provider. It's a guess: if most hosts serve qwen-3-32b with 32k, Cerebras gets 32k even though the catalog says Cerebras serves 128k. If nothing matches, the result is the 8,192 default.

Result: 157 of the 289 catalogued models for these providers got the wrong number. 131 deepinfra models got 6,963 (8,192 × 0.85), and a few got a number **larger** than their real limit.

The real answer was already in the catalog under `"deepinfra/<model>"`. Nobody looked there.

## 3. What the PR does (the "after")

```python
def get_context_window_size(self) -> int:
    provider_model = f"{self.provider}/{self.model}"      # "deepinfra/NousResearch/Hermes-3-..."
    if provider_model not in LLM_CONTEXT_WINDOW_SIZES:    # host not listed → change nothing
        return super().get_context_window_size()
    return resolve_context_window_size(
        provider_model, LLM_CONTEXT_WINDOW_SIZES,
        default=DEFAULT_CONTEXT_WINDOW_SIZE,
        configured=self.context_window_size,             # user's explicit value still wins
    )
```

In words: **if the catalog has an exact entry for this host and this model, trust it. Otherwise behave exactly as before.**

## 4. The design decision the cross-check caught

The first version copied the Groq override from #8013: look up `provider/model`, then the bare `model` id in the *whole* catalog. The independent review found that this also changed about 2,000 model ids for `hosted_vllm`/`ollama`, which are servers people run themselves.

Example: you run `meta-llama/Llama-3.1-8B-Instruct` on your own vLLM server with `--max-model-len 8192`. The broad version would borrow another host's 128k entry, so crewAI would think the window is 108k and overflow your server. That's the "too big" failure the issue complains about.

So the lookup was narrowed to **exact `provider/model` entries only**. This is a general lesson: *a fix should change exactly the cases you can prove, and leave the rest alone.*

## 5. Tests and why each exists

| Test | Proves | Fails on main? |
|---|---|---|
| `test_every_catalogued_model_uses_its_provider_entry[provider]` | All 289 catalogued models resolve to their own catalog entry | Yes, for 5 providers. This is the regression test. |
| `test_models_not_listed_under_the_provider_keep_the_openai_lookup` | Self-hosted and unlisted ids are unchanged | No. It's a guard against future over-reach. |
| `test_configured_window_wins_over_the_catalog` | `LLM(..., context_window_size=N)` still overrides | No (guard) |
| `test_uncatalogued_model_falls_back_to_the_default` | Unknown models still get 8,192 | No (guard) |

**Why the regression test reuses one client.** Building a client takes about 0.25 s, so 140 deepinfra models took 37 s. The suite kills any test that runs over 60 s, so on a busy machine it failed at random. Using `model_copy(update={"model": m})` swaps only the id, which brings the whole class down to about 6 s. This is safe because the lookup reads only `provider`, `model` and `context_window_size`.

## 6. What could still be improved

- **Interaction with #8013.** Both PRs touch the same method. Whichever merges second needs a small rebase, and the PR body explains both orders.
- **Ollama/vLLM users still get guesses.** The real fix there is asking the server for its limit, e.g. vLLM's `/v1/models` returns `max_model_len`. That could be a later feature.
- **The catalog is a snapshot.** When LiteLLM updates it, values change. The tests iterate over the catalog instead of hardcoding numbers, so they keep working after an update.

## 7. Process lessons

1. Measure before claiming. A script comparing old and new values for every model turned "I think it's wrong" into "157 of 289 are wrong".
2. Compare test failures against `main`. On Windows, 10 async tests fail on `main` too, so they aren't this PR's fault.
3. Get an independent review of your own diff. It caught the vLLM/Ollama over-reach I missed.
4. Read CONTRIBUTING.md. crewAI requires disclosure of AI-assisted work.
