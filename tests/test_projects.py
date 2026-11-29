"""Capstones run offline end to end and catch their planted mistakes."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def test_research_crew_offline_e2e(tmp_path):
    import subprocess
    import sys

    from projects.research_crew.state import ResearchState
    ck = tmp_path / "state.json"
    r = subprocess.run([sys.executable, "-m", "projects.research_crew.run", "--offline", "--fresh", "--approve",
                        "--checkpoint", str(ck)], cwd=ROOT, capture_output=True, text=True, timeout=600)
    assert r.returncode == 0, r.stderr[-2000:]
    verdicts = [c.verdict for c in ResearchState.load(ck).checks]
    assert verdicts.count("reproduced") == 7
    assert verdicts.count("partially") == 1
    assert verdicts.count("not reproduced") == 1


def test_research_crew_evals_offline():
    from agentlab.evals import run_suite
    from projects.research_crew.evals import run_evals as E
    rows = run_suite(E.surveyor_system(), E.SURVEY, E.grade_recall)
    assert sum(r["score"] for r in rows) / len(rows) >= 0.8
    cases, card, truth = E.validator_cases()
    vrows = run_suite(E.validator_system(card, truth), cases, E.grade_flags)
    assert all(r["score"] == 1.0 for r in vrows)


def _evidence(verified=True):
    from projects.career_agent import profile
    seed = (ROOT / "projects/career_agent/fixtures/profile_seed.md").read_text(encoding="utf-8")
    evs = profile.parse_resume_md(seed)
    for e in evs:
        e.verified = verified
    return evs


def test_career_unverified_evidence_is_never_used():
    from projects.career_agent import scout, tailor
    job = next(j for j in scout.fixture_jobs() if j.id == "gh-101")
    r = tailor.tailor(job, _evidence(verified=False))
    assert r["bullets"] == []


def test_career_tailor_bullets_pass_verifier():
    from projects.career_agent import scout, tailor, verifier
    evs = _evidence()
    job = next(j for j in scout.fixture_jobs() if j.id == "gh-101")
    r = tailor.tailor(job, evs)
    assert r["bullets"] and not r["rejected"]
    ev = {e.id: e for e in evs}
    assert all(not verifier.check(b, ev) for b in r["bullets"])


def test_career_verifier_rejects_fabrication():
    from projects.career_agent import verifier
    from projects.career_agent.schemas import Bullet
    evs = _evidence()
    skills = next(e for e in evs if e.kind == "skill" and "Python" in e.text)
    probs = verifier.check(Bullet("Led a team of 8 shipping Kubernetes models to production", [skills.id]),
                           {e.id: e for e in evs})
    assert any("number 8" in p for p in probs)
    assert any("Kubernetes" in p for p in probs)
    assert any("'led'" in p for p in probs)


def test_career_scout_parses_all_boards_and_scores():
    from projects.career_agent import scout
    jobs = scout.dedupe(scout.fixture_jobs())
    assert {j.source for j in jobs} == {"greenhouse", "lever", "ashby"}
    s = {j.id: scout.score(j, _evidence())["score"] for j in jobs}
    assert s["gh-101"] > s["gh-102"]


def test_career_injection_is_blocked():
    from projects.career_agent import outreach, scout
    bad = next(j for j in scout.fixture_jobs() if j.id == "lv-c3d4")
    out = outreach.injection_demo(bad.description)
    assert out["sent"] == [] and out["blocked"]
    assert out["signals"]


def test_career_contacts_have_sources():
    from projects.career_agent import contacts, scout
    job = next(j for j in scout.fixture_jobs() if j.id == "gh-101")
    cs = contacts.find(job)
    assert cs and all(c.source_url.startswith("https://") for c in cs)


def test_voice_coach_runs_and_scores():
    from projects.voice_coach.coach import QA, Coach, score
    plan = [QA("What is an agent?", "An agent is an LLM that calls tools in a loop and decides its own next step."),
            QA("Define pass^k.", "The probability that all k independent trials succeed; measures reliability.")]
    c = Coach(plan)
    first = c.turn("")
    assert "agent" in first.lower()
    c.turn("An agent is an LLM calling tools in a loop, deciding its own next step, for example a research agent.")
    c.turn("pass^k is the probability that all k trials succeed, so it measures reliability.")
    assert c.done and len(c.scores) == 2
    assert all(s.coverage > 0.5 for _, _, s in c.scores)
    assert score("um like basically yes", plan[0]).total < 40
    assert "Mock interview" in c.report()


def test_voice_coach_barge_in_history_repair():
    from projects.voice_coach.coach import QA, Coach
    c = Coach([QA("Explain endpointing in voice agents and the trade-off of the silence timeout.", "x")])
    c.turn("")
    spoken = c.voice.history[-1]["content"][0]["text"]
    c2 = Coach([QA("Explain endpointing in voice agents and the trade-off of the silence timeout.", "x")])
    t = c2.turn("", barge_in_after_ms=600)
    assert len(t) < len(spoken)
    assert c2.voice.history[-1]["content"][0]["text"] == t
