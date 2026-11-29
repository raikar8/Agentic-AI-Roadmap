"""
title: Durable execution with a human interrupt
week: 7
day: 5
level: hard
time: 60
tags: durable-execution, human-in-the-loop
core: yes

Implement `run_pipeline(steps, state_path, approve=None)`:

* `steps` is a list of `(name, fn)`; each `fn(state: dict) -> dict` returns updates merged into the state. A step
  whose name starts with `"approve:"` is a **human checkpoint**: call `approve(state) -> bool`; if `approve` is
  `None`, **pause**: save and return `{"status": "paused", "at": name}`; if it returns False, save and return
  `{"status": "rejected", "at": name}`.
* After every completed step, save the checkpoint JSON `{"done": [names], "state": {...}}` to `state_path`.
* On start, if `state_path` exists, load it and **skip** steps already in `done` (resume — never re-run them).
* When all steps are done return `{"status": "done", "state": state}`.
"""


import json
from pathlib import Path



def _save(path, done, state):
    raise NotImplementedError  # TODO: implement


def run_pipeline(steps, state_path, approve=None):
    raise NotImplementedError  # TODO: implement
