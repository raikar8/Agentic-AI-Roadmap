"""Optional: put the Coach's brain inside a real-time audio pipeline.

This is a sketch, not a pinned integration — Pipecat and LiveKit Agents change quickly. Follow the current
quickstart (https://docs.pipecat.ai, https://docs.livekit.io/agents/) on Windows; if a native dependency gives
trouble, run the pipeline under WSL 2. The shape is always the same:

    mic → VAD/turn detector → streaming ASR → [ Coach.turn(text) ] → sentence chunker → streaming TTS → speaker
                                   ↑ barge-in: when VAD fires while TTS plays, stop TTS, call
                                     Coach.turn(new_text, barge_in_after_ms=played_ms) so history holds what was heard.

Measure (week 12): voice-to-voice latency p50/p95 per stage, false barge-ins per minute, endpointing cut-offs.
"""
