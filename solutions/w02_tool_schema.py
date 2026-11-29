"""
title: Tool schema from a Python function
week: 2
day: 1
level: medium
time: 40
tags: tool-use, json-schema
core: yes

Implement `schema_from_function(fn) -> dict` that returns an Anthropic tool definition
`{"name", "description", "input_schema": {"type": "object", "properties", "required"}}`:

* name = function name; description = docstring text **before** the `Args:` line, whitespace-collapsed;
* each parameter becomes a property; types from annotations: `str`→string, `int`→integer, `float`→number,
  `bool`→boolean, `list[X]`→array with items, `dict`→object, `Literal["a","b"]`→the base type with `enum`;
* parameter descriptions from the docstring `Args:` section (`name: text`);
* parameters without defaults are required; defaults are included as `"default"`.
"""


import inspect
import typing
from typing import Literal, get_args, get_origin



def json_type(tp):
    base = {str: "string", int: "integer", float: "number", bool: "boolean", dict: "object", list: "array"}
    if tp in base:
        return {"type": base[tp]}
    o = get_origin(tp)
    if o is Literal:
        vals = list(get_args(tp))
        return {"type": base[type(vals[0])], "enum": vals}
    if o is list:
        (item,) = get_args(tp)
        return {"type": "array", "items": json_type(item)}
    if o is dict:
        return {"type": "object"}
    return {"type": "string"}


def schema_from_function(fn):
    doc = inspect.cleandoc(fn.__doc__ or "")
    head, _, args = doc.partition("Args:")
    pdesc = {}
    for line in args.splitlines():
        if ":" in line and line.strip():
            k, v = line.strip().split(":", 1)
            pdesc[k.strip()] = v.strip()
    hints = typing.get_type_hints(fn)
    props, req = {}, []
    for name, p in inspect.signature(fn).parameters.items():
        js = json_type(hints.get(name, str))
        if name in pdesc:
            js["description"] = pdesc[name]
        if p.default is inspect.Parameter.empty:
            req.append(name)
        else:
            js["default"] = p.default
        props[name] = js
    return {"name": fn.__name__, "description": " ".join(head.split()),
            "input_schema": {"type": "object", "properties": props, "required": req}}
