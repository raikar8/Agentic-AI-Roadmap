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
    return {"jsonrpc": "2.0", "id": mid, "error": {"code": code, "message": msg}}


def _ok(mid, result):
    return {"jsonrpc": "2.0", "id": mid, "result": result}


def handle(msg, tools):
    if msg.get("jsonrpc") != "2.0" or "method" not in msg:
        return _err(msg.get("id"), -32600, "Invalid Request")
    if "id" not in msg or msg["id"] is None:
        return None
    mid, method, params = msg["id"], msg["method"], msg.get("params") or {}
    if method == "tools/list":
        return _ok(mid, {"tools": [{"name": n, "description": d, "inputSchema": s} for n, (d, s, _) in tools.items()]})
    if method == "tools/call":
        name, args = params.get("name"), params.get("arguments") or {}
        if name not in tools:
            return _err(mid, -32602, f"Unknown tool: {name}")
        _, schema, fn = tools[name]
        missing = [r for r in schema.get("required", []) if r not in args]
        if missing:
            return _ok(mid, {"isError": True, "content": [{"type": "text", "text": f"missing required argument: {missing[0]}"}]})
        try:
            out = fn(**args)
        except Exception as e:
            return _ok(mid, {"isError": True, "content": [{"type": "text", "text": f"{type(e).__name__}: {e}"}]})
        return _ok(mid, {"isError": False, "content": [{"type": "text", "text": str(out)}]})
    return _err(mid, -32601, f"Method not found: {method}")
