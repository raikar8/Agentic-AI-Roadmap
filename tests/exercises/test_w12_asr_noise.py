from helpers import key_of, load

m = load(key_of(__file__))

import random

def test_corrupt():
    t = "book a table for four at seven tonight please"
    assert m.corrupt(t, 0.0, random.Random(0)) == t
    rates = [m.wer_of(t, m.corrupt(t, 0.3, random.Random(s))) for s in range(200)]
    assert 0.15 < sum(rates) / len(rates) < 0.45
    c = m.corrupt("patel", 1.0, random.Random(1), {"patel": ["pa tell"]})
    assert c in {"pa tell", "", "uh patel"}
    assert m.wer_of("a b c", "a x c") == 1 / 3
