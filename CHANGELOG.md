# Changelog

## 2.0.0 — branch `v2` (29 Nov 2026)
Process and quality release; the curriculum and capstones are unchanged in scope.
- **Added** `CLAUDE.md`, `docs/SPEC.md`, `docs/DECISIONS.md`, `docs/RETROSPECTIVE.md`, this changelog.
- **Added** CI on Windows and Linux (lint, tests, exercise solutions, offline capstones); weekly link check;
  `scripts/check.ps1`; `pyproject.toml`; optional pre-commit hooks.
- **Added** content quality gates (`tests/test_quality.py`) and `content/allowed_domains.txt`.
- **Added** Claude Code project setup: `.claude/settings.json` (permissions + protect-files hook), `fact-checker`
  subagent, `/new-week` and `/release` skills.
- **Added** Insights page: are you on pace, where are your weak topics, what to do next.
- **Fixed** duplicated code in a generated solution; fragile variable in `agent_loop_tokens`; unused imports.
- **Content** sources added to 10 theory days; BM25 worked example; blackboard failure case; week 11 aligned with
  the real voice coach; Speech Lab fact corrected (26 weeks).

## 1.1.0 — `main` (29 Nov 2026)
- Ollama backend (`OllamaLLM`, `AGENTLAB_BACKEND=ollama`).

## 1.0.0 — `main` (29 Nov 2026)
- 12-week curriculum, `agentlab` framework, 12 labs, 33 exercises, Claude track, deep dives, three capstones.
