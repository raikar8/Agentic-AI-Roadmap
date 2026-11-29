from helpers import key_of, load

m = load(key_of(__file__))

EV = {"e1": {"text": "Built Speech Lab: 41 tested exercises in PyTorch and NumPy", "verified": True},
      "e2": {"text": "Car voice assistant simulation with AEC and DNN noise suppression", "verified": True},
      "e3": {"text": "Led a team of 10", "verified": False}}

def test_checks():
    r = m.check_bullets([
        {"text": "Built 41 PyTorch exercises", "cites": ["e1"]},
        {"text": "Shipped AEC to 2 million cars", "cites": ["e2"]},
        {"text": "Deployed on Kubernetes", "cites": ["e1"]},
        {"text": "Led a team", "cites": ["e3"]},
        {"text": "Great communicator", "cites": []},
        {"text": "Did X", "cites": ["zz"]}], EV)
    assert r[0]["ok"]
    assert "number 2 not in evidence" in r[1]["problems"]
    assert "term Kubernetes not in evidence" in r[2]["problems"]
    assert "unverified evidence e3" in r[3]["problems"]
    assert r[4]["problems"] == ["no evidence cited"] and "unknown evidence zz" in r[5]["problems"]
