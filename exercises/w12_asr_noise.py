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
    raise NotImplementedError  # TODO: implement


def wer_of(ref, hyp):
    raise NotImplementedError  # TODO: implement
