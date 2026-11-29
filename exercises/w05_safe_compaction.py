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
    raise NotImplementedError  # TODO: implement


def compact(messages, keep_recent, summarize):
    raise NotImplementedError  # TODO: implement
