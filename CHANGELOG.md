# Changelog

All notable changes to GitHub Actions Cost Analyzer are documented in this file.

## [Unreleased]

- Added CI, Python, and License badges in `README.md`.
- Added `CONTRIBUTING.md`, `SECURITY.md`, `CODE_OF_CONDUCT.md`, and GitHub issue/PR templates.
- Current baseline includes:
  - Local GitHub Actions billing CSV analyzer with decimal arithmetic
  - Grouping by repository, SKU, organization, date, or workflow path
  - Period-over-period comparison (`--compare`), date filters, and strict reconciliation mode
  - Budget threshold enforcement and CSV/JSON export
  - Automated Windows and Linux CI workflow