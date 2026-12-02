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
