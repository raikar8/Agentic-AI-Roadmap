from helpers import key_of, load

m = load(key_of(__file__))

def hist(n):
    h = [{"role": "user", "content": "task"}]
    for i in range(n):
        h.append({"role": "assistant", "content": [{"type": "tool_use", "id": f"t{i}", "name": "s", "input": {}}]})
        h.append({"role": "user", "content": [{"type": "tool_result", "tool_use_id": f"t{i}", "content": "r" * 50}]})
    return h

def ok(h):
    roles = [x["role"] for x in h]
    assert roles[0] == "user" and all(a != b for a, b in zip(roles, roles[1:])), roles
    uses = {b["id"] for x in h if isinstance(x["content"], list) for b in x["content"] if b.get("type") == "tool_use"}
    res = {b["tool_use_id"] for x in h if isinstance(x["content"], list) for b in x["content"] if b.get("type") == "tool_result"}
    assert res <= uses

def test_compacts_and_stays_valid():
    h = hist(8)
    for keep in (1, 2, 3, 4, 5):
        out = m.compact(h, keep, lambda t: "S")
        ok(out)
        assert out[0]["content"] == "task" and len(out) < len(h)
        assert any(b.get("text", "").startswith("[Summary] S") for x in out if isinstance(x["content"], list) for b in x["content"])
    assert len(h) == 17  # input not mutated

def test_short_history_unchanged():
    h = hist(1)
    assert m.compact(h, 4, lambda t: "S") == h
