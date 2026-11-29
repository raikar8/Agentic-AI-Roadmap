from helpers import key_of, load

m = load(key_of(__file__))

import pytest

def test_extract():
    assert m.extract_json('Sure!\n```json\n{"a": 1}\n```') == {"a": 1}
    assert m.extract_json('x [1, 2] y') == [1, 2]
    with pytest.raises(ValueError):
        m.extract_json("nothing here")

def test_check():
    assert m.check({"title": "t", "year": 2020}, {"title": str, "year": int}) == []
    assert m.check({"title": "t", "year": True}, {"title": str, "year": int}) == ["field 'year' should be int"]
    assert "missing field 'year'" in m.check({"title": "t"}, {"title": str, "year": int})

def test_repair_loop_feeds_back_problems():
    replies = iter(['{"title": "x"}', 'oops', '{"title": "x", "year": 2021}'])
    seen = []
    def ask(p):
        seen.append(p); return next(replies)
    obj, n = m.repair_loop(ask, "give json", {"title": str, "year": int})
    assert obj["year"] == 2021 and n == 3 and "missing field 'year'" in seen[1]
    with pytest.raises(ValueError):
        m.repair_loop(lambda p: "{}", "p", {"a": str}, max_tries=2)
