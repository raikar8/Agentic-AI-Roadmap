"""Text-mode mock interview.

    python -m projects.voice_coach.run                    # interactive: type answers, empty line = skip
    python -m projects.voice_coach.run --answers my.txt   # one answer per paragraph (blank-line separated)
    python -m projects.voice_coach.run --claude           # Claude as the interviewer (needs ANTHROPIC_API_KEY)
Writes runs/voice_coach/feedback.md.
"""
import argparse
from pathlib import Path

from .coach import Coach, sample_plan


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=4)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--answers")
    ap.add_argument("--claude", action="store_true")
    a = ap.parse_args()
    llm = None
    if a.claude:
        from agentlab.llm import AnthropicLLM
        llm = AnthropicLLM(effort="low")
    coach = Coach(sample_plan(a.n, a.seed), llm)
    scripted = [p.strip() for p in Path(a.answers).read_text(encoding="utf-8").split("\n\n")] if a.answers else None
    print("Interviewer:", coach.turn(""))
    while not coach.done:
        if scripted is None:
            said = input("You: ")
        else:
            said = scripted.pop(0) if scripted else "Let's move on."
            print("You:", said)
        print("Interviewer:", coach.turn(said or "I'm not sure, let's move on."))
    out = Path("runs/voice_coach")
    out.mkdir(parents=True, exist_ok=True)
    (out / "feedback.md").write_text(coach.report(), encoding="utf-8")
    print("\nFeedback written to", out / "feedback.md")


if __name__ == "__main__":
    main()
