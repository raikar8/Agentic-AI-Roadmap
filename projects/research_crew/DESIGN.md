# ResearchCrew — design doc (template, week 3; revisit every build day)

> Filled with the reference implementation's choices. Rewrite it in your own words, and change what you disagree with.

## Problem and non-goals
Help one researcher go from a question to a reproduced baseline, a validated table, a shortlist of ideas and a draft
related-work section. **Non-goals:** autonomous paper submission; judging novelty without the human; scraping sites
against their terms.

## Components and autonomy level
| Stage | Component | Autonomy (Feng et al. levels) | Side effects |
|---|---|---|---|
| Survey | Surveyor (search → rank → citation hop → table) | L3 consultant: proposes, you prune | none (read-only APIs) |
| Explain | Explainer → PaperCard | L2 collaborator | none |
| Reproduce | Reproducer (sandboxed `python -I`, timeout, temp dir) | L3 | runs code — sandboxed |
| Validate | Validator (tolerance = max(0.3 dB, 2·std)) | code, not LLM | none |
| Novelty | gaps → ideas → prior-art check | L2: **you approve** (`approve:idea` gate) | none |
| Write | Writer (BibTeX + related work, citation check) | L2 | writes files in runs/ |

## Data sources and terms
arXiv API (≤1 request / 3 s), Semantic Scholar Graph API (rate-limited, key optional). Cache everything under `.cache/`.

## Human checkpoints
Survey table accepted · idea approved before writing · every number in the draft traced to a RunRecord or PaperCard.

## Verifiers
`verify_citations` (every row has an id that was actually retrieved) · `check_citations` (every `\cite` resolves) ·
Validator verdicts · ranking-claim check.

## Failure modes → mitigations
Hallucinated papers → ids only from tool results · wrong table parse → numbers carry `where` · flaky code → 3 seeds,
std reported · prompt injection in abstracts → abstracts are spotlighted data, no outbound tools in the same run.

## Budget
Target per run: ≤ 40 LLM calls, ≤ $1 on Sonnet 5.5 with caching; offline mode costs $0.

## Evaluation (week 8)
`python -m projects.research_crew.evals.run_evals`: Surveyor recall@10 with bootstrap CI; Validator catches every
planted discrepancy on every trial (pass^k).
