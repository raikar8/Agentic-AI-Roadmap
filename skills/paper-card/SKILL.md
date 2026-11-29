---
name: paper-card
description: Extract a reproducible "paper card" from a paper (Markdown, text or PDF) — task, method, datasets, metrics, every reported number with its table location, hyperparameters, code link and open questions. Use when asked to summarise a paper for reproduction or to fill ResearchCrew's Explainer output.
---
# Paper card

Reference version for week 5 (write your own first, then compare). Move it to `.claude/skills/paper-card/` in week 7.

## Steps
1. Read the whole paper once. Note the claimed contribution in one sentence, in your words.
2. Fill the card below. **Copy numbers exactly** with their location (`Table 2, row X, col Y`). Never round, never infer a number that is not printed.
3. Hyperparameters: list every value the paper states (frame size, hop, window, learning rate, epochs, seeds). Mark anything needed to reproduce but **not stated** as `UNSTATED` — these are your first questions for the authors.
4. Pseudocode: 5–15 lines for the core algorithm, with equation numbers.
5. Self-check (below). Fix or flag every failing item.

## Card
```
id / title / year / venue / code URL
task:            what goes in, what comes out
method:          one paragraph
baselines:       list
datasets:        name, split, size, licence
metrics:         name, direction (↑/↓), implementation used
reported:        - metric | condition | method | value | where
hyperparameters: key: value  (UNSTATED where missing)
pseudocode:      ...
open questions:  ...
```

## Self-check
- [ ] Every reported value appears verbatim in the paper at the cited location
- [ ] Each metric has a direction and an implementation
- [ ] Every `UNSTATED` item is something a reproduction actually needs
- [ ] No claim from the abstract is listed without the table/figure that supports it
