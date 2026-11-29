# Retrospective: building Agent Lab with Claude — and what v2 changes

*Written 29 Nov 2026. Covers the v1 build session, the lessons from Sadhana Fit and Speech Lab
(their own `docs/RETROSPECTIVE.md` files), and what branch `v2` does about them.*

## 1. How v1 was built

| Step | Request | Effect |
|---|---|---|
| 1 | A long first message covering the goals, two capstones and a "3-month app like ML-Lab and Speech Lab" | Good scope, and Claude chose the project approach |
| 2 | "Push here, and add how to use Claude step by step" | The Claude track was added mid-build |
| 3 | "Write about types of systems by automation level" | A new deep dive was added mid-build |
| 4 | "…for a job role in Voice Agents in the end" | The **target role** arrived after the plan was set, so weeks were re-balanced |
| 5 | "Don't assume, cite high-quality sources; stick to Windows; include industry tools" | The **non-negotiables** arrived after most content existed, so text, commands and links were re-checked |
| 6 | "Would it work with Ollama?" | A clean extension, because the LLM interface was already pluggable |

**What Claude did that cost time.** Responsibility is shared, so these are listed too:

* **Copied the Speech Lab scaffold and renamed it with search-and-replace.** Speech-specific text stayed in pages,
  the glossary and the figures, and had to be found and rewritten by hand.
* **Wrote week text before the code it described.** The text referred to flags, field names and fixture files that
  didn't exist (`verified_by_me`, `voice_agent_engineer.json`, coach tools). They were fixed by hand, one at a time.
* **Shipped 246 files in one commit, straight to `main`, with no CI.**
* **Let the session outgrow its context.** The build had to be summarised and resumed, and detail is lost at every
  summary.
* **Relied on a final check instead of executable rules.** A linter run in v2 found duplicated solution code. The
  new quality tests found 10 theory days with no source.

## 2. What you did well, across all three apps

1. **Rich first prompts with a persona and a request for a plan.** You asked "how would you plan it?" and "what
   would you add?" instead of only "build X". This consistently produced better designs.
2. **You insisted on evidence.** This is the single biggest quality driver in all three apps.
3. **You reused a proven structure** (ML-Lab → Speech Lab → Agent Lab).
4. **One repository per app, pushed early**, so nothing lived only in a chat.
5. **You test on real hardware and real use:** the phone, the Windows PC, and two weeks of training before new
   features.
6. **Clear, complete answers to clarifying questions**, which unblock the work in one turn.

## 3. What not to do, across all three apps

1. **Don't drip-feed non-negotiables.** "Windows only", "cite everything", "target role = voice agents" and "mantra
   is mandatory" each caused rework because they arrived late. Put them in the first message, then in `CLAUDE.md`.
2. **Don't approve scope after the build.** Speech Lab's 20 → 26-week rewrite and Agent Lab's voice re-balance
   would have cost minutes at the plan stage.
3. **Don't ask for everything at once.** "All of it" gives huge diffs and long sessions that run out of context.
   Milestones with a review stop are faster in total.
4. **Don't accept "done" without a gate.** A gate is CI, tests that enforce the rules, and a short hands-on check by
   you. A "thorough check" at the end is not a gate.
5. **Don't let the same agent write and grade content.** Use an independent reviewer with a fresh context.
6. **Don't copy-paste a codebase to start a new app.** Three apps now share about 80% of their engine. Extract it.

## 4. The playbook: how to build the next app with Claude

1. **Spec session (no code).** Claude interviews you and drafts `docs/SPEC.md`: goal, user, constraints,
   non-negotiables, a rubric, outcomes, non-goals, the v1 cut and a backlog. Ask: "What would an expert add, cut or
   reorder?" Freeze the spec.
2. **Project memory.** Put `CLAUDE.md` in the repo (Claude Code loads it every session). In claude.ai, use a Project
   with the same rules as its instructions.
3. **Skeleton and CI first.** Set up the repo, test runner and lint, plus a GitHub Actions workflow on
   `windows-latest`. It should pass on an empty app.
4. **Vertical slice.** Build one week, or one screen, end to end. Review it in your browser or on your PC, then lock
   the template.
5. **Scale in batches.** One branch and pull request per batch. After each batch, run an **independent fact-check**
   and the **quality tests**.
6. **Use the right surface for each job.**

   | Job | Surface |
   |---|---|
   | Research and spec | claude.ai with web search |
   | Building on your machine | Claude Code on your Windows laptop (it sees real errors, the real UI, your phone over adb) |
   | Repetitive batches | Subagents, each with a strict schema |
   | Things that must always happen | Hooks and tests |

7. **Close the loop with data.** Use it for two weeks, export the data (Insights here, the Insights ZIP in Sadhana
   Fit), then decide the next features from it.

## 5. What v2 changes in this repository

| Problem in v1 | v2 change | Where |
|---|---|---|
| Rules lived only in chat | Project memory: non-negotiables, layout, commands, definition of done | `CLAUDE.md`, `docs/SPEC.md` |
| Decisions not written down | Eight lightweight ADRs | `docs/DECISIONS.md` |
| No CI; everything to `main` | Windows and Linux CI: lint, tests, solutions, offline capstones. Work on branches; changelog | `.github/workflows/ci.yml`, `CHANGELOG.md` |
| "Check thoroughly" at the end | **Quality gates as tests:** sources per day, reviewed domains, complete reading entries, referenced files and modules exist, dated facts | `tests/test_quality.py`, `content/allowed_domains.txt` |
| Links rot silently | A weekly link-check job | `.github/workflows/links.yml`, `tools/check_links.py` |
| No local "run what CI runs" | One command on Windows | `scripts/check.ps1` |
| Writer graded its own facts | An independent `fact-checker` subagent; a `/new-week` skill that ends with it | `.claude/agents/`, `.claude/skills/` |
| Bugs only a linter sees | `ruff` in CI; the duplicated solution code fixed in the generator | `pyproject.toml` |
| Progress data unused | **Insights page:** pace, projected finish, weak topics from mock interviews, next actions, an export for a review | `app_pages/insights.py`, `agentprep/insights.py` |
| Content gaps found by hand | Sources added to 10 days; BM25 worked example with computed numbers; blackboard failure case; week 11 aligned with the real code; a stale fact fixed | `content/weeks/` |

**Not done in v2, and why:**
* **Extracting the shared engine** used by ML-Lab, Speech Lab and Agent Lab. It is the right next step, but it
  touches three repositories, so it needs its own spec and should wait until you have used the apps for a while.
* **The link check** can't run inside Claude's sandbox, which has no general web access. It runs in GitHub Actions,
  and GitHub only lists a scheduled or manual workflow once it is on the default branch, so it starts after `v2` is
  merged.
* **CI** has run on the first push of `v2`: it passed on `windows-latest` (1 min 52 s) and `ubuntu-latest`.
