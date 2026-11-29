from exgen import write


def M(title, week, day, level, time, tags, core="no"):
    return {"title": title, "week": week, "day": day, "level": level, "time": time, "tags": tags, "core": core}

write("w05_safe_compaction", M("Compaction that never breaks the history", 5, 2, "hard", 60, "context, compaction, memory", "yes"), """
Implement `compact(messages, keep_recent, summarize) -> list` (Anthropic message format):

* If `len(messages) <= keep_recent + 1`, return the messages unchanged.
* Always keep `messages[0]` (the task) verbatim.
* Keep (at least) the last `keep_recent` messages verbatim — but move the cut **earlier** if the first kept message
  is a user message containing `tool_result` blocks, so a `tool_use` is never separated from its result.
* Replace everything between the task and the kept tail with **one** summary: call `summarize(text)` with a
  plain-text transcript of the dropped messages and insert it so roles still alternate:
  `[task, {"role": "assistant", "content": [{"type": "text", "text": "Continuing."}]}, <user message with
  "[Summary] " + summary>]` followed by the tail; if the tail starts with a user message, merge the summary text
  block **into** that message (as its first block) instead of adding a separate user message.
* Return the new list. Never mutate the input.
""", "import copy\nimport json", [
("def _is_result_msg(m):", """
return m["role"] == "user" and isinstance(m["content"], list) and any(b.get("type") == "tool_result" for b in m["content"])"""),
("def compact(messages, keep_recent, summarize):", """
msgs = copy.deepcopy(messages)
if len(msgs) <= keep_recent + 1:
    return msgs
cut = len(msgs) - keep_recent
while cut > 1 and _is_result_msg(msgs[cut]):
    cut -= 1
if cut <= 1:
    return msgs
dropped = msgs[1:cut]
transcript = "\\n".join(f"{m['role']}: {json.dumps(m['content'], default=str)}" for m in dropped)
note = {"type": "text", "text": "[Summary] " + summarize(transcript)}
tail = msgs[cut:]
bridge = {"role": "assistant", "content": [{"type": "text", "text": "Continuing."}]}
if tail and tail[0]["role"] == "user":
    c = tail[0]["content"]
    c = c if isinstance(c, list) else [{"type": "text", "text": c}]
    tail[0] = {"role": "user", "content": [note] + c}
    return [msgs[0], bridge] + tail
return [msgs[0], bridge, {"role": "user", "content": [note]}] + tail"""),
], """
def hist(n):
    h = [{"role": "user", "content": "task"}]
    for i in range(n):
        h.append({"role": "assistant", "content": [{"type": "tool_use", "id": f"t{i}", "name": "s", "input": {}}]})
        h.append({"role": "user", "content": [{"type": "tool_result", "tool_use_id": f"t{i}", "content": "r" * 50}]})
    return h

def ok(h):
    roles = [x["role"] for x in h]
    assert roles[0] == "user" and all(a != b for a, b in zip(roles, roles[1:])), roles
    uses = {b["id"] for x in h if isinstance(x["content"], list) for b in x["content"] if b.get("type") == "tool_use"}
    res = {b["tool_use_id"] for x in h if isinstance(x["content"], list) for b in x["content"] if b.get("type") == "tool_result"}
    assert res <= uses

def test_compacts_and_stays_valid():
    h = hist(8)
    for keep in (1, 2, 3, 4, 5):
        out = m.compact(h, keep, lambda t: "S")
        ok(out)
        assert out[0]["content"] == "task" and len(out) < len(h)
        assert any(b.get("text", "").startswith("[Summary] S") for x in out if isinstance(x["content"], list) for b in x["content"])
    assert len(h) == 17  # input not mutated

def test_short_history_unchanged():
    h = hist(1)
    assert m.compact(h, 4, lambda t: "S") == h
""")

