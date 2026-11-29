"""
title: Repair the history after barge-in
week: 10
day: 5
level: medium
time: 35
tags: voice, barge-in, memory
core: no

When the user interrupts, keep only what was heard. Implement:

* `spoken_prefix(words, word_end_ms, played_ms)` — given the reply's words and each word's end time in ms (from TTS
  word timestamps), return the words fully played before `played_ms`, joined by spaces.
* `repair(history, played_ms, word_end_ms)` — `history[-1]` is the assistant message (content: list with one text
  block) that was interrupted; return a **new** history whose last message text is the spoken prefix plus `" —"`
  (or `"(interrupted)"` if nothing was played). Don't mutate the input.
"""


import copy



def spoken_prefix(words, word_end_ms, played_ms):
    return ' '.join(w for w, t in zip(words, word_end_ms) if t <= played_ms)


def repair(history, played_ms, word_end_ms):
    h = copy.deepcopy(history)
    words = h[-1]["content"][0]["text"].split()
    pre = spoken_prefix(words, word_end_ms, played_ms)
    h[-1]["content"] = [{"type": "text", "text": (pre + " —") if pre else "(interrupted)"}]
    return h
