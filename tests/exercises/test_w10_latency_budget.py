from helpers import key_of, load

m = load(key_of(__file__))

C = dict(endpoint_ms=500, asr_ms=150, ttft_ms=400, tokens_per_s=50, first_chunk_tokens=15, reply_tokens=60,
         tts_ttfb_ms=200, network_ms=50, stream_tts=True, tool=False, tool_call_tokens=30, tool_ms=800)

def test_budget():
    r = m.voice_to_voice_ms(C)
    assert r["total_ms"] == 500 + 150 + 400 + 300 + 200 + 50
    assert [n for n, _ in r["stages"]][0:2] == ["endpoint", "asr"]
    t = m.voice_to_voice_ms(dict(C, tool=True))
    assert t["total_ms"] - r["total_ms"] == 400 + 600 + 800
    assert m.voice_to_voice_ms(dict(C, stream_tts=False))["total_ms"] - r["total_ms"] == 900
