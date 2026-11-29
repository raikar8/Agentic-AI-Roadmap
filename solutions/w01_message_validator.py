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
    errs = []
    if not messages:
        return ["history is empty"]
    if messages[0].get("role") != "user":
        errs.append("message 0: first message must be from the user")
    for i, m in enumerate(messages):
        if i and m.get("role") == messages[i - 1].get("role"):
            errs.append(f"message {i}: two '{m.get('role')}' messages in a row")
        c = m.get("content")
        if not isinstance(c, (str, list)) or (isinstance(c, list) and not all(isinstance(b, dict) and "type" in b for b in c)):
            errs.append(f"message {i}: content must be a string or a list of typed blocks")
    def blocks(m, t):
        c = m.get("content")
        return [b for b in c if isinstance(b, dict) and b.get("type") == t] if isinstance(c, list) else []
    for i, m in enumerate(messages):
        if m.get("role") == "assistant":
            ids = [b.get("id") for b in blocks(m, "tool_use")]
            nxt = messages[i + 1] if i + 1 < len(messages) else None
            got = {b.get("tool_use_id") for b in blocks(nxt, "tool_result")} if nxt and nxt.get("role") == "user" else set()
            for tid in ids:
                if tid not in got:
                    errs.append(f"message {i}: tool_use {tid} has no tool_result in the next message")
        if m.get("role") == "user":
            prev = messages[i - 1] if i else None
            ids = {b.get("id") for b in blocks(prev, "tool_use")} if prev and prev.get("role") == "assistant" else set()
            for b in blocks(m, "tool_result"):
                if b.get("tool_use_id") not in ids:
                    errs.append(f"message {i}: tool_result {b.get('tool_use_id')} answers no tool_use in message {i - 1}")
    return errs
