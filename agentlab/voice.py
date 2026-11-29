"""Voice-agent runtime concepts, from scratch and deterministic, so you can study them without audio hardware.

A cascaded voice agent turn:

    user speaks ──► VAD/endpointer decides "turn ended" ──► ASR final ──► LLM (may call tools) ──► TTS ──► audio out
                    (silence timeout or a turn model)                    first token → first sentence → first audio

What matters for the user is *voice-to-voice latency*: from the end of their speech to the first audio of the reply.
This module gives you:

* ``LatencyModel`` + ``simulate_turn``: a millisecond timeline of one turn, including tool calls, a spoken filler
  while a slow tool runs, sentence-level streaming TTS, and speculative tool calls on a partial transcript;
* ``endpoint``: hysteresis + hangover endpointing on VAD frames (silence timeout trade-off);
* ``SentenceChunker``: turn a token stream into speakable chunks as soon as a sentence (or clause) is complete;
* ``truncate_spoken``: on barge-in, keep in the history only what the user actually heard;
* ``VoiceAgent``: wraps an ``Agent`` with those pieces so the same agent works for text and voice.

Real deployments put these behind a framework (Pipecat, LiveKit Agents) and real models (streaming ASR, an LLM,
streaming TTS); the concepts and the numbers you reason about are the same.
"""
from __future__ import annotations

import re
from collections.abc import Iterable, Iterator
from dataclasses import dataclass, field

from .agent import Agent


@dataclass
class LatencyModel:
    """Typical component latencies in milliseconds (edit to match your stack; measure, don't guess)."""
    endpoint_silence_ms: float = 500     # silence the endpointer waits before declaring end of turn
    asr_final_ms: float = 150            # streaming ASR: time from end-of-turn to final transcript
    llm_ttft_ms: float = 450             # time to first token (includes network + prompt processing)
    llm_tokens_per_s: float = 60
    tool_ms: float = 900                 # one tool round trip (API call)
    tool_call_tokens: int = 40           # tokens the model writes to emit the tool call
    tts_ttfb_ms: float = 200             # TTS time to first audio byte for a chunk
    network_ms: float = 60               # transport (WebRTC / telephony) one way, to the user
    first_sentence_tokens: int = 18      # tokens until the first speakable chunk


@dataclass
class TurnOptions:
    uses_tool: bool = True
    filler: bool = False                 # speak "Let me check that." while the tool runs
    stream_tts: bool = True              # start TTS on the first sentence instead of the whole reply
    speculative_tool: bool = False       # start the tool on a confident partial transcript, during the silence wait
    reply_tokens: int = 60


@dataclass
class Event:
    t_ms: float
    what: str
    lane: str          # user | vad | asr | llm | tool | tts | audio


