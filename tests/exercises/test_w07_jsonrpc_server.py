from helpers import key_of, load

m = load(key_of(__file__))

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
