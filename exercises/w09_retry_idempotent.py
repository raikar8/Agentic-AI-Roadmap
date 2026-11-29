"""
title: Retries with backoff and idempotency keys
week: 9
day: 4
level: medium
time: 45
tags: reliability, production
core: yes

* `backoff_delays(n, base=0.5, cap=8.0, jitter=None)` — the delays before retries 1..n: min(cap, base·2^(i−1)),
  multiplied by `jitter()` if given (a function returning a factor in [0, 1], for "full jitter").
* `call_with_retries(fn, *, retries=3, transient=(TimeoutError, ConnectionError), sleep=lambda s: None, **delay_kw)`
  — call `fn()`; on a transient exception sleep the next delay and retry; re-raise non-transient exceptions
  immediately; after `retries` retries re-raise the last error.
* `IdempotentSender(send)` — wraps a side-effecting `send(payload) -> receipt`; `.send(key, payload)` returns the
  stored receipt for a key already sent (never calls `send` twice for the same key).
"""






class IdempotentSender:
    def __init__(self, send):
        raise NotImplementedError  # TODO: implement

    def send(self, key, payload):
        raise NotImplementedError  # TODO: implement


def backoff_delays(n, base=0.5, cap=8.0, jitter=None):
    raise NotImplementedError  # TODO: implement


def call_with_retries(fn, *, retries=3, transient=(TimeoutError, ConnectionError), sleep=lambda s: None, **delay_kw):
    raise NotImplementedError  # TODO: implement