write("w05_memory_scoring", M("Generative-agents memory retrieval", 5, 3, "medium", 40, "memory, retrieval"), """
Implement retrieval scoring from *Generative Agents* (Park et al., 2023). Each memory is a dict
`{"text", "t_last_access" (hours), "importance" (1..10), "vec" (list of floats)}`.

* `recency(m, now, decay=0.995)` = decay ** (now − t_last_access).
* `relevance(m, qvec)` = cosine similarity mapped to [0, 1] as (cos + 1)/2.
* `minmax(xs)` = min-max normalise a list to [0, 1] (all-equal → all 1.0).
* `retrieve(memories, qvec, now, k, w=(1, 1, 1))` — score = w0·minmax(recency) + w1·minmax(importance/10) +
  w2·minmax(relevance); return the texts of the top k (ties → earlier memory first) and update their
  `t_last_access` to `now`.
""", "import math", [
("def recency(m, now, decay=0.995):", "return decay ** (now - m['t_last_access'])"),
("def relevance(m, qvec):", """
a, b = m["vec"], qvec
na, nb = math.sqrt(sum(x * x for x in a)), math.sqrt(sum(x * x for x in b))
cos = sum(x * y for x, y in zip(a, b)) / (na * nb) if na and nb else 0.0
return (cos + 1) / 2"""),
("def minmax(xs):", """
lo, hi = min(xs), max(xs)
return [1.0] * len(xs) if hi == lo else [(x - lo) / (hi - lo) for x in xs]"""),
("def retrieve(memories, qvec, now, k, w=(1, 1, 1)):", """
if not memories:
    return []
r = minmax([recency(m, now) for m in memories])
i = minmax([m["importance"] / 10 for m in memories])
v = minmax([relevance(m, qvec) for m in memories])
s = [w[0] * a + w[1] * b + w[2] * c for a, b, c in zip(r, i, v)]
idx = sorted(range(len(memories)), key=lambda j: (-s[j], j))[:k]
for j in idx:
    memories[j]["t_last_access"] = now
return [memories[j]["text"] for j in idx]"""),
], """
def test_retrieve():
    mem = [{"text": "likes PyTorch", "t_last_access": 0, "importance": 8, "vec": [1, 0]},
           {"text": "cafeteria hours", "t_last_access": 90, "importance": 2, "vec": [0, 1]},
           {"text": "uses JAX sometimes", "t_last_access": 10, "importance": 5, "vec": [0.9, 0.1]}]
    assert m.retrieve(mem, [1, 0], 100, 1, w=(0, 1, 1)) == ["likes PyTorch"]
    assert mem[0]["t_last_access"] == 100
    assert m.retrieve(mem, [0, 1], 100, 1, w=(1, 0, 0))[0] in {"likes PyTorch", "cafeteria hours"}
    assert m.minmax([2, 2]) == [1.0, 1.0] and abs(m.relevance(mem[0], [-1, 0])) < 1e-12
""")

write("w06_orchestrator", M("Orchestrator–workers with a budget", 6, 2, "medium", 45, "multi-agent, orchestration", "yes"), """
Implement `orchestrate(plan, worker, synthesize, task, max_workers=4, token_budget=10_000)`:

* `plan(task) -> list[str]` — sub-tasks (deduplicate them, keeping order; ignore empty strings).
* `worker(subtask) -> (text, tokens_used)`.
* Run workers concurrently (ThreadPoolExecutor with `max_workers`), but stop **scheduling** new sub-tasks once the
  tokens used by completed workers reach `token_budget` (run sub-tasks in batches of `max_workers`; check the
  budget between batches).
* `synthesize(task, results) -> str` where results is a list of `(subtask, text)` in plan order for the sub-tasks
  that ran.
* Return `{"subtasks": all deduped subtasks, "ran": names that ran, "skipped": names not run, "tokens": total,
  "final": synthesis}`.
""", "from concurrent.futures import ThreadPoolExecutor", [
("def orchestrate(plan, worker, synthesize, task, max_workers=4, token_budget=10_000):", """
subs, seen = [], set()
for s in plan(task):
    s = s.strip()
    if s and s not in seen:
        seen.add(s)
        subs.append(s)
results, tokens, i = [], 0, 0
with ThreadPoolExecutor(max_workers=max_workers) as ex:
    while i < len(subs) and tokens < token_budget:
        batch = subs[i:i + max_workers]
        outs = list(ex.map(worker, batch))
        for s, (text, used) in zip(batch, outs):
            results.append((s, text))
            tokens += used
        i += len(batch)
ran = [s for s, _ in results]
return {"subtasks": subs, "ran": ran, "skipped": subs[len(ran):], "tokens": tokens,
        "final": synthesize(task, results)}"""),
], """
def test_budget_and_dedupe():
    plan = lambda t: ["a", "b", "a", "", "c", "d", "e"]
    worker = lambda s: (s.upper(), 600)
    synth = lambda t, rs: ",".join(x for _, x in rs)
    r = m.orchestrate(plan, worker, synth, "T", max_workers=2, token_budget=2000)
    assert r["subtasks"] == ["a", "b", "c", "d", "e"]
    assert r["ran"] == ["a", "b", "c", "d"] and r["skipped"] == ["e"] and r["tokens"] == 2400
    assert r["final"] == "A,B,C,D"
""")

