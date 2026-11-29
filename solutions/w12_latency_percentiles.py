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
    s = sorted(xs)
    if not s:
        return float("nan")
    k = (len(s) - 1) * p / 100
    lo, hi = math.floor(k), math.ceil(k)
    return s[lo] + (s[hi] - s[lo]) * (k - lo)


def v2v(turns):
    return [t['first_audio'] - t['speech_end'] for t in turns if 'first_audio' in t and 'speech_end' in t]


def report(turns):
    x = v2v(turns)
    return {"n": len(x), "p50": percentile(x, 50), "p95": percentile(x, 95), "max": max(x) if x else float("nan"),
            "over_budget": sum(v > 1500 for v in x) / len(x) if x else 0.0}
