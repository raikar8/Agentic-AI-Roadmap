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
    raise NotImplementedError  # TODO: implement
