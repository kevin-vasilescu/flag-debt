# Examples

`demo-shop/tables/` holds the CSV tables produced by this command, run on the fictional sample written by `flagdebt sample`:

```
flagdebt scan demo-shop/src --registry demo-shop/flags.csv --as-of 2025-06-30 --out-dir out --formats md,json,csv
```

The tool names the output folder after the scanned directory, so the tables were copied from `out/src/tables/`.
