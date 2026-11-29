"""
title: Parse → validate → repair loop
week: 1
day: 5
level: medium
time: 40
tags: structured-output, validation
core: yes

Implement a bounded repair loop for structured output.

* `extract_json(text)` — return the first JSON object or array in `text`; tolerate a ```json fence and prose
  around it; raise `ValueError` if none.
* `check(obj, required)` — `required` maps field → Python type (e.g. `{"title": str, "year": int}`); return a
  list of problems (`"missing field 'year'"`, `"field 'year' should be int"`). `bool` is not an `int`.
* `repair_loop(ask, prompt, required, max_tries=3)` — `ask(prompt) -> str` is a model call. Call it, extract and
  check; on failure call again with the original prompt **plus** the list of problems; return
  `(obj, attempts)` on success, or raise `ValueError` mentioning the last problems after `max_tries` attempts.
"""


import json
import re



def extract_json(text):
    m = re.search(r"```(?:json)?\s*(.*?)```", text, re.S)
    s = m.group(1) if m else text
    starts = [i for i in (s.find("{"), s.find("[")) if i >= 0]
    if not starts:
        raise ValueError("no JSON found")
    dec = json.JSONDecoder()
    obj, _ = dec.raw_decode(s[min(starts):])
    return obj


def check(obj, required):
    if not isinstance(obj, dict):
        return ["expected a JSON object"]
    out = []
    for k, t in required.items():
        if k not in obj:
            out.append(f"missing field '{k}'")
        elif not isinstance(obj[k], t) or (t is int and isinstance(obj[k], bool)):
            out.append(f"field '{k}' should be {t.__name__}")
    return out


def repair_loop(ask, prompt, required, max_tries=3):
    problems = []
    for attempt in range(1, max_tries + 1):
        p = prompt if not problems else prompt + "\n\nYour previous reply had these problems: " + "; ".join(problems) + ". Reply with corrected JSON only."
        try:
            obj = extract_json(ask(p))
            problems = check(obj, required)
        except ValueError as e:
            problems = [str(e)]
        if not problems:
            return obj, attempt
    raise ValueError("could not get valid output: " + "; ".join(problems))
