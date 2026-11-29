from exgen import write


def M(title, week, day, level, time, tags, core="no"):
    return {"title": title, "week": week, "day": day, "level": level, "time": time, "tags": tags, "core": core}

# ---------------------------------------------------------------- W1
write("w01_loop_cost", M("Cost of an agent loop (why it grows quadratically)", 1, 2, "easy", 25, "cost, tokens, basics", "yes"), """
An agent re-sends its whole history on every call. Implement, without agentlab:

* `loop_input_tokens(steps, prefix, per_step)` — list with the **input** tokens of each call when the first call
  sends `prefix` tokens and every step adds `per_step` tokens (the model's output plus the tool result) to the history.
* `total_cost(steps, prefix, per_step, out_per_step, price_in, price_out)` — total USD for the loop. Prices are
  per **million** tokens; each call outputs `out_per_step` tokens.
* `cached_total_cost(..., cache_read_frac)` — same, but every call after the first reads the previous call's whole
  input from cache at `cache_read_frac × price_in` and pays full price only for the new tokens.
""", "", [
("def loop_input_tokens(steps, prefix, per_step):", "return [prefix + i * per_step for i in range(steps)]"),
("def total_cost(steps, prefix, per_step, out_per_step, price_in, price_out):", """
ins = loop_input_tokens(steps, prefix, per_step)
return (sum(ins) * price_in + steps * out_per_step * price_out) / 1e6"""),
("def cached_total_cost(steps, prefix, per_step, out_per_step, price_in, price_out, cache_read_frac):", """
ins = loop_input_tokens(steps, prefix, per_step)
usd = ins[0] * price_in
for prev, cur in zip(ins, ins[1:]):
    usd += prev * price_in * cache_read_frac + (cur - prev) * price_in
return (usd + steps * out_per_step * price_out) / 1e6"""),
], """
def test_growth_and_cost():
    assert m.loop_input_tokens(3, 1000, 500) == [1000, 1500, 2000]
    assert abs(m.total_cost(3, 1000, 500, 100, 2.0, 10.0) - (4500 * 2 + 300 * 10) / 1e6) < 1e-12

def test_caching_is_cheaper_and_equal_without_discount():
    a = m.total_cost(20, 8000, 1500, 300, 2.0, 10.0)
    b = m.cached_total_cost(20, 8000, 1500, 300, 2.0, 10.0, 0.05)
    assert b < 0.5 * a
    assert abs(m.cached_total_cost(20, 8000, 1500, 300, 2.0, 10.0, 1.0) - a) < 1e-12
""")

