from helpers import key_of, load

m = load(key_of(__file__))

def test_growth_and_cost():
    assert m.loop_input_tokens(3, 1000, 500) == [1000, 1500, 2000]
    assert abs(m.total_cost(3, 1000, 500, 100, 2.0, 10.0) - (4500 * 2 + 300 * 10) / 1e6) < 1e-12

def test_caching_is_cheaper_and_equal_without_discount():
    a = m.total_cost(20, 8000, 1500, 300, 2.0, 10.0)
    b = m.cached_total_cost(20, 8000, 1500, 300, 2.0, 10.0, 0.05)
    assert b < 0.5 * a
    assert abs(m.cached_total_cost(20, 8000, 1500, 300, 2.0, 10.0, 1.0) - a) < 1e-12
