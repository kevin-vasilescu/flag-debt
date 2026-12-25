# Formulas

All examples use the fixture in `tests/fixtures/small` with `--as-of 2025-06-30`.

- age = days between `created` and `as_of`. new-checkout: 2025-01-15 to 2025-06-30 is 166 days.
- OVERDUE: `expected_removal < as_of` and refs > 0. legacy-export: removal 2025-05-31, so 30 days overdue.
- STALE: no removal date, type release (limit 90) or experiment (limit 60), age strictly greater than the limit, refs > 0. new-checkout: 166 > 90. beta-banner: 121 > 60.
- NO_OWNER: blank owner. no-owner-flag.
- ORPHAN_FLAG: referenced but not registered. mystery-flag.
- SPREAD: distinct files > `--max-files`. With `--max-files 1`, new-checkout (2 files) triggers it.
- UNUSED_REGISTRY: refs = 0. old-kill-switch, removed-exp.
- debt_days: 0 when refs = 0; `max(0, as_of - expected_removal)` when a removal date exists; `max(0, age - limit)` for release and experiment flags; otherwise 0.
- score = debt_days x files. new-checkout: 76 x 2 = 152. beta-banner: 61 x 1 = 61. legacy-export: 30 x 1 = 30.
- Total debt = sum of debt_days = 167.