def simulate_turn(lm: LatencyModel, opt: TurnOptions, user_speech_ms: float = 1800) -> dict:
    """Return {'events': [...], 'voice_to_voice_ms', 'first_audio_ms', 'silent_gap_ms'} for one turn.
    t = 0 is the start of the user's speech."""
    ev: list[Event] = [Event(0, "user starts speaking", "user"), Event(user_speech_ms, "user stops speaking", "user")]
    t_end = user_speech_ms + lm.endpoint_silence_ms
    ev.append(Event(t_end, f"endpoint (after {lm.endpoint_silence_ms:.0f} ms silence)", "vad"))
    t_asr = t_end + lm.asr_final_ms
    ev.append(Event(t_asr, "final transcript", "asr"))
    tok_ms = 1000 / lm.llm_tokens_per_s
    t = t_asr
    filler_audio = None
    if opt.uses_tool:
        if opt.speculative_tool:
            # a partial transcript is usually available ~asr latency after speech stops; the LLM call that emits
            # the tool call overlaps the endpointer's silence wait
            t_start_llm = user_speech_ms + lm.asr_final_ms
            ev.append(Event(t_start_llm, "LLM starts on partial transcript (speculative)", "llm"))
            t_call = t_start_llm + lm.llm_ttft_ms + lm.tool_call_tokens * tok_ms
        else:
            ev.append(Event(t, "LLM request (with tools)", "llm"))
            t_call = t + lm.llm_ttft_ms + lm.tool_call_tokens * tok_ms
        ev.append(Event(t_call, "tool_use emitted", "llm"))
        t_tool_done = t_call + lm.tool_ms
        ev.append(Event(t_call, "tool running", "tool"))
        ev.append(Event(t_tool_done, "tool result", "tool"))
        if opt.filler:
            f_start = max(t_asr, t_call) if not opt.speculative_tool else t_asr
            filler_audio = f_start + lm.tts_ttfb_ms + lm.network_ms
            ev.append(Event(filler_audio, "filler audio: 'Let me check that.'", "audio"))
        t = max(t_tool_done, t_asr)
        ev.append(Event(t, "LLM request (with tool result)", "llm"))
    else:
        ev.append(Event(t, "LLM request", "llm"))
    t_first_tok = t + lm.llm_ttft_ms
    ev.append(Event(t_first_tok, "first token", "llm"))
    if opt.stream_tts:
        t_chunk = t_first_tok + lm.first_sentence_tokens * tok_ms
        ev.append(Event(t_chunk, "first sentence ready → TTS", "tts"))
    else:
        t_chunk = t_first_tok + opt.reply_tokens * tok_ms
        ev.append(Event(t_chunk, "whole reply ready → TTS", "tts"))
    t_audio = t_chunk + lm.tts_ttfb_ms + lm.network_ms
    ev.append(Event(t_audio, "first reply audio reaches user", "audio"))
    first_audio = min(t_audio, filler_audio) if filler_audio else t_audio
    ev.sort(key=lambda e: e.t_ms)
    return {"events": ev, "voice_to_voice_ms": t_audio - user_speech_ms,
            "first_audio_ms": first_audio - user_speech_ms,
            "silent_gap_ms": first_audio - user_speech_ms}


def latency_budget(lm: LatencyModel, opt: TurnOptions) -> list[tuple[str, float]]:
    """Contribution of each stage to voice-to-voice latency (for a waterfall chart)."""
    tok_ms = 1000 / lm.llm_tokens_per_s
    rows = [("endpoint silence", lm.endpoint_silence_ms), ("ASR final", lm.asr_final_ms)]
    if opt.uses_tool:
        rows += [("LLM → tool call", lm.llm_ttft_ms + lm.tool_call_tokens * tok_ms), ("tool", lm.tool_ms)]
    first = lm.first_sentence_tokens if opt.stream_tts else opt.reply_tokens
    rows += [("LLM first token", lm.llm_ttft_ms), ("tokens to first chunk", first * tok_ms),
             ("TTS first byte", lm.tts_ttfb_ms), ("network", lm.network_ms)]
    return rows


# ---------------------------------------------------------------- endpointing
def endpoint(vad: Iterable[float], frame_ms: float = 20, on: float = 0.6, off: float = 0.4,
             min_speech_ms: float = 100, silence_ms: float = 500) -> list[tuple[float, float]]:
    """Speech segments [(start_ms, end_ms)] from per-frame VAD probabilities with hysteresis (on/off thresholds),
    a minimum speech length, and a silence timeout (hangover) before a segment is closed."""
    segs, in_speech, start, last_voiced = [], False, 0.0, 0.0
    t = 0.0
    for p in vad:
        if not in_speech and p >= on:
            in_speech, start, last_voiced = True, t, t
        elif in_speech:
            if p >= off:
                last_voiced = t
            elif t - last_voiced >= silence_ms:
                if last_voiced + frame_ms - start >= min_speech_ms:
                    segs.append((start, last_voiced + frame_ms))
                in_speech = False
        t += frame_ms
    if in_speech and last_voiced + frame_ms - start >= min_speech_ms:
        segs.append((start, last_voiced + frame_ms))
    return segs