write("w01_message_validator", M("Validate a Messages API history", 1, 3, "medium", 40, "messages-api, tool-use, basics", "yes"), """
Most agent bugs at this level are malformed histories. Implement `validate_history(messages) -> list[str]` returning
human-readable problems (empty list = valid). Rules:

1. Non-empty list; the first message has role `user`.
2. Roles alternate `user` / `assistant` (no two equal roles in a row).
3. Content is a string or a list of blocks (dicts with a `type`).
4. Every `tool_use` block in an assistant message must be answered by a `tool_result` with the same `tool_use_id`
   in the **next** message, which must be a user message.
5. A `tool_result` must answer a `tool_use` from the immediately preceding assistant message.

Each problem string must contain the message index, e.g. `"message 3: tool_use toolu_1 has no tool_result"`.
""", "", [
("def validate_history(messages):", """
errs = []
if not messages:
    return ["history is empty"]
if messages[0].get("role") != "user":
    errs.append("message 0: first message must be from the user")
for i, m in enumerate(messages):
    if i and m.get("role") == messages[i - 1].get("role"):
        errs.append(f"message {i}: two '{m.get('role')}' messages in a row")
    c = m.get("content")
    if not isinstance(c, (str, list)) or (isinstance(c, list) and not all(isinstance(b, dict) and "type" in b for b in c)):
        errs.append(f"message {i}: content must be a string or a list of typed blocks")
def blocks(m, t):
    c = m.get("content")
    return [b for b in c if isinstance(b, dict) and b.get("type") == t] if isinstance(c, list) else []
for i, m in enumerate(messages):
    if m.get("role") == "assistant":
        ids = [b.get("id") for b in blocks(m, "tool_use")]
        nxt = messages[i + 1] if i + 1 < len(messages) else None
        got = {b.get("tool_use_id") for b in blocks(nxt, "tool_result")} if nxt and nxt.get("role") == "user" else set()
        for tid in ids:
            if tid not in got:
                errs.append(f"message {i}: tool_use {tid} has no tool_result in the next message")
    if m.get("role") == "user":
        prev = messages[i - 1] if i else None
        ids = {b.get("id") for b in blocks(prev, "tool_use")} if prev and prev.get("role") == "assistant" else set()
        for b in blocks(m, "tool_result"):
            if b.get("tool_use_id") not in ids:
                errs.append(f"message {i}: tool_result {b.get('tool_use_id')} answers no tool_use in message {i - 1}")
return errs"""),
], """
TU = {"type": "tool_use", "id": "t1", "name": "x", "input": {}}
TR = {"type": "tool_result", "tool_use_id": "t1", "content": "ok"}

def test_valid():
    h = [{"role": "user", "content": "hi"}, {"role": "assistant", "content": [TU]},
         {"role": "user", "content": [TR]}, {"role": "assistant", "content": [{"type": "text", "text": "done"}]}]
    assert m.validate_history(h) == []

def test_missing_result_and_roles():
    h = [{"role": "user", "content": "hi"}, {"role": "assistant", "content": [TU]},
         {"role": "user", "content": "no result"}, {"role": "user", "content": "again"}]
    errs = m.validate_history(h)
    assert any("message 1" in e and "t1" in e for e in errs)
    assert any("message 3" in e for e in errs)

def test_orphan_result_and_first_role():
    h = [{"role": "assistant", "content": "x"}, {"role": "user", "content": [TR]}]
    errs = m.validate_history(h)
    assert any("message 0" in e for e in errs) and any("message 1" in e and "t1" in e for e in errs)
    assert m.validate_history([])
""")

write("w01_json_repair", M("Parse → validate → repair loop", 1, 5, "medium", 40, "structured-output, validation", "yes"), """
Implement a bounded repair loop for structured output.

* `extract_json(text)` — return the first JSON object or array in `text`; tolerate a ```json fence and prose
  around it; raise `ValueError` if none.
* `check(obj, required)` — `required` maps field → Python type (e.g. `{"title": str, "year": int}`); return a
  list of problems (`"missing field 'year'"`, `"field 'year' should be int"`). `bool` is not an `int`.
* `repair_loop(ask, prompt, required, max_tries=3)` — `ask(prompt) -> str` is a model call. Call it, extract and
  check; on failure call again with the original prompt **plus** the list of problems; return
  `(obj, attempts)` on success, or raise `ValueError` mentioning the last problems after `max_tries` attempts.
""", "import json\nimport re", [
("def extract_json(text):", r"""
m = re.search(r"```(?:json)?\s*(.*?)```", text, re.S)
s = m.group(1) if m else text
starts = [i for i in (s.find("{"), s.find("[")) if i >= 0]
if not starts:
    raise ValueError("no JSON found")
dec = json.JSONDecoder()
obj, _ = dec.raw_decode(s[min(starts):])
return obj"""),
("def check(obj, required):", """
if not isinstance(obj, dict):
    return ["expected a JSON object"]
out = []
for k, t in required.items():
    if k not in obj:
        out.append(f"missing field '{k}'")
    elif not isinstance(obj[k], t) or (t is int and isinstance(obj[k], bool)):
        out.append(f"field '{k}' should be {t.__name__}")
return out"""),
("def repair_loop(ask, prompt, required, max_tries=3):", """
problems = []
for attempt in range(1, max_tries + 1):
    p = prompt if not problems else prompt + "\\n\\nYour previous reply had these problems: " + "; ".join(problems) + ". Reply with corrected JSON only."
    try:
        obj = extract_json(ask(p))
        problems = check(obj, required)
    except ValueError as e:
        problems = [str(e)]
    if not problems:
        return obj, attempt
raise ValueError("could not get valid output: " + "; ".join(problems))"""),
], """
import pytest

def test_extract():
    assert m.extract_json('Sure!\\n```json\\n{"a": 1}\\n```') == {"a": 1}
    assert m.extract_json('x [1, 2] y') == [1, 2]
    with pytest.raises(ValueError):
        m.extract_json("nothing here")

def test_check():
    assert m.check({"title": "t", "year": 2020}, {"title": str, "year": int}) == []
    assert m.check({"title": "t", "year": True}, {"title": str, "year": int}) == ["field 'year' should be int"]
    assert "missing field 'year'" in m.check({"title": "t"}, {"title": str, "year": int})

def test_repair_loop_feeds_back_problems():
    replies = iter(['{"title": "x"}', 'oops', '{"title": "x", "year": 2021}'])
    seen = []
    def ask(p):
        seen.append(p); return next(replies)
    obj, n = m.repair_loop(ask, "give json", {"title": str, "year": int})
    assert obj["year"] == 2021 and n == 3 and "missing field 'year'" in seen[1]
    with pytest.raises(ValueError):
        m.repair_loop(lambda p: "{}", "p", {"a": str}, max_tries=2)
""")

