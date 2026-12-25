"""Fictional sample codebase written by ``flagdebt sample``."""

from __future__ import annotations

from pathlib import Path

NAME = "demo-shop"
REGISTRY = """flag,owner,created,type,expected_removal
new-checkout,payments-team,2025-01-15,release,
dark-mode,web-team,2025-06-01,release,
beta-banner,growth-team,2025-03-01,experiment,
legacy-export,data-team,2024-12-01,release,2025-05-31
old-kill-switch,platform-team,2023-01-01,ops,
removed-exp,growth-team,2025-02-01,experiment,
no-owner-flag,,2025-06-20,release,
"""
FILES = {
    "src/app.py": 'if is_enabled("new-checkout"):\n    pass\ndark = is_enabled(\'dark-mode\')\n'
    '# is_enabled("commented-out")\n',
    "src/cart.js": 'if (isEnabled("new-checkout")) {}\nconst b = useFlag("beta-banner");\n'
    'const n = flag("no-owner-flag");\n',
    "src/export.go": 'if flag("legacy-export") {}\n',
    "src/misc.py": 'x = is_enabled("mystery-flag")\n',
}


def write_sample(out: Path) -> Path:
    """Write the sample under ``out/demo-shop`` and return that directory."""
    base = out / NAME
    for rel, content in FILES.items():
        target = base / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8", newline="\n")
    (base / "flags.csv").write_text(REGISTRY, encoding="utf-8", newline="\n")
    return base
