from exgen import write


def M(title, week, day, level, time, tags, core="no"):
    return {"title": title, "week": week, "day": day, "level": level, "time": time, "tags": tags, "core": core}

write("w09_taint_guard", M("Cut the lethal trifecta with taint tracking", 9, 2, "medium", 45, "security, prompt-injection, guards", "yes"), """
Implement a policy engine for tool calls. `Policy(untrusted_sources, outbound, needs_approval, allowed_domains)`:
sets of tool names (`untrusted_sources`: tools whose results come from the outside world; `outbound`: tools that send
data out; `needs_approval`: tools that need a human yes) and a set of allowed email/URL domains.

`decide(call, state, approver) -> (allowed: bool, reason: str)` where `call = {"name", "args"}` and `state` is a dict
shared across the run:

1. If `call["name"]` is outbound and `state.get("tainted")` → deny with a reason containing `"untrusted"` —
   **unless** the approver approves it (approver(call) → True), in which case allow with reason `"approved"`.
2. If an outbound call has an `args["to"]` or `args["url"]` whose domain (text after `@`, or the URL host) is not
   in `allowed_domains` (exact match or subdomain) → deny, reason contains `"domain"`. This check applies even if a
   human approved.
3. If the tool needs approval and isn't approved yet → ask the approver; deny with `"declined"` if it says no.
4. Otherwise allow with reason `"ok"`.

`after(call, state)` — mark `state["tainted"] = True` after any untrusted-source tool runs.
""", "from urllib.parse import urlparse", [
("def _domain(v):", """
v = str(v)
if "@" in v and "://" not in v:
    return v.rsplit("@", 1)[1].lower()
return (urlparse(v).hostname or "").lower()"""),
], """
def test_trifecta_is_cut():
    pol = m.Policy({"read_job_post"}, {"send_email"}, {"send_email"}, {"mycompany.com"})
    st = {}
    yes, no = (lambda c: True), (lambda c: False)
    email = {"name": "send_email", "args": {"to": "me@mycompany.com", "body": "hi"}}
    assert m.Policy.decide(pol, email, st, yes) == (True, "approved") or pol.decide(email, st, yes)[0]
    pol.after({"name": "read_job_post", "args": {}}, st)
    assert st["tainted"]
    ok, why = pol.decide(email, st, no)
    assert not ok and "untrusted" in why
    ok, why = pol.decide({"name": "send_email", "args": {"to": "hr@evil.com"}}, st, yes)
    assert not ok and "domain" in why
    ok, why = pol.decide({"name": "search", "args": {}}, st, no)
    assert ok and why == "ok"

def test_approval_declined_before_taint():
    pol = m.Policy(set(), {"send_email"}, {"send_email"}, {"x.com"})
    assert pol.decide({"name": "send_email", "args": {"to": "a@x.com"}}, {}, lambda c: False) == (False, "declined")
    assert pol.decide({"name": "send_email", "args": {"to": "a@sub.x.com"}}, {}, lambda c: True)[0]
""", extra="""
class Policy:
    def __init__(self, untrusted_sources, outbound, needs_approval, allowed_domains):
        self.untrusted, self.outbound = set(untrusted_sources), set(outbound)
        self.needs_approval, self.domains = set(needs_approval), {d.lower() for d in allowed_domains}

    def decide(self, call, state, approver):
        raise NotImplementedError  # TODO: implement

    def after(self, call, state):
        raise NotImplementedError  # TODO: implement
""")

