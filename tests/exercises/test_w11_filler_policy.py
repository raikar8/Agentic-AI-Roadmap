from helpers import key_of, load

m = load(key_of(__file__))

def test_plan():
    lat = {"calendar": 300, "flights": 1800}
    assert m.plan_turn(["calendar"], lat) == {"filler": False, "wait_ms": 300, "confirm": []}
    p = m.plan_turn(["calendar", "flights", "book"], lat, side_effect={"book"})
    assert p["filler"] and p["wait_ms"] == 1800 and p["confirm"] == ["book"]
    assert m.plan_turn([], lat)["filler"] is False
    opts = ["Let me check.", "One moment.", "Looking that up."]
    assert m.pick_filler(4, opts) == "One moment." and m.pick_filler(5, opts) != m.pick_filler(4, opts)
