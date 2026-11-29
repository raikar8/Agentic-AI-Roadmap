"""A minimal, from-scratch MCP-style tool server and client over JSON-RPC 2.0 on stdio.

Purpose: to understand what the Model Context Protocol actually puts on the wire, before you use the official
SDK (``pip install mcp``) in week 7. This is a *teaching subset*, not a conformant implementation:

* methods: ``tools/list`` and ``tools/call`` (the core of the tools feature);
* every request is self-contained (no initialize handshake, no session) — in the spirit of the stateless core
  introduced in the 2026-07-28 specification, where each request carries its own protocol version and client
  capabilities in ``_meta``;
* tool errors are returned as a *result* with ``isError: true`` (so the model can read and fix them), while
  protocol errors (unknown method, bad JSON) are JSON-RPC errors.

Spec: https://modelcontextprotocol.io/specification/2026-07-28
Run a demo server:  python -m agentlab.mcp_min   (then type JSON lines, or use StdioClient below)
"""
from __future__ import annotations

import json
import subprocess
import sys
from typing import Any

from .tools import ToolRegistry, format_output, validate

PROTOCOL_VERSION = "2026-07-28"


class MiniServer:
    def __init__(self, registry: ToolRegistry, name: str = "agentlab-mini", version: str = "0.1"):
        self.registry, self.name, self.version = registry, name, version

    def handle(self, msg: dict) -> dict | None:
        """One JSON-RPC message in → one response out (None for notifications)."""
        mid = msg.get("id")
        if msg.get("jsonrpc") != "2.0" or "method" not in msg:
            return _err(mid, -32600, "Invalid Request")
        if mid is None:          # notification: no response
            return None
        method, params = msg["method"], msg.get("params") or {}
        if method == "tools/list":
            tools = [{"name": t["name"], "description": t["description"], "inputSchema": t["input_schema"]}
                     for t in self.registry.schemas()]
            return _ok(mid, {"resultType": "complete", "tools": tools})
        if method == "tools/call":
            name, args = params.get("name"), params.get("arguments") or {}
            t = self.registry.tools.get(name)
            if t is None:
                return _err(mid, -32602, f"Unknown tool: {name}")
            problems = validate(args, t.schema["input_schema"])
            if problems:   # input validation errors are tool-execution errors, so the model can self-correct
                return _ok(mid, {"resultType": "complete", "isError": True,
                                 "content": [{"type": "text", "text": "Invalid arguments: " + "; ".join(problems)}]})
            try:
                out = t.fn(**args)
                return _ok(mid, {"resultType": "complete", "isError": False,
                                 "content": [{"type": "text", "text": format_output(out)}]})
            except Exception as e:
                return _ok(mid, {"resultType": "complete", "isError": True,
                                 "content": [{"type": "text", "text": f"{type(e).__name__}: {e}"}]})
        if method == "server/discover":
            return _ok(mid, {"resultType": "complete", "supportedVersions": [PROTOCOL_VERSION],
                             "capabilities": {"tools": {}}, "serverInfo": {"name": self.name, "version": self.version}})
        return _err(mid, -32601, f"Method not found: {method}")

    def handle_line(self, line: str) -> str | None:
        try:
            msg = json.loads(line)
        except json.JSONDecodeError:
            return json.dumps(_err(None, -32700, "Parse error"))
        out = self.handle(msg)
        return None if out is None else json.dumps(out)

    def serve_stdio(self) -> None:
        for line in sys.stdin:
            if line.strip():
                resp = self.handle_line(line)
                if resp is not None:
                    sys.stdout.write(resp + "\n")
                    sys.stdout.flush()


def _ok(mid, result):
    return {"jsonrpc": "2.0", "id": mid, "result": result}


def _err(mid, code, message):
    return {"jsonrpc": "2.0", "id": mid, "error": {"code": code, "message": message}}


def request(mid: int, method: str, params: dict | None = None) -> dict:
    return {"jsonrpc": "2.0", "id": mid, "method": method,
            "params": {**(params or {}), "_meta": {"io.modelcontextprotocol/protocolVersion": PROTOCOL_VERSION}}}


class InProcessClient:
    """Talks to a MiniServer object directly — handy in tests and labs."""

    def __init__(self, server: MiniServer):
        self.server, self._id = server, 0

    def _call(self, method, params=None):
        self._id += 1
        return self.server.handle(request(self._id, method, params))

    def list_tools(self) -> list[dict]:
        return self._call("tools/list")["result"]["tools"]

    def call_tool(self, name: str, arguments: dict) -> dict:
        return self._call("tools/call", {"name": name, "arguments": arguments})["result"]

    def as_anthropic_tools(self) -> list[dict]:
        """MCP tool list → Claude API tool definitions (inputSchema → input_schema)."""
        return [{"name": t["name"], "description": t["description"], "input_schema": t["inputSchema"]}
                for t in self.list_tools()]


class StdioClient(InProcessClient):
    """Launches a server as a subprocess and speaks JSON lines over its stdin/stdout (works on Windows too)."""

    def __init__(self, cmd: list[str]):
        self.proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, bufsize=1)
        self._id = 0

    def _call(self, method, params=None):
        self._id += 1
        self.proc.stdin.write(json.dumps(request(self._id, method, params)) + "\n")
        self.proc.stdin.flush()
        return json.loads(self.proc.stdout.readline())

    def close(self):
        self.proc.stdin.close()
        self.proc.wait(timeout=5)


def _demo_registry() -> ToolRegistry:
    from .tools import tool

    @tool
    def add(a: float, b: float) -> float:
        """Add two numbers.

        Args:
            a: First number.
            b: Second number.
        """
        return a + b

    @tool
    def snr_db(signal_power: float, noise_power: float) -> float:
        """Signal-to-noise ratio in dB from two powers.

        Args:
            signal_power: Mean signal power (linear).
            noise_power: Mean noise power (linear, > 0).
        """
        import math
        if noise_power <= 0:
            raise ValueError("noise_power must be > 0")
        return round(10 * math.log10(signal_power / noise_power), 3)

    return ToolRegistry.of(add, snr_db)


if __name__ == "__main__":
    MiniServer(_demo_registry()).serve_stdio()
