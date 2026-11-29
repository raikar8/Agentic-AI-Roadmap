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
    raise NotImplementedError  # TODO: implement


def repair(history, played_ms, word_end_ms):
    raise NotImplementedError  # TODO: implement
