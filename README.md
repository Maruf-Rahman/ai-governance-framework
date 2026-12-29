# AI Governance Framework

**v0.1.0 | Practical risk management | Python 3.11+ | MIT (draft)**

A lightweight toolkit for structuring AI risk ownership, impact assessments, evaluation evidence and release decisions. It includes editable templates and an offline validation/reporting CLI; it is not a legal compliance assessment.

## Quick start

```sh
python governance.py examples/risk-register.json --as-of 2026-12-29
python governance.py examples/risk-register.json --as-of 2026-12-29 --format markdown
python -m unittest discover -s tests -v
```

The synthetic sample intentionally contains one open high risk, so the first commands produce an advisory report and exit 1. Try the cleared sample below for an exit 0:

```sh
python governance.py examples/risk-register-cleared.json --as-of 2026-12-29
```

## Governance workflow

1. Inventory the system, owner, purpose, affected groups and dependencies.
2. Use the impact assessment template and record new risks.
3. Score likelihood and impact (1–5 each) and record an evidence-based mitigation.
4. Assign a review date and gather evidence. Accepted risks require an approver different from the risk owner, plus an evidence reference.
5. Run the report, review its blockers and complete the human release decision template.

| Field | Definition |
|---|---|
| id, system, title, description | Stable ID, system name, risk title and context |
| owner | Accountable individual or designated role |
| likelihood, impact | Integers 1–5, assessed with documented criteria |
| status | open, mitigated, accepted |
| mitigation | Planned or implemented risk treatment |
| evidence | List of evidence reference strings |
| review_date | Next review date, YYYY-MM-DD |
| approver | Separate approver for accepted risks; empty if not applicable |

Score = likelihood × impact. 1–5 low, 6–11 medium, 12–19 high, 20–25 critical. This simple ordinal matrix is a local example: organizations should calibrate scoring and acceptance criteria.

Exit codes: 0 advisory checks pass, 1 human review blocker remains (open high/critical or expired review), 2 invalid input.

## Templates

- [System impact assessment](templates/impact-assessment.md)
- [Evaluation and control checklist](templates/evaluation-checklist.md)
- [Ownership and review record](templates/ownership-review.md)
- [Release decision](templates/release-decision.md)

Passing checks does not approve a release. Evidence is referenced but not independently validated; approval identity is not authenticated. Evaluate operational, privacy, safety, legal, supplier and security obligations using qualified review. Do not store actual customer data or credentials in this repo.

## Maintainer

Maruf Rahman — AI governance and security engineering. [Professional profile](https://github.com/Maruf-Rahman).
