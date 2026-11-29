from helpers import key_of, load

m = load(key_of(__file__))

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