write("w06_blackboard", M("A blackboard with one writer per field", 6, 4, "medium", 40, "multi-agent, state, checkpoints"), """
Implement a tiny blackboard for multi-agent state.

* `Blackboard(owners)` — `owners` maps field name → the agent name allowed to write it. Fields start as `None`.
* `write(agent, field, value)` — raise `PermissionError` if `agent` doesn't own `field`, `KeyError` for unknown
  fields; otherwise set it and append `(agent, field)` to `log`.
* `read(field)` — the value.
* `save(path)` / `Blackboard.load(path, owners)` — JSON checkpoint of the values and the log (log entries as
  lists), so a run can resume.
""", "import json\nfrom pathlib import Path", [], """
import pytest

def test_ownership_and_checkpoint(tmp_path):
    bb = m.Blackboard({"papers": "surveyor", "cards": "explainer"})
    bb.write("surveyor", "papers", ["p1"])
    with pytest.raises(PermissionError):
        bb.write("explainer", "papers", [])
    with pytest.raises(KeyError):
        bb.write("surveyor", "nope", 1)
    bb.save(tmp_path / "s.json")
    bb2 = m.Blackboard.load(tmp_path / "s.json", {"papers": "surveyor", "cards": "explainer"})
    assert bb2.read("papers") == ["p1"] and bb2.read("cards") is None and bb2.log == [["surveyor", "papers"]]
""", extra="""
class Blackboard:
    def __init__(self, owners):
        raise NotImplementedError  # TODO: implement (store owners, values = {field: None}, log = [])

    def write(self, agent, field, value):
        raise NotImplementedError  # TODO: implement

    def read(self, field):
        raise NotImplementedError  # TODO: implement

    def save(self, path):
        raise NotImplementedError  # TODO: implement

    @classmethod
    def load(cls, path, owners):
        raise NotImplementedError  # TODO: implement
""")

write("w07_jsonrpc_server", M("An MCP-style JSON-RPC tool server", 7, 1, "medium", 50, "mcp, json-rpc, protocols", "yes"), """
Implement `handle(msg, tools) -> dict | None` for a minimal MCP-style server. `tools` maps name →
`(description, input_schema, fn)`.

* Not JSON-RPC 2.0 (missing `"jsonrpc": "2.0"` or `method`) → error `-32600`.
* Notification (no `id`) → return `None`.
* `tools/list` → result `{"tools": [{"name", "description", "inputSchema"}]}` in insertion order.
* `tools/call` with `params.name` / `params.arguments`:
  unknown tool → JSON-RPC error `-32602`; missing required arguments → a **result** with `isError: true` and a text
  content naming the missing argument; exceptions in `fn` → result with `isError: true`; success → result
  `{"isError": false, "content": [{"type": "text", "text": str(output)}]}`.
* Unknown method → error `-32601`.
Responses are `{"jsonrpc": "2.0", "id": ..., "result": ...}` or `{"jsonrpc": "2.0", "id": ..., "error": {"code", "message"}}`.
""", "", [
("def _err(mid, code, msg):", 'return {"jsonrpc": "2.0", "id": mid, "error": {"code": code, "message": msg}}'),
("def _ok(mid, result):", 'return {"jsonrpc": "2.0", "id": mid, "result": result}'),
("def handle(msg, tools):", """
if msg.get("jsonrpc") != "2.0" or "method" not in msg:
    return _err(msg.get("id"), -32600, "Invalid Request")
if "id" not in msg or msg["id"] is None:
    return None
mid, method, params = msg["id"], msg["method"], msg.get("params") or {}
if method == "tools/list":
    return _ok(mid, {"tools": [{"name": n, "description": d, "inputSchema": s} for n, (d, s, _) in tools.items()]})
if method == "tools/call":
    name, args = params.get("name"), params.get("arguments") or {}
    if name not in tools:
        return _err(mid, -32602, f"Unknown tool: {name}")
    _, schema, fn = tools[name]
    missing = [r for r in schema.get("required", []) if r not in args]
    if missing:
        return _ok(mid, {"isError": True, "content": [{"type": "text", "text": f"missing required argument: {missing[0]}"}]})
    try:
        out = fn(**args)
    except Exception as e:
        return _ok(mid, {"isError": True, "content": [{"type": "text", "text": f"{type(e).__name__}: {e}"}]})
    return _ok(mid, {"isError": False, "content": [{"type": "text", "text": str(out)}]})
return _err(mid, -32601, f"Method not found: {method}")"""),
], """
T = {"add": ("Add numbers", {"type": "object", "properties": {"a": {}, "b": {}}, "required": ["a", "b"]}, lambda a, b: a + b),
     "div": ("Divide", {"type": "object", "properties": {"a": {}, "b": {}}, "required": ["a", "b"]}, lambda a, b: a / b)}

def test_protocol():
    assert m.handle({"method": "tools/list", "id": 1}, T)["error"]["code"] == -32600
    assert m.handle({"jsonrpc": "2.0", "method": "tools/list"}, T) is None
    lst = m.handle({"jsonrpc": "2.0", "id": 1, "method": "tools/list"}, T)["result"]["tools"]
    assert [t["name"] for t in lst] == ["add", "div"] and "inputSchema" in lst[0]
    ok = m.handle({"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"name": "add", "arguments": {"a": 2, "b": 3}}}, T)
    assert ok["result"] == {"isError": False, "content": [{"type": "text", "text": "5"}]}
    miss = m.handle({"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {"name": "add", "arguments": {"a": 2}}}, T)
    assert miss["result"]["isError"] and "b" in miss["result"]["content"][0]["text"]
    assert m.handle({"jsonrpc": "2.0", "id": 4, "method": "tools/call", "params": {"name": "div", "arguments": {"a": 1, "b": 0}}}, T)["result"]["isError"]
    assert m.handle({"jsonrpc": "2.0", "id": 5, "method": "tools/call", "params": {"name": "x"}}, T)["error"]["code"] == -32602
    assert m.handle({"jsonrpc": "2.0", "id": 6, "method": "nope"}, T)["error"]["code"] == -32601
""")

