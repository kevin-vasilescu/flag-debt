# flag-debt

Scan source code for feature-flag checks, compare them with a flag registry, and find overdue, stale, orphaned, and unowned flags with a transparent debt score.

[![CI](https://github.com/kevin-vasilescu/flag-debt/actions/workflows/ci.yml/badge.svg)](https://github.com/kevin-vasilescu/flag-debt/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue.svg)

> **Responsible use.** The scanner is regex based. It cannot see flags built dynamically, flags read through wrappers with other names, or flags in unsupported languages. Findings are cleanup prompts, not verdicts, and the debt score is a simple labelled heuristic. Owners are shown as given in the registry: use team names, and never use these reports to evaluate individuals. Sample code and registries are fictional.

## Why this exists

Flags are cheap to add and expensive to forget. `flagdebt` tells you which flags are past their removal date, which were never registered, and how much cleanup debt has built up.

## Install

Zero runtime dependencies, Python 3.11+, Windows, macOS and Linux.

```
pip install git+https://github.com/kevin-vasilescu/flag-debt.git
```

## Quickstart

Output below was captured from a real run.

```
$ flagdebt sample --out ./tmp
wrote sample to tmp/demo-shop

$ flagdebt validate ./tmp/demo-shop/flags.csv
OK: 7 flags, no problems

$ flagdebt flags ./tmp/demo-shop/flags.csv --as-of 2025-06-30
flag                     owner            type        created       age  removal
new-checkout             payments-team    release     2025-01-15    166  -
dark-mode                web-team         release     2025-06-01     29  -
beta-banner              growth-team      experiment  2025-03-01    121  -
legacy-export            data-team        release     2024-12-01    211  2025-05-31
old-kill-switch          platform-team    ops         2023-01-01    911  -
removed-exp              growth-team      experiment  2025-02-01    149  -
no-owner-flag            -                release     2025-06-20     10  -

$ flagdebt scan ./tmp/demo-shop/src --registry ./tmp/demo-shop/flags.csv --as-of 2025-06-30 --top 3
7 registered flags, 6 flags in code (7 references in 4 files). 7 findings: 1 errors, 4 warnings, 2 info. Total debt 167 flag-days. Worst: new-checkout (152).

Findings:
  ERROR   OVERDUE          legacy-export: 30 days overdue for removal
  WARNING NO_OWNER         no-owner-flag: no owner in registry
  WARNING ORPHAN_FLAG      mystery-flag: used in code but not in registry
  WARNING STALE            beta-banner: age 121 days exceeds limit 60
  WARNING STALE            new-checkout: age 166 days exceeds limit 90
  INFO    UNUSED_REGISTRY  old-kill-switch: registered but not referenced
  INFO    UNUSED_REGISTRY  removed-exp: registered but not referenced

Debt ranking:
  new-checkout             76 days x 2 files = 152
  beta-banner              61 days x 1 files = 61
  legacy-export            30 days x 1 files = 30
```

## Registry format

`flags.csv` with the header `flag,owner,created,type,expected_removal`.

- `flag`: letters, digits, `_`, `.`, `-`; case-sensitive and unique.
- `owner`: may be blank (reported as NO_OWNER).
- `created`: `YYYY-MM-DD`, a valid calendar date.
- `type`: `release`, `experiment`, `ops` or `permission` (case-insensitive).
- `expected_removal`: blank or `YYYY-MM-DD`, not before `created`.

Problems are reported with CSV line numbers (the header is line 1).

## Findings

| Rule | Severity | Meaning and action |
| --- | --- | --- |
| OVERDUE | error | Referenced after its removal date. Remove the checks or move the date. |
| ORPHAN_FLAG | warning | In code, not in the registry. Register it or delete it. |
| STALE | warning | Release (90 days) or experiment (60 days) flag with no removal date, older than its limit. Set a removal date or remove it. |
| NO_OWNER | warning | Registry owner is blank. Assign a team. |
| SPREAD | info | Used in more than `--max-files` files (default 5). Consider consolidating. |
| UNUSED_REGISTRY | info | Registered but never referenced. Drop it from the registry. |

Ops and permission flags are long-lived and exempt from STALE.

## Debt score

`debt_days` is 0 when the flag has no references. Otherwise it is `max(0, as_of - expected_removal)` when a removal date exists, or `max(0, age - limit)` for release and experiment flags without one. The score is `debt_days x files`.

Worked example (`new-checkout`, as of 2025-06-30): created 2025-01-15, so age is 166 days. The release limit is 90, so debt is 76 days. It is referenced in 2 files, so the score is 152.

## CI gate

```yaml
- run: pip install git+https://github.com/kevin-vasilescu/flag-debt.git
- run: flagdebt scan src --registry flags.csv --fail-on error
```

## Python API

```python
from datetime import date
from pathlib import Path

from flag_debt.analysis import analyze
from flag_debt.registry import load_registry
from flag_debt.scan import scan_directory

result = analyze(load_registry(Path("flags.csv")), scan_directory(Path("src")), date.today())
print(result.headline)
```

## CLI

| Command | Purpose |
| --- | --- |
| `flagdebt scan DIR --registry flags.csv` | Scan and report. Options: `--as-of`, `--exclude GLOB`, `--release-days`, `--experiment-days`, `--max-files`, `--fail-on error\|warning\|none`, `--top`, `--format text\|md\|json\|csv`, `--out PATH`, `--out-dir DIR --formats md,json,csv` |
| `flagdebt flags REGISTRY` | Registry table with ages |
| `flagdebt validate REGISTRY` | Validate with line numbers |
| `flagdebt sample --out DIR` | Write a fictional sample codebase |
| `flagdebt rules` | List rules |

Exit codes: 0 success, 1 data error, 2 usage error, 3 gate failed.

## Limitations

- Regex scanning only. Dynamic flag names, wrapper functions with other names, config-file flags and unsupported languages are invisible.
- A line is skipped as a comment only when the whole line is a comment.
- A flag name used in two unrelated systems is counted once.
- Age limits and the score are conventions, not facts.
- Sample code is fictional.
- This first release does not include HTML reports, SVG charts, per-flag pages, or the multi-codebase sample set; see `docs/decisions.md`.

## Privacy

No network access and no telemetry. The scanner only reads files.

## Development

```
pip install -e .[dev]
pytest
python tools/independent_check.py
```

## Roadmap

Custom call patterns via a config file, git history for real creation dates, SARIF output, per-owner summaries for teams.
