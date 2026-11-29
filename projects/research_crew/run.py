"""CLI:  python -m projects.research_crew.run --offline --question "complex-spectrum speech enhancement" [--approve]"""
import argparse
from pathlib import Path

from . import crew


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--question", default="wiener gain a priori snr estimation")
    ap.add_argument("--offline", action="store_true", help="fixture corpus, no model calls")
    ap.add_argument("--checkpoint", default="runs/research_crew/state.json")
    ap.add_argument("--approve", action="store_true", help="approve the idea gate and write the draft")
    ap.add_argument("--fresh", action="store_true")
    a = ap.parse_args()
    cp = Path(a.checkpoint)
    if a.fresh and cp.exists():
        cp.unlink()
    llm = None
    if not a.offline:
        from agentlab import AnthropicLLM
        llm = AnthropicLLM()
    st = crew.run(a.question, cp, llm=llm, approve=(lambda s: True) if a.approve else None)
    print("done stages:", st.done)
    print(f"{len(st.papers)} papers · {len(st.runs)} runs · " +
          ", ".join(f"{v}: {sum(c.verdict == v for c in st.checks)}" for v in ("reproduced", "partially", "not reproduced")))
    for i in st.ideas:
        print(f"- [{i.novelty_flag}] {i.title}")
    out = cp.parent / "draft"
    out.mkdir(parents=True, exist_ok=True)
    for k, v in st.draft.items():
        (out / k).write_text(v, encoding="utf-8")
    if st.draft:
        print("draft written to", out)
    elif "novelty" in st.done:
        print("Paused at the idea gate. Review the ideas above, then re-run with --approve.")


if __name__ == "__main__":
    main()
