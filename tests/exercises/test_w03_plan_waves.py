from helpers import key_of, load

m = load(key_of(__file__))

import pytest
P = [{"id": "a", "deps": []}, {"id": "b", "deps": []}, {"id": "c", "deps": ["a", "b"]}, {"id": "d", "deps": ["a"]}, {"id": "e", "deps": ["c", "d"]}]
D = {"a": 1.0, "b": 3.0, "c": 0.5, "d": 2.0, "e": 1.0}

def test_waves_and_times():
    assert m.waves(P) == [["a", "b"], ["c", "d"], ["e"]]
    assert m.critical_path(P, D) == 4.5 and m.sequential_time(P, D) == 7.5

def test_errors():
    with pytest.raises(ValueError, match="cycle"):
        m.waves([{"id": "x", "deps": ["y"]}, {"id": "y", "deps": ["x"]}])
    with pytest.raises(ValueError, match="unknown"):
        m.waves([{"id": "x", "deps": ["z"]}])
