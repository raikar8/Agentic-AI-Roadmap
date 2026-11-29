from helpers import key_of, load

m = load(key_of(__file__))

def test_numbers():
    assert m.speak_number(420) == "four hundred and twenty" and m.speak_number(21) == "twenty-one"
    assert m.speak_number(1005) == "one thousand and five" and m.speak_number(0) == "zero"
    assert m.speak_number(999999) == "nine hundred and ninety-nine thousand nine hundred and ninety-nine"

def test_times_digits():
    assert m.speak_time("09:15") == "nine fifteen a.m." and m.speak_time("19:00") == "seven o'clock p.m."
    assert m.speak_time("08:05") == "eight oh five a.m." and m.speak_time("00:30") == "twelve thirty a.m."
    assert m.speak_time("12:00") == "twelve o'clock p.m."
    assert m.speak_digits("44-27") == "four four two seven"
