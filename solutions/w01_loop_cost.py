"""
title: Cost of an agent loop (why it grows quadratically)
week: 1
day: 2
level: easy
time: 25
tags: cost, tokens, basics
core: yes

An agent re-sends its whole history on every call. Implement, without agentlab:

* `loop_input_tokens(steps, prefix, per_step)` — list with the **input** tokens of each call when the first call
  sends `prefix` tokens and every step adds `per_step` tokens (the model's output plus the tool result) to the history.
* `total_cost(steps, prefix, per_step, out_per_step, price_in, price_out)` — total USD for the loop. Prices are
  per **million** tokens; each call outputs `out_per_step` tokens.
* `cached_total_cost(..., cache_read_frac)` — same, but every call after the first reads the previous call's whole
  input from cache at `cache_read_frac × price_in` and pays full price only for the new tokens.
"""






def loop_input_tokens(steps, prefix, per_step):
    return [prefix + i * per_step for i in range(steps)]


def total_cost(steps, prefix, per_step, out_per_step, price_in, price_out):
    ins = loop_input_tokens(steps, prefix, per_step)
    return (sum(ins) * price_in + steps * out_per_step * price_out) / 1e6


def cached_total_cost(steps, prefix, per_step, out_per_step, price_in, price_out, cache_read_frac):
    ins = loop_input_tokens(steps, prefix, per_step)
    usd = ins[0] * price_in
    for prev, cur in zip(ins, ins[1:]):
        usd += prev * price_in * cache_read_frac + (cur - prev) * price_in
    return (usd + steps * out_per_step * price_out) / 1e6
