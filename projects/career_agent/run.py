"""CLI (offline fixtures by default):
    python -m projects.career_agent.run profile [--verify-all]
    python -m projects.career_agent.run scout
    python -m projects.career_agent.run tailor --job gh-101
    python -m projects.career_agent.run outreach --job gh-101
    python -m projects.career_agent.run injection-demo
"""
import argparse
from pathlib import Path

from . import contacts, outreach, profile, scout, tailor

OUT = Path("runs/career_agent")
SEED = Path(__file__).resolve().parent / "fixtures" / "profile_seed.md"


def load_profile(verify_all=False):
    p = OUT / "profile.json"
    if not p.exists():
        profile.save(profile.parse_resume_md(SEED.read_text(encoding="utf-8")), p)
    evs = profile.load(p)
    if verify_all:
        for e in evs:
            e.verified = True
        profile.save(evs, p)
    return evs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["profile", "scout", "tailor", "outreach", "injection-demo"])
    ap.add_argument("--job", default="gh-101")
    ap.add_argument("--offline", action="store_true", help="use fixture job boards (the default; live boards: see scout.py)")
    ap.add_argument("--verify-all", action="store_true", help="mark every seed claim verified (only after you read them!)")
    ap.add_argument("--locations", default="Pune,Bengaluru,Munich,Berlin,Tokyo,Seoul")
    a = ap.parse_args()
    evs = load_profile(a.verify_all)
    jobs = scout.dedupe(scout.fixture_jobs())
    if a.cmd == "profile":
        for e in evs:
            print(("✔" if e.verified else "·"), e.id, e.kind, "|", e.text[:90])
        print(f"{sum(e.verified for e in evs)}/{len(evs)} verified · edit {OUT / 'profile.json'} to verify claims")
    elif a.cmd == "scout":
        keep = [j for j in jobs if scout.keep(j, a.locations.split(","))]
        for j in sorted(keep, key=lambda j: -scout.score(j, evs)["score"]):
            s = scout.score(j, evs)
            print(f"{s['score']:5.1f}  {j.id:8s} {j.company:16s} {j.title} — {j.location}\n       {s['why']}; missing: {', '.join(s['missing']) or '-'}")
    else:
        job = next(j for j in jobs if j.id == a.job)
        if a.cmd == "tailor":
            r = tailor.tailor(job, evs)
            md = tailor.render_markdown("Aditya", job, r)
            OUT.mkdir(parents=True, exist_ok=True)
            (OUT / f"resume_{job.id}.md").write_text(md, encoding="utf-8")
            print(md)
            for b, probs in r["rejected"]:
                print("REJECTED:", b.text, probs)
        elif a.cmd == "outreach":
            tr = outreach.Tracker(OUT / "tracker.sqlite")
            for c in contacts.find(job):
                d = outreach.draft(c, job, evs)
                tr.upsert(d)
                print(f"--- draft to {c.name} ({c.role}; source: {c.source_url}) ---\n{d.body}\n")
            print("Drafts saved. Edit and send them yourself; the tracker is at", OUT / "tracker.sqlite")
        else:
            bad = next(j for j in jobs if j.id == "lv-c3d4")
            print(outreach.injection_demo(bad.description))


if __name__ == "__main__":
    main()
