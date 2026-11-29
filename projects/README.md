# The three capstones

You learn each capstone **one agent per week**. Every agent you add uses exactly the concept that week teaches. By
week 12 you have built three systems piece by piece, and you know why each piece is there.

Three rules make this work:

1. **Offline first, then Claude.** Every project runs end to end with **fixtures** and **scripted models**. The
   fixtures are a fictional paper corpus, a toy paper with a runnable experiment, fictional job boards and a
   fictional team page. Offline runs cost nothing, are deterministic and are testable. When a stage works offline,
   switch on `AnthropicLLM` and compare.
2. **Planted mistakes.** The fixtures contain errors on purpose, and your agents must catch them:
   * a paper-table number that does **not** reproduce;
   * one that only **partially** reproduces;
   * a job post carrying a **prompt injection**;
   * resume bullets that would **overstate** your evidence.

   A system you can't test against known mistakes is a system you can't trust.
3. **Autonomy follows verifiability.** Agents act on their own where a check is cheap: citations, sandboxed runs,
   tolerances, guards. **You** stay in the loop for ideas, claims about yourself, and messages to people (see the
   *From vibe coding to autonomous agents* page).

---

## A · ResearchCrew — survey → understand → reproduce → validate → novelty → co-write

```
Surveyor ──► Explainer ──► Reproducer ──► Validator ──► Novelty scout ──► [you approve an idea] ──► Co-writer
 (RAG, W4)   (cards, W5–6)  (sandbox, W6)   (evals, W8)    (prior art, W8)                         (W7)
```

| Week | Milestone | What you learn by building it |
|---|---|---|
| 2 | `search_papers` / `get_paper` tools | Tool design, the agent loop |
| 3 | `DESIGN.md` | Autonomy levels, checkpoints, failure modes |
| 4 | **A1 Surveyor**: query expansion, hybrid search, citation hop, survey table | RAG, recall@k, verifying citations |
| 5–6 | **A2 Explainer** (paper card with every number and its table cell) and **A3 Reproducer** (sandboxed runs, 3 seeds) | Structured output, context, orchestration, checkpoint/resume |
| 7 | MCP server, ports to the Agent SDK and LangGraph, **A6 Co-writer** (BibTeX + related work, citation check) | Protocols, frameworks |
| 8 | **A4 Validator** (tolerance = max(0.3 dB, 2·std)), **A5 Novelty scout**, `evals/` | Honest evaluation |

Run it (PowerShell, repo root, venv active):

```powershell
python -m projects.research_crew.run --offline --fresh       # stops at the idea gate
python -m projects.research_crew.run --offline --approve     # writes runs/research_crew/draft/
python -m projects.research_crew.evals.run_evals             # recall@10 with CI; validator pass^k
pip install mcp; claude mcp add research-crew -- python -m projects.research_crew.mcp_server
```

Expected offline result: 9 runs, 7 reproduced, 1 partially (Wiener-ML at 10 dB), 1 not reproduced (Wiener-DD at
0 dB). Then point the Surveyor at arXiv and Semantic Scholar (`ArxivSource`, `SemanticScholarSource`; both cached
and rate-limited) and at a real paper of yours.

## B · CareerAgent — profile → tailor → scout → contacts → outreach

```
Profile (you verify every claim) ──► Scout (public job-board APIs) ──► Tailor + fabrication verifier
                                                                   └──► Contacts (public, sourced) ──► Drafts ──► YOU send
```

| Week | Milestone | What you learn by building it |
|---|---|---|
| 5 | **B1 Profile**: resume + GitHub → evidence records; you set `verified` | Memory as evidence; human confirmation |
| 9 | **B2 Tailor + verifier**: bullets must cite verified evidence; numbers, tools and seniority verbs are checked | Verifiers beat prompts |
| 9 | **B3 Scout**: Greenhouse, Lever and Ashby public job-board APIs; dedupe; explained fit score | Real APIs, terms of use |
| 9 | **B4 Contacts + outreach**: only public professional info with a source URL; drafts in SQLite; guarded `send_email` | Prompt injection, the lethal trifecta, guards in code |

```powershell
python -m projects.career_agent.run profile          # then edit runs\career_agent\profile.json → "verified": true
python -m projects.career_agent.run scout
python -m projects.career_agent.run tailor --job gh-101
python -m projects.career_agent.run outreach --job gh-101
python -m projects.career_agent.run injection-demo   # the malicious post tries to exfiltrate; the guard blocks it
```

**Ground rules** (also in `DESIGN.md`):

* no scraping against a site's terms, and no LinkedIn automation;
* no guessing email addresses;
* nothing about you enters a prompt unless you put it in your profile;
* the agent never sends anything. You do.

## C · Voice mock-interview coach (weeks 10–12)

The same `Agent`, wrapped in `VoiceAgent`. It speaks in short turns, asks one question at a time, follows up when
an answer is thin, and repairs its history on barge-in. Questions come from this app's question bank. Answers are
scored with an explainable rubric: coverage of key ideas, length, fillers and signposting.

```powershell
python -m projects.voice_coach.run                 # text mode: type your answers
python -m projects.voice_coach.run --claude        # Claude as the interviewer
```

Week 11 puts it behind Pipecat or LiveKit Agents (see `voice_coach/pipeline_pipecat.py`). Week 12 evaluates it with
simulated candidates (cut-off rate, false barge-ins, follow-up relevance, p95 latency). This capstone is the one to
demo in a Voice Agents interview.

## Going live with Claude

Set your key for the session, run any stage with Claude (see each `run.py` / `--claude`), and keep three habits:

```powershell
$env:ANTHROPIC_API_KEY = "sk-ant-..."    # never commit it; .env is git-ignored
```

1. **Read the trace.** `res.trace.pretty()`
2. **Read the cost** in `agentlab.cost` (`usage_cost`).
3. **Re-run the evals** after every prompt change.
