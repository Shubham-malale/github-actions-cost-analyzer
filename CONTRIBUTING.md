# Contributing to GitHub Actions Cost Analyzer

Contributions, bug reports, and documentation improvements are welcome.

## Development Setup

1. Fork and clone the repository.
2. Ensure Python 3.10+ is installed (no third-party dependencies required).
3. Run the verification suite:

~~~sh
python -m unittest discover -v
python actions_cost.py sample.csv --strict --compare sample.csv --json
python actions_cost.py sample.csv --since 2026-01-05 --budget 4.11 --csv report.csv
~~~

## Pull Request Guidelines

- Use only synthetic CSV fixtures in issues and tests — never commit real GitHub billing exports.
- Preserve exact decimal arithmetic and strict reconciliation checks.
- Keep the CLI dependency-free unless discussed in an issue first.
- Ensure Windows and Linux CI checks pass before requesting a review.