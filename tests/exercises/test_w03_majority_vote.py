from helpers import key_of, load

m = load(key_of(__file__))

def test_normalize_vote():
    assert m.normalize(" 1,000. ") == "1000" and m.normalize("12.0") == "12" and m.normalize("Paris") == "paris"
    assert m.vote(["12", "12.0", "13", "Twelve"]) == ("12", 0.5)
    assert m.vote(["a", "b"])[0] == "a"

def test_binomial():
    assert abs(m.p_majority_correct(0.6, 1) - 0.6) < 1e-12
    assert m.p_majority_correct(0.6, 9) > m.p_majority_correct(0.6, 3) > 0.6
    assert m.p_majority_correct(0.4, 9) < 0.4
