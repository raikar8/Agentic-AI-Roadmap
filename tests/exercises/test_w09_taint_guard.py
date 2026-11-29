from helpers import key_of, load

m = load(key_of(__file__))

def test_trifecta_is_cut():
    pol = m.Policy({"read_job_post"}, {"send_email"}, {"send_email"}, {"mycompany.com"})
    st = {}
    yes, no = (lambda c: True), (lambda c: False)
    email = {"name": "send_email", "args": {"to": "me@mycompany.com", "body": "hi"}}
    assert m.Policy.decide(pol, email, st, yes) == (True, "approved") or pol.decide(email, st, yes)[0]
    pol.after({"name": "read_job_post", "args": {}}, st)
    assert st["tainted"]
    ok, why = pol.decide(email, st, no)
    assert not ok and "untrusted" in why
    ok, why = pol.decide({"name": "send_email", "args": {"to": "hr@evil.com"}}, st, yes)
    assert not ok and "domain" in why
    ok, why = pol.decide({"name": "search", "args": {}}, st, no)
    assert ok and why == "ok"

def test_approval_declined_before_taint():
    pol = m.Policy(set(), {"send_email"}, {"send_email"}, {"x.com"})
    assert pol.decide({"name": "send_email", "args": {"to": "a@x.com"}}, {}, lambda c: False) == (False, "declined")
    assert pol.decide({"name": "send_email", "args": {"to": "a@sub.x.com"}}, {}, lambda c: True)[0]