write("w07_checkpoint_resume", M("Durable execution with a human interrupt", 7, 5, "hard", 60, "durable-execution, human-in-the-loop", "yes"), """
Implement `run_pipeline(steps, state_path, approve=None)`:

* `steps` is a list of `(name, fn)`; each `fn(state: dict) -> dict` returns updates merged into the state. A step
  whose name starts with `"approve:"` is a **human checkpoint**: call `approve(state) -> bool`; if `approve` is
  `None`, **pause**: save and return `{"status": "paused", "at": name}`; if it returns False, save and return
  `{"status": "rejected", "at": name}`.
* After every completed step, save the checkpoint JSON `{"done": [names], "state": {...}}` to `state_path`.
* On start, if `state_path` exists, load it and **skip** steps already in `done` (resume — never re-run them).
* When all steps are done return `{"status": "done", "state": state}`.
""", "import json\nfrom pathlib import Path", [
("def _save(path, done, state):", "Path(path).write_text(json.dumps({'done': done, 'state': state}))"),
("def run_pipeline(steps, state_path, approve=None):", """
p = Path(state_path)
ck = json.loads(p.read_text()) if p.exists() else {"done": [], "state": {}}
done, state = ck["done"], ck["state"]
for name, fn in steps:
    if name in done:
        continue
    if name.startswith("approve:"):
        if approve is None:
            _save(p, done, state)
            return {"status": "paused", "at": name}
        if not approve(state):
            _save(p, done, state)
            return {"status": "rejected", "at": name}
    else:
        state.update(fn(state) or {})
    done.append(name)
    _save(p, done, state)
return {"status": "done", "state": state}"""),
], """
def test_pause_and_resume(tmp_path):
    calls = []
    def search(s): calls.append("search"); return {"papers": 3}
    def draft(s): calls.append("draft"); return {"draft": f"{s['papers']} papers"}
    steps = [("search", search), ("approve:send", None), ("draft", draft)]
    path = tmp_path / "ck.json"
    assert m.run_pipeline(steps, path) == {"status": "paused", "at": "approve:send"}
    r = m.run_pipeline(steps, path, approve=lambda s: s["papers"] == 3)
    assert r == {"status": "done", "state": {"papers": 3, "draft": "3 papers"}}
    assert calls == ["search", "draft"]  # search was not re-run on resume

def test_reject(tmp_path):
    steps = [("a", lambda s: {"x": 1}), ("approve:go", None), ("b", lambda s: {"y": 2})]
    assert m.run_pipeline(steps, tmp_path / "c.json", approve=lambda s: False)["status"] == "rejected"
""")

