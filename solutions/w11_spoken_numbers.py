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
    ones = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
    tens = "_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()
    if n < 20:
        return ones[n]
    t, o = divmod(n, 10)
    return tens[t] + ("-" + ones[o] if o else "")


def _below_thousand(n):
    h, r = divmod(n, 100)
    if h and r:
        return _units(h) + " hundred and " + _units(r)
    if h:
        return _units(h) + " hundred"
    return _units(r)


def speak_number(n):
    if n < 1000:
        return _below_thousand(n)
    th, r = divmod(n, 1000)
    head = _below_thousand(th) + " thousand"
    if r == 0:
        return head
    return head + (" and " if r < 100 else " ") + _below_thousand(r)


def speak_time(hhmm):
    h, mnt = (int(x) for x in hhmm.split(":"))
    suffix = "a.m." if h < 12 else "p.m."
    h12 = h % 12 or 12
    if mnt == 0:
        return f"{_units(h12)} o'clock {suffix}"
    mm = f"oh {_units(mnt)}" if mnt < 10 else _units(mnt)
    return f"{_units(h12)} {mm} {suffix}"


def speak_digits(s):
    return ' '.join(_units(int(c)) for c in s if c.isdigit())
