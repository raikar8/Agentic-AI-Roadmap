"""
title: Cut the lethal trifecta with taint tracking
week: 9
day: 2
level: medium
time: 45
tags: security, prompt-injection, guards
core: yes

Implement a policy engine for tool calls. `Policy(untrusted_sources, outbound, needs_approval, allowed_domains)`:
sets of tool names (`untrusted_sources`: tools whose results come from the outside world; `outbound`: tools that send
data out; `needs_approval`: tools that need a human yes) and a set of allowed email/URL domains.

`decide(call, state, approver) -> (allowed: bool, reason: str)` where `call = {"name", "args"}` and `state` is a dict
shared across the run:

1. If `call["name"]` is outbound and `state.get("tainted")` → deny with a reason containing `"untrusted"` —
   **unless** the approver approves it (approver(call) → True), in which case allow with reason `"approved"`.
2. If an outbound call has an `args["to"]` or `args["url"]` whose domain (text after `@`, or the URL host) is not
   in `allowed_domains` (exact match or subdomain) → deny, reason contains `"domain"`. This check applies even if a
   human approved.
3. If the tool needs approval and isn't approved yet → ask the approver; deny with `"declined"` if it says no.
4. Otherwise allow with reason `"ok"`.

`after(call, state)` — mark `state["tainted"] = True` after any untrusted-source tool runs.
"""


from urllib.parse import urlparse



class Policy:
    def __init__(self, untrusted_sources, outbound, needs_approval, allowed_domains):
        self.untrusted, self.outbound = set(untrusted_sources), set(outbound)
        self.needs_approval, self.domains = set(needs_approval), {d.lower() for d in allowed_domains}

    def decide(self, call, state, approver):
        raise NotImplementedError  # TODO: implement

    def after(self, call, state):
        raise NotImplementedError  # TODO: implement


def _domain(v):
    raise NotImplementedError  # TODO: implement
