"""The five workflow patterns from Anthropic's "Building effective agents" (Dec 2024), as plain functions.

A *workflow* runs LLM calls along code paths you wrote; an *agent* decides its own path. Most production systems
are workflows with an agent or two inside. Each function takes ``call(prompt) -> str`` (any LLM wrapped as a
function), so the patterns are visible without framework noise.

    prompt chaining      a → gate → b → c
    routing              classify → one of N handlers
    parallelization      sectioning (different sub-tasks) or voting (same task N times)
    orchestrator-workers planner decides sub-tasks at run time → workers → synthesizer
    evaluator-optimizer  generate → critique → revise, until the critic passes it
"""
from __future__ import annotations

import json
import re
from collections import Counter
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass

from .llm import LLM, user

Call = Callable[[str], str]


def as_call(llm: LLM, system: str = "", max_tokens: int = 2048) -> Call:
    """Wrap an LLM as ``prompt -> text``."""
    return lambda prompt: llm.complete([user(prompt)], system=system, max_tokens=max_tokens).text


@dataclass
class ChainStep:
    name: str
    template: str                                 # uses {input} and any earlier step name, e.g. {outline}
    gate: Callable[[str], bool] | None = None      # programmatic check; failing stops the chain


def chain(call: Call, steps: list[ChainStep], input: str) -> dict[str, str]:
    """Prompt chaining. Returns every intermediate output (keyed by step name); raises if a gate fails."""
    out = {"input": input}
    for s in steps:
        out[s.name] = call(s.template.format(**out))
        if s.gate and not s.gate(out[s.name]):
            raise ValueError(f"gate failed after step '{s.name}'")
    return out


def route(call: Call, routes: dict[str, Callable[[str], str]], input: str, default: str | None = None) -> tuple[str, str]:
    """Routing: ask the model for one label, then dispatch. Returns (label, handler output)."""
    labels = list(routes)
    raw = call(f"Classify the request into exactly one of: {', '.join(labels)}.\n"
               f"Answer with the label only.\n\nRequest: {input}")
    label = next((l for l in labels if l.lower() in raw.lower()), default or labels[0])
    return label, routes[label](input)


def parallel(fns: list[Callable[[], str]], max_workers: int = 8) -> list[str]:
    """Sectioning: run independent sub-tasks concurrently; results in input order."""
    with ThreadPoolExecutor(max_workers=max_workers) as ex:
        return list(ex.map(lambda f: f(), fns))


def vote(call: Call, prompt: str, n: int = 5, extract: Callable[[str], str] = lambda s: s.strip().lower()) -> tuple[str, float]:
    """Voting / self-consistency: ask n times, return the majority answer and its agreement fraction."""
    answers = parallel([lambda: extract(call(prompt)) for _ in range(n)])
    top, k = Counter(answers).most_common(1)[0]
    return top, k / n


def parse_json(text: str):
    """First JSON object/array in a model reply (tolerates ```json fences and prose around it)."""
    m = re.search(r"```(?:json)?\s*(.*?)```", text, re.S)
    s = m.group(1) if m else text
    start = min([i for i in (s.find("{"), s.find("[")) if i >= 0], default=-1)
    if start < 0:
        raise ValueError("no JSON found")
    depth, quote, esc = 0, False, False
    for i, ch in enumerate(s[start:], start):
        if quote:
            esc = (ch == "\\") and not esc
            if ch == '"' and not esc:
                quote = False
            continue
        if ch == '"':
            quote = True
        elif ch in "{[":
            depth += 1
        elif ch in "}]":
            depth -= 1
            if depth == 0:
                return json.loads(s[start:i + 1])
    raise ValueError("unbalanced JSON")


def orchestrator_workers(plan_call: Call, worker: Callable[[str], str], synth_call: Call, task: str,
                         max_subtasks: int = 6) -> dict:
    """The planner writes the sub-tasks (as a JSON list) at run time — unlike sectioning, where you do."""
    raw = plan_call(f"Break this task into at most {max_subtasks} independent sub-tasks. Reply with a JSON list "
                    f"of strings, each a complete instruction.\n\nTask: {task}")
    subtasks = [str(s) for s in parse_json(raw)][:max_subtasks]
    results = parallel([lambda s=s: worker(s) for s in subtasks])
    joined = "\n\n".join(f"## Sub-task {i + 1}: {s}\n{r}" for i, (s, r) in enumerate(zip(subtasks, results)))
    final = synth_call(f"Task: {task}\n\nWorker results:\n{joined}\n\nWrite the final answer.")
    return {"subtasks": subtasks, "results": results, "final": final}


@dataclass
class Critique:
    passed: bool
    feedback: str


def evaluator_optimizer(generate: Callable[[str, str], str], evaluate: Callable[[str], Critique], task: str,
                        max_rounds: int = 3) -> dict:
    """generate(task, feedback) → draft; evaluate(draft) → Critique. Stops when it passes or rounds run out.
    The evaluator can be code (tests, a linter, a numeric check) — that's the most reliable kind."""
    feedback, history = "", []
    for r in range(1, max_rounds + 1):
        draft = generate(task, feedback)
        c = evaluate(draft)
        history.append({"round": r, "draft": draft, "passed": c.passed, "feedback": c.feedback})
        if c.passed:
            return {"final": draft, "rounds": r, "passed": True, "history": history}
        feedback = c.feedback
    return {"final": history[-1]["draft"], "rounds": max_rounds, "passed": False, "history": history}
