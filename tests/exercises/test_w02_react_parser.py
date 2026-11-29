from helpers import key_of, load

m = load(key_of(__file__))

import pytest

def test_action():
    r = m.parse_react("Thought: first\nThought: I should search.\nAction: search_papers[complex ratio mask]\n")
    assert r == {"thought": "I should search.", "action": "search_papers", "action_input": "complex ratio mask", "final": None}
    assert m.parse_react("Thought: t\nAction: calc[(2+3)*4]")["action_input"] == "(2+3)*4"

def test_final_and_order():
    r = m.parse_react("Thought: done.\nFinal Answer: DCCRN was at Interspeech 2020.")
    assert r["final"] == "DCCRN was at Interspeech 2020." and r["action"] is None
    r2 = m.parse_react("Thought: a\nAction: s[x]\nFinal Answer: y")
    assert r2["action"] == "s"
    with pytest.raises(ValueError):
        m.parse_react("Thought: hmm")
