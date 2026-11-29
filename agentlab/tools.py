"""Tools: turn a typed Python function into a schema the model can call, validate the model's arguments, run it
safely and turn the outcome into a ``tool_result`` block.

    @tool
    def search_papers(query: str, year_from: int = 2015, limit: int = 5) -> list[dict]:
        '''Search the paper index by keywords.

        Args:
            query: Keywords, e.g. "complex spectral mapping speech enhancement".
            year_from: Oldest publication year to include.
            limit: Maximum number of results (1-20).
        '''

``search_papers.schema`` is then the JSON the API expects: name, description and an ``input_schema`` built from
the type hints and the "Args:" section of the docstring. Good tool design (week 2, day 2) is mostly about those
descriptions and about returning errors the model can act on.
"""
from __future__ import annotations

import inspect
import json
import re
import time
import typing
from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any, Literal, get_args, get_origin

_PY2JSON = {str: "string", int: "integer", float: "number", bool: "boolean", dict: "object", list: "array"}


def _json_type(tp: Any) -> dict:
    origin = get_origin(tp)
    if tp in _PY2JSON:
        return {"type": _PY2JSON[tp]}
    if origin is Literal:
        vals = list(get_args(tp))
        return {"type": _PY2JSON[type(vals[0])], "enum": vals}
    if origin in (list, list):
        (item,) = get_args(tp) or (str,)
        return {"type": "array", "items": _json_type(item)}
    if origin in (dict, dict):
        return {"type": "object"}
    if origin in (typing.Union, getattr(__import__("types"), "UnionType", object)):
        args = [a for a in get_args(tp) if a is not type(None)]
        return _json_type(args[0]) if len(args) == 1 else {"anyOf": [_json_type(a) for a in args]}
    return {"type": "string"}


def _parse_docstring(doc: str) -> tuple[str, dict[str, str]]:
    doc = inspect.cleandoc(doc or "")
    head, _, rest = doc.partition("Args:")
    params: dict[str, str] = {}
    cur = None
    for line in rest.splitlines():
        m = re.match(r"\s*(\w+)\s*(?:\([^)]*\))?:\s*(.*)", line)
        if m and (line.startswith("    ") or line.startswith("\t") or not line.startswith(" " * 8)):
            cur = m.group(1)
            params[cur] = m.group(2).strip()
        elif cur and line.strip():
            params[cur] += " " + line.strip()
    # stop at a "Returns:" section if present
    head = head.split("Returns:")[0]
    return " ".join(head.split()), params


def schema_from_function(fn: Callable, name: str | None = None, description: str | None = None) -> dict:
    """JSON tool definition (Anthropic format) from a function's signature, hints and docstring."""
    hints = typing.get_type_hints(fn)
    desc, pdocs = _parse_docstring(fn.__doc__ or "")
    props, required = {}, []
    for pname, p in inspect.signature(fn).parameters.items():
        if pname in ("self", "ctx") or p.kind in (p.VAR_POSITIONAL, p.VAR_KEYWORD):
            continue
        js = _json_type(hints.get(pname, str))
        if pname in pdocs:
            js["description"] = pdocs[pname]
        if p.default is inspect.Parameter.empty:
            required.append(pname)
        else:
            js["default"] = p.default
        props[pname] = js
    return {"name": name or fn.__name__, "description": description or desc or fn.__name__,
            "input_schema": {"type": "object", "properties": props, "required": required}}


def validate(args: dict, schema: dict) -> list[str]:
    """A small JSON-Schema validator for the subset tools use (types, required, enum, no extra keys).
    Returns a list of human-readable problems — written for the *model* to read and fix."""
    errs: list[str] = []
    props, req = schema.get("properties", {}), schema.get("required", [])
    for r in req:
        if r not in args:
            errs.append(f"missing required argument '{r}'")
    for k, v in args.items():
        if k not in props:
            errs.append(f"unknown argument '{k}' (allowed: {', '.join(props) or 'none'})")
            continue
        errs += _check(k, v, props[k])
    return errs


