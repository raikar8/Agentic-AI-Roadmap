from helpers import key_of, load

m = load(key_of(__file__))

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
