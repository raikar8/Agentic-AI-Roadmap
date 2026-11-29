# Decisions (lightweight ADRs)

Each entry: context → decision → consequences. Add one when a choice would surprise a future reader.

**D1 · Build the agent framework from scratch (`agentlab`) instead of starting on a framework.**
The learner's goal is to build agentic systems himself and to be interviewable on internals. → A ~1,700-line
framework with the Messages API shapes. → Frameworks (Agent SDK, LangGraph) come in week 7 as *ports*, compared
against code he understands.

**D2 · Offline first: fixtures + `ScriptedLLM`.**
Tests must be free, deterministic and runnable in CI; the learner must be able to study without spending money.
→ Every lab, exercise and capstone runs offline; live models are opt-in. → Fixtures need planted mistakes
(non-reproducing numbers, an injected job post) so the offline path still teaches something.

**D3 · Fictional fixtures only.** Real companies or people in fixtures could mislead or harm. → Fictional names,
`example.org` URLs, labelled "FICTIONAL".

**D4 · Safety in code, not prompts.** Prompt instructions can be overridden by injected text; guards can't.
→ `agentlab.guards` (taint, approval, allowlists, rate limits) wraps every side-effecting tool; the injection demo
uses a deliberately gullible model to prove it.

**D5 · Streamlit for the app, Markdown for the curriculum.** Same stack as ML-Lab and Speech Lab; content is
diffable and testable. → Rich interaction is limited to what Streamlit offers; acceptable for a study app.

**D6 · Ollama through its Anthropic-compatible API (`OllamaLLM`).** One message format for Claude and local models.
→ Features Ollama doesn't support (prompt caching, `tool_choice`, effort) are not sent; lessons on them need Claude.

**D7 (v2) · Rules as tests, not as review.** v1 relied on careful writing; gaps (days without sources, text that
described non-existent flags) were found by hand. → `tests/test_quality.py` enforces the rubric in CI.

**D8 (v2) · Branch + CI as the gate.** v1 went straight to `main` in two large commits. → Work on branches, small
commits, CI on Windows and Linux must pass, tags for releases.
