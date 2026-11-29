# Agent Lab — spec (v2)

## Goal
In 12 weeks, take a speech/audio engineer from "what is an agent?" to interview-ready for **Voice Agents engineer**
roles, by building three working capstones he can demo and explain.

## Learner and constraints
One learner (speech enhancement, in-car acoustics, ITU-T). Windows laptop. ~1.5–2 h on weekdays, 2–3 h on weekends.
Paid Claude API available; also wants to run local models (Ollama). Wants only cited, high-quality sources.

## Outcomes (how we know it worked)
1. Explains and implements the agent loop, tools, RAG, memory, multi-agent, MCP, evals and injection defences from
   scratch (exercises pass; mock interview ≥ 2/3 on ★ questions).
2. Three capstones run offline end to end and against a live model, each with an eval and one measured number:
   ResearchCrew (Validator catches planted discrepancies), CareerAgent (0 fabricated bullets; injection blocked),
   voice coach (p95 voice-to-voice latency measured on his laptop).
3. Uses Claude Code and the Agent SDK fluently (Claude track checklists done).

## Non-goals
Production deployment; scraping job sites; auto-sending messages; non-Windows desktop support beyond CI.

## Content rubric (enforced by `studylab.testing`; thresholds in `course.toml` `[rubric]`)
| Unit | Rule |
|---|---|
| Theory day | ≥ 120 words of prose (code excluded); ≥ 1 linked source; one idea explained, with an example or figure where it helps |
| Question | Model answer ≥ 15 words; ★ marks the essentials |
| Link | https; domain in `content/allowed_domains.txt`; papers also in `content/reading.md` |
| Reading entry | `- [Title](https://…) — Authors, Venue Year. Why it matters.` — unique URL |
| Dated fact | Prices, versions, "current" claims state when they were checked |
| Reference | Every file path and `python -m` module mentioned in docs exists |

## Release plan
- **v1.0** (main): curriculum, framework, labs, exercises, capstones, Claude track.
- **v2.0** (this branch): engineering process — CLAUDE.md, spec, decisions, CI on Windows, quality gates as tests,
  Claude Code skills/agents/hooks, a learning-loop Insights page, retrospective.
- **Backlog** (decide with data from the Insights page after 2 weeks of use): extract the shared study-app engine
  used by ML-Lab, Speech Lab and Agent Lab into one package; real audio front end for the voice coach; live
  job-board scouting with a target-company list.
