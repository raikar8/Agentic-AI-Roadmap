"""
title: An MCP-style JSON-RPC tool server
week: 7
day: 1
level: medium
time: 50
tags: mcp, json-rpc, protocols
core: yes

Implement `handle(msg, tools) -> dict | None` for a minimal MCP-style server. `tools` maps name →
`(description, input_schema, fn)`.

* Not JSON-RPC 2.0 (missing `"jsonrpc": "2.0"` or `method`) → error `-32600`.
* Notification (no `id`) → return `None`.
* `tools/list` → result `{"tools": [{"name", "description", "inputSchema"}]}` in insertion order.
* `tools/call` with `params.name` / `params.arguments`:
  unknown tool → JSON-RPC error `-32602`; missing required arguments → a **result** with `isError: true` and a text
  content naming the missing argument; exceptions in `fn` → result with `isError: true`; success → result
  `{"isError": false, "content": [{"type": "text", "text": str(output)}]}`.
* Unknown method → error `-32601`.
Responses are `{"jsonrpc": "2.0", "id": ..., "result": ...}` or `{"jsonrpc": "2.0", "id": ..., "error": {"code", "message"}}`.
"""






def _err(mid, code, msg):
    raise NotImplementedError  # TODO: implement


def _ok(mid, result):
    raise NotImplementedError  # TODO: implement


def handle(msg, tools):
    raise NotImplementedError  # TODO: implement
