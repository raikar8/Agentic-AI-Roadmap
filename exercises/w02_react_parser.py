"""
title: Parse ReAct-style text actions
week: 2
day: 4
level: easy
time: 30
tags: react, parsing, small-models
core: no

Small on-device models often lack native tool calling, so you parse ReAct text. Implement
`parse_react(text) -> dict` for outputs in this format:

```
Thought: I should search.
Action: search_papers[complex ratio mask]
```
or
```
Thought: done.
Final Answer: DCCRN was published at Interspeech 2020.
```

Return `{"thought": str, "action": name or None, "action_input": str or None, "final": str or None}`.
Use the **last** `Thought:` before the action. If both an action and a final answer appear, the one that comes
**first** wins (the model should stop after an action). Ignore leading/trailing whitespace. Raise `ValueError` when
neither an action nor a final answer is present. `Action:` arguments may contain brackets inside, e.g.
`calc[(2+3)*4]` → input `(2+3)*4`.
"""


import re



def parse_react(text):
    raise NotImplementedError  # TODO: implement
