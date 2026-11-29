"""
title: Voice-to-voice latency budget
week: 10
day: 2
level: easy
time: 30
tags: voice, latency
core: yes

Implement `voice_to_voice_ms(cfg) -> dict` for one cascaded turn (all times in ms; tokens/s for throughput):

`cfg` keys: `endpoint_ms, asr_ms, ttft_ms, tokens_per_s, first_chunk_tokens, reply_tokens, tts_ttfb_ms, network_ms,
stream_tts (bool), tool (bool), tool_call_tokens, tool_ms`.

* Without a tool: endpoint + asr + ttft + T + tts_ttfb + network, where T = tokens-to-first-chunk time if
  `stream_tts` (first_chunk_tokens / tokens_per_s · 1000) else the whole reply (reply_tokens / tokens_per_s · 1000).
* With a tool, insert before the final generation: ttft + tool_call_tokens/tokens_per_s·1000 + tool_ms (the first
  LLM call that emits the tool call, then the tool round trip); the final generation then pays its own ttft.
Return `{"total_ms": ..., "stages": [(name, ms), ...]}` with stages in order, names:
`endpoint, asr, llm_to_tool_call, tool, llm_ttft, tokens_to_first_audio, tts, network` (omit the two tool stages
when `tool` is False). `total_ms` is the sum.
"""






def voice_to_voice_ms(cfg):
    tok = 1000 / cfg["tokens_per_s"]
    st = [("endpoint", cfg["endpoint_ms"]), ("asr", cfg["asr_ms"])]
    if cfg.get("tool"):
        st += [("llm_to_tool_call", cfg["ttft_ms"] + cfg["tool_call_tokens"] * tok), ("tool", cfg["tool_ms"])]
    first = cfg["first_chunk_tokens"] if cfg.get("stream_tts") else cfg["reply_tokens"]
    st += [("llm_ttft", cfg["ttft_ms"]), ("tokens_to_first_audio", first * tok), ("tts", cfg["tts_ttfb_ms"]),
           ("network", cfg["network_ms"])]
    return {"total_ms": sum(v for _, v in st), "stages": st}
