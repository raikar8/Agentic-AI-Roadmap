from helpers import key_of, load

m = load(key_of(__file__))

import numpy as np

def test_bootstrap():
    rng = np.random.default_rng(1)
    a = rng.random(60)
    assert m.significant(a, a + 0.2)
    b = a + np.tile([0.1, -0.1], 30)          # same mean: no real difference
    est, lo, hi = m.paired_bootstrap(a, b)
    assert lo <= est <= hi and abs(est) < 1e-12
    assert not m.significant(a, b)
