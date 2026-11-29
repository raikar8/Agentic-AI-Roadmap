"""Week 8 eval harness for ResearchCrew (offline by default).

    python -m projects.research_crew.evals.run_evals            # offline: deterministic, so trials agree
    python -m projects.research_crew.evals.run_evals --claude   # Claude expands queries; run 3 trials, read the CIs

Surveyor: recall@10 against relevance labels (10 phrasings of 3 questions).
Validator: does it flag exactly the planted discrepancies (5 cases with perturbed run values)?
"""
import argparse
import json
from dataclasses import replace

from agentlab.evals import Case, bootstrap_ci, pass_hat_k, run_suite
from agentlab.retrieval import recall_at_k

from .. import surveyor, validator
from ..explainer import card_from_text
from ..schemas import RunRecord
from ..sources import FIXTURES, FixtureSource

REL = json.loads((FIXTURES / "corpus.json").read_text(encoding="utf-8"))["relevance"]
PHRASINGS = {
    "complex-spectrum speech enhancement": ["complex-spectrum speech enhancement", "complex spectral masking for denoising speech",
                                            "phase-aware DNN speech enhancement", "complex ratio mask enhancement"],
    "wiener gain a priori snr estimation": ["wiener gain a priori snr estimation", "decision-directed a priori SNR",
                                            "statistical spectral gain for noise reduction"],
    "low-latency speech enhancement for hearing devices and embedded": [
        "low-latency speech enhancement for hearing devices and embedded", "real-time denoising on hearing aids",
        "embedded low-complexity speech enhancement"],
}
SURVEY = [Case(f"s{i:02d}", q, REL[base], ("surveyor",)) for i, (base, qs) in
          enumerate(((b, q) for b, qq in PHRASINGS.items() for q in qq)) for q in [qs]]


def surveyor_system(llm=None):
    src = [FixtureSource()]
    return lambda q: [p.id for p in surveyor.run(q, src, llm)[0]]


def grade_recall(c: Case, out) -> float:
    return recall_at_k(out, set(c.expected), 10)


def validator_cases() -> tuple[list[Case], object, list[RunRecord]]:
    card = card_from_text((FIXTURES / "toy_paper.md").read_text(encoding="utf-8"), "toy.0001")
    truth = [RunRecord("toy.0001", r.method, r.condition, r.metric, r.value, 0.05, [0, 1, 2], [], "official code")
             for r in card.reported]                                   # a 'perfect' reproduction
    cases = []
    for i, (j, delta) in enumerate([(0, 0.0), (1, 2.0), (3, -0.5), (5, 4.0), (7, 0.2)]):
        cases.append(Case(f"v{i}", json.dumps({"index": j, "delta": delta}),
                          {"flag": abs(delta) > 0.3, "where": card.reported[j].where}, ("validator",)))
    return cases, card, truth


def validator_system(card, truth):
    def run(spec: str):
        s = json.loads(spec)
        runs = list(truth)
        runs[s["index"]] = replace(runs[s["index"]], value=runs[s["index"]].value + s["delta"])
        return [c.where for c in validator.compare(card, runs) if c.verdict != "reproduced"]
    return run


def grade_flags(c: Case, out) -> float:
    return float((c.expected["where"] in out) == c.expected["flag"] and len(out) <= 1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--claude", action="store_true")
    ap.add_argument("--trials", type=int, default=1)
    a = ap.parse_args()
    llm = None
    if a.claude:
        from agentlab.llm import AnthropicLLM
        llm = AnthropicLLM(effort="low")
    rows = run_suite(surveyor_system(llm), SURVEY, grade_recall, a.trials)
    scores = [r["score"] for r in rows]
    _, lo, hi = bootstrap_ci(scores)
    print(f"Surveyor recall@10: mean {sum(scores) / len(scores):.2f}  95% CI [{lo:.2f}, {hi:.2f}]  n={len(scores)}")
    cases, card, truth = validator_cases()
    vrows = run_suite(validator_system(card, truth), cases, grade_flags, a.trials)
    by = {}
    for r in vrows:
        by.setdefault(r["case"], []).append(r["score"] == 1.0)
    print(f"Validator: {sum(all(v) for v in by.values())}/{len(by)} cases correct on every trial "
          f"(pass^{a.trials} ≈ {sum(pass_hat_k(len(v), sum(v), a.trials) for v in by.values()) / len(by):.2f})")


if __name__ == "__main__":
    main()