# ---------------------------------------------------------------- streaming text → speech chunks
class SentenceChunker:
    """Feed tokens; get speakable chunks. Emits at sentence ends, or at a clause break once `max_chars` is
    exceeded, so the first audio starts early without chopping words."""
    _END = re.compile(r"([.!?])(\s+|$)")

    def __init__(self, min_chars: int = 12, max_chars: int = 120):
        self.buf, self.min_chars, self.max_chars = "", min_chars, max_chars

    def feed(self, token: str) -> list[str]:
        self.buf += token
        out = []
        while True:
            m = next((mm for mm in self._END.finditer(self.buf) if mm.end() >= self.min_chars and mm.group(2)), None)
            if m:
                out.append(self.buf[:m.end()].strip())
                self.buf = self.buf[m.end():]
                continue
            if len(self.buf) > self.max_chars:
                cut = max(self.buf.rfind(", ", 0, self.max_chars), self.buf.rfind("; ", 0, self.max_chars))
                if cut > self.min_chars:
                    out.append(self.buf[:cut + 1].strip())
                    self.buf = self.buf[cut + 2:]
                    continue
            break
        return [c for c in out if c]

    def flush(self) -> list[str]:
        rest, self.buf = self.buf.strip(), ""
        return [rest] if rest else []


def stream_chunks(tokens: Iterable[str], **kw) -> Iterator[str]:
    ch = SentenceChunker(**kw)
    for tok in tokens:
        yield from ch.feed(tok)
    yield from ch.flush()


# ---------------------------------------------------------------- barge-in
def truncate_spoken(text: str, played_ms: float, words_per_minute: float = 165) -> str:
    """When the user interrupts, the assistant's message in the history must be cut to what was actually played,
    otherwise the agent 'remembers' saying things the user never heard. Word-level estimate from speaking rate
    (a real system uses the TTS's word timestamps)."""
    words = text.split()
    n = int(played_ms / 60000 * words_per_minute)
    if n >= len(words):
        return text
    return " ".join(words[:n]) + " —" if n else ""


@dataclass
class VoiceTurn:
    transcript: str
    reply: str
    chunks: list[str]
    interrupted: bool = False
    spoken: str = ""


@dataclass
class VoiceAgent:
    """The same Agent, given voice-specific behaviour: a voice-style system prompt, chunked output for TTS, and
    history repair on barge-in. ASR and TTS are injected (text in/out here, so it runs anywhere)."""
    agent: Agent
    history: list[dict] = field(default_factory=list)

    VOICE_RULES = ("You are speaking out loud. Reply in one to three short sentences, no lists, no markdown, "
                   "no URLs. Say numbers the way a person would. If you need to look something up, say so first.")

    def __post_init__(self):
        if self.VOICE_RULES not in self.agent.system:
            self.agent.system = (self.agent.system + "\n\n" + self.VOICE_RULES).strip()

    def turn(self, transcript: str, barge_in_after_ms: float | None = None) -> VoiceTurn:
        self.history.append({"role": "user", "content": transcript})
        res = self.agent.run(list(self.history))
        chunks = list(stream_chunks(w + " " for w in res.text.split()))
        spoken, interrupted = res.text, False
        if barge_in_after_ms is not None:
            spoken = truncate_spoken(res.text, barge_in_after_ms)
            interrupted = spoken != res.text
        # keep tool calls/results from this run, but store the assistant's final words as actually spoken
        new = res.messages[len(self.history):]
        if new and new[-1]["role"] == "assistant":
            new = new[:-1] + [{"role": "assistant", "content": [{"type": "text", "text": spoken or "(interrupted)"}]}]
        self.history.extend(new)
        return VoiceTurn(transcript, res.text, chunks, interrupted, spoken)
