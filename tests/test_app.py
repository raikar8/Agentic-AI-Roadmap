"""Open every page through the app's navigation and check it renders without exceptions."""
import os
import tempfile
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parent.parent
os.environ.setdefault("AGENTLAB_PROGRESS", str(Path(tempfile.mkdtemp()) / "progress.json"))


def _pages():
    from agentprep.plan import LABS
    from agentprep.ui import PAGES
    paths = [p for p in PAGES.values() if (ROOT / p).exists()]
    paths += [v[1] for v in LABS.values() if (ROOT / v[1]).exists()]
    return paths


def _run(path, state=None):
    at = AppTest.from_file(str(ROOT / "streamlit_app.py"), default_timeout=180)
    at.run()
    assert not at.exception, at.exception
    for k, v in (state or {}).items():
        at.session_state[k] = v
    at.switch_page(path)
    at.run()
    assert not at.exception, [e.message for e in at.exception]
    return at


@pytest.mark.parametrize("path", _pages())
def test_page_renders(path):
    _run(path)


def _sections():
    from agentprep import content
    return [(wk, d.day) for wk, w in content.weeks().items() for d in w.days]


@pytest.mark.parametrize("week,day", _sections())
def test_theory_section_renders(week, day):
    """Every theory day renders, including all its live figures and diagrams."""
    _run("app_pages/theory.py", {"theory_week": week, "theory_day": day})


def test_all_viz_keys_exist():
    import re

    from agentprep import content, figures
    used = set()
    for w in content.weeks().values():
        for d in w.days:
            used |= set(re.findall(r"```viz[ \t]+(\S+)", d.body))
        for q in w.questions:
            used |= set(re.findall(r"```viz[ \t]+(\S+)", q.answer))
    missing = used - set(figures.keys())
    assert not missing, missing


def test_weeks_complete():
    from agentprep import content, plan
    ws = content.weeks()
    assert sorted(ws) == list(range(1, plan.TOTAL_WEEKS + 1))
    for wk, w in ws.items():
        assert len(w.days) == 5, wk
        assert len(w.questions) >= 6, wk
        assert w.project, wk
        assert w.lab in plan.LABS, (wk, w.lab)
        assert {q.day for q in w.questions} == {1, 2, 3, 4, 5}, wk


def test_insights_logic():
    import datetime as dt

    from agentprep import content, insights, plan
    start = dt.date(2026, 12, 1)
    today = start + dt.timedelta(days=20)
    tasks = [t for t in plan.all_tasks() if plan.date_for(start, t.week, t.day) <= start + dt.timedelta(days=9)]
    data = {"done": {t.tid: (start + dt.timedelta(days=i % 14)).isoformat() for i, t in enumerate(tasks)},
            "cards": {}, "exercise_status": {"w01_loop_cost": {"ok": True}},
            "mocks": [{"date": "2026-12-15", "label": "W1", "pct": 0.3,
                       "scores": [[q.qid, 0] for q in content.all_questions() if q.week <= 3]}]}
    p = insights.pace(data, start, today)
    assert p["behind"] > 0 and p["done"] == len(tasks) and p["projected_finish"] is not None
    weak = insights.weak_topics(data)
    assert weak and weak[0]["avg"] == 0
    acts = insights.next_actions(data, start, today)
    assert any("Weakest topic" in a for a in acts)
    ex = insights.export(data, start, today)
    assert ex["exercises_passed"] == ["w01_loop_cost"] and len(ex["weekly"]) == 12
