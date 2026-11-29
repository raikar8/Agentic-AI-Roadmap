"""
title: A blackboard with one writer per field
week: 6
day: 4
level: medium
time: 40
tags: multi-agent, state, checkpoints
core: no

Implement a tiny blackboard for multi-agent state.

* `Blackboard(owners)` — `owners` maps field name → the agent name allowed to write it. Fields start as `None`.
* `write(agent, field, value)` — raise `PermissionError` if `agent` doesn't own `field`, `KeyError` for unknown
  fields; otherwise set it and append `(agent, field)` to `log`.
* `read(field)` — the value.
* `save(path)` / `Blackboard.load(path, owners)` — JSON checkpoint of the values and the log (log entries as
  lists), so a run can resume.
"""


import json
from pathlib import Path



class Blackboard:
    def __init__(self, owners):
        raise NotImplementedError  # TODO: implement (store owners, values = {field: None}, log = [])

    def write(self, agent, field, value):
        raise NotImplementedError  # TODO: implement

    def read(self, field):
        raise NotImplementedError  # TODO: implement

    def save(self, path):
        raise NotImplementedError  # TODO: implement

    @classmethod
    def load(cls, path, owners):
        raise NotImplementedError  # TODO: implement
