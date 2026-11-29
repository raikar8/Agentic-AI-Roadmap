"""Tracing: every model call and tool call becomes a span, so you can see (and test) what an agent did.

The shape follows OpenTelemetry's idea of spans (name, start, end, attributes, parent) so the same data can be
exported to a real tracing backend later. ``Trace.cost()`` turns token usage into dollars with ``cost.PRICES``.
"""
from __future__ import annotations

import json
import time
import uuid
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass
class Span:
    kind: str                 # agent | llm | tool | step | guard | human
    name: str
    start: float
    end: float = 0.0
    parent: str | None = None
    id: str = field(default_factory=lambda: uuid.uuid4().hex[:8])
    attrs: dict[str, Any] = field(default_factory=dict)

    @property
    def ms(self) -> float:
        return (self.end - self.start) * 1000


@dataclass
class Trace:
    spans: list[Span] = field(default_factory=list)
    _stack: list[str] = field(default_factory=list)
    clock: Any = time.perf_counter   # labs swap in a simulated clock

    @contextmanager
    def span(self, kind: str, name: str, **attrs) -> Iterator[Span]:
        s = Span(kind, name, self.clock(), parent=self._stack[-1] if self._stack else None, attrs=dict(attrs))
        self.spans.append(s)
        self._stack.append(s.id)
        try:
            yield s
        finally:
            self._stack.pop()
            s.end = self.clock()

    def of_kind(self, kind: str) -> list[Span]:
        return [s for s in self.spans if s.kind == kind]

    def tokens(self) -> tuple[int, int]:
        llm = self.of_kind("llm")
        return (sum(s.attrs.get("input_tokens", 0) for s in llm), sum(s.attrs.get("output_tokens", 0) for s in llm))

    def cost(self, prices: dict | None = None) -> float:
        from .cost import span_cost
        return sum(span_cost(s, prices) for s in self.of_kind("llm"))

    def tool_sequence(self) -> list[str]:
        return [s.name for s in self.of_kind("tool")]

    def to_json(self) -> str:
        return json.dumps([asdict(s) for s in self.spans], default=str, indent=1)

    def to_rows(self) -> list[dict]:
        """Flat rows for a table / waterfall chart."""
        t0 = min((s.start for s in self.spans), default=0)
        depth: dict[str, int] = {}
        rows = []
        for s in self.spans:
            depth[s.id] = depth.get(s.parent, -1) + 1 if s.parent else 0
            rows.append({"id": s.id, "kind": s.kind, "name": s.name, "depth": depth[s.id],
                         "start_ms": round((s.start - t0) * 1000, 2), "ms": round(s.ms, 2),
                         **{k: v for k, v in s.attrs.items() if isinstance(v, (int, float, str, bool))}})
        return rows

    def pretty(self) -> str:
        lines = []
        for r in self.to_rows():
            extra = ""
            if r["kind"] == "llm":
                extra = f"  in={r.get('input_tokens', 0)} out={r.get('output_tokens', 0)} stop={r.get('stop_reason', '')}"
            if r["kind"] == "tool":
                extra = "  ERROR" if r.get("is_error") else ""
            lines.append(f"{'  ' * r['depth']}[{r['kind']}] {r['name']} {r['ms']:.1f} ms{extra}")
        return "\n".join(lines)


class SimClock:
    """A fake clock you advance by hand — lets labs and tests reason about latency deterministically."""

    def __init__(self, t: float = 0.0):
        self.t = t

    def __call__(self) -> float:
        return self.t

    def advance(self, seconds: float) -> None:
        self.t += seconds