write("w09_retry_idempotent", M("Retries with backoff and idempotency keys", 9, 4, "medium", 45, "reliability, production", "yes"), """
* `backoff_delays(n, base=0.5, cap=8.0, jitter=None)` — the delays before retries 1..n: min(cap, base·2^(i−1)),
  multiplied by `jitter()` if given (a function returning a factor in [0, 1], for "full jitter").
* `call_with_retries(fn, *, retries=3, transient=(TimeoutError, ConnectionError), sleep=lambda s: None, **delay_kw)`
  — call `fn()`; on a transient exception sleep the next delay and retry; re-raise non-transient exceptions
  immediately; after `retries` retries re-raise the last error.
* `IdempotentSender(send)` — wraps a side-effecting `send(payload) -> receipt`; `.send(key, payload)` returns the
  stored receipt for a key already sent (never calls `send` twice for the same key).
""", "", [
("def backoff_delays(n, base=0.5, cap=8.0, jitter=None):", """
out = []
for i in range(1, n + 1):
    d = min(cap, base * 2 ** (i - 1))
    out.append(d * jitter() if jitter else d)
return out"""),
("def call_with_retries(fn, *, retries=3, transient=(TimeoutError, ConnectionError), sleep=lambda s: None, **delay_kw):", """
delays = backoff_delays(retries, **delay_kw)
for attempt in range(retries + 1):
    try:
        return fn()
    except transient:
        if attempt == retries:
            raise
        sleep(delays[attempt])"""),
], """
import pytest

def test_backoff():
    assert m.backoff_delays(5, base=0.5, cap=4.0) == [0.5, 1.0, 2.0, 4.0, 4.0]
    assert m.backoff_delays(2, jitter=lambda: 0.5) == [0.25, 0.5]

def test_retries():
    n = {"c": 0}; slept = []
    def flaky():
        n["c"] += 1
        if n["c"] < 3: raise TimeoutError("slow")
        return "ok"
    assert m.call_with_retries(flaky, sleep=slept.append) == "ok" and slept == [0.5, 1.0]
    with pytest.raises(ValueError):
        m.call_with_retries(lambda: (_ for _ in ()).throw(ValueError("bad")))
    with pytest.raises(TimeoutError):
        m.call_with_retries(lambda: (_ for _ in ()).throw(TimeoutError()), retries=2)

def test_idempotent():
    sent = []
    s = m.IdempotentSender(lambda p: sent.append(p) or f"r{len(sent)}")
    assert s.send("k1", "hello") == "r1" and s.send("k1", "hello again") == "r1" and s.send("k2", "x") == "r2"
    assert sent == ["hello", "x"]
""", extra="""
class IdempotentSender:
    def __init__(self, send):
        raise NotImplementedError  # TODO: implement

    def send(self, key, payload):
        raise NotImplementedError  # TODO: implement
""")

write("w09_fabrication_check", M("Resume fabrication checker", 9, 5, "medium", 45, "career-agent, verification", "yes"), """
Implement `check_bullets(bullets, evidence) -> list[dict]` for the CareerAgent's tailor.

`evidence` maps id → `{"text": str, "verified": bool}`. Each bullet is `{"text": str, "cites": [ids]}`.
For every bullet return `{"text", "ok": bool, "problems": [str]}` with problems for:
* no citations → `"no evidence cited"`;
* a cited id that doesn't exist → `"unknown evidence <id>"`; exists but not verified → `"unverified evidence <id>"`;
* every **number** in the bullet (integers or decimals, with optional `%`, e.g. `41`, `2.5x` → `2.5`, `30%`) must
  appear in the text of at least one cited evidence → `"number <n> not in evidence"`;
* every **capitalised technical term** in the bullet from this list must appear (case-insensitive) in the cited
  evidence: the terms in `TERMS` → `"term <t> not in evidence"`.
""", "import re\n\nTERMS = ['PyTorch', 'TensorFlow', 'C++', 'ONNX', 'Kubernetes', 'AEC', 'Whisper', 'Pipecat', 'LiveKit', 'LangGraph']", [
("def check_bullets(bullets, evidence):", r"""
out = []
for b in bullets:
    probs = []
    cites = b.get("cites") or []
    if not cites:
        probs.append("no evidence cited")
    texts = []
    for c in cites:
        e = evidence.get(c)
        if e is None:
            probs.append(f"unknown evidence {c}")
        elif not e.get("verified"):
            probs.append(f"unverified evidence {c}")
        else:
            texts.append(e["text"])
    blob = " ".join(texts)
    ev_nums = set(re.findall(r"\d+(?:\.\d+)?", blob))
    for n in re.findall(r"\d+(?:\.\d+)?", b["text"]):
        if n not in ev_nums:
            probs.append(f"number {n} not in evidence")
    for t in TERMS:
        if t.lower() in b["text"].lower() and t.lower() not in blob.lower():
            probs.append(f"term {t} not in evidence")
    out.append({"text": b["text"], "ok": not probs, "problems": probs})
return out"""),
], """
EV = {"e1": {"text": "Built Speech Lab: 41 tested exercises in PyTorch and NumPy", "verified": True},
      "e2": {"text": "Car voice assistant simulation with AEC and DNN noise suppression", "verified": True},
      "e3": {"text": "Led a team of 10", "verified": False}}

def test_checks():
    r = m.check_bullets([
        {"text": "Built 41 PyTorch exercises", "cites": ["e1"]},
        {"text": "Shipped AEC to 2 million cars", "cites": ["e2"]},
        {"text": "Deployed on Kubernetes", "cites": ["e1"]},
        {"text": "Led a team", "cites": ["e3"]},
        {"text": "Great communicator", "cites": []},
        {"text": "Did X", "cites": ["zz"]}], EV)
    assert r[0]["ok"]
    assert "number 2 not in evidence" in r[1]["problems"]
    assert "term Kubernetes not in evidence" in r[2]["problems"]
    assert "unverified evidence e3" in r[3]["problems"]
    assert r[4]["problems"] == ["no evidence cited"] and "unknown evidence zz" in r[5]["problems"]
""")

