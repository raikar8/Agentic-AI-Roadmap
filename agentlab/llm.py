"""The model interface: one small protocol, a real Claude backend, and two offline backends for tests and labs.

Messages use the Anthropic Messages API format directly (``{"role": ..., "content": [blocks]}``), so what you learn
here is exactly what goes over the wire. A block is a dict such as::

    {"type": "text", "text": "..."}
    {"type": "tool_use", "id": "toolu_1", "name": "search", "input": {"q": "..."}}
    {"type": "tool_result", "tool_use_id": "toolu_1", "content": "...", "is_error": False}

Backends
--------
AnthropicLLM   the real thing (needs ``pip install anthropic`` and ANTHROPIC_API_KEY)
ScriptedLLM    replays a fixed list of responses, or calls a policy function — deterministic, free, offline
CassetteLLM    record/replay: record real responses once, replay them in tests forever (like VCR for HTTP)
"""
from __future__ import annotations

import hashlib
import json
import os
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Protocol

DEFAULT_MODEL = os.environ.get("AGENTLAB_MODEL", "claude-sonnet-5-5")


@dataclass
class ToolCall:
    id: str
    name: str
    input: dict


@dataclass
class Usage:
    input_tokens: int = 0
    output_tokens: int = 0
    cache_read_tokens: int = 0
    cache_write_tokens: int = 0

    def __add__(self, o: Usage) -> Usage:
        return Usage(self.input_tokens + o.input_tokens, self.output_tokens + o.output_tokens,
                     self.cache_read_tokens + o.cache_read_tokens, self.cache_write_tokens + o.cache_write_tokens)


@dataclass
class LLMResponse:
    """What one model call returned.

    ``content`` is the list of blocks to append, unchanged, as the assistant message (it may contain thinking
    blocks that must be passed back verbatim during tool use).
    """
    content: list[dict]
    stop_reason: str = "end_turn"   # end_turn | tool_use | max_tokens | stop_sequence | refusal | pause_turn
    usage: Usage = field(default_factory=Usage)
    model: str = ""

    @property
    def text(self) -> str:
        return "".join(b.get("text", "") for b in self.content if b.get("type") == "text")

    @property
    def tool_calls(self) -> list[ToolCall]:
        return [ToolCall(b["id"], b["name"], dict(b.get("input") or {}))
                for b in self.content if b.get("type") == "tool_use"]


class LLM(Protocol):
    def complete(self, messages: list[dict], *, system: str = "", tools: list[dict] | None = None,
                 max_tokens: int = 4096, **kw: Any) -> LLMResponse: ...


# ---------------------------------------------------------------- helpers to build blocks/responses
def text_block(t: str) -> dict:
    return {"type": "text", "text": t}


def tool_use_block(name: str, inp: dict, id: str | None = None) -> dict:
    return {"type": "tool_use", "id": id or f"toolu_{hashlib.md5((name + json.dumps(inp, sort_keys=True)).encode()).hexdigest()[:10]}",
            "name": name, "input": inp}


