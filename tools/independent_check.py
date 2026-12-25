"""Standalone recomputation of Example 1 (does not import the package)."""

import re
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / "tests" / "fixtures" / "small"
AS_OF = date(2025, 6, 30)
PAT = re.compile(r"\b(?:is_enabled|isEnabled|feature_enabled|isFeatureEnabled|variation"
                 r"|boolVariation|getBooleanValue|useFlag|useFeatureFlag|flag)"
                 r"\s*\(\s*([\"'])([A-Za-z0-9_.-]+)\1")


def main() -> int:
    refs: list[tuple[str, str]] = []
    for path in sorted(ROOT.rglob("*")):
        rel = path.relative_to(ROOT).parts
        if "node_modules" in rel or path.suffix not in {".py", ".js", ".go"}:
            continue
        for line in path.read_text().splitlines():
            if line.strip().startswith(("#", "//", "/*", "*")):
                continue
            refs += [(m.group(2), "/".join(rel)) for m in PAT.finditer(line)]
    rows = [ln.split(",") for ln in (ROOT / "flags.csv").read_text().splitlines()[1:]]
    total, worst, errors = 0, ("", 0), []
    expect_age = {"new-checkout": 166, "dark-mode": 29, "beta-banner": 121,
                  "legacy-export": 211, "no-owner-flag": 10}
    for name, owner, created, typ, removal in rows:
        age = (AS_OF - date.fromisoformat(created)).days
        if name in expect_age and age != expect_age[name]:
            errors.append(f"age {name}: {age}")
        n = sum(1 for r in refs if r[0] == name)
        nf = len({r[1] for r in refs if r[0] == name})
        limit = {"release": 90, "experiment": 60}.get(typ)
        if n == 0:
            d = 0
        elif removal:
            d = max(0, (AS_OF - date.fromisoformat(removal)).days)
        elif limit is not None:
            d = max(0, age - limit)
        else:
            d = 0
        total += d
        if d * nf > worst[1]:
            worst = (name, d * nf)
    checks = {"references": (len(refs), 7), "files": (len({r[1] for r in refs}), 4),
              "flags in code": (len({r[0] for r in refs}), 6), "total debt": (total, 167),
              "worst": (worst, ("new-checkout", 152))}
    for label, (got, want) in checks.items():
        if got != want:
            errors.append(f"{label}: got {got}, want {want}")
    if errors:
        print("MISMATCH: " + "; ".join(errors))
        return 1
    print("independent check: all values match")
    return 0


if __name__ == "__main__":
    sys.exit(main())