write("w10_latency_budget", M("Voice-to-voice latency budget", 10, 2, "easy", 30, "voice, latency", "yes"), """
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
""", "", [
("def voice_to_voice_ms(cfg):", """
tok = 1000 / cfg["tokens_per_s"]
st = [("endpoint", cfg["endpoint_ms"]), ("asr", cfg["asr_ms"])]
if cfg.get("tool"):
    st += [("llm_to_tool_call", cfg["ttft_ms"] + cfg["tool_call_tokens"] * tok), ("tool", cfg["tool_ms"])]
first = cfg["first_chunk_tokens"] if cfg.get("stream_tts") else cfg["reply_tokens"]
st += [("llm_ttft", cfg["ttft_ms"]), ("tokens_to_first_audio", first * tok), ("tts", cfg["tts_ttfb_ms"]),
       ("network", cfg["network_ms"])]
return {"total_ms": sum(v for _, v in st), "stages": st}"""),
], """
C = dict(endpoint_ms=500, asr_ms=150, ttft_ms=400, tokens_per_s=50, first_chunk_tokens=15, reply_tokens=60,
         tts_ttfb_ms=200, network_ms=50, stream_tts=True, tool=False, tool_call_tokens=30, tool_ms=800)

def test_budget():
    r = m.voice_to_voice_ms(C)
    assert r["total_ms"] == 500 + 150 + 400 + 300 + 200 + 50
    assert [n for n, _ in r["stages"]][0:2] == ["endpoint", "asr"]
    t = m.voice_to_voice_ms(dict(C, tool=True))
    assert t["total_ms"] - r["total_ms"] == 400 + 600 + 800
    assert m.voice_to_voice_ms(dict(C, stream_tts=False))["total_ms"] - r["total_ms"] == 900
""")

