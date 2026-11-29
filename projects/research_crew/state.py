"""The ResearchCrew blackboard: typed shared state with one writer per field, saved as a JSON checkpoint."""
from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from pathlib import Path

from .schemas import Check, Idea, PaperCard, Paper, RunRecord

OWNERS = {"papers": "surveyor", "survey": "surveyor", "cards": "explainer", "runs": "reproducer",
          "checks": "validator", "ideas": "novelty", "draft": "writer"}


@dataclass
class ResearchState:
    question: str
    papers: dict = field(default_factory=dict)      # id -> Paper
    survey: list = field(default_factory=list)      # rows (dicts)
    cards: dict = field(default_factory=dict)       # id -> PaperCard
    runs: list = field(default_factory=list)        # RunRecord
    checks: list = field(default_factory=list)      # Check
    ideas: list = field(default_factory=list)       # Idea
    draft: dict = field(default_factory=dict)       # section -> text
    done: list = field(default_factory=list)        # completed stages
    log: list = field(default_factory=list)         # [agent, field]

    def write(self, agent: str, name: str, value) -> None:
        if OWNERS.get(name) != agent:
            raise PermissionError(f"{agent} may not write '{name}' (owner: {OWNERS.get(name)})")
        setattr(self, name, value)
        self.log.append([agent, name])

    def save(self, path: str | Path) -> None:
        d = asdict(self)
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        Path(path).write_text(json.dumps(d, indent=1), encoding="utf-8")

    @classmethod
    def load(cls, path: str | Path) -> "ResearchState":
        d = json.loads(Path(path).read_text(encoding="utf-8"))
        st = cls(d["question"])
        st.papers = {k: Paper(**v) for k, v in d["papers"].items()}
        st.survey = d["survey"]
        st.cards = {k: PaperCard.from_dict(v) for k, v in d["cards"].items()}
        st.runs = [RunRecord(**r) for r in d["runs"]]
        st.checks = [Check(**c) for c in d["checks"]]
        st.ideas = [Idea(**i) for i in d["ideas"]]
        st.draft, st.done, st.log = d["draft"], d["done"], d["log"]
        return st