# ---------------------------------------------------------------- W2
write("w02_tool_schema", M("Tool schema from a Python function", 2, 1, "medium", 40, "tool-use, json-schema", "yes"), """
Implement `schema_from_function(fn) -> dict` that returns an Anthropic tool definition
`{"name", "description", "input_schema": {"type": "object", "properties", "required"}}`:

* name = function name; description = docstring text **before** the `Args:` line, whitespace-collapsed;
* each parameter becomes a property; types from annotations: `str`→string, `int`→integer, `float`→number,
  `bool`→boolean, `list[X]`→array with items, `dict`→object, `Literal["a","b"]`→the base type with `enum`;
* parameter descriptions from the docstring `Args:` section (`name: text`);
* parameters without defaults are required; defaults are included as `"default"`.
""", "import inspect\nimport typing\nfrom typing import Literal, get_args, get_origin", [
("def json_type(tp):", """
base = {str: "string", int: "integer", float: "number", bool: "boolean", dict: "object", list: "array"}
if tp in base:
    return {"type": base[tp]}
o = get_origin(tp)
if o is Literal:
    vals = list(get_args(tp))
    return {"type": base[type(vals[0])], "enum": vals}
if o is list:
    (item,) = get_args(tp)
    return {"type": "array", "items": json_type(item)}
if o is dict:
    return {"type": "object"}
return {"type": "string"}"""),
("def schema_from_function(fn):", """
doc = inspect.cleandoc(fn.__doc__ or "")
head, _, args = doc.partition("Args:")
pdesc = {}
for line in args.splitlines():
    if ":" in line and line.strip():
        k, v = line.strip().split(":", 1)
        pdesc[k.strip()] = v.strip()
hints = typing.get_type_hints(fn)
props, req = {}, []
for name, p in inspect.signature(fn).parameters.items():
    js = json_type(hints.get(name, str))
    if name in pdesc:
        js["description"] = pdesc[name]
    if p.default is inspect.Parameter.empty:
        req.append(name)
    else:
        js["default"] = p.default
    props[name] = js
return {"name": fn.__name__, "description": " ".join(head.split()),
        "input_schema": {"type": "object", "properties": props, "required": req}}"""),
], """
from typing import Literal

def search(query: str, venue: Literal["arxiv", "s2"] = "arxiv", years: list[int] = None, limit: int = 5) -> list:
    '''Search papers by keywords.

    Args:
        query: Keywords to search for.
        venue: Which index to search.
        limit: Max results.
    '''

def test_schema():
    s = m.schema_from_function(search)
    assert s["name"] == "search" and s["description"] == "Search papers by keywords."
    p = s["input_schema"]["properties"]
    assert s["input_schema"]["required"] == ["query"]
    assert p["query"] == {"type": "string", "description": "Keywords to search for."}
    assert p["venue"]["enum"] == ["arxiv", "s2"] and p["venue"]["default"] == "arxiv"
    assert p["years"]["type"] == "array" and p["years"]["items"] == {"type": "integer"}
    assert p["limit"]["default"] == 5 and p["limit"]["type"] == "integer"
""")

