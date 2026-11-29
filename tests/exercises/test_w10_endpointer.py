from helpers import key_of, load

m = load(key_of(__file__))

def test_segments():
    probs = [0.9] * 10 + [0.5] * 5 + [0.1] * 30 + [0.7] * 2 + [0.0] * 40 + [0.95] * 20
    s = m.segments(probs, silence_ms=300)
    assert s[0] == (0, 300)                  # 0.5 frames kept by hysteresis
    assert len(s) == 2 and s[1][0] == 87 * 20  # the 2-frame blip (40 ms) is dropped
    assert m.cutoff_rate([200, 400, 700, 900], 500) == 0.5
