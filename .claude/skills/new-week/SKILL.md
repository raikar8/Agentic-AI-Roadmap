---
name: new-week
description: Add or rewrite a week of the Agent Lab curriculum (content/weeks/wNN.md) to the content rubric, with sources, questions, an exercise and a lab or project step. Use when asked to add, extend or deepen a week or a theory day.
---
# New or revised week

1. **Read first**: docs/SPEC.md (rubric), the neighbouring weeks, and `content/reading.md` for that week.
2. **Research**: for every new fact, find a primary source (paper, standard, official docs, engineering blog).
   Add papers to `content/reading.md` under `## WNN` in the house format; add new domains to
   `content/allowed_domains.txt` and tell the user which ones you added.
3. **Write** `content/weeks/wNN.md`: frontmatter (`week`, `phase`, `title`, `goal`, `lab`), `## D1 · …` to
   `## D5 · …` (each: plain-language idea → mechanism → worked example or figure → voice-agent angle → source),
   `## Project` (a capstone milestone that runs offline), `## Questions` (`??* dN [tags] | question` + answer,
   ≥ 6 questions covering all five days).
4. **Code it**: if the week needs an exercise, add it to the right `tools/ex_*.py` and run
   `python tools/make_exercises.py`; never edit generated files. New figures go in `agentprep/figures.py`.
5. **Consistency**: every file path, flag and function you mention must exist (tests check this).
6. **Verify**: run `.\scripts\check.ps1` (or `python -m pytest -q`), then ask the `fact-checker` subagent to review
   the week, fix what it finds, and summarise for the user what was checked and what could not be.