write("w02_agent_loop", M("The agent loop from scratch", 2, 3, "medium", 50, "agent-loop, tool-use", "yes"), """
Implement `run_agent(llm, tools, task, max_steps=8) -> dict` **without importing agentlab.agent**.

* `llm(messages) -> dict` returns `{"content": [blocks], "stop_reason": str}` (Anthropic block format).
* `tools` maps name → Python function taking keyword arguments.
* Loop: call the model, append its content as an assistant message unchanged; if it has `tool_use` blocks, run
  each tool (unknown tool or exception → a `tool_result` with `is_error: True` and an explanatory message) and
  append **one** user message with all results in order; stop when there are no tool calls, or after `max_steps`
  model calls.
* Return `{"text": final assistant text, "messages": history, "steps": model calls,
  "stop": "end_turn" | "max_steps", "tool_calls": [names in order]}`.
* Tool outputs that are not strings are JSON-encoded.
""", "import json", [
("def run_agent(llm, tools, task, max_steps=8):", """
messages = [{"role": "user", "content": task}]
calls, steps, stop = [], 0, "end_turn"
while True:
    if steps >= max_steps:
        stop = "max_steps"
        break
    r = llm(messages)
    steps += 1
    messages.append({"role": "assistant", "content": r["content"]})
    uses = [b for b in r["content"] if b.get("type") == "tool_use"]
    if not uses:
        break
    results = []
    for b in uses:
        calls.append(b["name"])
        res = {"type": "tool_result", "tool_use_id": b["id"]}
        fn = tools.get(b["name"])
        if fn is None:
            res.update(content=f"Error: unknown tool {b['name']}", is_error=True)
        else:
            try:
                out = fn(**b.get("input", {}))
                res["content"] = out if isinstance(out, str) else json.dumps(out)
            except Exception as e:
                res.update(content=f"Error: {type(e).__name__}: {e}", is_error=True)
        results.append(res)
    messages.append({"role": "user", "content": results})
text = ""
for msg in reversed(messages):
    if msg["role"] == "assistant":
        text = "".join(b.get("text", "") for b in msg["content"] if b.get("type") == "text")
        break
return {"text": text, "messages": messages, "steps": steps, "stop": stop, "tool_calls": calls}"""),
], """
def scripted(responses):
    it = iter(responses)
    return lambda messages: next(it)

def tu(i, name, **inp):
    return {"type": "tool_use", "id": i, "name": name, "input": inp}

def test_two_steps_and_parallel_results():
    llm = scripted([{"content": [tu("a", "add", x=1, y=2), tu("b", "add", x=3, y=4)], "stop_reason": "tool_use"},
                    {"content": [{"type": "text", "text": "3 and 7"}], "stop_reason": "end_turn"}])
    r = m.run_agent(llm, {"add": lambda x, y: x + y}, "add things")
    assert r["text"] == "3 and 7" and r["steps"] == 2 and r["tool_calls"] == ["add", "add"]
    res = r["messages"][2]["content"]
    assert [b["tool_use_id"] for b in res] == ["a", "b"] and [b["content"] for b in res] == ["3", "7"]

def test_errors_and_max_steps():
    def boom(): raise RuntimeError("down")
    llm = lambda msgs: {"content": [tu("x" + str(len(msgs)), "boom"), tu("y" + str(len(msgs)), "nope")], "stop_reason": "tool_use"}
    r = m.run_agent(llm, {"boom": boom}, "go", max_steps=3)
    assert r["stop"] == "max_steps" and r["steps"] == 3
    res = r["messages"][2]["content"]
    assert all(b.get("is_error") for b in res) and "down" in res[0]["content"] and "unknown tool" in res[1]["content"]
""")

