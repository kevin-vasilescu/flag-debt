# Usage

```
flagdebt sample --out ./tmp
flagdebt validate ./tmp/demo-shop/flags.csv
flagdebt flags ./tmp/demo-shop/flags.csv --as-of 2025-06-30
flagdebt scan ./tmp/demo-shop/src --registry ./tmp/demo-shop/flags.csv --as-of 2025-06-30
flagdebt scan ./tmp/demo-shop/src --registry ./tmp/demo-shop/flags.csv --as-of 2025-06-30 --out-dir ./out --formats md,json,csv
```

With `--out-dir DIR` the reports go to `DIR/<name>/report.<ext>` and the tables to `DIR/<name>/tables/`, where `<name>` is the scanned directory's name. `--out` and `--out-dir` cannot be combined.

Exit codes: 0 success, 1 data error, 2 usage error, 3 gate failed (`--fail-on`).
