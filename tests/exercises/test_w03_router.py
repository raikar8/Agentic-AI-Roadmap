from helpers import key_of, load

m = load(key_of(__file__))

H = {"research": lambda r: "R:" + r, "job": lambda r: "J:" + r, "general": lambda r: "G:" + r}

def test_route():
    assert m.route(lambda p: "Job", H, "find roles") == ("job", "J:find roles")
    assert m.route(lambda p: "I think research, not job", H, "x")[0] == "research"
    assert m.route(lambda p: "no idea", H, "x") == ("general", "G:x")
    seen = []
    m.route(lambda p: seen.append(p) or "job", H, "find roles")
    assert "research" in seen[0] and "find roles" in seen[0]
