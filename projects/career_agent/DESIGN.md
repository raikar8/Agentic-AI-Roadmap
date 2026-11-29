# CareerAgent — design doc (template, week 3; revisit every build day)

## Problem and non-goals
Find relevant voice/speech roles worldwide, tailor an honest resume per role, and draft outreach to the right person.
**Non-goals:** auto-applying; auto-sending messages; scraping LinkedIn or any site against its terms; guessing emails.

## Components and autonomy level
| Stage | Component | Autonomy | Side effects |
|---|---|---|---|
| Profile | resume Markdown + public GitHub → Evidence (you set `verified`) | L1 operator | none |
| Scout | Greenhouse / Lever / Ashby public job-board APIs → normalise → dedupe → filter → explained score | L3 | none (read-only) |
| Tailor | requirements → matched verified evidence → bullets that cite evidence → verifier | L2 | writes resume file |
| Contacts | public, professional info published for that purpose, each with a source URL | L2 | none |
| Outreach | drafts saved to SQLite tracker; **you edit and send** | L1 | none by default |

## Guards (enforced in code, not in the prompt)
`no_exfiltration_after_untrusted` (after reading a job post, outbound tools are off) · `require_approval` on any send ·
`rate_limit` · fabrication verifier (numbers, tools and seniority verbs must appear in cited verified evidence).

## Privacy
Store the minimum: name, role, company, why, source URL. No personal emails, phone numbers or home locations.
Your own salary/phone never enter a prompt.

## Failure modes → mitigations
Invented achievements → verifier drops the bullet and reports it · injected job post → guard blocks sends; demo:
`python -m projects.career_agent.run injection-demo` · stale postings → keep `posted` date, re-scout weekly.

## Evaluation
Scout: precision@10 against your own labels of 30 postings. Tailor: 0 fabrication flags on 20 JDs; you grade relevance
1–5 and compare with an LLM judge (Cohen's kappa ≥ 0.6 before trusting it). Outreach: reply rate, tracked by you.
