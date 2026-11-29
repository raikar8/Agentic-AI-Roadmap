from helpers import key_of, load

m = load(key_of(__file__))

import numpy as np

def test_report():
    xs = [800, 950, 1000, 1200, 3100, 900, 1600]
    assert abs(m.percentile(xs, 95) - np.percentile(xs, 95)) < 1e-9
    turns = [{"speech_end": 0, "first_audio": v} for v in xs] + [{"speech_end": 5}]
    r = m.report(turns)
    assert r["n"] == 7 and r["max"] == 3100 and abs(r["over_budget"] - 2 / 7) < 1e-12
