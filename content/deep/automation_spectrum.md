# From vibe coding to fully autonomous agents

How much of the work the machine does, and how much the human checks, varies a lot between AI systems. This page
puts the types you'll meet in interviews and job descriptions on one map. It uses the same two axes as week 1:

* **Who decides the next step.** This is the autonomy level, named by the human's role in Feng, McDonald & Zhang's
  [Levels of Autonomy for AI Agents](https://arxiv.org/abs/2506.12469): operator, collaborator, consultant,
  approver, observer.
* **Who checks the result, and when.** This covers review, tests, approvals and logs.

Autonomy is a **deployment choice**, separate from capability: the same model can sit at any level
([Feng et al.](https://arxiv.org/abs/2506.12469); [Morris et al., Levels of AGI](https://arxiv.org/abs/2311.02462)).
The car analogy follows [SAE J3016](https://www.sae.org/standards/content/j3016_202104/). There, the levels are
defined by who drives and who is the fallback. They are not defined by how good the sensors are.

```dot The spectrum (left = human does more, right = machine does more)
digraph G { rankdir=LR; node[shape=box, style="rounded,filled", fillcolor="#eef3fb"];
 a[label="Autocomplete\nL1"]; b[label="Chat assistant\nL1–L2"]; c[label="IDE assistant /\npair programmer\nL2"];
 v[label="Vibe coding\nL2 tool, no review", fillcolor="#fde2e2"];
 d[label="Agentic coding\nwith permissions\nL3–L4"]; e[label="Workflow automation\n(LLM steps in fixed code)\nL4–L5"];
 f[label="Autonomous agent\nwith guardrails\nL4–L5"]; g[label="Multi-agent /\nlong-running agents\nL5"];
 a -> b -> c -> v -> d -> e -> f -> g; }
```

| # | System type | Who decides the next step | Who checks, when | Where errors get caught | Typical risk |
|---|---|---|---|---|---|
| 1 | **Autocomplete** (inline code or text suggestions) | You | You, keystroke by keystroke | Immediately | Subtle wrong suggestions accepted out of habit |
| 2 | **Chat assistant** (answers you copy by hand) | You | You, when you paste | When you run it | Confident wrong answers; no access to your context |
| 3 | **IDE assistant / pair programmer** (edits the file you point at) | Both, turn by turn | You review each diff | At review | Review fatigue |
| 4 | **Vibe coding** — prompting, accepting every change, not reading the code (term coined by Andrej Karpathy in Feb 2025; precise line drawn by [Willison](https://simonwillison.net/2025/Mar/19/vibe-coding/)) | You prompt each step | **Nobody** reads the code | In production, by users | Security bugs and code nobody can explain. In car terms: an L2 system driven as if it were L4 (*automation complacency*) |
| 5 | **Agentic coding with permissions** (e.g. Claude Code: plan mode, then edits with permission prompts, or an auto mode where a classifier reviews actions — [Permission modes](https://code.claude.com/docs/en/permission-modes), [auto mode](https://www.anthropic.com/research/claude-code-auto-mode)) | The agent, inside rules you set | You approve risky actions; tests and hooks check every change | At the gate (hook or test) | Over-broad permissions; prompt injection from files or web pages |
| 6 | **Workflow automation** (LLM steps inside code paths you wrote — [Building effective agents](https://www.anthropic.com/research/building-effective-agents)) | Your code | Schema validation, evals in CI | At each step's validator | Silent drift when inputs change |
| 7 | **Autonomous agent with guardrails** (the model picks tools in a loop; side effects gated) | The agent | Guards enforced in code; humans approve side effects; traces | At the guard, or afterwards in traces | Tool misuse, cost blow-ups, exfiltration ([lethal trifecta](https://simonwillison.net/2025/Jun/16/the-lethal-trifecta/)) |
| 8 | **Multi-agent and long-running agents** (orchestrator plus workers; hours of work across sessions, with harnesses and checkpoints — [multi-agent research](https://www.anthropic.com/research/multi-agent-research-system), [long-running harnesses](https://www.anthropic.com/research/effective-harnesses-for-long-running-agents)) | Agents | Evals, verifiers, logs; a human reads the result | At verification, or late | Compounding errors, conflicting decisions between agents ([Cemri et al.](https://arxiv.org/abs/2503.13657)), token cost |

## How to talk about this in an interview

1. **Name the level, then name the check.** For example: "This is L4: the agent books, and the caller confirms.
   The check is a read-back of the date and the member number."
2. **Autonomy should follow verifiability.** Give the machine more autonomy where results can be checked cheaply
   and automatically, such as tests, schemas, reproduced numbers or exact tool arguments. Keep the human in the
   loop where they can't, such as novelty, tone or sending an email to a stranger.
3. **Reversibility matters as much as accuracy.** Reading is safe to automate. Sending, paying and deleting are
   not, so gate them.
4. **Vibe coding has a place, but a narrow one:** throwaway prototypes and personal tools with no secrets and no
   users. Willison's rule is that if you reviewed, tested and understood the code, it isn't vibe coding.

## Where this course's projects sit

| Project | Component | Level | The check |
|---|---|---|---|
| ResearchCrew | Surveyor, Explainer, Reproducer | L3 | Citation verifier, sandbox, three seeds |
| ResearchCrew | Novelty, Writer | L2 | **You approve the idea** before anything is written |
| CareerAgent | Scout, Tailor | L3 | Fabrication verifier: every bullet cites verified evidence |
| CareerAgent | Outreach | L1 | **You edit and send** every message; the agent cannot send |
| Voice coach | Interviewer | L4 | Rubric scoring, which you calibrate against your own grades |

## The voice angle

A production voice agent usually runs at **L4 for actions**: it asks "Shall I book the 9:15?" before booking. It
must still feel instantaneous, and every confirmation costs a turn of about one to two seconds. So in voice,
autonomy decisions are also **latency decisions** (weeks 10–12).
