from helpers import key_of, load

m = load(key_of(__file__))

import numpy as np

def test_topk():
    X = np.array([[1, 0], [0, 1], [1, 1], [0, 0]], float)
    idx, sc = m.topk([1, 0.1], X, 2)
    assert idx == [0, 2] and abs(sc[0] - 1 / np.sqrt(1.01)) < 1e-9
    assert not np.isnan(m.normalize_rows(X)).any()
