"""Capstone C — a voice mock-interview coach (weeks 10–12).

It is a VoiceAgent: the interviewer speaks short turns, asks one question at a time, follows up when an answer is
thin, and handles barge-in. Answers are scored with an explainable rubric (code first; an LLM judge is optional and
must be calibrated against your own grades with Cohen's kappa — week 8).

Text mode runs anywhere (type your answers, or pass a file). For real audio, wire the same `Coach.turn` into a
Pipecat or LiveKit Agents pipeline (see pipeline_pipecat.py) — the brain does not change.
"""
from __future__ import annotations

import random
import re
from dataclasses import dataclass, field

from agentlab import Agent, ScriptedLLM, reply
from agentlab.llm import LLM, last_user_text
from agentlab.retrieval import tokenize
from agentlab.voice import VoiceAgent

FILLERS = ["um", "uh", "like", "you know", "basically", "sort of", "kind of", "i mean"]
STRUCTURE = ["first", "second", "because", "trade-off", "tradeoff", "for example", "measured", "result", "so the"]
WPM = 150   # comfortable speaking rate used to turn word counts into seconds


@dataclass
class QA:
    question: str
    reference: str
    tags: list[str] = field(default_factory=list)


@dataclass
class Score:
    coverage: float          # share of the reference's key terms you mentioned
    seconds: float           # estimated speaking time
    fillers: int
    structure: int           # signposts / reasoning markers
    total: float
    hit: list[str]
    missed: list[str]
    advice: list[str]


def key_terms(reference: str, k: int = 12) -> list[str]:
    toks = [t for t in tokenize(re.sub(r"`[^`]*`|\$[^$]*\$", " ", reference)) if len(t) > 3]
    freq: dict[str, int] = {}
    for t in toks:
        freq[t] = freq.get(t, 0) + 1
    return [t for t, _ in sorted(freq.items(), key=lambda x: (-x[1], toks.index(x[0])))[:k]]


def score(answer: str, qa: QA) -> Score:
    terms = key_terms(qa.reference)
    mine = set(tokenize(answer))
    hit = [t for t in terms if t in mine]
    missed = [t for t in terms if t not in mine]
    words = len(answer.split())
    secs = 60 * words / WPM
    low = " " + answer.lower() + " "
    fillers = sum(len(re.findall(rf"\b{re.escape(f)}\b", low)) for f in FILLERS)
    struct = sum(1 for s in STRUCTURE if s in low)
    cov = len(hit) / max(1, len(terms))
    length_ok = 1.0 if 30 <= secs <= 120 else 0.5 if 15 <= secs <= 180 else 0.0
    total = round(100 * (0.6 * cov + 0.2 * length_ok + 0.1 * min(1, struct / 3) + 0.1 * max(0, 1 - fillers / 6)), 1)
    advice = []
    if cov < 0.4:
        advice.append("Name the key ideas explicitly: " + ", ".join(missed[:4]) + ".")
    if secs < 30:
        advice.append("Too short for an interview answer — add a concrete example or a number you measured.")
    if secs > 120:
        advice.append("Over two minutes — lead with the answer, then one example; let them ask for more.")
    if fillers >= 4:
        advice.append(f"{fillers} filler words — pause silently instead.")
    if struct < 2:
        advice.append("Signpost: 'two reasons… first… second…', and say the trade-off.")
    return Score(round(cov, 2), round(secs), fillers, struct, total, hit, missed, advice)


def question_bank(weeks: list[int] | None = None, tags: list[str] | None = None, core_only: bool = True) -> list[QA]:
    from agentprep import content
    qs = [q for q in content.all_questions() if (not weeks or q.week in weeks) and (not core_only or q.core)
          and (not tags or set(tags) & set(q.tags))]
    return [QA(q.text, q.answer, q.tags) for q in qs]


