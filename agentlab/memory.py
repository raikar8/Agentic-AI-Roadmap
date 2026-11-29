"""Memory and context management.

Short-term (inside one run):  the message list. Keep it inside the context window with *compaction*:
                              clear old tool results, then summarise old turns.
Long-term (across runs):      * NoteStore — files the agent reads/writes through tools (like the memory tool)
                              * EpisodicMemory — scored retrieval of past observations
                                (recency × importance × relevance, after Park et al. 2023, Generative Agents)
"""
from __future__ import annotations

import json
import math
import re
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

import numpy as np

from .llm import estimate_tokens
from .retrieval import HashingEmbedder
from .tools import Tool, schema_from_function


# ---------------------------------------------------------------- compaction
def clear_old_tool_results(messages: list[dict], keep_last: int = 3, placeholder: str = "[old tool result cleared]") -> list[dict]:
    """Replace the content of all but the last `keep_last` tool results with a short placeholder. Cheapest,
    safest compaction: the model keeps the *fact* that it called the tool and can call it again."""
    idx = [(i, j) for i, m in enumerate(messages) if m["role"] == "user" and isinstance(m["content"], list)
           for j, b in enumerate(m["content"]) if b.get("type") == "tool_result"]
    to_clear = set(idx[:-keep_last]) if keep_last else set(idx)
    out = []
    for i, m in enumerate(messages):
        if isinstance(m["content"], list):
            blocks = [dict(b, content=placeholder) if (i, j) in to_clear else b for j, b in enumerate(m["content"])]
            out.append({**m, "content": blocks})
        else:
            out.append(m)
    return out


def _safe_split(messages: list[dict], keep_recent: int) -> int:
    """Index where the 'recent' tail starts, moved back so we never separate a tool_use from its tool_result."""
    cut = max(0, len(messages) - keep_recent)
    while 0 < cut < len(messages):
        m = messages[cut]
        if m["role"] == "user" and isinstance(m["content"], list) and any(b.get("type") == "tool_result" for b in m["content"]):
            cut -= 1           # this message answers the assistant turn before it; keep them together
        else:
            break
    return cut


def make_compactor(summarize: Callable[[str], str], max_tokens: int = 20_000, keep_recent: int = 6) -> Callable:
    """Returns a function for Agent(compactor=...). When the history exceeds `max_tokens`, old turns are replaced
    by one user message holding a summary; the first user message (the task) is always kept verbatim."""
    def compact(messages: list[dict]) -> list[dict]:
        if estimate_tokens(messages) <= max_tokens or len(messages) <= keep_recent + 2:
            return messages
        cut = _safe_split(messages, keep_recent)
        if cut <= 1:
            return messages
        old = messages[1:cut]
        transcript = "\n".join(f"{m['role'].upper()}: {json.dumps(m['content'], default=str)[:2000]}" for m in old)
        summary = summarize("Summarise this agent transcript for your future self. Keep: decisions, facts found "
                            "(with sources), open questions, what was tried and failed.\n\n" + transcript)
        note = {"role": "user", "content": f"[Summary of {len(old)} earlier messages]\n{summary}"}
        tail = messages[cut:]
        # the API needs alternating roles: if the tail starts with a user turn, merge the note into it
        if tail and tail[0]["role"] == "user":
            first = tail[0]
            content = first["content"] if isinstance(first["content"], list) else [{"type": "text", "text": first["content"]}]
            tail = [{"role": "user", "content": [{"type": "text", "text": note["content"]}] + content}] + tail[1:]
            return [messages[0], {"role": "assistant", "content": [{"type": "text", "text": "Noted."}]}] + tail
        return [messages[0], {"role": "assistant", "content": [{"type": "text", "text": "Continuing."}]}, note] + tail
    return compact


