"""Token prices and cost arithmetic.

Prices are USD per million tokens, from the Claude docs models overview as checked on 29 Nov 2026
(https://platform.claude.com/docs/en/models/overview). Prices change: check that page, and edit PRICES or pass
your own table. Haiku 5.5 is listed "from" $0.10/$0.50, so its real price may be higher for some uses.
"""
from __future__ import annotations

PRICES: dict[str, dict[str, float]] = {
    # input, output, cache-read multiplier (fraction of input price), cache-write multiplier
    "claude-fable-5-2": {"in": 8.0, "out": 40.0, "cache_read": 0.025, "cache_write": 1.25},
    "claude-opus-5-5": {"in": 4.0, "out": 20.0, "cache_read": 0.05, "cache_write": 1.25},
    "claude-sonnet-5-5": {"in": 2.0, "out": 10.0, "cache_read": 0.05, "cache_write": 1.25},
    "claude-haiku-5-5": {"in": 0.10, "out": 0.50, "cache_read": 0.10, "cache_write": 1.25},
}
DEFAULT = "claude-sonnet-5-5"
LOCAL = {"in": 0.0, "out": 0.0, "cache_read": 0.0, "cache_write": 0.0}
BATCH_DISCOUNT = 0.5   # Message Batches API: 50% off


def price(model: str, prices: dict | None = None) -> dict[str, float]:
    table = prices or PRICES
    for k, v in table.items():
        if model and model.startswith(k):
            return v
    if model and not model.startswith("claude") and prices is None:
        return LOCAL                      # e.g. an Ollama model on your own machine: no per-token bill
    return table.get(DEFAULT, next(iter(table.values())))


def cost(model: str, input_tokens: int, output_tokens: int, cache_read: int = 0, cache_write: int = 0,
         batch: bool = False, prices: dict | None = None) -> float:
    p = price(model, prices)
    usd = (input_tokens * p["in"] + output_tokens * p["out"] + cache_read * p["in"] * p["cache_read"]
           + cache_write * p["in"] * p["cache_write"]) / 1e6
    return usd * (BATCH_DISCOUNT if batch else 1.0)


def usage_cost(usage, model: str = "", prices: dict | None = None) -> float:
    return cost(model, usage.input_tokens, usage.output_tokens, usage.cache_read_tokens, usage.cache_write_tokens,
                prices=prices)


def span_cost(span, prices: dict | None = None) -> float:
    a = span.attrs
    return cost(a.get("model", ""), a.get("input_tokens", 0), a.get("output_tokens", 0),
                a.get("cache_read_tokens", 0), a.get("cache_write_tokens", 0), prices=prices)


def agent_loop_tokens(steps: int, system: int, tools: int, task: int, per_step_out: int, per_step_obs: int,
                      cached_prefix: bool = False) -> dict[str, int]:
    """Input tokens grow every step because the whole history is re-sent. Returns totals for a loop of `steps`
    calls where each call adds `per_step_out` output tokens and `per_step_obs` tool-result tokens.

    With prompt caching the previously-seen prefix is read from cache instead of billed as fresh input."""
    fresh = cached = out = prev = 0
    hist = system + tools + task
    for i in range(steps):
        if cached_prefix and i > 0:
            cached += prev
            fresh += hist - prev
        else:
            fresh += hist
        prev = hist
        out += per_step_out
        hist += per_step_out + per_step_obs
    return {"input": fresh, "cache_read": cached, "output": out}
