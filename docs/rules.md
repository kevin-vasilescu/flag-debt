# Rules

The source of truth is `src/flag_debt/data/rules.csv`.

| Rule | Severity | Description |
| --- | --- | --- |
| OVERDUE | error | Registered flag is still referenced after its expected removal date. |
| ORPHAN_FLAG | warning | Flag is checked in code but missing from the registry. |
| STALE | warning | Release or experiment flag with no removal date is older than its age limit and still referenced. |
| NO_OWNER | warning | Registered flag has no owner. |
| SPREAD | info | Flag is referenced in more files than the allowed maximum. |
| UNUSED_REGISTRY | info | Registered flag has no references in code. |
