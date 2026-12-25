# Contributing

1. Fork and create a branch.
2. Install: `pip install -e .[dev]`.
3. Run `ruff check .`, `mypy --strict src`, `pytest` and `python tools/independent_check.py`.
4. Use Conventional Commit messages (for example `fix: handle empty registry`).
5. Keep the package free of runtime dependencies and keep report output deterministic.

Test expectations must come from hand-calculated examples, never from the code under test.