write("w02_react_parser", M("Parse ReAct-style text actions", 2, 4, "easy", 30, "react, parsing, small-models"), """
Small on-device models often lack native tool calling, so you parse ReAct text. Implement
`parse_react(text) -> dict` for outputs in this format:

```
Thought: I should search.
Action: search_papers[complex ratio mask]
```
or
```
Thought: done.
Final Answer: DCCRN was published at Interspeech 2020.
```

Return `{"thought": str, "action": name or None, "action_input": str or None, "final": str or None}`.
Use the **last** `Thought:` before the action. If both an action and a final answer appear, the one that comes
**first** wins (the model should stop after an action). Ignore leading/trailing whitespace. Raise `ValueError` when
neither an action nor a final answer is present. `Action:` arguments may contain brackets inside, e.g.
`calc[(2+3)*4]` → input `(2+3)*4`.
""", "import re", [
("def parse_react(text):", r"""
thought = None
act = re.search(r"^\s*Action:\s*([A-Za-z_][\w.-]*)\[(.*)\]\s*$", text, re.M)
fin = re.search(r"^\s*Final Answer:\s*(.*)", text, re.M | re.S)
if not act and not fin:
    raise ValueError("no Action or Final Answer")
use_action = act and (not fin or act.start() < fin.start())
cut = act.start() if use_action else fin.start()
ths = re.findall(r"^\s*Thought:\s*(.*)$", text[:cut], re.M)
thought = ths[-1].strip() if ths else ""
if use_action:
    return {"thought": thought, "action": act.group(1), "action_input": act.group(2).strip(), "final": None}
final = fin.group(1).strip()
final = re.split(r"\n\s*(?:Thought|Action):", final)[0].strip()
return {"thought": thought, "action": None, "action_input": None, "final": final}"""),
], """
import pytest

def test_action():
    r = m.parse_react("Thought: first\\nThought: I should search.\\nAction: search_papers[complex ratio mask]\\n")
    assert r == {"thought": "I should search.", "action": "search_papers", "action_input": "complex ratio mask", "final": None}
    assert m.parse_react("Thought: t\\nAction: calc[(2+3)*4]")["action_input"] == "(2+3)*4"

def test_final_and_order():
    r = m.parse_react("Thought: done.\\nFinal Answer: DCCRN was at Interspeech 2020.")
    assert r["final"] == "DCCRN was at Interspeech 2020." and r["action"] is None
    r2 = m.parse_react("Thought: a\\nAction: s[x]\\nFinal Answer: y")
    assert r2["action"] == "s"
    with pytest.raises(ValueError):
        m.parse_react("Thought: hmm")
""")

# ---------------------------------------------------------------- W3
write("w03_majority_vote", M("Self-consistency voting", 3, 1, "easy", 25, "reasoning, self-consistency"), """
* `normalize(answer)` — lower-case, strip whitespace and a trailing period, remove thousands separators in numbers
  (`"1,000"` → `"1000"`), and turn `"12.0"` into `"12"` (integral floats).
* `vote(answers)` — `(winner, agreement)` where winner is the most common normalised answer (ties broken by the
  answer that appeared **first**) and agreement is its count / len(answers).
* `p_majority_correct(p, n)` — probability that a strict majority of `n` independent samples (odd n) is correct
  when each is correct with probability `p` (binomial tail). Use `math.comb`.
""", "import math\nimport re\nfrom collections import Counter", [
("def normalize(answer):", r"""
s = answer.strip().lower().rstrip(".").strip()
s = re.sub(r"(?<=\d),(?=\d{3})", "", s)
try:
    f = float(s)
    if f.is_integer():
        return str(int(f))
except ValueError:
    pass
return s"""),
("def vote(answers):", """
norm = [normalize(a) for a in answers]
counts = Counter(norm)
best = max(counts.values())
winner = next(a for a in norm if counts[a] == best)
return winner, best / len(norm)"""),
("def p_majority_correct(p, n):", """
k0 = n // 2 + 1
return sum(math.comb(n, k) * p ** k * (1 - p) ** (n - k) for k in range(k0, n + 1))"""),
], """
def test_normalize_vote():
    assert m.normalize(" 1,000. ") == "1000" and m.normalize("12.0") == "12" and m.normalize("Paris") == "paris"
    assert m.vote(["12", "12.0", "13", "Twelve"]) == ("12", 0.5)
    assert m.vote(["a", "b"])[0] == "a"

def test_binomial():
    assert abs(m.p_majority_correct(0.6, 1) - 0.6) < 1e-12
    assert m.p_majority_correct(0.6, 9) > m.p_majority_correct(0.6, 3) > 0.6
    assert m.p_majority_correct(0.4, 9) < 0.4
""")

