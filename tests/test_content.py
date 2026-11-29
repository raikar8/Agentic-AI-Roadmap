"""Content integrity: reading list, exercises, Claude track, glossary, links."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def test_reading_list_covers_every_week():
    from agentprep import papers, plan
    secs = {p.section for p in papers.all_papers()}
    assert {f"W{w}" for w in range(1, plan.TOTAL_WEEKS + 1)} <= secs


def test_every_exercise_has_solution_and_test():
    from agentprep import content
    exs = [e for w in range(1, 13) for e in content.exercises_for(w)]
    assert len(exs) >= 30
    for e in exs:
        key = e.key if hasattr(e, "key") else e
        assert (ROOT / "solutions" / f"{key}.py").exists(), key
        assert (ROOT / "tests" / "exercises" / f"test_{key}.py").exists(), key


def test_claude_track_has_twelve_modules():
    from agentprep import content
    mods = content.claude_modules()
    assert sorted(mods) == list(range(1, 13))
    assert all(m.title and m.body for m in mods.values())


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


def test_glossary_weeks_in_range():
    from agentprep.glossary import TERMS
    assert len(TERMS) >= 80
    assert all(1 <= w <= 12 for _, w in TERMS.values())


def test_sources_titles_used_in_labs_exist():
    from agentprep import papers
    known = set(papers.by_title())
    for f in (ROOT / "app_pages" / "labs").glob("*.py"):
        m = re.search(r"sources\(\[(.*?)\]\)", f.read_text(encoding="utf-8"), re.S)
        if m:
            for t in re.findall(r'"([^"]+)"', m.group(1)):
                assert t in known, (f.name, t)


def test_no_speech_lab_leftovers():
    bad = re.compile(r"26 weeks|Android capstone|speechprep|SPEECHLAB_")
    for f in list((ROOT / "app_pages").rglob("*.py")) + list((ROOT / "agentprep").glob("*.py")) + [ROOT / "streamlit_app.py"]:
        assert not bad.search(f.read_text(encoding="utf-8")), f
