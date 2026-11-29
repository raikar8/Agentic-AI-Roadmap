from helpers import key_of, load

m = load(key_of(__file__))

CAT = ["Dr. Patel", "Dr. Pathak", "Dr. Mehta", "Dr. Iyer"]

def test_resolve():
    assert m.levenshtein("kitten", "sitting") == 3 and m.norm("Dr. Pa tell") == "drpatell"
    r = m.resolve("doctor patel", ["Dr. Patel", "Dr. Iyer"])
    assert r["match"] is None or r["match"] == "Dr. Patel"
    r = m.resolve("dr pa tell", CAT)
    assert r["match"] == "Dr. Patel"
    assert m.resolve("dr pathal", CAT)["ask"] is True
    assert m.resolve("professor smith", CAT)["match"] is None