write("w03_plan_waves", M("Execute a plan DAG in parallel waves", 3, 2, "medium", 45, "planning, dag, parallel", "yes"), """
A plan is a list of steps `{"id", "deps": [ids]}`. Implement:

* `waves(steps)` — list of lists of ids: wave 0 has steps with no deps, each later wave has steps whose deps are
  all in earlier waves. Keep the input order within a wave. Raise `ValueError("cycle")` on cycles and
  `ValueError("unknown dependency ...")` for deps that don't exist.
* `critical_path(steps, duration)` — wall-clock time of an ideal parallel run (`duration` maps id → seconds).
* `sequential_time(steps, duration)` — sum of durations (what a ReAct-style one-at-a-time agent pays).
""", "", [
("def waves(steps):", """
ids = [s["id"] for s in steps]
for s in steps:
    for d in s.get("deps", []):
        if d not in ids:
            raise ValueError(f"unknown dependency {d} in step {s['id']}")
done, out = set(), []
while len(done) < len(steps):
    w = [s["id"] for s in steps if s["id"] not in done and all(d in done for d in s.get("deps", []))]
    if not w:
        raise ValueError("cycle")
    out.append(w)
    done |= set(w)
return out"""),
("def critical_path(steps, duration):", """
by = {s["id"]: s for s in steps}
finish = {}
for w in waves(steps):
    for i in w:
        finish[i] = max((finish[d] for d in by[i].get("deps", [])), default=0) + duration[i]
return max(finish.values(), default=0)"""),
("def sequential_time(steps, duration):", "return sum(duration[s['id']] for s in steps)"),
], """
import pytest
P = [{"id": "a", "deps": []}, {"id": "b", "deps": []}, {"id": "c", "deps": ["a", "b"]}, {"id": "d", "deps": ["a"]}, {"id": "e", "deps": ["c", "d"]}]
D = {"a": 1.0, "b": 3.0, "c": 0.5, "d": 2.0, "e": 1.0}

def test_waves_and_times():
    assert m.waves(P) == [["a", "b"], ["c", "d"], ["e"]]
    assert m.critical_path(P, D) == 4.5 and m.sequential_time(P, D) == 7.5

def test_errors():
    with pytest.raises(ValueError, match="cycle"):
        m.waves([{"id": "x", "deps": ["y"]}, {"id": "y", "deps": ["x"]}])
    with pytest.raises(ValueError, match="unknown"):
        m.waves([{"id": "x", "deps": ["z"]}])
""")

write("w03_router", M("A router workflow with a fallback", 3, 4, "easy", 30, "workflows, routing"), """
Implement `route(classify, handlers, request, fallback="general")`:

* `classify(prompt) -> str` is a model call; build a prompt listing the labels (the keys of `handlers`) and the
  request, and ask for exactly one label.
* Parse the reply robustly: case-insensitive; the **first label mentioned** in the reply wins (by position in the
  reply); if none is mentioned use `fallback` (which must be a key of `handlers`).
* Call the chosen handler with the request and return `(label, handler_output)`.
""", "", [
("def route(classify, handlers, request, fallback='general'):", """
labels = list(handlers)
reply = classify("Classify this request into exactly one of: " + ", ".join(labels) +
                 ". Answer with the label only.\\n\\nRequest: " + request).lower()
hits = [(reply.find(l.lower()), l) for l in labels if l.lower() in reply]
label = min(hits)[1] if hits else fallback
return label, handlers[label](request)"""),
], """
H = {"research": lambda r: "R:" + r, "job": lambda r: "J:" + r, "general": lambda r: "G:" + r}

def test_route():
    assert m.route(lambda p: "Job", H, "find roles") == ("job", "J:find roles")
    assert m.route(lambda p: "I think research, not job", H, "x")[0] == "research"
    assert m.route(lambda p: "no idea", H, "x") == ("general", "G:x")
    seen = []
    m.route(lambda p: seen.append(p) or "job", H, "find roles")
    assert "research" in seen[0] and "find roles" in seen[0]
""")

# ---------------------------------------------------------------- W4
write("w04_cosine_topk", M("Cosine top-k search with NumPy", 4, 1, "easy", 25, "retrieval, embeddings, numpy"), """
* `normalize_rows(X)` — L2-normalise each row (rows of zeros stay zero, no NaNs).
* `topk(q, X, k)` — indices and cosine scores of the k most similar rows of X to vector q, best first. Use one
  matrix–vector product on normalised data; ties broken by lower index.
""", "import numpy as np", [
("def normalize_rows(X):", """
X = np.asarray(X, float)
n = np.linalg.norm(X, axis=1, keepdims=True)
return np.divide(X, n, out=np.zeros_like(X), where=n > 0)"""),
("def topk(q, X, k):", """
Xn = normalize_rows(X)
qn = normalize_rows(np.asarray(q, float)[None, :])[0]
s = Xn @ qn
idx = sorted(range(len(s)), key=lambda i: (-s[i], i))[:k]
return [int(i) for i in idx], [float(s[i]) for i in idx]"""),
], """
import numpy as np

def test_topk():
    X = np.array([[1, 0], [0, 1], [1, 1], [0, 0]], float)
    idx, sc = m.topk([1, 0.1], X, 2)
    assert idx == [0, 2] and abs(sc[0] - 1 / np.sqrt(1.01)) < 1e-9
    assert not np.isnan(m.normalize_rows(X)).any()
""")