# ---------------------------------------------------------------- long-term: files
class NoteStore:
    """A tiny file-backed memory the agent manages itself through tools (view / write / append / search).
    Paths are confined to the root directory — never let a model write anywhere on disk."""

    def __init__(self, root: str | Path):
        self.root = Path(root).resolve()
        self.root.mkdir(parents=True, exist_ok=True)

    def _p(self, path: str) -> Path:
        p = (self.root / path.lstrip("/")).resolve()
        if self.root not in p.parents and p != self.root:
            raise PermissionError("path escapes the memory directory")
        return p

    def view(self, path: str = "/") -> str:
        """Show a memory file, or list the memory directory.

        Args:
            path: File or directory inside memory, e.g. "/" or "/papers/dccrn.md".
        """
        p = self._p(path)
        if p.is_dir():
            items = sorted(str(q.relative_to(self.root)) for q in p.rglob("*") if q.is_file())
            return "\n".join(items) or "(empty)"
        return p.read_text(encoding="utf-8") if p.exists() else f"(no file {path})"

    def write(self, path: str, text: str) -> str:
        """Create or overwrite a memory file.

        Args:
            path: File inside memory, e.g. "/notes/plan.md".
            text: Full new content.
        """
        p = self._p(path)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")
        return f"wrote {len(text)} chars to {path}"

    def append(self, path: str, text: str) -> str:
        """Append a line to a memory file.

        Args:
            path: File inside memory.
            text: Text to add on a new line.
        """
        p = self._p(path)
        p.parent.mkdir(parents=True, exist_ok=True)
        with p.open("a", encoding="utf-8") as f:
            f.write(text.rstrip() + "\n")
        return f"appended to {path}"

    def search(self, query: str) -> str:
        """Case-insensitive search across all memory files; returns matching lines.

        Args:
            query: Word or phrase to find.
        """
        hits = []
        for q in self.root.rglob("*"):
            if q.is_file():
                for n, line in enumerate(q.read_text(encoding="utf-8", errors="ignore").splitlines(), 1):
                    if query.lower() in line.lower():
                        hits.append(f"{q.relative_to(self.root)}:{n}: {line.strip()}")
        return "\n".join(hits[:50]) or "(no matches)"

    def tools(self) -> list[Tool]:
        out = []
        for name in ("view", "write", "append", "search"):
            fn = getattr(self, name)
            out.append(Tool(fn, schema_from_function(fn, name=f"memory_{name}")))
        return out


# ---------------------------------------------------------------- long-term: episodic retrieval
@dataclass
class Memory:
    text: str
    t: float
    importance: float          # 1..10, e.g. rated by the model when stored
    vec: np.ndarray | None = None
    last_access: float = 0.0


@dataclass
class EpisodicMemory:
    embedder: HashingEmbedder = field(default_factory=HashingEmbedder)
    decay_per_hour: float = 0.995
    weights: tuple[float, float, float] = (1.0, 1.0, 1.0)     # recency, importance, relevance
    items: list[Memory] = field(default_factory=list)

    def add(self, text: str, importance: float = 5.0, t: float | None = None) -> None:
        t = time.time() if t is None else t
        self.items.append(Memory(text, t, importance, self.embedder.embed([text])[0], t))

    def scores(self, query: str, now: float | None = None) -> np.ndarray:
        now = time.time() if now is None else now
        if not self.items:
            return np.zeros(0)
        q = self.embedder.embed([query])[0]
        rec = np.array([self.decay_per_hour ** ((now - m.last_access) / 3600) for m in self.items])
        imp = np.array([m.importance / 10 for m in self.items])
        rel = np.array([(float(m.vec @ q) + 1) / 2 for m in self.items])

        def norm(x):
            return (x - x.min()) / (x.max() - x.min()) if x.max() > x.min() else np.ones_like(x)
        a, b, c = self.weights
        return a * norm(rec) + b * norm(imp) + c * norm(rel)

    def retrieve(self, query: str, k: int = 3, now: float | None = None) -> list[str]:
        s = self.scores(query, now)
        idx = list(np.argsort(-s)[:k])
        now = time.time() if now is None else now
        for i in idx:
            self.items[i].last_access = now
        return [self.items[i].text for i in idx]
