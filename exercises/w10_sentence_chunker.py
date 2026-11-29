"""
title: Sentence chunker for streaming TTS
week: 10
day: 3
level: medium
time: 40
tags: voice, streaming, tts
core: yes

Implement `Chunker(min_chars=12)` with `.feed(token) -> list[str]` and `.flush() -> list[str]` that turns a token
stream into speakable chunks:

* Emit a chunk when the buffer contains a sentence end (`.`, `!` or `?`) **followed by whitespace**, and the chunk
  would be at least `min_chars` long (otherwise keep accumulating — "Sure." alone is too short).
* Never split decimals like `3.5` or abbreviations followed by a digit (`No. 4`): the "followed by whitespace"
  rule handles `3.5`; for abbreviations, don't split on `No.`, `Dr.`, `Mr.`, `Ms.`, `e.g.`, `i.e.` .
* Chunks are stripped; `flush()` returns any remaining text (stripped, if non-empty).
"""


import re

ABBREV = ('no.', 'dr.', 'mr.', 'ms.', 'e.g.', 'i.e.')



class Chunker:
    def __init__(self, min_chars=12):
        raise NotImplementedError  # TODO: implement

    def feed(self, token):
        raise NotImplementedError  # TODO: implement

    def flush(self):
        raise NotImplementedError  # TODO: implement
