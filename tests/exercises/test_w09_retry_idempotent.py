from helpers import key_of, load

m = load(key_of(__file__))

import pytest

def test_backoff():
    assert m.backoff_delays(5, base=0.5, cap=4.0) == [0.5, 1.0, 2.0, 4.0, 4.0]
    assert m.backoff_delays(2, jitter=lambda: 0.5) == [0.25, 0.5]

def test_retries():
    n = {"c": 0}; slept = []
    def flaky():
        n["c"] += 1
        if n["c"] < 3: raise TimeoutError("slow")
        return "ok"
    assert m.call_with_retries(flaky, sleep=slept.append) == "ok" and slept == [0.5, 1.0]
    with pytest.raises(ValueError):
        m.call_with_retries(lambda: (_ for _ in ()).throw(ValueError("bad")))
    with pytest.raises(TimeoutError):
        m.call_with_retries(lambda: (_ for _ in ()).throw(TimeoutError()), retries=2)

def test_idempotent():
    sent = []
    s = m.IdempotentSender(lambda p: sent.append(p) or f"r{len(sent)}")
    assert s.send("k1", "hello") == "r1" and s.send("k1", "hello again") == "r1" and s.send("k2", "x") == "r2"
    assert sent == ["hello", "x"]