write("w04_bm25", M("BM25 from the formula", 4, 2, "medium", 40, "retrieval, bm25", "yes"), """
Implement `bm25_scores(query_tokens, docs_tokens, k1=1.5, b=0.75) -> list[float]` where docs are lists of tokens.

idf(t) = ln(1 + (N − n_t + 0.5) / (n_t + 0.5)), n_t = number of docs containing t;
score(d) = Σ_t idf(t) · f(t,d)·(k1+1) / (f(t,d) + k1·(1 − b + b·|d|/avgdl)).

Repeated query terms count once. Return one score per document, in order.
""", "import math\nfrom collections import Counter", [
("def bm25_scores(query_tokens, docs_tokens, k1=1.5, b=0.75):", """
N = len(docs_tokens)
avgdl = sum(len(d) for d in docs_tokens) / max(1, N)
df = Counter(t for d in docs_tokens for t in set(d))
out = []
for d in docs_tokens:
    tf = Counter(d)
    s = 0.0
    for t in set(query_tokens):
        if t in tf:
            idf = math.log(1 + (N - df[t] + 0.5) / (df[t] + 0.5))
            s += idf * tf[t] * (k1 + 1) / (tf[t] + k1 * (1 - b + b * len(d) / avgdl))
    out.append(s)
return out"""),
], """
def test_against_reference():
    from agentlab.retrieval import BM25, tokenize
    docs = ["speech enhancement with complex masks", "echo cancellation adaptive filter", "speech recognition with transformers speech"]
    toks = [tokenize(d) for d in docs]
    ref = BM25(docs).scores("speech masks")
    got = m.bm25_scores(["speech", "masks", "speech"], toks)
    assert all(abs(a - b) < 1e-9 for a, b in zip(got, ref))
    assert got[1] == 0.0 and got[0] > got[2]
""")

write("w04_retrieval_metrics", M("Recall@k, MRR and nDCG", 4, 3, "easy", 30, "retrieval, evaluation", "yes"), """
* `recall_at_k(ranked, relevant, k)` — |top-k ∩ relevant| / |relevant| (0 if no relevant items).
* `mrr(ranked_lists, relevant_sets)` — mean over queries of 1/rank of the first relevant item (0 if none).
* `ndcg_at_k(ranked, gains, k)` — DCG = Σ gain/log2(rank+1) over the top k, divided by the ideal DCG.
""", "import math", [
("def recall_at_k(ranked, relevant, k):", "return len(set(ranked[:k]) & set(relevant)) / len(relevant) if relevant else 0.0"),
("def mrr(ranked_lists, relevant_sets):", """
tot = 0.0
for r, rel in zip(ranked_lists, relevant_sets):
    tot += next((1 / i for i, d in enumerate(r, 1) if d in rel), 0.0)
return tot / max(1, len(ranked_lists))"""),
("def ndcg_at_k(ranked, gains, k):", """
dcg = sum(gains.get(d, 0) / math.log2(i + 1) for i, d in enumerate(ranked[:k], 1))
ideal = sorted(gains.values(), reverse=True)[:k]
idcg = sum(g / math.log2(i + 1) for i, g in enumerate(ideal, 1))
return dcg / idcg if idcg else 0.0"""),
], """
def test_metrics():
    assert m.recall_at_k(["a", "b", "c"], {"b", "z"}, 2) == 0.5
    assert m.mrr([["x", "a"], ["b"], ["q"]], [{"a"}, {"b"}, {"z"}]) == (0.5 + 1 + 0) / 3
    assert abs(m.ndcg_at_k(["a", "b"], {"a": 3, "b": 1}, 2) - 1.0) < 1e-12
    assert m.ndcg_at_k(["b", "a"], {"a": 3, "b": 1}, 2) < 1.0
""")
print("W1-W4 written")
