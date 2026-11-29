from helpers import key_of, load

m = load(key_of(__file__))

def test_repair():
    H = [{"role": "user", "content": "when?"}, {"role": "assistant", "content": [{"type": "text", "text": "Your flight leaves at nine"}]}]
    ends = [200, 500, 800, 1000, 1150]
    out = m.repair(H, 820, ends)
    assert out[-1]["content"][0]["text"] == "Your flight leaves —"
    assert H[-1]["content"][0]["text"] == "Your flight leaves at nine"
    assert m.repair(H, 100, ends)[-1]["content"][0]["text"] == "(interrupted)"
