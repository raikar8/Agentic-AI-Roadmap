"""
title: Execute a plan DAG in parallel waves
week: 3
day: 2
level: medium
time: 45
tags: planning, dag, parallel
core: yes

A plan is a list of steps `{"id", "deps": [ids]}`. Implement:

* `waves(steps)` — list of lists of ids: wave 0 has steps with no deps, each later wave has steps whose deps are
  all in earlier waves. Keep the input order within a wave. Raise `ValueError("cycle")` on cycles and
  `ValueError("unknown dependency ...")` for deps that don't exist.
* `critical_path(steps, duration)` — wall-clock time of an ideal parallel run (`duration` maps id → seconds).
* `sequential_time(steps, duration)` — sum of durations (what a ReAct-style one-at-a-time agent pays).
"""






def waves(steps):
    ids = [s["id"] for s in steps]
    for s in steps:
        for d in s.get("deps", []):
            if d not in ids:
                raise ValueError(f"unknown dependency {d} in step {s['id']}")
    done, out = set(), []
    while len(done) < len(steps):
        w = [s["id"] for s in steps if s["id"] not in done and all(d in done for d in s.get("deps", []))]
        if not w:
            raise ValueError("cycle")
        out.append(w)
        done |= set(w)
    return out


def critical_path(steps, duration):
    by = {s["id"]: s for s in steps}
    finish = {}
    for w in waves(steps):
        for i in w:
            finish[i] = max((finish[d] for d in by[i].get("deps", [])), default=0) + duration[i]
    return max(finish.values(), default=0)


def sequential_time(steps, duration):
    return sum(duration[s['id']] for s in steps)
