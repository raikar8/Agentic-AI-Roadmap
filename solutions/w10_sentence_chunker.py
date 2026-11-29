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
        self.min_chars, self.buf = min_chars, ""

    def feed(self, token):
        self.buf += token
        out = []
        while True:
            cut = None
            for m in re.finditer(r"[.!?](?=\s)", self.buf):
                end = m.end()
                before = self.buf[:end].lower().split()
                if before and before[-1] in ABBREV:
                    continue
                if len(self.buf[:end].strip()) >= self.min_chars:
                    cut = end
                    break
            if cut is None:
                break
            out.append(self.buf[:cut].strip())
            self.buf = self.buf[cut:]
        return out

    def flush(self):
        rest, self.buf = self.buf.strip(), ""
        return [rest] if rest else []
