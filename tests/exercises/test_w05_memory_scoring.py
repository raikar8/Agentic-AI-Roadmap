from helpers import key_of, load

m = load(key_of(__file__))

def test_retrieve():
    mem = [{"text": "likes PyTorch", "t_last_access": 0, "importance": 8, "vec": [1, 0]},
           {"text": "cafeteria hours", "t_last_access": 90, "importance": 2, "vec": [0, 1]},
           {"text": "uses JAX sometimes", "t_last_access": 10, "importance": 5, "vec": [0.9, 0.1]}]
    assert m.retrieve(mem, [1, 0], 100, 1, w=(0, 1, 1)) == ["likes PyTorch"]
    assert mem[0]["t_last_access"] == 100
    assert m.retrieve(mem, [0, 1], 100, 1, w=(1, 0, 0))[0] in {"likes PyTorch", "cafeteria hours"}
    assert m.minmax([2, 2]) == [1.0, 1.0] and abs(m.relevance(mem[0], [-1, 0])) < 1e-12
