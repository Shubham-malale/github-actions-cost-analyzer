# GitHub Actions Cost Analyzer

[![Project checks](https://github.com/Shubham-malale/github-actions-cost-analyzer/actions/workflows/checks.yml/badge.svg)](https://github.com/Shubham-malale/github-actions-cost-analyzer/actions/workflows/checks.yml)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](https://github.com/Shubham-malale/github-actions-cost-analyzer/blob/main/LICENSE)

[Contributing](https://github.com/Shubham-malale/github-actions-cost-analyzer/blob/main/CONTRIBUTING.md) | [Security](https://github.com/Shubham-malale/github-actions-cost-analyzer/blob/main/SECURITY.md) | [Changelog](https://github.com/Shubham-malale/github-actions-cost-analyzer/blob/main/CHANGELOG.md) | [Code of Conduct](https://github.com/Shubham-malale/github-actions-cost-analyzer/blob/main/CODE_OF_CONDUCT.md) | [AGENTS.md](https://github.com/Shubham-malale/github-actions-cost-analyzer/blob/main/AGENTS.md)

Find the repositories or SKUs responsible for the largest billable amounts in a GitHub usage CSV. Python 3.10+ with no network access, tokens or third-party dependencies.

## Monthly reports from a billing export

~~~sh
python actions_cost.py sample.csv --group month --json
python actions_cost.py billing.csv --last-month --group repository --strict --json
~~~

The first command groups every included Actions row by calendar month in order. The sample has 11.46 USD net for January 2026. The second automatically selects the previous complete UTC month each time it runs. No API key is required. Supply a fresh export covering the period. Missing months are not assumed to cost zero. An empty period exits 2.

For a recurring report, run the second command from your private scheduler after refreshing billing.csv. For example, on Linux, with the project at /opt/gha and a writable private reports folder, use this crontab entry. It runs on the third day at 06:15 in the scheduler's time zone. A failed report leaves the previous output intact.

~~~cron
15 6 3 * * cd /opt/gha && umask 077 && python3 actions_cost.py billing.csv --last-month --strict --json > reports/month.tmp && mv reports/month.tmp reports/month.json
~~~

Do not commit your billing data or publish the report. Budget checks apply to the full filtered period. Baseline dates remain independent.

## Reproduce a report

~~~sh
python actions_cost.py sample.csv
python actions_cost.py sample.csv --group sku --json
python actions_cost.py sample.csv --csv totals.csv
python actions_cost.py sample.csv --budget 10
~~~

The sample has three Actions rows and one unrelated storage row. Gross USD 19.66 minus 8.20 in discounts leaves **11.46**. The last command intentionally exits 1.

## Find cost increases

~~~sh
python actions_cost.py sample.csv --since 2026-01-05 --until 2026-01-05 --strict
python actions_cost.py sample.csv --compare sample.csv --group sku --json
~~~

The first command selects 4.11 USD. The second compares a report with itself and returns zero changes. Replace the second path with a previous period of equal length and scope. Changes include groups missing from either side with zero spend on that side. CSV exports cover current totals. Use JSON to include deltas.

To compare two periods in one export, pass the same file twice. This compares January 5 with January 4.

~~~sh
python actions_cost.py sample.csv --since 2026-01-05 --until 2026-01-05 --compare sample.csv --compare-since 2026-01-04 --compare-until 2026-01-04
~~~

All dates are inclusive. `--since` and `--until` filter the current report. `--compare-since` and `--compare-until` filter the baseline independently. Omit both to use the entire baseline.

Unreconciled rows count exact differences between gross minus discount and reported net, including rounding. Strict mode rejects discrepancies before writing. Use plain decimal values with up to 15 integer and 12 fractional digits.

## Your data

Use one [GitHub usage report](https://docs.github.com/en/billing/reference/billing-reports) at a time. Required fields are product, gross_amount, discount_amount, net_amount and the grouping column. Choose repository (default), sku, organization, date or workflow_path if present. Names are case-sensitive. The product filter accepts Actions and GitHub Actions. Amounts use decimal arithmetic. The report's net amount is authoritative.

Choose a report with the granularity you need. A summarized report cannot reconstruct individual jobs. No runner prices are hard-coded. Rows are not deduplicated. Avoid combining overlapping exports. A missing currency column assumes one currency across the file. All reports stay local. Do not commit billing exports.

## Automation

Exit 0 for success, 1 when net exceeds the optional budget, 2 for invalid input or output conflicts. CSV export refuses existing files. Test with python -m unittest discover -v.

## Install & GitHub Action

~~~sh
python -m pip install git+https://github.com/Shubham-malale/github-actions-cost-analyzer.git
gha-cost --help
~~~

~~~yaml
- uses: Shubham-malale/github-actions-cost-analyzer@main
  with:
    report: billing.csv
    budget: '25'
    strict: 'true'
~~~

(Pin to a release tag or commit SHA in production workflows.)

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md), [SECURITY.md](SECURITY.md), and [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md). Run the tests and include a small synthetic fixture in any bug report. Never share credentials or real private data. MIT license.
