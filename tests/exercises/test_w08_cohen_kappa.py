from helpers import key_of, load

m = load(key_of(__file__))

def test_kappa():
    assert m.cohen_kappa([1, 1, 0, 0], [1, 1, 0, 0]) == 1.0
    assert abs(m.cohen_kappa(["p"] * 9 + ["f"], ["p"] * 10)) < 1e-12   # 90% raw agreement, zero beyond chance
    assert m.position_consistent(["A", "A", "tie"], ["B", "A", "tie"]) == 2 / 3
