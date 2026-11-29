from helpers import key_of, load

m = load(key_of(__file__))

TU = {"type": "tool_use", "id": "t1", "name": "x", "input": {}}
TR = {"type": "tool_result", "tool_use_id": "t1", "content": "ok"}

def test_valid():
    h = [{"role": "user", "content": "hi"}, {"role": "assistant", "content": [TU]},
         {"role": "user", "content": [TR]}, {"role": "assistant", "content": [{"type": "text", "text": "done"}]}]
    assert m.validate_history(h) == []

def test_missing_result_and_roles():
    h = [{"role": "user", "content": "hi"}, {"role": "assistant", "content": [TU]},
         {"role": "user", "content": "no result"}, {"role": "user", "content": "again"}]
    errs = m.validate_history(h)
    assert any("message 1" in e and "t1" in e for e in errs)
    assert any("message 3" in e for e in errs)

def test_orphan_result_and_first_role():
    h = [{"role": "assistant", "content": "x"}, {"role": "user", "content": [TR]}]
    errs = m.validate_history(h)
    assert any("message 0" in e for e in errs) and any("message 1" in e and "t1" in e for e in errs)
    assert m.validate_history([])
