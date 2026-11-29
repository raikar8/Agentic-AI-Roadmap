from helpers import key_of, load

m = load(key_of(__file__))

import pytest

def test_ownership_and_checkpoint(tmp_path):
    bb = m.Blackboard({"papers": "surveyor", "cards": "explainer"})
    bb.write("surveyor", "papers", ["p1"])
    with pytest.raises(PermissionError):
        bb.write("explainer", "papers", [])
    with pytest.raises(KeyError):
        bb.write("surveyor", "nope", 1)
    bb.save(tmp_path / "s.json")
    bb2 = m.Blackboard.load(tmp_path / "s.json", {"papers": "surveyor", "cards": "explainer"})
    assert bb2.read("papers") == ["p1"] and bb2.read("cards") is None and bb2.log == [["surveyor", "papers"]]
