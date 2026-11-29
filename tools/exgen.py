"""Write exercises/<key>.py (stub), solutions/<key>.py and tests/exercises/test_<key>.py from a spec dict.

Each entry: meta (title, week, day, level, time, tags, core), spec (markdown), header (imports), funcs: list of
(signature_line, solution_body). The stub gets `raise NotImplementedError` bodies; the solution gets the bodies.
"""
from __future__ import annotations

import textwrap
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def write(key: str, meta: dict, spec: str, header: str, funcs: list[tuple[str, str]], test: str, extra: str = "") -> None:
    head = "\n".join(f"{k}: {v}" for k, v in meta.items())
    doc = f'"""\n{head}\n\n{textwrap.dedent(spec).strip()}\n"""\n'
    hdr = textwrap.dedent(header).strip()
    stub_parts, sol_parts = [doc, hdr, ""], [doc, hdr, ""]
    if extra:
        stub_parts.append(textwrap.dedent(extra).strip() + "\n")
        sol_parts.append(textwrap.dedent(extra).strip() + "\n")
    for sig, body in funcs:
        sig = textwrap.dedent(sig).strip()
        stub_parts.append(f"{sig}\n    raise NotImplementedError  # TODO: implement\n")
        sol_parts.append(f"{sig}\n{textwrap.indent(textwrap.dedent(body).strip(), '    ')}\n")
    (ROOT / "exercises" / f"{key}.py").write_text("\n\n".join(stub_parts).rstrip() + "\n", encoding="utf-8")
    (ROOT / "solutions" / f"{key}.py").write_text("\n\n".join(sol_parts).rstrip() + "\n", encoding="utf-8")
    t = "from helpers import key_of, load\n\nm = load(key_of(__file__))\n\n" + textwrap.dedent(test).strip() + "\n"
    (ROOT / "tests" / "exercises" / f"test_{key}.py").write_text(t, encoding="utf-8")
