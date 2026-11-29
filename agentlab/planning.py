"""Planning: plans as data.

* ``Plan`` is a DAG of steps with dependencies (ReWOO / LLMCompiler style: plan once, then execute, running
  independent steps in parallel and substituting earlier results into later arguments with ``$step_id``).
* ``plan_and_execute`` adds re-planning: after each wave the planner may revise the remaining steps.
"""
from __future__ import annotations

import re
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from typing import Any


@dataclass
class Step:
    id: str
    tool: str
    args: dict
    deps: list[str] = field(default_factory=list)


@dataclass
class Plan:
    steps: list[Step]

    @classmethod
    def from_json(cls, items: list[dict]) -> Plan:
        steps = []
        for d in items:
            deps = list(d.get("deps") or [])
            # dependencies are also implied by $refs in the arguments
            deps += [r for r in re.findall(r"\$(\w+)", str(d.get("args", {}))) if r not in deps]
            steps.append(Step(str(d["id"]), d["tool"], dict(d.get("args") or {}), deps))
        return cls(steps)

    def validate(self, tools: set[str] | None = None) -> list[str]:
        ids = [s.id for s in self.steps]
        errs = [f"duplicate step id {i}" for i in set(ids) if ids.count(i) > 1]
        for s in self.steps:
            errs += [f"step {s.id} depends on unknown step {d}" for d in s.deps if d not in ids]
            if tools is not None and s.tool not in tools:
                errs.append(f"step {s.id} uses unknown tool {s.tool}")
        try:
            self.waves()
        except ValueError as e:
            errs.append(str(e))
        return errs

    def waves(self) -> list[list[Step]]:
        """Topological layers (Kahn's algorithm): every step in a wave depends only on earlier waves."""
        by_id = {s.id: s for s in self.steps}
        indeg = {s.id: len([d for d in s.deps if d in by_id]) for s in self.steps}
        done: set[str] = set()
        out = []
        while len(done) < len(self.steps):
            wave = [by_id[i] for i, k in indeg.items() if k == 0 and i not in done]
            if not wave:
                raise ValueError("plan has a dependency cycle")
            out.append(wave)
            for s in wave:
                done.add(s.id)
            for s in self.steps:
                if s.id not in done:
                    indeg[s.id] = len([d for d in s.deps if d in by_id and d not in done])
        return out


def substitute(args: Any, results: dict[str, Any]) -> Any:
    """Replace "$id" (whole string) by the result object, and "$id" inside text by its string form."""
    if isinstance(args, dict):
        return {k: substitute(v, results) for k, v in args.items()}
    if isinstance(args, list):
        return [substitute(v, results) for v in args]
    if isinstance(args, str):
        m = re.fullmatch(r"\$(\w+)", args)
        if m and m.group(1) in results:
            return results[m.group(1)]
        return re.sub(r"\$(\w+)", lambda mm: str(results.get(mm.group(1), mm.group(0))), args)
    return args


def execute(plan: Plan, tools: dict[str, Callable[..., Any]], parallel: bool = True) -> dict[str, Any]:
    """Run the plan wave by wave. Returns {step_id: result}. Errors are stored as "ERROR: ..." strings so a
    re-planner can see them."""
    results: dict[str, Any] = {}
    for wave in plan.waves():
        def run(s: Step):
            try:
                return s.id, tools[s.tool](**substitute(s.args, results))
            except Exception as e:
                return s.id, f"ERROR: {type(e).__name__}: {e}"
        if parallel and len(wave) > 1:
            with ThreadPoolExecutor(max_workers=min(8, len(wave))) as ex:
                pairs = list(ex.map(run, wave))
        else:
            pairs = [run(s) for s in wave]
        results.update(pairs)
    return results


def critical_path_ms(plan: Plan, durations: dict[str, float]) -> float:
    """Wall-clock of an ideal parallel execution = longest path through the DAG."""
    finish: dict[str, float] = {}
    for wave in plan.waves():
        for s in wave:
            finish[s.id] = max((finish[d] for d in s.deps if d in finish), default=0.0) + durations.get(s.id, 0.0)
    return max(finish.values(), default=0.0)


def plan_and_execute(planner: Callable[[str, dict], list[dict]], tools: dict[str, Callable[..., Any]], goal: str,
                     max_replans: int = 2) -> dict:
    """planner(goal, results_so_far) → list of step dicts (empty list = done). Re-plans after failures."""
    results: dict[str, Any] = {}
    history = []
    for attempt in range(max_replans + 1):
        items = planner(goal, results)
        if not items:
            break
        plan = Plan.from_json(items)
        errs = plan.validate(set(tools))
        if errs:
            history.append({"attempt": attempt, "invalid": errs})
            continue
        new = execute(plan, tools)
        results.update(new)
        history.append({"attempt": attempt, "steps": [s.id for s in plan.steps]})
        if not any(isinstance(v, str) and v.startswith("ERROR") for v in new.values()):
            break
    return {"results": results, "history": history}
