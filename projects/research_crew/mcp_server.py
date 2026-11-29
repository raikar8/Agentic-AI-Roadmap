"""Expose ResearchCrew tools as an MCP server (official SDK) so Claude Code / Claude Desktop can use them.

    pip install mcp
    python -m projects.research_crew.mcp_server                       # stdio server
    claude mcp add research-crew -- python -m projects.research_crew.mcp_server   (run from the repo root)

Check the current SDK API in its README if anything here has moved; the tool functions themselves are plain Python.
"""
from __future__ import annotations

import json
from pathlib import Path

from .sources import FixtureSource
from .state import ResearchState

STATE = Path("runs/research_crew/state.json")
_src = FixtureSource()


def search_papers(query: str, limit: int = 5) -> str:
    """Search the paper index (fixture corpus offline) and return id, title, year as JSON."""
    return json.dumps([{"id": p.id, "title": p.title, "year": p.year} for p in _src.search(query, limit)])


def get_card(paper_id: str) -> str:
    """Return the Explainer's paper card for a paper id from the current research state."""
    if not STATE.exists():
        return "No research state yet — run the crew first."
    st = ResearchState.load(STATE)
    c = st.cards.get(paper_id)
    return json.dumps(c.to_dict(), indent=1) if c else f"No card for {paper_id}."


def check_citation(paper_id: str) -> str:
    """Say whether a paper id exists in the research state (use before citing anything)."""
    if not STATE.exists():
        return "unknown (no state)"
    return "exists" if paper_id in ResearchState.load(STATE).papers else "NOT FOUND — do not cite"


def main() -> None:
    from mcp.server.fastmcp import FastMCP     # official Python SDK
    server = FastMCP("research-crew")
    for fn in (search_papers, get_card, check_citation):
        server.tool()(fn)
    server.run()


if __name__ == "__main__":
    main()
