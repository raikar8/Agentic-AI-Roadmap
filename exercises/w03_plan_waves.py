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
    raise NotImplementedError  # TODO: implement


def critical_path(steps, duration):
    raise NotImplementedError  # TODO: implement


def sequential_time(steps, duration):
    raise NotImplementedError  # TODO: implement
