"""
title: Resume fabrication checker
week: 9
day: 5
level: medium
time: 45
tags: career-agent, verification
core: yes

Implement `check_bullets(bullets, evidence) -> list[dict]` for the CareerAgent's tailor.

`evidence` maps id → `{"text": str, "verified": bool}`. Each bullet is `{"text": str, "cites": [ids]}`.
For every bullet return `{"text", "ok": bool, "problems": [str]}` with problems for:
* no citations → `"no evidence cited"`;
* a cited id that doesn't exist → `"unknown evidence <id>"`; exists but not verified → `"unverified evidence <id>"`;
* every **number** in the bullet (integers or decimals, with optional `%`, e.g. `41`, `2.5x` → `2.5`, `30%`) must
  appear in the text of at least one cited evidence → `"number <n> not in evidence"`;
* every **capitalised technical term** in the bullet from this list must appear (case-insensitive) in the cited
  evidence: the terms in `TERMS` → `"term <t> not in evidence"`.
"""


import re

TERMS = ['PyTorch', 'TensorFlow', 'C++', 'ONNX', 'Kubernetes', 'AEC', 'Whisper', 'Pipecat', 'LiveKit', 'LangGraph']



def check_bullets(bullets, evidence):
    out = []
    for b in bullets:
        probs = []
        cites = b.get("cites") or []
        if not cites:
            probs.append("no evidence cited")
        texts = []
        for c in cites:
            e = evidence.get(c)
            if e is None:
                probs.append(f"unknown evidence {c}")
            elif not e.get("verified"):
                probs.append(f"unverified evidence {c}")
            else:
                texts.append(e["text"])
        blob = " ".join(texts)
        ev_nums = set(re.findall(r"\d+(?:\.\d+)?", blob))
        for n in re.findall(r"\d+(?:\.\d+)?", b["text"]):
            if n not in ev_nums:
                probs.append(f"number {n} not in evidence")
        for t in TERMS:
            if t.lower() in b["text"].lower() and t.lower() not in blob.lower():
                probs.append(f"term {t} not in evidence")
        out.append({"text": b["text"], "ok": not probs, "problems": probs})
    return out