write("w08_pass_k", M("pass@k and pass^k estimators", 8, 4, "easy", 30, "evals, statistics", "yes"), """
From n trials with c successes:

* `pass_at_k(n, c, k)` — unbiased estimate of P(at least one of k succeeds) = 1 − C(n−c, k)/C(n, k)
  (Chen et al., 2021). Return 1.0 when n − c < k.
* `pass_hat_k(n, c, k)` — unbiased estimate of P(all k succeed) = C(c, k)/C(n, k) (τ-bench).
* `suite_scores(results, k)` — `results` maps task → list of booleans (trials). Return
  `{"pass@1", "pass@k", "pass^k"}` averaged over tasks.
""", "import math", [
("def pass_at_k(n, c, k):", "return 1.0 if n - c < k else 1.0 - math.comb(n - c, k) / math.comb(n, k)"),
("def pass_hat_k(n, c, k):", "return math.comb(c, k) / math.comb(n, k)"),
("def suite_scores(results, k):", """
rows = [(len(v), sum(v)) for v in results.values()]
mean = lambda xs: sum(xs) / len(xs)
return {"pass@1": mean([c / n for n, c in rows]), "pass@k": mean([pass_at_k(n, c, k) for n, c in rows]),
        "pass^k": mean([pass_hat_k(n, c, k) for n, c in rows])}"""),
], """
def test_estimators():
    assert m.pass_at_k(5, 0, 2) == 0.0 and m.pass_at_k(5, 4, 2) == 1.0
    assert abs(m.pass_at_k(4, 2, 2) - 5 / 6) < 1e-12 and abs(m.pass_hat_k(4, 2, 2) - 1 / 6) < 1e-12
    s = m.suite_scores({"t1": [True] * 4, "t2": [True, True, False, False]}, 2)
    assert abs(s["pass@1"] - 0.75) < 1e-12 and s["pass^k"] < s["pass@1"] < s["pass@k"]
""")

write("w08_cohen_kappa", M("Calibrate an LLM judge with Cohen's kappa", 8, 3, "easy", 30, "evals, llm-judge"), """
* `cohen_kappa(a, b)` — agreement beyond chance between two label lists: (p_o − p_e)/(1 − p_e), where p_e sums,
  over labels, the product of each rater's label frequencies. Return 1.0 if p_e == 1.
* `position_consistent(verdicts_ab, verdicts_ba)` — fraction of items where a pairwise judge's verdict flips
  consistently when answers are swapped: (`"A"`,`"B"`), (`"B"`,`"A"`) or (`"tie"`,`"tie"`).
""", "", [
("def cohen_kappa(a, b):", """
n = len(a)
labels = set(a) | set(b)
po = sum(x == y for x, y in zip(a, b)) / n
pe = sum((list(a).count(l) / n) * (list(b).count(l) / n) for l in labels)
return 1.0 if pe == 1 else (po - pe) / (1 - pe)"""),
("def position_consistent(verdicts_ab, verdicts_ba):", """
good = {("A", "B"), ("B", "A"), ("tie", "tie")}
return sum((x, y) in good for x, y in zip(verdicts_ab, verdicts_ba)) / len(verdicts_ab)"""),
], """
def test_kappa():
    assert m.cohen_kappa([1, 1, 0, 0], [1, 1, 0, 0]) == 1.0
    assert abs(m.cohen_kappa(["p"] * 9 + ["f"], ["p"] * 10)) < 1e-12   # 90% raw agreement, zero beyond chance
    assert m.position_consistent(["A", "A", "tie"], ["B", "A", "tie"]) == 2 / 3
""")

write("w08_paired_bootstrap", M("Is system B really better? Paired bootstrap", 8, 4, "medium", 35, "evals, statistics"), """
Implement `paired_bootstrap(a, b, n_boot=5000, seed=0, alpha=0.05) -> (mean_diff, low, high)` for per-task scores
of systems A and B **on the same tasks**: resample task indices with replacement (NumPy `default_rng(seed)`), compute
mean(b − a) for each resample, and return the observed mean difference with the percentile interval.
Also `significant(a, b, **kw)` → True if the interval excludes 0.
""", "import numpy as np", [
("def paired_bootstrap(a, b, n_boot=5000, seed=0, alpha=0.05):", """
d = np.asarray(b, float) - np.asarray(a, float)
rng = np.random.default_rng(seed)
idx = rng.integers(0, len(d), size=(n_boot, len(d)))
boots = d[idx].mean(axis=1)
return float(d.mean()), float(np.quantile(boots, alpha / 2)), float(np.quantile(boots, 1 - alpha / 2))"""),
("def significant(a, b, **kw):", """
_, lo, hi = paired_bootstrap(a, b, **kw)
return lo > 0 or hi < 0"""),
], """
import numpy as np

def test_bootstrap():
    rng = np.random.default_rng(1)
    a = rng.random(60)
    assert m.significant(a, a + 0.2)
    b = a + np.tile([0.1, -0.1], 30)          # same mean: no real difference
    est, lo, hi = m.paired_bootstrap(a, b)
    assert lo <= est <= hi and abs(est) < 1e-12
    assert not m.significant(a, b)
""")
print("W5-W8 written")