def _check(path: str, v: Any, s: dict) -> list[str]:
    t = s.get("type")
    ok = {"string": isinstance(v, str), "integer": isinstance(v, int) and not isinstance(v, bool),
          "number": isinstance(v, (int, float)) and not isinstance(v, bool), "boolean": isinstance(v, bool),
          "object": isinstance(v, dict), "array": isinstance(v, list), None: True}.get(t, True)
    if "anyOf" in s:
        return [] if any(not _check(path, v, a) for a in s["anyOf"]) else [f"'{path}' has the wrong type"]
    if not ok:
        return [f"'{path}' should be {t}, got {type(v).__name__} {json.dumps(v)[:40]}"]
    if "enum" in s and v not in s["enum"]:
        return [f"'{path}' must be one of {s['enum']}, got {v!r}"]
    if t == "array" and "items" in s:
        return [e for i, x in enumerate(v) for e in _check(f"{path}[{i}]", x, s["items"])]
    return []


@dataclass
class Tool:
    fn: Callable
    schema: dict
    requires_approval: bool = False   # side effects (send, delete, pay, publish) → a human says yes first
    reads_untrusted: bool = False      # returns content from the outside world (web, email, PDFs) → taints context
    timeout_s: float = 60.0

    @property
    def name(self) -> str:
        return self.schema["name"]

    def __call__(self, *a, **kw):
        return self.fn(*a, **kw)


def tool(fn: Callable | None = None, *, name: str | None = None, description: str | None = None,
         requires_approval: bool = False, reads_untrusted: bool = False) -> Any:
    """Decorator: ``@tool`` or ``@tool(requires_approval=True)``."""
    def wrap(f):
        return Tool(f, schema_from_function(f, name, description), requires_approval, reads_untrusted)
    return wrap(fn) if fn is not None else wrap


def format_output(out: Any, max_chars: int = 6000) -> str:
    """Tool output → text for the model. Truncate *with a note* so the model knows there is more."""
    s = out if isinstance(out, str) else json.dumps(out, indent=1, default=str, ensure_ascii=False)
    if len(s) > max_chars:
        s = s[:max_chars] + f"\n…[truncated {len(s) - max_chars} characters; narrow the query or ask for a page]"
    return s


@dataclass
class ToolResult:
    call_id: str
    name: str
    content: str
    is_error: bool = False
    seconds: float = 0.0

    def block(self) -> dict:
        b = {"type": "tool_result", "tool_use_id": self.call_id, "content": self.content}
        if self.is_error:
            b["is_error"] = True
        return b


@dataclass
class ToolRegistry:
    tools: dict[str, Tool] = field(default_factory=dict)
    max_output_chars: int = 6000

    @classmethod
    def of(cls, *tools: Tool | Callable, **kw) -> ToolRegistry:
        reg = cls(**kw)
        for t in tools:
            reg.add(t)
        return reg

    def add(self, t: Tool | Callable) -> None:
        t = t if isinstance(t, Tool) else tool(t)
        self.tools[t.name] = t

    def schemas(self) -> list[dict]:
        return [t.schema for t in self.tools.values()]

    def run(self, call_id: str, name: str, args: dict) -> ToolResult:
        t0 = time.perf_counter()
        if name not in self.tools:
            return ToolResult(call_id, name, f"Error: no tool named '{name}'. Available: {', '.join(self.tools)}",
                              True)
        t = self.tools[name]
        problems = validate(args, t.schema["input_schema"])
        if problems:
            return ToolResult(call_id, name, "Error: invalid arguments — " + "; ".join(problems)
                              + ". Fix the arguments and call the tool again.", True, time.perf_counter() - t0)
        try:
            out = t.fn(**args)
            return ToolResult(call_id, name, format_output(out, self.max_output_chars), False, time.perf_counter() - t0)
        except Exception as e:  # the model should see the error and recover, not crash the agent
            return ToolResult(call_id, name, f"Error: {type(e).__name__}: {e}", True, time.perf_counter() - t0)
