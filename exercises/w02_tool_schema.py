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
    raise NotImplementedError  # TODO: implement


def schema_from_function(fn):
    raise NotImplementedError  # TODO: implement
