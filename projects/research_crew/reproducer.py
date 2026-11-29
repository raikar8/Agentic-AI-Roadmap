"""A3 — Reproducer: start from the official code when it exists, run it in the sandbox for every reported
condition with several seeds, and record exactly what was run. Re-implementation is the marked fallback."""
from __future__ import annotations

import json
import re
from pathlib import Path

from .sandbox import run_python
from .schemas import PaperCard, RunRecord

HERE = Path(__file__).resolve().parent
METHOD_ARG = {"spectral subtraction": "spectral_subtraction", "wiener (ml)": "wiener_ml", "wiener (dd": "wiener_dd"}


def locate_code(card: PaperCard) -> Path | None:
    """Official code if the card points to something we can run locally (fixture) — live: clone the repo URL."""
    if card.code_url and not card.code_url.startswith("http"):
        p = (HERE / card.code_url).resolve()
        return p if p.exists() else None
    return None


def method_arg(name: str) -> str | None:
    n = name.lower()
    return next((v for k, v in METHOD_ARG.items() if n.startswith(k)), None)


def plan_runs(card: PaperCard) -> list[tuple[str, str, float]]:
    """(method name in paper, CLI method arg, input SNR) for every reported number."""
    out = []
    for r in card.reported:
        arg = method_arg(r.method)
        snr = re.search(r"-?\d+(?:\.\d+)?", r.condition)
        if arg and snr:
            out.append((r.method, arg, float(snr.group())))
    return out


def reproduce(card: PaperCard, seeds=(0, 1, 2), timeout: float = 300) -> list[RunRecord]:
    code = locate_code(card)
    if code is None:
        raise FileNotFoundError("no runnable official code; write a re-implementation and mark based_on accordingly")
    records = []
    for paper_method, arg, snr in plan_runs(card):
        args = ["--method", arg, "--snr", str(snr), "--seeds", *map(str, seeds), "--json"]
        if "alpha" in card.hyperparameters and arg == "wiener_dd":
            args += ["--alpha", str(card.hyperparameters["alpha"])]
        res = run_python(code, args, timeout=timeout)
        if res.returncode != 0:
            records.append(RunRecord(card.paper_id, paper_method, f"{snr:g} dB", "SNR improvement (dB)", float("nan"),
                                     float("nan"), list(seeds), ["python", code.name, *args], "official code",
                                     res.stderr[-2000:]))
            continue
        out = json.loads(res.stdout.strip().splitlines()[-1])
        records.append(RunRecord(card.paper_id, paper_method, f"{snr:g} dB", "SNR improvement (dB)",
                                 round(out["snr_improvement_db"], 3), round(out["std"], 3), list(seeds),
                                 ["python", code.name, *args], "official code"))
    return records
