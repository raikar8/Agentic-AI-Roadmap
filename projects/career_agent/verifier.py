"""No-fabrication checks for resume bullets (code first; a calibrated judge can be added on top)."""
from __future__ import annotations

import re

from .schemas import Bullet, Evidence

TERMS = ["PyTorch", "TensorFlow", "C++", "ONNX", "Kubernetes", "AEC", "Whisper", "Pipecat", "LiveKit", "LangGraph",
         "Android", "MCP", "Streamlit", "ITU-T", "KEMAR"]
OVERSTATEMENT = {"led": ["led", "lead"], "managed": ["managed", "manager"], "architected": ["architect"],
                 "owned": ["owned", "owner"], "shipped": ["shipped", "production", "deployed"]}


def check(b: Bullet, evidence: dict[str, Evidence]) -> list[str]:
    probs = []
    if not b.cites:
        return ["no evidence cited"]
    texts = []
    for c in b.cites:
        e = evidence.get(c)
        if e is None:
            probs.append(f"unknown evidence {c}")
        elif not e.verified:
            probs.append(f"unverified evidence {c}")
        else:
            texts.append(e.text)
    blob = " ".join(texts).lower()
    for n in re.findall(r"\d+(?:\.\d+)?", b.text):
        if n not in re.findall(r"\d+(?:\.\d+)?", blob):
            probs.append(f"number {n} not in evidence")
    for t in TERMS:
        if re.search(r"(?<![\w])" + re.escape(t.lower()) + r"(?![\w])", b.text.lower()) and t.lower() not in blob:
            probs.append(f"term {t} not in evidence")
    for verb, roots in OVERSTATEMENT.items():
        if re.search(rf"\b{verb}\b", b.text.lower()) and not any(r in blob for r in roots):
            probs.append(f"'{verb}' overstates the evidence")
    return probs
