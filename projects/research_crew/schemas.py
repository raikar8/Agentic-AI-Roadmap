"""Typed records shared by the ResearchCrew agents (the blackboard's vocabulary)."""
from __future__ import annotations

from dataclasses import asdict, dataclass, field


@dataclass
class Paper:
    id: str
    title: str
    year: int
    venue: str = ""
    abstract: str = ""
    cites: list[str] = field(default_factory=list)
    code_url: str | None = None
    source: str = "fixture"


@dataclass
class ReportedNumber:
    metric: str
    condition: str        # e.g. "0 dB"
    method: str
    value: float
    where: str            # e.g. "Table 1, row 'Wiener (DD)', col '0 dB'"


@dataclass
class PaperCard:
    paper_id: str
    title: str
    task: str = ""
    method: str = ""
    equations: list[str] = field(default_factory=list)
    hyperparameters: dict = field(default_factory=dict)
    datasets: list[str] = field(default_factory=list)
    metrics: list[str] = field(default_factory=list)
    reported: list[ReportedNumber] = field(default_factory=list)
    code_url: str | None = None
    limitations: list[str] = field(default_factory=list)
    pseudocode: str = ""

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, d: dict) -> "PaperCard":
        d = dict(d)
        d["reported"] = [ReportedNumber(**r) for r in d.get("reported", [])]
        return cls(**d)


@dataclass
class RunRecord:
    paper_id: str
    method: str
    condition: str
    metric: str
    value: float
    std: float
    seeds: list[int]
    command: list[str]
    based_on: str          # "official code" | "re-implementation"
    log: str = ""


@dataclass
class Check:
    method: str
    condition: str
    reported: float
    reproduced: float | None
    tolerance: float
    verdict: str           # reproduced | partially | not reproduced | missing
    where: str = ""


@dataclass
class Idea:
    title: str
    hypothesis: str
    minimal_experiment: str
    risks: str
    prior_art: list[str] = field(default_factory=list)
    novelty_flag: str = "unclear"   # likely novel | close prior art | unclear
