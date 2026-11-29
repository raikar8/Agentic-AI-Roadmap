"""
title: VAD endpointer with hysteresis and hangover
week: 10
day: 4
level: medium
time: 45
tags: voice, vad, turn-taking
core: yes

Implement `segments(probs, frame_ms=20, on=0.6, off=0.4, silence_ms=500, min_speech_ms=100)` returning a list of
`(start_ms, end_ms)` speech turns from per-frame VAD probabilities:

* Start a turn at the first frame with p ≥ `on`.
* Inside a turn, frames with p ≥ `off` count as voiced (hysteresis: off < on).
* Close the turn when the time since the last voiced frame reaches `silence_ms`; the turn ends at the end of the
  last voiced frame (`last_voiced_start + frame_ms`).
* Drop turns shorter than `min_speech_ms`. Close an open turn at the end of the input the same way.
Also `cutoff_rate(pauses_ms, silence_ms)` — the fraction of within-utterance pauses (list of pause lengths) that
would wrongly end the turn (pause ≥ silence_ms).
"""






def segments(probs, frame_ms=20, on=0.6, off=0.4, silence_ms=500, min_speech_ms=100):
    raise NotImplementedError  # TODO: implement


def cutoff_rate(pauses_ms, silence_ms):
    raise NotImplementedError  # TODO: implement