write("w10_sentence_chunker", M("Sentence chunker for streaming TTS", 10, 3, "medium", 40, "voice, streaming, tts", "yes"), """
Implement `Chunker(min_chars=12)` with `.feed(token) -> list[str]` and `.flush() -> list[str]` that turns a token
stream into speakable chunks:

* Emit a chunk when the buffer contains a sentence end (`.`, `!` or `?`) **followed by whitespace**, and the chunk
  would be at least `min_chars` long (otherwise keep accumulating — "Sure." alone is too short).
* Never split decimals like `3.5` or abbreviations followed by a digit (`No. 4`): the "followed by whitespace"
  rule handles `3.5`; for abbreviations, don't split on `No.`, `Dr.`, `Mr.`, `Ms.`, `e.g.`, `i.e.` .
* Chunks are stripped; `flush()` returns any remaining text (stripped, if non-empty).
""", "import re\n\nABBREV = ('no.', 'dr.', 'mr.', 'ms.', 'e.g.', 'i.e.')", [], """
def run(tokens, **kw):
    c = m.Chunker(**kw); out = []
    for t in tokens: out += c.feed(t)
    return out + c.flush()

def test_chunks():
    assert run(["Sure. ", "Your table ", "is booked. ", "See you then"]) == ["Sure. Your table is booked.", "See you then"]
    assert run(["It costs 3.5 euros. ", "Room No. 4 is free. ", "ok"]) == ["It costs 3.5 euros.", "Room No. 4 is free.", "ok"]
    assert run(["Dr. Patel will call you back today! ", "Bye"]) == ["Dr. Patel will call you back today!", "Bye"]
""", extra="""
class Chunker:
    def __init__(self, min_chars=12):
        raise NotImplementedError  # TODO: implement

    def feed(self, token):
        raise NotImplementedError  # TODO: implement

    def flush(self):
        raise NotImplementedError  # TODO: implement
""")

write("w10_endpointer", M("VAD endpointer with hysteresis and hangover", 10, 4, "medium", 45, "voice, vad, turn-taking", "yes"), """
Implement `segments(probs, frame_ms=20, on=0.6, off=0.4, silence_ms=500, min_speech_ms=100)` returning a list of
`(start_ms, end_ms)` speech turns from per-frame VAD probabilities:

* Start a turn at the first frame with p ≥ `on`.
* Inside a turn, frames with p ≥ `off` count as voiced (hysteresis: off < on).
* Close the turn when the time since the last voiced frame reaches `silence_ms`; the turn ends at the end of the
  last voiced frame (`last_voiced_start + frame_ms`).
* Drop turns shorter than `min_speech_ms`. Close an open turn at the end of the input the same way.
Also `cutoff_rate(pauses_ms, silence_ms)` — the fraction of within-utterance pauses (list of pause lengths) that
would wrongly end the turn (pause ≥ silence_ms).
""", "", [
("def segments(probs, frame_ms=20, on=0.6, off=0.4, silence_ms=500, min_speech_ms=100):", """
out, active, start, last = [], False, 0.0, 0.0
for i, p in enumerate(probs):
    t = i * frame_ms
    if not active:
        if p >= on:
            active, start, last = True, t, t
    else:
        if p >= off:
            last = t
        elif t - last >= silence_ms:
            if last + frame_ms - start >= min_speech_ms:
                out.append((start, last + frame_ms))
            active = False
if active and last + frame_ms - start >= min_speech_ms:
    out.append((start, last + frame_ms))
return out"""),
("def cutoff_rate(pauses_ms, silence_ms):", "return sum(p >= silence_ms for p in pauses_ms) / len(pauses_ms) if pauses_ms else 0.0"),
], """
def test_segments():
    probs = [0.9] * 10 + [0.5] * 5 + [0.1] * 30 + [0.7] * 2 + [0.0] * 40 + [0.95] * 20
    s = m.segments(probs, silence_ms=300)
    assert s[0] == (0, 300)                  # 0.5 frames kept by hysteresis
    assert len(s) == 2 and s[1][0] == 87 * 20  # the 2-frame blip (40 ms) is dropped
    assert m.cutoff_rate([200, 400, 700, 900], 500) == 0.5
""")

