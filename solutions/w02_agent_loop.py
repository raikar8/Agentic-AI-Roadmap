"""
title: The agent loop from scratch
week: 2
day: 3
level: medium
time: 50
tags: agent-loop, tool-use
core: yes

Implement `run_agent(llm, tools, task, max_steps=8) -> dict` **without importing agentlab.agent**.

* `llm(messages) -> dict` returns `{"content": [blocks], "stop_reason": str}` (Anthropic block format).
* `tools` maps name → Python function taking keyword arguments.
* Loop: call the model, append its content as an assistant message unchanged; if it has `tool_use` blocks, run
  each tool (unknown tool or exception → a `tool_result` with `is_error: True` and an explanatory message) and
  append **one** user message with all results in order; stop when there are no tool calls, or after `max_steps`
  model calls.
* Return `{"text": final assistant text, "messages": history, "steps": model calls,
  "stop": "end_turn" | "max_steps", "tool_calls": [names in order]}`.
* Tool outputs that are not strings are JSON-encoded.
"""


import json



def run_agent(llm, tools, task, max_steps=8):
    messages = [{"role": "user", "content": task}]
    calls, steps, stop = [], 0, "end_turn"
    while True:
        if steps >= max_steps:
            stop = "max_steps"
            break
        r = llm(messages)
        steps += 1
        messages.append({"role": "assistant", "content": r["content"]})
        uses = [b for b in r["content"] if b.get("type") == "tool_use"]
        if not uses:
            break
        results = []
        for b in uses:
            calls.append(b["name"])
            res = {"type": "tool_result", "tool_use_id": b["id"]}
            fn = tools.get(b["name"])
            if fn is None:
                res.update(content=f"Error: unknown tool {b['name']}", is_error=True)
            else:
                try:
                    out = fn(**b.get("input", {}))
                    res["content"] = out if isinstance(out, str) else json.dumps(out)
                except Exception as e:
                    res.update(content=f"Error: {type(e).__name__}: {e}", is_error=True)
            results.append(res)
        messages.append({"role": "user", "content": results})
    text = ""
    for msg in reversed(messages):
        if msg["role"] == "assistant":
            text = "".join(b.get("text", "") for b in msg["content"] if b.get("type") == "text")
            break
    return {"text": text, "messages": messages, "steps": steps, "stop": stop, "tool_calls": calls}
