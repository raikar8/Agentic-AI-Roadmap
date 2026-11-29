from helpers import key_of, load

m = load(key_of(__file__))

def run(tokens, **kw):
    c = m.Chunker(**kw); out = []
    for t in tokens: out += c.feed(t)
    return out + c.flush()

def test_chunks():
    assert run(["Sure. ", "Your table ", "is booked. ", "See you then"]) == ["Sure. Your table is booked.", "See you then"]
    assert run(["It costs 3.5 euros. ", "Room No. 4 is free. ", "ok"]) == ["It costs 3.5 euros.", "Room No. 4 is free.", "ok"]
    assert run(["Dr. Patel will call you back today! ", "Bye"]) == ["Dr. Patel will call you back today!", "Bye"]
