"""
title: Normalise numbers and times for TTS
week: 11
day: 2
level: medium
time: 40
tags: voice, tts, dialogue
core: no

Implement `speak_number(n: int) -> str` for 0 ≤ n < 1,000,000 in British-style English ("four hundred and twenty",
"one thousand and five", "twenty-one", "nine hundred and ninety-nine thousand nine hundred and ninety-nine"),
`speak_time("09:15") -> "nine fifteen a.m."` (24-hour input; `:00` → "o'clock" e.g. "seven o'clock p.m.";
`:05` → "oh five"; 12:00 → "twelve o'clock p.m."; 00:30 → "twelve thirty a.m."), and
`speak_digits("4427") -> "four four two seven"` for codes and phone numbers.
"""






def _units(n):
    raise NotImplementedError  # TODO: implement


def _below_thousand(n):
    raise NotImplementedError  # TODO: implement


def speak_number(n):
    raise NotImplementedError  # TODO: implement


def speak_time(hhmm):
    raise NotImplementedError  # TODO: implement


def speak_digits(s):
    raise NotImplementedError  # TODO: implement
