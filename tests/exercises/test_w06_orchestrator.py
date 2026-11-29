from helpers import key_of, load

m = load(key_of(__file__))

def test_budget_and_dedupe():
    plan = lambda t: ["a", "b", "a", "", "c", "d", "e"]
    worker = lambda s: (s.upper(), 600)
    synth = lambda t, rs: ",".join(x for _, x in rs)
    r = m.orchestrate(plan, worker, synth, "T", max_workers=2, token_budget=2000)
    assert r["subtasks"] == ["a", "b", "c", "d", "e"]
    assert r["ran"] == ["a", "b", "c", "d"] and r["skipped"] == ["e"] and r["tokens"] == 2400
    assert r["final"] == "A,B,C,D"
