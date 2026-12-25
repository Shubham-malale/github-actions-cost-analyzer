# AGENTS.md — GitHub Actions Cost Analyzer

Instructions for automated coding agents (including OpenAI Codex) and contributors working on this repository.

## Project Goal
Offline, zero-dependency Python 3.10+ CLI and checkout-scoped GitHub Action to summarize GitHub Actions billing CSVs, detect discrepancies, compare periods, and enforce CI budgets.

## Verification Commands
- Unit tests: `python -m unittest discover -v`
- Strict compare check: `python actions_cost.py sample.csv --strict --compare sample.csv --json`
- Package install check: `python -m pip install . && gha-cost --help`

## Hard Invariants
- Keep the CLI 100% offline with zero third-party dependencies and no GitHub tokens.
- Use exact `Decimal` arithmetic (`money()`) — never floats for monetary totals.
- Escape CSV values starting with `=`, `+`, `-`, `@`, `\t`, or `\r` in `export()`.
- Keep `action.yml` free of direct `${{ inputs.* }}` shell interpolation and restrict paths to `GITHUB_WORKSPACE`.
- Never commit real billing exports or private organization/repository names.
