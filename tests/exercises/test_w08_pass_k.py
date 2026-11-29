from helpers import key_of, load

m = load(key_of(__file__))

def test_estimators():
    assert m.pass_at_k(5, 0, 2) == 0.0 and m.pass_at_k(5, 4, 2) == 1.0
    assert abs(m.pass_at_k(4, 2, 2) - 5 / 6) < 1e-12 and abs(m.pass_hat_k(4, 2, 2) - 1 / 6) < 1e-12
    s = m.suite_scores({"t1": [True] * 4, "t2": [True, True, False, False]}, 2)
    assert abs(s["pass@1"] - 0.75) < 1e-12 and s["pass^k"] < s["pass@1"] < s["pass@k"]
