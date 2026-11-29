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
        self.owners = dict(owners)
        self.values = {f: None for f in owners}
        self.log = []

    def write(self, agent, field, value):
        if field not in self.owners:
            raise KeyError(field)
        if self.owners[field] != agent:
            raise PermissionError(f"{agent} may not write {field} (owner: {self.owners[field]})")
        self.values[field] = value
        self.log.append([agent, field])

    def read(self, field):
        return self.values[field]

    def save(self, path):
        Path(path).write_text(json.dumps({"values": self.values, "log": self.log}))

    @classmethod
    def load(cls, path, owners):
        d = json.loads(Path(path).read_text())
        bb = cls(owners)
        bb.values.update(d["values"])
        bb.log = d["log"]
        return bb
