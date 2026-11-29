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
    raise NotImplementedError  # TODO: implement


def check(obj, required):
    raise NotImplementedError  # TODO: implement


def repair_loop(ask, prompt, required, max_tries=3):
    raise NotImplementedError  # TODO: implement
