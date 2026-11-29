from helpers import key_of, load

m = load(key_of(__file__))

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