write("w10_barge_in_truncate", M("Repair the history after barge-in", 10, 5, "medium", 35, "voice, barge-in, memory"), """
When the user interrupts, keep only what was heard. Implement:

* `spoken_prefix(words, word_end_ms, played_ms)` — given the reply's words and each word's end time in ms (from TTS
  word timestamps), return the words fully played before `played_ms`, joined by spaces.
* `repair(history, played_ms, word_end_ms)` — `history[-1]` is the assistant message (content: list with one text
  block) that was interrupted; return a **new** history whose last message text is the spoken prefix plus `" —"`
  (or `"(interrupted)"` if nothing was played). Don't mutate the input.
""", "import copy", [
("def spoken_prefix(words, word_end_ms, played_ms):", "return ' '.join(w for w, t in zip(words, word_end_ms) if t <= played_ms)"),
("def repair(history, played_ms, word_end_ms):", """
h = copy.deepcopy(history)
words = h[-1]["content"][0]["text"].split()
pre = spoken_prefix(words, word_end_ms, played_ms)
h[-1]["content"] = [{"type": "text", "text": (pre + " —") if pre else "(interrupted)"}]
return h"""),
], """
def test_repair():
    H = [{"role": "user", "content": "when?"}, {"role": "assistant", "content": [{"type": "text", "text": "Your flight leaves at nine"}]}]
    ends = [200, 500, 800, 1000, 1150]
    out = m.repair(H, 820, ends)
    assert out[-1]["content"][0]["text"] == "Your flight leaves —"
    assert H[-1]["content"][0]["text"] == "Your flight leaves at nine"
    assert m.repair(H, 100, ends)[-1]["content"][0]["text"] == "(interrupted)"
""")

write("w11_spoken_numbers", M("Normalise numbers and times for TTS", 11, 2, "medium", 40, "voice, tts, dialogue"), """
Implement `speak_number(n: int) -> str` for 0 ≤ n < 1,000,000 in British-style English ("four hundred and twenty",
"one thousand and five", "twenty-one", "nine hundred and ninety-nine thousand nine hundred and ninety-nine"),
`speak_time("09:15") -> "nine fifteen a.m."` (24-hour input; `:00` → "o'clock" e.g. "seven o'clock p.m.";
`:05` → "oh five"; 12:00 → "twelve o'clock p.m."; 00:30 → "twelve thirty a.m."), and
`speak_digits("4427") -> "four four two seven"` for codes and phone numbers.
""", "", [
("def _units(n):", """
ones = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
tens = "_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()
if n < 20:
    return ones[n]
t, o = divmod(n, 10)
return tens[t] + ("-" + ones[o] if o else "")"""),
("def _below_thousand(n):", """
h, r = divmod(n, 100)
if h and r:
    return _units(h) + " hundred and " + _units(r)
if h:
    return _units(h) + " hundred"
return _units(r)"""),
("def speak_number(n):", """
if n < 1000:
    return _below_thousand(n)
th, r = divmod(n, 1000)
head = _below_thousand(th) + " thousand"
if r == 0:
    return head
return head + (" and " if r < 100 else " ") + _below_thousand(r)"""),
("def speak_time(hhmm):", """
h, mnt = (int(x) for x in hhmm.split(":"))
suffix = "a.m." if h < 12 else "p.m."
h12 = h % 12 or 12
if mnt == 0:
    return f"{_units(h12)} o'clock {suffix}"
mm = f"oh {_units(mnt)}" if mnt < 10 else _units(mnt)
return f"{_units(h12)} {mm} {suffix}" """),
("def speak_digits(s):", "return ' '.join(_units(int(c)) for c in s if c.isdigit())"),
], """
def test_numbers():
    assert m.speak_number(420) == "four hundred and twenty" and m.speak_number(21) == "twenty-one"
    assert m.speak_number(1005) == "one thousand and five" and m.speak_number(0) == "zero"
    assert m.speak_number(999999) == "nine hundred and ninety-nine thousand nine hundred and ninety-nine"

def test_times_digits():
    assert m.speak_time("09:15") == "nine fifteen a.m." and m.speak_time("19:00") == "seven o'clock p.m."
    assert m.speak_time("08:05") == "eight oh five a.m." and m.speak_time("00:30") == "twelve thirty a.m."
    assert m.speak_time("12:00") == "twelve o'clock p.m."
    assert m.speak_digits("44-27") == "four four two seven"
""")

