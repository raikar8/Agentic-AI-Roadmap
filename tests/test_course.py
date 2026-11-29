"""Agent Lab–specific checks (the generic ones come from studylab.testing)."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def test_claude_track_files_referenced_exist():
    for rel in ["agentlab/examples/hello.py", "agentlab/examples/tool_loop.py", ".claude/hooks/protect_files.py",
                ".claude/settings.example.json", "skills/paper-card/SKILL.md", ".claude/agents/repro-reviewer.md"]:
        assert (ROOT / rel).exists(), rel


def test_week_project_files_exist():
    for rel in ["projects/research_crew/DESIGN.md", "projects/career_agent/DESIGN.md",
                "projects/research_crew/mcp_server.py", "projects/research_crew/ports/surveyor_agent_sdk.py",
                "projects/research_crew/ports/surveyor_langgraph.py", "projects/research_crew/evals/run_evals.py",
                "projects/voice_coach/coach.py"]:
        assert (ROOT / rel).exists(), rel


def test_lab_sources_are_in_the_reading_list():
    from studylab import papers
    known = set(papers.by_title())
    for f in (ROOT / "app_pages" / "labs").glob("*.py"):
        m = re.search(r"sources\(\[(.*?)\]\)", f.read_text(encoding="utf-8"), re.S)
        if m:
            for t in re.findall(r'"([^"]+)"', m.group(1)):
                assert t in known, (f.name, t)


def test_no_leftovers_from_other_courses():
    bad = re.compile(r"26 weeks|Android capstone|speechprep|SPEECHLAB_")
    for f in list((ROOT / "app_pages").rglob("*.py")) + list((ROOT / "agentprep").glob("*.py")) + [ROOT / "streamlit_app.py"]:
        assert not bad.search(f.read_text(encoding="utf-8")), f


def test_dated_facts_carry_a_date():
    """Prices and 'current' claims rot. Pages that state them must say when they were checked."""
    for rel in ["agentlab/cost.py", "content/deep/toolbox.md"]:
        text = (ROOT / rel).read_text(encoding="utf-8")
        assert re.search(r"\b20\d\d\b", text) and re.search(r"checked|as of", text, re.I), rel
