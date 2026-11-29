# Agent Lab: Agentic AI Roadmap

A **12-week, day-by-day study and interview-prep app for agentic AI**. It is written for a speech/audio engineer
starting from scratch, and the goal at the end is a **Voice Agents engineer** role. It follows the same pattern as
ML-Lab and Speech Lab: daily tasks, theory with live figures, labs, tested coding exercises, a spaced-repetition
deck, a mock interview, an error log and a papers tracker.

**What's inside:**

- **Five phases, 60 theory days.** Foundations → Knowledge → Many agents & protocols → Reliability → **Voice
  agents** (weeks 10–12).
- **`agentlab/`**: a small agent framework you read and extend from scratch. It covers the Messages API, tools,
  the agent loop, workflows, planning, RAG, memory/compaction, guards, evals, a minimal MCP server and voice
  (latency model, endpointing, sentence chunking, barge-in repair). There are 19 tests.
- **12 interactive labs**: autonomy levels, agent-loop X-ray, workflow patterns, retrieval, context and
  compaction, multi-agent, MCP wire inspector, eval statistics, prompt-injection red team, voice latency,
  endpointing and barge-in, and voice-agent evaluation.
- **33 coding exercises** with reference solutions and pytest tests.
- **About 110 interview questions** with model answers, plus a **reading list of 111 primary sources** (papers,
  official docs, engineering blogs), all linked.
- **Three capstones** that you build one agent per week. All of them run **offline** on fixtures; then switch on
  the Claude API (see [`projects/README.md`](projects/README.md)):
  - **ResearchCrew**: survey → explain → reproduce → validate against the paper → find novelty with you → co-write.
  - **CareerAgent**: verified profile → job scout over public ATS APIs → honest resume tailoring → sourced
    contacts → drafts that *you* send.
  - **Voice mock-interview coach**: a voice agent that interviews you and scores your answers.
- **Claude, step by step**: 12 modules, from the first API call to Claude Code (CLAUDE.md, plan mode,
  permissions, skills, subagents, hooks, MCP, plugins), the Agent SDK, headless runs and scheduled agents.
- **Deep dives**:
  - *From vibe coding to fully autonomous agents* (system types by level of automation);
  - *Industry toolbox* (the frameworks, protocols, voice stacks and eval/observability tools used today, with docs
    links);
  - *System-design bank*.

## What's new in v3 (branch `studylab`)

Agent Lab now runs on **[studylab](https://github.com/raikar8/studylab)**, the shared engine for ML-Lab, Speech Lab
and Agent Lab. The planner, the review and mock-interview pages, Insights and the quality tests come from
`studylab-core` (pinned in `requirements.txt`), and [`course.toml`](course.toml) holds what makes Agent Lab
different. A fix in studylab now reaches every course. The full list is in [CHANGELOG.md](CHANGELOG.md).

While studylab is a private repository, `pip install -r requirements.txt` needs your GitHub sign-in (Git for
Windows' credential manager asks once). CI needs a `STUDYLAB_TOKEN` repository secret, or studylab made public.

## What's new in v2 (branch `v2`)

v2 keeps the curriculum and changes **how the project is engineered**:

* `CLAUDE.md` with the project rules, plus a spec and decision log;
* CI on Windows and Linux;
* content quality rules enforced by tests;
* a weekly link check;
* Claude Code skills, a subagent and a hook;
* an **Insights** page that turns your progress into next actions.

Why each change was made is in [docs/RETROSPECTIVE.md](docs/RETROSPECTIVE.md), and the full list is in
[CHANGELOG.md](CHANGELOG.md). To compare with v1, run `git diff main..v2 --stat`.

## Setup on Windows (PowerShell)

Install **Python 3.11+** from python.org (tick *Add python.exe to PATH*), **Git for Windows** and **VS Code**. Then:

```powershell
git clone https://github.com/raikar8/Agentic-AI-Roadmap.git
cd Agentic-AI-Roadmap
py -m venv .venv
.\.venv\Scripts\Activate.ps1          # if blocked: Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
pip install -r requirements.txt
streamlit run streamlit_app.py
```

Set your start date on **Settings**, then follow **Today**.

### Tests

```powershell
.\scripts\check.ps1                                # everything CI runs: lint, tests, solutions, offline capstones
python -m pytest -q tests                          # app pages, content, agentlab, projects
$env:AGENTLAB_TARGET = "solutions"; python -m pytest -q tests\exercises   # reference solutions
Remove-Item Env:AGENTLAB_TARGET;     python -m pytest -q tests\exercises\test_w02_agent_loop.py   # your code
```

### Using Claude

```powershell
$env:ANTHROPIC_API_KEY = "sk-ant-..."             # this session only; never commit keys (.env is git-ignored)
python -m agentlab.examples.hello                 # one call: reply, tokens, cost
python -m agentlab.examples.tool_loop             # a two-tool agent and its trace
```

**Local models with Ollama (free, private, slower and less reliable at tool use).** Ollama v0.14+ serves an
Anthropic-compatible Messages API ([docs](https://docs.ollama.com/api/anthropic-compatibility)), so `agentlab`
talks to it through `OllamaLLM` with the same message and tool shapes as Claude:

```powershell
ollama pull qwen3                                  # any model with tool support
$env:AGENTLAB_BACKEND = "ollama"; $env:AGENTLAB_MODEL = "qwen3"
python -m agentlab.examples.tool_loop              # labs, examples and the projects' live flags now use Ollama
```

Not available through Ollama: prompt caching, `tool_choice` and Claude's effort setting, so those lessons still need
Claude. Compare both backends with `python -m projects.research_crew.evals.run_evals --claude --trials 3`.

Without a key or a backend, everything runs offline with scripted models. Prices used for cost estimates live in
`agentlab/cost.py`; they were taken from the Claude models overview on 29 Nov 2026, so re-check them before quoting.

**Claude Code on Windows:** `irm https://claude.ai/install.ps1 | iex`, then run `claude` in this folder (module 6
of the Claude track). `.claude/settings.example.json` and `.claude/hooks/protect_files.py` show a permission setup
and a hook that blocks edits to secrets.

### The capstones

```powershell
python -m projects.research_crew.run --offline --fresh --approve
python -m projects.research_crew.evals.run_evals
python -m projects.career_agent.run scout
python -m projects.career_agent.run injection-demo
python -m projects.voice_coach.run
```

## Layout

| Folder | What |
|---|---|
| `agentprep/`, `app_pages/`, `streamlit_app.py` | The Streamlit app |
| `content/weeks/`, `content/claude/`, `content/deep/`, `content/reading.md` | Curriculum (Markdown) |
| `agentlab/` | From-scratch agent framework used by labs, exercises and projects |
| `exercises/`, `solutions/`, `tests/exercises/` | Coding exercises (regenerate with `python tools/make_exercises.py`) |
| `projects/` | ResearchCrew, CareerAgent, voice coach (fixtures are fictional) |
| `.claude/`, `skills/` | Claude Code examples: hook, settings, subagent, skill |

Your progress is stored in `progress.json`, and project outputs go to `runs/`. Both are git-ignored.