write("w11_entity_resolver", M("Resolve ASR-garbled entities against a catalogue", 11, 2, "medium", 45, "voice, asr, tools", "yes"), """
ASR mangles names: "doctor pa tell" for "Dr. Patel". Implement:

* `norm(s)` — lower-case, drop punctuation, drop spaces (so "Pa tell" → "patell").
* `levenshtein(a, b)` — edit distance (insert/delete/substitute cost 1), iterative DP.
* `resolve(spoken, catalogue, max_ratio=0.34, margin=0.15)` — compare `norm(spoken)` with `norm` of each catalogue
  entry using ratio = distance / max(len(a), len(b)). Return `{"match": entry or None, "ratio": best ratio,
  "ask": bool}`: no match (`None`, ask=True) if best ratio > max_ratio; ask=True also when the second-best ratio is
  within `margin` of the best (ambiguous → confirm with the user); otherwise ask=False.
""", "import re", [
("def norm(s):", "return re.sub(r'[^a-z0-9]', '', s.lower())"),
("def levenshtein(a, b):", """
prev = list(range(len(b) + 1))
for i, ca in enumerate(a, 1):
    cur = [i]
    for j, cb in enumerate(b, 1):
        cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
    prev = cur
return prev[-1]"""),
("def resolve(spoken, catalogue, max_ratio=0.34, margin=0.15):", """
s = norm(spoken)
scored = sorted(((levenshtein(s, norm(c)) / max(len(s), len(norm(c)), 1), c) for c in catalogue), key=lambda x: x[0])
best_r, best = scored[0]
if best_r > max_ratio:
    return {"match": None, "ratio": best_r, "ask": True}
ambiguous = len(scored) > 1 and scored[1][0] - best_r < margin
return {"match": best, "ratio": best_r, "ask": ambiguous}"""),
], """
CAT = ["Dr. Patel", "Dr. Pathak", "Dr. Mehta", "Dr. Iyer"]

def test_resolve():
    assert m.levenshtein("kitten", "sitting") == 3 and m.norm("Dr. Pa tell") == "drpatell"
    r = m.resolve("doctor patel", ["Dr. Patel", "Dr. Iyer"])
    assert r["match"] is None or r["match"] == "Dr. Patel"
    r = m.resolve("dr pa tell", CAT)
    assert r["match"] == "Dr. Patel"
    assert m.resolve("dr pathal", CAT)["ask"] is True
    assert m.resolve("professor smith", CAT)["match"] is None
""")

write("w11_filler_policy", M("When to speak a filler", 11, 1, "easy", 25, "voice, tools, latency"), """
Implement `plan_turn(tools_called, expected_ms, threshold_ms=700, side_effect=frozenset())`:
`tools_called` is the list of tool names the model wants to call this turn and `expected_ms` maps tool → typical
latency (unknown tools assume 1500 ms). Calls run in parallel, so the wait is the **max** of their latencies.

Return `{"filler": bool, "wait_ms": int, "confirm": [tools needing spoken confirmation]}` where a filler is used if
`wait_ms ≥ threshold_ms`, and tools in `side_effect` must be confirmed first (listed in call order).
Also `pick_filler(turn_index, options)` — rotate through `options` deterministically so the agent doesn't repeat the
same phrase twice in a row (`options[turn_index % len(options)]`).
""", "", [
("def plan_turn(tools_called, expected_ms, threshold_ms=700, side_effect=frozenset()):", """
wait = max((expected_ms.get(t, 1500) for t in tools_called), default=0)
return {"filler": bool(tools_called) and wait >= threshold_ms, "wait_ms": int(wait),
        "confirm": [t for t in tools_called if t in side_effect]}"""),
("def pick_filler(turn_index, options):", "return options[turn_index % len(options)]"),
], """
def test_plan():
    lat = {"calendar": 300, "flights": 1800}
    assert m.plan_turn(["calendar"], lat) == {"filler": False, "wait_ms": 300, "confirm": []}
    p = m.plan_turn(["calendar", "flights", "book"], lat, side_effect={"book"})
    assert p["filler"] and p["wait_ms"] == 1800 and p["confirm"] == ["book"]
    assert m.plan_turn([], lat)["filler"] is False
    opts = ["Let me check.", "One moment.", "Looking that up."]
    assert m.pick_filler(4, opts) == "One moment." and m.pick_filler(5, opts) != m.pick_filler(4, opts)
""")