def reply(text: str = "", *calls: tuple[str, dict], in_tok: int = 0, out_tok: int = 0) -> LLMResponse:
    """Build a response by hand: ``reply("Let me search", ("search", {"q": "x"}))``."""
    content = ([text_block(text)] if text else []) + [tool_use_block(n, i) for n, i in calls]
    out = out_tok or max(1, len(text.split()) * 4 // 3 + 20 * len(calls))
    return LLMResponse(content, "tool_use" if calls else "end_turn", Usage(in_tok, out))


def user(text: str) -> dict:
    return {"role": "user", "content": text}


def estimate_tokens(obj: Any) -> int:
    """Rough token estimate (≈ 4 characters per token). Good enough for budgets and labs; use the API's
    token-counting endpoint when you need the exact number."""
    s = obj if isinstance(obj, str) else json.dumps(obj, default=str)
    return max(1, len(s) // 4)


# ---------------------------------------------------------------- real backend
class AnthropicLLM:
    """Claude through the official SDK.

    ``effort`` maps to ``output_config.effort`` (low | medium | high | xhigh | max). Current models think
    adaptively by default; thinking blocks come back inside ``content`` and are passed back unchanged.
    ``cache_system=True`` puts a prompt-cache breakpoint on the system prompt and tools (they rarely change).
    """

    def __init__(self, model: str = DEFAULT_MODEL, effort: str | None = None, cache_system: bool = True,
                 client: Any = None, **defaults: Any):
        if client is None:
            import anthropic  # imported lazily so the rest of the library works without it
            client = anthropic.Anthropic()
        self.client, self.model, self.effort, self.cache_system, self.defaults = client, model, effort, cache_system, defaults

    def complete(self, messages, *, system="", tools=None, max_tokens=4096, **kw):
        params: dict[str, Any] = dict(model=self.model, max_tokens=max_tokens, messages=messages, **self.defaults)
        if system:
            params["system"] = ([{"type": "text", "text": system, "cache_control": {"type": "ephemeral"}}]
                                if self.cache_system else system)
        if tools:
            params["tools"] = tools
        if self.effort:
            params["output_config"] = {"effort": self.effort}
        params.update(kw)
        r = self.client.messages.create(**params)
        content = [b.model_dump(exclude_none=True) if hasattr(b, "model_dump") else dict(b) for b in r.content]
        u = r.usage
        usage = Usage(getattr(u, "input_tokens", 0) or 0, getattr(u, "output_tokens", 0) or 0,
                      getattr(u, "cache_read_input_tokens", 0) or 0, getattr(u, "cache_creation_input_tokens", 0) or 0)
        return LLMResponse(content, r.stop_reason or "end_turn", usage, r.model)


class OllamaLLM(AnthropicLLM):
    """A local open model served by Ollama (v0.14+), through Ollama's Anthropic-compatible Messages API.

    Same message and tool_use/tool_result shapes as Claude, so Agent, tools, guards and traces work unchanged.
    Ollama supports a *subset* of the API (https://docs.ollama.com/api/anthropic-compatibility): no prompt caching,
    no tool_choice, and Claude-only settings such as effort are not sent. Small local models call tools less
    reliably than Claude — measure it with the week-8 harness instead of assuming.

        ollama pull qwen3            # any model with tool support; check `ollama list`
        $env:AGENTLAB_BACKEND = "ollama"; $env:AGENTLAB_MODEL = "qwen3"
    """

    def __init__(self, model: str | None = None, base_url: str | None = None, client: Any = None, **defaults: Any):
        if client is None:
            import anthropic
            client = anthropic.Anthropic(base_url=base_url or os.environ.get("OLLAMA_HOST", "http://localhost:11434"),
                                         api_key="ollama")   # required by the SDK, ignored by Ollama
        defaults.pop("effort", None)
        super().__init__(model or os.environ.get("AGENTLAB_MODEL", "qwen3"), effort=None, cache_system=False,
                         client=client, **defaults)


def online_llm(**kw) -> LLM:
    """The live backend chosen by AGENTLAB_BACKEND: 'ollama' → OllamaLLM, anything else → Claude."""
    if os.environ.get("AGENTLAB_BACKEND", "").lower() == "ollama":
        return OllamaLLM(**{k: v for k, v in kw.items() if k != "effort"})
    if os.environ.get("AGENTLAB_MODEL"):
        kw.setdefault("model", os.environ["AGENTLAB_MODEL"])
    return AnthropicLLM(**kw)


# ---------------------------------------------------------------- offline backends
Policy = Callable[[list[dict], str, list[dict] | None], LLMResponse]


class ScriptedLLM:
    """A deterministic stand-in for a model.

    * ``ScriptedLLM([r1, r2, ...])`` returns the responses in order (raises when it runs out — a test bug).
    * ``ScriptedLLM(policy=fn)`` calls ``fn(messages, system, tools)`` — write tiny rule-based "brains" for labs.

    Every call is recorded in ``.calls`` so tests can assert on what the agent sent.
    """

    def __init__(self, responses: list[LLMResponse] | None = None, policy: Policy | None = None, name: str = "scripted"):
        self.responses, self.policy, self.name = list(responses or []), policy, name
        self.calls: list[dict] = []

    def complete(self, messages, *, system="", tools=None, max_tokens=4096, **kw):
        self.calls.append({"messages": json.loads(json.dumps(messages, default=str)), "system": system,
                           "tools": [t["name"] for t in tools or []]})
        if self.policy is not None:
            r = self.policy(messages, system, tools)
        elif self.responses:
            r = self.responses.pop(0)
        else:
            raise RuntimeError("ScriptedLLM ran out of responses — the agent made more calls than the script expected")
        if not r.usage.input_tokens:
            r.usage = Usage(estimate_tokens(messages) + estimate_tokens(system) + estimate_tokens(tools or []),
                            r.usage.output_tokens)
        r.model = r.model or self.name
        return r


def last_user_text(messages: list[dict]) -> str:
    """Text of the latest user turn (string content or text blocks); tool results are included as text."""
    for m in reversed(messages):
        if m["role"] != "user":
            continue
        c = m["content"]
        if isinstance(c, str):
            return c
        parts = []
        for b in c:
            if b.get("type") == "text":
                parts.append(b["text"])
            elif b.get("type") == "tool_result":
                cc = b.get("content")
                parts.append(cc if isinstance(cc, str) else json.dumps(cc))
        return "\n".join(parts)
    return ""


class CassetteLLM:
    """Record/replay wrapper. In ``record`` mode it calls ``inner`` and saves each response under a hash of the
    request; in ``replay`` mode it serves saved responses and fails loudly on an unknown request.

    This is how you test an agent that uses a real model without paying for (or depending on) the model in CI.
    """

    def __init__(self, path: str | Path, mode: str = "replay", inner: LLM | None = None):
        self.path, self.mode, self.inner = Path(path), mode, inner
        self.tape: dict[str, dict] = json.loads(self.path.read_text()) if self.path.exists() else {}

    @staticmethod
    def key(messages, system, tools) -> str:
        blob = json.dumps({"m": messages, "s": system, "t": [t["name"] for t in tools or []]}, sort_keys=True, default=str)
        return hashlib.sha256(blob.encode()).hexdigest()[:16]

    def complete(self, messages, *, system="", tools=None, max_tokens=4096, **kw):
        k = self.key(messages, system, tools)
        if self.mode == "replay":
            if k not in self.tape:
                raise KeyError(f"No recording for request {k}; re-record the cassette with mode='record'")
            d = self.tape[k]
            return LLMResponse(d["content"], d["stop_reason"], Usage(**d["usage"]), d.get("model", "cassette"))
        assert self.inner is not None, "record mode needs an inner LLM"
        r = self.inner.complete(messages, system=system, tools=tools, max_tokens=max_tokens, **kw)
        self.tape[k] = {"content": r.content, "stop_reason": r.stop_reason, "usage": r.usage.__dict__, "model": r.model}
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps(self.tape, indent=1))
        return r


def default_llm(offline_policy: Policy | None = None, **kw) -> LLM:
    """Ollama if AGENTLAB_BACKEND=ollama, else Claude if an API key is configured, otherwise a ScriptedLLM with
    the given policy (labs use this)."""
    live = os.environ.get("AGENTLAB_BACKEND", "").lower() == "ollama" or os.environ.get("ANTHROPIC_API_KEY")
    if live and os.environ.get("AGENTLAB_OFFLINE") != "1":
        try:
            return online_llm(**kw)
        except ImportError:
            pass
    return ScriptedLLM(policy=offline_policy or (lambda m, s, t: reply("(offline) " + last_user_text(m)[:200])))
