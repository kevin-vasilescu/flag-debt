# Decisions

## Reduced scope for v0.1.0

- Context: the project was published through the GitHub connector, which can write files but cannot run `gh`, trigger workflows, create releases, or enable Pages.
- Decision: ship the P0 core (registry, scanner, rules, debt, CLI, text/Markdown/JSON/CSV reports, tests, CI, README, LICENSE). HTML, SVG, per-flag pages, the three large sample codebases, the composite action and demo pages are not included.
- Consequence: the CLI offers `--format text|md|json|csv` only, and `flagdebt sample` writes one small fictional codebase (`demo-shop`).

## SPREAD applies to every flag in code

- Context: the spec does not say whether orphan flags can be SPREAD.
- Decision: any flag found in code, registered or not, can trigger SPREAD.
- Consequence: an orphan used in many files shows both ORPHAN_FLAG and SPREAD.

## Example 1 check

- Context: Example 1 values were recomputed by `tools/independent_check.py`, which does not import the package.
- Decision: ages 166, 121, 211, 29 and 10, total debt 167 and worst new-checkout (152) all matched; the strict-greater boundary at 166 is covered by tests.
- Consequence: no corrections were needed.

## Headline wording

- Context: the headline is specified as "1 errors".
- Decision: keep the specified wording exactly.
- Consequence: singular counts read slightly oddly.
