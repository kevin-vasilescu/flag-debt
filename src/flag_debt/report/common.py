"""Shared report text."""

LIMITATIONS = (
    "The scanner is regex based. It cannot see flags built dynamically, flags read through "
    "wrappers with other names, or flags in unsupported languages. Findings are cleanup "
    "prompts, not verdicts."
)
FOOTER = (
    "The debt score is a simple labelled heuristic (debt days x files). Owners are listed as "
    "given in the registry; prefer team names and never use these reports to evaluate "
    "individuals."
)