def interviewer_policy(plan: list[QA], follow_up_below: float = 0.35):
    """Offline 'brain': ask questions in order, follow up once when an answer is thin, then move on."""
    state = {"i": -1, "followed": False}

    def policy(messages, system, tools):
        said = last_user_text(messages).strip()
        if state["i"] >= 0 and said and not state["followed"]:
            s = score(said, plan[state["i"]])
            if s.coverage < follow_up_below and s.missed:
                state["followed"] = True
                return reply(f"Okay. Can you say a bit more about {s.missed[0]}?")
        state["i"] += 1
        state["followed"] = False
        if state["i"] >= len(plan):
            return reply("That's all my questions. Thanks, that was useful. Let's look at your feedback.")
        lead = "Let's start." if state["i"] == 0 else "Thanks."
        return reply(f"{lead} {plan[state['i']].question}")
    return policy, state


SYSTEM = ("You are a friendly but rigorous interviewer for a Voice Agents engineer role. Ask one question at a time "
          "from the plan, follow up once if an answer is vague, never answer for the candidate.")


class Coach:
    def __init__(self, plan: list[QA], llm: LLM | None = None, job: str = "", profile: str = ""):
        self.plan = plan
        policy, self.state = interviewer_policy(plan)
        sys = SYSTEM + (f"\n\nJob description:\n{job}" if job else "") + (f"\n\nCandidate profile:\n{profile}" if profile else "")
        if llm is not None:
            sys += "\n\nQuestion plan:\n" + "\n".join(f"{i + 1}. {q.question}" for i, q in enumerate(plan))
        self.voice = VoiceAgent(Agent(llm or ScriptedLLM(policy=policy), [], system=sys, name="interviewer"))
        self.transcript: list[tuple[str, str]] = []
        self.scores: list[tuple[QA, str, Score]] = []
        self._pending: list[str] = []

    @property
    def current(self) -> QA | None:
        i = self.state["i"]
        return self.plan[i] if 0 <= i < len(self.plan) else None

    def turn(self, said: str, barge_in_after_ms: float | None = None) -> str:
        q = self.current
        if q is not None and said:
            self._pending.append(said)
        t = self.voice.turn(said or "(start)", barge_in_after_ms)
        if q is not None and self.current is not q and self._pending:   # moved on → score the full answer
            ans = " ".join(self._pending)
            self.scores.append((q, ans, score(ans, q)))
            self._pending = []
        self.transcript += [("you", said)] if said else []
        self.transcript.append(("interviewer", t.spoken))
        return t.spoken

    @property
    def done(self) -> bool:
        return self.state["i"] >= len(self.plan)

    def report(self) -> str:
        lines = ["# Mock interview — feedback", ""]
        if self.scores:
            avg = sum(s.total for _, _, s in self.scores) / len(self.scores)
            lines += [f"**Overall: {avg:.0f}/100** over {len(self.scores)} answers", ""]
        for i, (q, ans, s) in enumerate(self.scores, 1):
            lines += [f"## {i}. {q.question}", f"*{s.total}/100 · coverage {s.coverage:.0%} · ~{s.seconds:.0f}s · "
                      f"{s.fillers} fillers*", "", "**You said:** " + ans, "",
                      "**Covered:** " + (", ".join(s.hit) or "—"), "**Missed:** " + (", ".join(s.missed) or "—"), ""]
            lines += [f"- {a}" for a in s.advice] + ["", "<details><summary>Reference answer</summary>\n\n" + q.reference +
                                                     "\n\n</details>", ""]
        lines += ["## Transcript", ""] + [f"**{who}:** {txt}" for who, txt in self.transcript]
        return "\n".join(lines)


def sample_plan(n: int = 4, seed: int = 0) -> list[QA]:
    bank = question_bank(weeks=[1, 2, 8, 9, 10, 11, 12])
    random.Random(seed).shuffle(bank)
    voice = [q for q in bank if any("voice" in t or "latency" in t for t in q.tags)]
    rest = [q for q in bank if q not in voice]
    return (voice[: n // 2] + rest)[:n]
