"""
title: Simulate ASR errors for text-level voice evals
week: 12
day: 2
level: medium
time: 40
tags: voice, evaluation, simulation
core: no

Text-level simulation is how you run hundreds of voice-eval trials cheaply. Implement
`corrupt(text, wer, rng, confusions=None)` that returns `text` with word errors at roughly rate `wer`:
for each word, with probability `wer` apply one error chosen uniformly from substitution / deletion / insertion
(substitution uses `confusions[word]` if present — a list of plausible mishearings — else a near-miss made by
dropping the word's last character; insertion adds "uh" before the word). Use `rng.random()` and `rng.choice()`
(a `random.Random`). Also `wer_of(ref, hyp)` — word error rate = word-level edit distance / len(ref words).
"""


import random



def corrupt(text, wer, rng, confusions=None):
    confusions = confusions or {}
    out = []
    for w in text.split():
        if rng.random() < wer:
            kind = rng.choice(["sub", "del", "ins"])
            if kind == "sub":
                out.append(rng.choice(confusions[w.lower()]) if w.lower() in confusions else (w[:-1] or w))
            elif kind == "ins":
                out += ["uh", w]
        else:
            out.append(w)
    return " ".join(out)


def wer_of(ref, hyp):
    r, h = ref.split(), hyp.split()
    prev = list(range(len(h) + 1))
    for i, a in enumerate(r, 1):
        cur = [i]
        for j, b in enumerate(h, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (a != b)))
        prev = cur
    return prev[-1] / max(1, len(r))
