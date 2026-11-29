"""
title: Compaction that never breaks the history
week: 5
day: 2
level: hard
time: 60
tags: context, compaction, memory
core: yes

Implement `compact(messages, keep_recent, summarize) -> list` (Anthropic message format):

* If `len(messages) <= keep_recent + 1`, return the messages unchanged.
* Always keep `messages[0]` (the task) verbatim.
* Keep (at least) the last `keep_recent` messages verbatim — but move the cut **earlier** if the first kept message
  is a user message containing `tool_result` blocks, so a `tool_use` is never separated from its result.
* Replace everything between the task and the kept tail with **one** summary: call `summarize(text)` with a
  plain-text transcript of the dropped messages and insert it so roles still alternate:
  `[task, {"role": "assistant", "content": [{"type": "text", "text": "Continuing."}]}, <user message with
  "[Summary] " + summary>]` followed by the tail; if the tail starts with a user message, merge the summary text
  block **into** that message (as its first block) instead of adding a separate user message.
* Return the new list. Never mutate the input.
"""


import copy
import json



def _is_result_msg(m):
    return m["role"] == "user" and isinstance(m["content"], list) and any(b.get("type") == "tool_result" for b in m["content"])


def compact(messages, keep_recent, summarize):
    msgs = copy.deepcopy(messages)
    if len(msgs) <= keep_recent + 1:
        return msgs
    cut = len(msgs) - keep_recent
    while cut > 1 and _is_result_msg(msgs[cut]):
        cut -= 1
    if cut <= 1:
        return msgs
    dropped = msgs[1:cut]
    transcript = "\n".join(f"{m['role']}: {json.dumps(m['content'], default=str)}" for m in dropped)
    note = {"type": "text", "text": "[Summary] " + summarize(transcript)}
    tail = msgs[cut:]
    bridge = {"role": "assistant", "content": [{"type": "text", "text": "Continuing."}]}
    if tail and tail[0]["role"] == "user":
        c = tail[0]["content"]
        c = c if isinstance(c, list) else [{"type": "text", "text": c}]
        tail[0] = {"role": "user", "content": [note] + c}
        return [msgs[0], bridge] + tail
    return [msgs[0], bridge, {"role": "user", "content": [note]}] + tail
