"""
title: Latency percentiles from turn logs
week: 12
day: 1
level: easy
time: 30
tags: voice, evaluation, latency
core: no

Each logged turn is a dict of timestamps in ms: `speech_end, first_audio` (and optionally `asr_done, llm_first_token`).

* `percentile(xs, p)` — linear-interpolation percentile (same as NumPy's default) without NumPy.
* `v2v(turns)` — list of voice-to-voice latencies (`first_audio − speech_end`) for turns that have both keys.
* `report(turns)` — `{"n", "p50", "p95", "max", "over_budget": fraction above 1500 ms}` of `v2v`.
"""


import math



def percentile(xs, p):
    raise NotImplementedError  # TODO: implement


def v2v(turns):
    raise NotImplementedError  # TODO: implement


def report(turns):
    raise NotImplementedError  # TODO: implement
