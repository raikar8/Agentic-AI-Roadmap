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
    thought = None
    act = re.search(r"^\s*Action:\s*([A-Za-z_][\w.-]*)\[(.*)\]\s*$", text, re.M)
    fin = re.search(r"^\s*Final Answer:\s*(.*)", text, re.M | re.S)
    if not act and not fin:
        raise ValueError("no Action or Final Answer")
    use_action = act and (not fin or act.start() < fin.start())
    cut = act.start() if use_action else fin.start()
    ths = re.findall(r"^\s*Thought:\s*(.*)$", text[:cut], re.M)
    thought = ths[-1].strip() if ths else ""
    if use_action:
        return {"thought": thought, "action": act.group(1), "action_input": act.group(2).strip(), "final": None}
    final = fin.group(1).strip()
    final = re.split(r"\n\s*(?:Thought|Action):", final)[0].strip()
    return {"thought": thought, "action": None, "action_input": None, "final": final}
