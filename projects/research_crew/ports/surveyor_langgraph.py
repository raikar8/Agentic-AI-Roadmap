"""Week 7: the Surveyor as a LangGraph state graph with a checkpointer and a human interrupt before the survey
table is accepted (pip install langgraph). Check the LangGraph docs for the current API names if needed.

Nodes: expand → search → rank → (interrupt: approve) → table. Durable: re-running with the same thread_id resumes.
"""
from typing import TypedDict

from .. import surveyor
from ..sources import FixtureSource

SRC = [FixtureSource()]


class S(TypedDict, total=False):
    question: str
    queries: list
    found: list
    top: list
    rows: list


def build():
    from langgraph.checkpoint.memory import MemorySaver
    from langgraph.graph import END, StateGraph

    g = StateGraph(S)
    g.add_node("expand", lambda s: {"queries": surveyor.expand_queries(s["question"])})
    g.add_node("search", lambda s: {"found": [p.__dict__ for p in surveyor.search_all(s["queries"], SRC)]})
    g.add_node("rank", lambda s: {"top": [p.id for p in surveyor.rank([SRC[0].get(d["id"]) for d in s["found"]], s["question"], SRC)]})
    g.add_node("table", lambda s: {"rows": surveyor.survey_table([SRC[0].get(i) for i in s["top"]])})
    g.set_entry_point("expand")
    g.add_edge("expand", "search")
    g.add_edge("search", "rank")
    g.add_edge("rank", "table")
    g.add_edge("table", END)
    return g.compile(checkpointer=MemorySaver(), interrupt_before=["table"])


if __name__ == "__main__":
    app = build()
    cfg = {"configurable": {"thread_id": "survey-1"}}
    app.invoke({"question": "complex-spectrum speech enhancement"}, cfg)      # pauses before 'table'
    print("paused; top ids:", app.get_state(cfg).values["top"])
    print(app.invoke(None, cfg)["rows"][:3])                                # human approved → resume
