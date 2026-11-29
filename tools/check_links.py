"""Check that every external link in the curriculum resolves (run weekly in CI, or locally).

    python tools/check_links.py                 # print broken links, exit 1 if any
    python tools/check_links.py --report out.md

Some sites refuse automated requests (403/429). Those are reported as "check by hand", not as failures.
"""
from __future__ import annotations

import argparse
import re
import sys
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LINK = re.compile(r"\]\((https?://[^)\s]+)\)")
FILES = ["content", "README.md", "projects/README.md"]


def links() -> dict[str, set[str]]:
    out: dict[str, set[str]] = {}
    for f in FILES:
        p = ROOT / f
        for md in ([p] if p.is_file() else p.rglob("*.md")):
            for u in LINK.findall(md.read_text(encoding="utf-8")):
                out.setdefault(u, set()).add(str(md.relative_to(ROOT)))
    return out


def status(url: str) -> tuple[str, int | str]:
    req = urllib.request.Request(url, method="GET", headers={"User-Agent": "Mozilla/5.0 (agent-lab link check)"})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return url, r.status
    except urllib.error.HTTPError as e:
        return url, e.code
    except Exception as e:  # noqa: BLE001 - report any network failure
        return url, type(e).__name__


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--report")
    a = ap.parse_args()
    found = links()
    with ThreadPoolExecutor(8) as ex:
        results = dict(ex.map(status, sorted(found)))
    broken = {u: s for u, s in results.items() if s in (404, 410) or isinstance(s, str)}
    manual = {u: s for u, s in results.items() if s in (401, 403, 429)}
    lines = [f"# Link check: {len(found)} links, {len(broken)} broken, {len(manual)} to check by hand", ""]
    for title, group in (("Broken", broken), ("Check by hand (site blocks bots)", manual)):
        if group:
            lines += [f"## {title}", ""] + [f"- {u} → {s} (in {', '.join(sorted(found[u]))})" for u, s in group.items()]
            lines.append("")
    text = "\n".join(lines)
    print(text)
    if a.report:
        Path(a.report).write_text(text, encoding="utf-8")
    return 1 if broken else 0


if __name__ == "__main__":
    sys.exit(main())
