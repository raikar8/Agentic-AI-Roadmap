"""
title: When to speak a filler
week: 11
day: 1
level: easy
time: 25
tags: voice, tools, latency
core: no

Implement `plan_turn(tools_called, expected_ms, threshold_ms=700, side_effect=frozenset())`:
`tools_called` is the list of tool names the model wants to call this turn and `expected_ms` maps tool → typical
latency (unknown tools assume 1500 ms). Calls run in parallel, so the wait is the **max** of their latencies.

Return `{"filler": bool, "wait_ms": int, "confirm": [tools needing spoken confirmation]}` where a filler is used if
`wait_ms ≥ threshold_ms`, and tools in `side_effect` must be confirmed first (listed in call order).
Also `pick_filler(turn_index, options)` — rotate through `options` deterministically so the agent doesn't repeat the
same phrase twice in a row (`options[turn_index % len(options)]`).
"""






def plan_turn(tools_called, expected_ms, threshold_ms=700, side_effect=frozenset()):
    wait = max((expected_ms.get(t, 1500) for t in tools_called), default=0)
    return {"filler": bool(tools_called) and wait >= threshold_ms, "wait_ms": int(wait),
            "confirm": [t for t in tools_called if t in side_effect]}


def pick_filler(turn_index, options):
    return options[turn_index % len(options)]
