"""The agent loop — the 60 lines everything else in this course builds on.

    while not done:
        response = llm(system, messages, tools)          # think
        append response to messages
        if response asks for tools:
            for each call: check guards → run tool        # act
            append all tool results in ONE user message   # observe
        else:
            done

Everything that makes agents production-grade is a policy around this loop: stop conditions (max steps, token and
dollar budgets, wall-clock), guards (approval gates, taint rules), hooks (logging, metrics), and context management
(compaction). Those are parameters here, so each week can turn one on and watch what changes.
"""
from __future__ import annotations

from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field

from .llm import LLM, LLMResponse, Usage, user
from .tools import Tool, ToolRegistry, ToolResult
from .trace import Trace

# A guard sees each tool call before it runs and may block it: return None to allow, or a reason string to deny.
Guard = Callable[["ToolCallContext"], str | None]


@dataclass
class ToolCallContext:
    tool: Tool | None
    name: str
    args: dict
    step: int
    messages: list[dict]
    state: dict          # shared mutable state (e.g. taint flags); lives for one run


@dataclass
class Budget:
    max_steps: int = 12             # model calls
    max_input_tokens: int = 400_000
    max_output_tokens: int = 60_000
    max_cost_usd: float | None = None

    def exceeded(self, usage: Usage, steps: int, cost: float) -> str | None:
        if steps >= self.max_steps:
            return f"max_steps ({self.max_steps})"
        if usage.input_tokens > self.max_input_tokens:
            return "input token budget"
        if usage.output_tokens > self.max_output_tokens:
            return "output token budget"
        if self.max_cost_usd is not None and cost > self.max_cost_usd:
            return f"cost budget (${self.max_cost_usd})"
        return None


@dataclass
class AgentResult:
    text: str
    messages: list[dict]
    trace: Trace
    steps: int
    usage: Usage
    stop: str                      # end_turn | budget:<why> | max_tokens | refusal | error:<msg>
    tool_results: list[ToolResult] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return self.stop == "end_turn"


class Agent:
    def __init__(self, llm: LLM, tools: ToolRegistry | list | None = None, system: str = "",
                 budget: Budget | None = None, guards: list[Guard] | None = None,
                 on_step: Callable[[int, LLMResponse], None] | None = None,
                 compactor: Callable[[list[dict]], list[dict]] | None = None,
                 parallel_tools: bool = True, max_tokens: int = 4096, name: str = "agent", trace: Trace | None = None):
        self.llm = llm
        self.tools = tools if isinstance(tools, ToolRegistry) else ToolRegistry.of(*(tools or []))
        self.system, self.budget, self.guards = system, budget or Budget(), list(guards or [])
        self.on_step, self.compactor, self.parallel_tools = on_step, compactor, parallel_tools
        self.max_tokens, self.name, self.trace = max_tokens, name, trace

    # ------------------------------------------------------------------ one tool call, guarded
    def _run_tool(self, call, step, messages, state, trace) -> ToolResult:
        t = self.tools.tools.get(call.name)
        ctx = ToolCallContext(t, call.name, call.input, step, messages, state)
        for g in self.guards:
            why = g(ctx)
            if why:
                with trace.span("guard", f"blocked:{call.name}", reason=why):
                    pass
                return ToolResult(call.id, call.name, f"Blocked by policy: {why}. Do not retry this action; "
                                  "tell the user what you wanted to do and why.", True)
        with trace.span("tool", call.name, args=str(call.input)[:300]) as sp:
            r = self.tools.run(call.id, call.name, call.input)
            sp.attrs.update(is_error=r.is_error, out_chars=len(r.content))
        if t is not None and t.reads_untrusted:
            state["tainted"] = True       # see guards.no_exfiltration_after_untrusted
        return r

    # ------------------------------------------------------------------ the loop
    def run(self, task: str | list[dict], state: dict | None = None) -> AgentResult:
        from .cost import usage_cost
        trace = self.trace or Trace()
        messages: list[dict] = [user(task)] if isinstance(task, str) else list(task)
        state = state if state is not None else {}
        usage, steps, results = Usage(), 0, []
        stop = "end_turn"
        with trace.span("agent", self.name, task=str(task)[:200]):
            while True:
                why = self.budget.exceeded(usage, steps, usage_cost(usage, getattr(self.llm, "model", "")))
                if why:
                    stop = f"budget:{why}"
                    break
                if self.compactor:
                    messages = self.compactor(messages)
                with trace.span("llm", f"call {steps + 1}") as sp:
                    try:
                        r = self.llm.complete(messages, system=self.system, tools=self.tools.schemas() or None,
                                              max_tokens=self.max_tokens)
                    except Exception as e:
                        stop = f"error:{type(e).__name__}: {e}"
                        break
                    sp.attrs.update(input_tokens=r.usage.input_tokens, output_tokens=r.usage.output_tokens,
                                    cache_read_tokens=r.usage.cache_read_tokens, stop_reason=r.stop_reason,
                                    model=r.model or getattr(self.llm, "model", ""))
                steps += 1
                usage = usage + r.usage
                messages.append({"role": "assistant", "content": r.content})
                if self.on_step:
                    self.on_step(steps, r)
                calls = r.tool_calls
                if r.stop_reason == "pause_turn":          # server-side tool loop paused: just continue
                    continue
                if not calls:
                    stop = r.stop_reason if r.stop_reason != "tool_use" else "end_turn"
                    break
                if self.parallel_tools and len(calls) > 1:
                    with ThreadPoolExecutor(max_workers=min(8, len(calls))) as ex:
                        outs = list(ex.map(lambda c: self._run_tool(c, steps, messages, state, trace), calls))
                else:
                    outs = [self._run_tool(c, steps, messages, state, trace) for c in calls]
                results += outs
                # all results of one assistant turn go back together, in one user message, in call order
                messages.append({"role": "user", "content": [o.block() for o in outs]})
        text = ""
        for m in reversed(messages):
            if m["role"] == "assistant":
                text = "".join(b.get("text", "") for b in m["content"] if b.get("type") == "text")
                break
        return AgentResult(text, messages, trace, steps, usage, stop, results)


def as_tool(agent: Agent, name: str, description: str) -> Tool:
    """Wrap an agent as a tool another agent can call (the simplest multi-agent pattern: agents-as-tools).
    The sub-agent starts with a fresh context and only its final answer comes back."""
    from .tools import Tool as _Tool

    def run(task: str) -> str:
        res = agent.run(task)
        return res.text if res.ok else f"(sub-agent stopped: {res.stop}) {res.text}"

    schema = {"name": name, "description": description,
              "input_schema": {"type": "object", "properties": {"task": {
                  "type": "string", "description": "A complete, self-contained task description."}},
                  "required": ["task"]}}
    return _Tool(run, schema)
