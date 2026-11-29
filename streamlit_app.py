"""Agent Lab — a 12-week, day-by-day course in agentic AI, from "what is an agent?" to production voice agents:
the agent loop, tools, RAG, memory, multi-agent systems, MCP, evals, security and real-time voice, with three
capstones (ResearchCrew, CareerAgent, a voice mock-interview coach) and a step-by-step Claude track.

Run from the repository root:
    streamlit run streamlit_app.py
"""
import streamlit as st

from agentprep import __version__
from agentprep.content import ROOT
from agentprep.plan import LABS
from agentprep.ui import PAGES

st.set_page_config(page_title="Agent Lab", page_icon=":material/smart_toy:", layout="wide")


def page(key: str, title: str, icon: str, **kw):
    return st.Page(PAGES[key], title=title, icon=icon, **kw) if (ROOT / PAGES[key]).exists() else None


sections = {
    "Daily": [
        page("today", "Today", ":material/today:", default=True),
        page("roadmap", "Roadmap", ":material/map:"),
        page("review", "Review (spaced repetition)", ":material/replay:"),
        page("mock", "Self-test & mock interview", ":material/timer:"),
        page("errorlog", "Error log", ":material/bug_report:"),
        page("insights", "Insights", ":material/insights:"),
    ],
    "Learn": [
        page("theory", "Theory by week", ":material/menu_book:"),
        page("exercises", "Coding exercises", ":material/code:"),
        page("papers", "Papers", ":material/article:"),
        page("glossary", "Glossary", ":material/dictionary:"),
    ],
    "Deep dives": [
        page("automation", "From vibe coding to autonomous agents", ":material/stairs:"),
        page("toolbox", "Industry toolbox (Nov 2026)", ":material/construction:"),
        page("design", "System-design bank", ":material/architecture:"),
    ],
    "Build": [
        page("projects", "Capstone projects", ":material/build:"),
        page("claude", "Claude, step by step", ":material/smart_toy:"),
    ],
    "In a hurry?": [
        page("crash", "Crash course in a week", ":material/rocket_launch:"),
    ],
    "Labs": [st.Page(path, title=title, icon=":material/science:", url_path=f"lab_{key}")
             for key, (title, path, _) in LABS.items() if (ROOT / path).exists()],
    "Setup": [page("settings", "Settings & data", ":material/settings:")],
}
st.sidebar.caption(f"Agent Lab v{__version__}")
pages = {name: [p for p in ps if p is not None] for name, ps in sections.items()}
st.navigation({k: v for k, v in pages.items() if v}).run()
