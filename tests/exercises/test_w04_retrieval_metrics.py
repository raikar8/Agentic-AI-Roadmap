from helpers import key_of, load

m = load(key_of(__file__))

def test_metrics():
    assert m.recall_at_k(["a", "b", "c"], {"b", "z"}, 2) == 0.5
    assert m.mrr([["x", "a"], ["b"], ["q"]], [{"a"}, {"b"}, {"z"}]) == (0.5 + 1 + 0) / 3
    assert abs(m.ndcg_at_k(["a", "b"], {"a": 3, "b": 1}, 2) - 1.0) < 1e-12
    assert m.ndcg_at_k(["b", "a"], {"a": 3, "b": 1}, 2) < 1.0
