from helpers import key_of, load

m = load(key_of(__file__))

def test_against_reference():
    from agentlab.retrieval import BM25, tokenize
    docs = ["speech enhancement with complex masks", "echo cancellation adaptive filter", "speech recognition with transformers speech"]
    toks = [tokenize(d) for d in docs]
    ref = BM25(docs).scores("speech masks")
    got = m.bm25_scores(["speech", "masks", "speech"], toks)
    assert all(abs(a - b) < 1e-9 for a, b in zip(got, ref))
    assert got[1] == 0.0 and got[0] > got[2]