write("w12_latency_percentiles", M("Latency percentiles from turn logs", 12, 1, "easy", 30, "voice, evaluation, latency"), """
Each logged turn is a dict of timestamps in ms: `speech_end, first_audio` (and optionally `asr_done, llm_first_token`).

* `percentile(xs, p)` — linear-interpolation percentile (same as NumPy's default) without NumPy.
* `v2v(turns)` — list of voice-to-voice latencies (`first_audio − speech_end`) for turns that have both keys.
* `report(turns)` — `{"n", "p50", "p95", "max", "over_budget": fraction above 1500 ms}` of `v2v`.
""", "import math", [
("def percentile(xs, p):", """
s = sorted(xs)
if not s:
    return float("nan")
k = (len(s) - 1) * p / 100
lo, hi = math.floor(k), math.ceil(k)
return s[lo] + (s[hi] - s[lo]) * (k - lo)"""),
("def v2v(turns):", "return [t['first_audio'] - t['speech_end'] for t in turns if 'first_audio' in t and 'speech_end' in t]"),
("def report(turns):", """
x = v2v(turns)
return {"n": len(x), "p50": percentile(x, 50), "p95": percentile(x, 95), "max": max(x) if x else float("nan"),
        "over_budget": sum(v > 1500 for v in x) / len(x) if x else 0.0}"""),
], """
import numpy as np

def test_report():
    xs = [800, 950, 1000, 1200, 3100, 900, 1600]
    assert abs(m.percentile(xs, 95) - np.percentile(xs, 95)) < 1e-9
    turns = [{"speech_end": 0, "first_audio": v} for v in xs] + [{"speech_end": 5}]
    r = m.report(turns)
    assert r["n"] == 7 and r["max"] == 3100 and abs(r["over_budget"] - 2 / 7) < 1e-12
""")

write("w12_asr_noise", M("Simulate ASR errors for text-level voice evals", 12, 2, "medium", 40, "voice, evaluation, simulation"), """
Text-level simulation is how you run hundreds of voice-eval trials cheaply. Implement
`corrupt(text, wer, rng, confusions=None)` that returns `text` with word errors at roughly rate `wer`:
for each word, with probability `wer` apply one error chosen uniformly from substitution / deletion / insertion
(substitution uses `confusions[word]` if present — a list of plausible mishearings — else a near-miss made by
dropping the word's last character; insertion adds "uh" before the word). Use `rng.random()` and `rng.choice()`
(a `random.Random`). Also `wer_of(ref, hyp)` — word error rate = word-level edit distance / len(ref words).
""", "import random", [
("def corrupt(text, wer, rng, confusions=None):", """
confusions = confusions or {}
out = []
for w in text.split():
    if rng.random() < wer:
        kind = rng.choice(["sub", "del", "ins"])
        if kind == "sub":
            out.append(rng.choice(confusions[w.lower()]) if w.lower() in confusions else (w[:-1] or w))
        elif kind == "ins":
            out += ["uh", w]
    else:
        out.append(w)
return " ".join(out)"""),
("def wer_of(ref, hyp):", """
r, h = ref.split(), hyp.split()
prev = list(range(len(h) + 1))
for i, a in enumerate(r, 1):
    cur = [i]
    for j, b in enumerate(h, 1):
        cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (a != b)))
    prev = cur
return prev[-1] / max(1, len(r))"""),
], """
import random

def test_corrupt():
    t = "book a table for four at seven tonight please"
    assert m.corrupt(t, 0.0, random.Random(0)) == t
    rates = [m.wer_of(t, m.corrupt(t, 0.3, random.Random(s))) for s in range(200)]
    assert 0.15 < sum(rates) / len(rates) < 0.45
    c = m.corrupt("patel", 1.0, random.Random(1), {"patel": ["pa tell"]})
    assert c in {"pa tell", "", "uh patel"}
    assert m.wer_of("a b c", "a x c") == 1 / 3
""")
print("W9-W12 written")
