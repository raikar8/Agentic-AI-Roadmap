"""
title: Validate a Messages API history
week: 1
day: 3
level: medium
time: 40
tags: messages-api, tool-use, basics
core: yes

Most agent bugs at this level are malformed histories. Implement `validate_history(messages) -> list[str]` returning
human-readable problems (empty list = valid). Rules:

1. Non-empty list; the first message has role `user`.
2. Roles alternate `user` / `assistant` (no two equal roles in a row).
3. Content is a string or a list of blocks (dicts with a `type`).
4. Every `tool_use` block in an assistant message must be answered by a `tool_result` with the same `tool_use_id`
   in the **next** message, which must be a user message.
5. A `tool_result` must answer a `tool_use` from the immediately preceding assistant message.

Each problem string must contain the message index, e.g. `"message 3: tool_use toolu_1 has no tool_result"`.
"""






def validate_history(messages):
    raise NotImplementedError  # TODO: implement
