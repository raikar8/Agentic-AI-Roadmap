"""Insert the class-based reference solutions (exgen writes stubs for classes into both files)."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CLASSES = {'w09_taint_guard': 'class Policy:\n    def __init__(self, untrusted_sources, outbound, needs_approval, allowed_domains):\n        self.untrusted, self.outbound = set(untrusted_sources), set(outbound)\n        self.needs_approval, self.domains = set(needs_approval), {d.lower() for d in allowed_domains}\n\n    def _domain_ok(self, call):\n        for k in ("to", "url"):\n            if k in call.get("args", {}):\n                d = _domain(call["args"][k])\n                if not any(d == a or d.endswith("." + a) for a in self.domains):\n                    return False\n        return True\n\n    def decide(self, call, state, approver):\n        name = call["name"]\n        approved = False\n        if name in self.outbound and state.get("tainted"):\n            if not approver(call):\n                return False, "untrusted content was read in this run; outbound action needs approval"\n            approved = True\n        if name in self.outbound and not self._domain_ok(call):\n            return False, "domain not on the allowlist"\n        if name in self.needs_approval and not approved:\n            if not approver(call):\n                return False, "declined"\n            approved = True\n        return True, "approved" if approved else "ok"\n\n    def after(self, call, state):\n        if call["name"] in self.untrusted:\n            state["tainted"] = True\n\n\n\ndef _domain(v):\n    v = str(v)\n    if "@" in v and "://" not in v:\n        return v.rsplit("@", 1)[1].lower()\n    return (urlparse(v).hostname or "").lower()\n', 'w09_retry_idempotent': 'class IdempotentSender:\n    def __init__(self, send):\n        self._send, self.receipts = send, {}\n\n    def send(self, key, payload):\n        if key not in self.receipts:\n            self.receipts[key] = self._send(payload)\n        return self.receipts[key]\n', 'w10_sentence_chunker': 'class Chunker:\n    def __init__(self, min_chars=12):\n        self.min_chars, self.buf = min_chars, ""\n\n    def feed(self, token):\n        self.buf += token\n        out = []\n        while True:\n            cut = None\n            for m in re.finditer(r"[.!?](?=\\s)", self.buf):\n                end = m.end()\n                before = self.buf[:end].lower().split()\n                if before and before[-1] in ABBREV:\n                    continue\n                if len(self.buf[:end].strip()) >= self.min_chars:\n                    cut = end\n                    break\n            if cut is None:\n                break\n            out.append(self.buf[:cut].strip())\n            self.buf = self.buf[cut:]\n        return out\n\n    def flush(self):\n        rest, self.buf = self.buf.strip(), ""\n        return [rest] if rest else []\n\n', 'w06_blackboard': 'class Blackboard:\n    def __init__(self, owners):\n        self.owners = dict(owners)\n        self.values = {f: None for f in owners}\n        self.log = []\n\n    def write(self, agent, field, value):\n        if field not in self.owners:\n            raise KeyError(field)\n        if self.owners[field] != agent:\n            raise PermissionError(f"{agent} may not write {field} (owner: {self.owners[field]})")\n        self.values[field] = value\n        self.log.append([agent, field])\n\n    def read(self, field):\n        return self.values[field]\n\n    def save(self, path):\n        Path(path).write_text(json.dumps({"values": self.values, "log": self.log}))\n\n    @classmethod\n    def load(cls, path, owners):\n        d = json.loads(Path(path).read_text())\n        bb = cls(owners)\n        bb.values.update(d["values"])\n        bb.log = d["log"]\n        return bb\n'}


def fill(key, cls_src):
    p = ROOT / "solutions" / f"{key}.py"
    s = p.read_text(encoding="utf-8")
    start = s.index("class ")
    marker = "raise NotImplementedError  # TODO: implement"
    last = s.rindex(marker) + len(marker)
    tail = s[last:]
    tail = tail.split("\n", 1)[1] if "\n" in tail else ""
    p.write_text(s[:start] + cls_src.rstrip() + "\n" + tail, encoding="utf-8")


if __name__ == "__main__":
    for k, v in CLASSES.items():
        fill(k, v)
    print("filled", len(CLASSES))
