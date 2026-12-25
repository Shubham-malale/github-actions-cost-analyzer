# GitHub Actions Cost Analyzer

Find the repositories or SKUs responsible for the largest billable amounts in a GitHub usage CSV. Python 3.10+ with no network access, tokens or third-party dependencies.

## Reproduce a report

~~~sh
python actions_cost.py sample.csv
python actions_cost.py sample.csv --group sku --json
python actions_cost.py sample.csv --csv totals.csv
python actions_cost.py sample.csv --budget 10
~~~

The sample has three Actions rows and one unrelated storage row. Gross USD 19.66 minus 8.20 in discounts leaves **11.46**. The last command intentionally exits 1.

## Your data

Use one [GitHub usage report](https://docs.github.com/en/billing/reference/billing-reports) at a time. Required fields are product, gross_amount, discount_amount, net_amount and the grouping column. Choose repository (default), sku, organization, date or workflow_path if present. Names are case-sensitive. The product filter accepts Actions and GitHub Actions. Amounts use decimal arithmetic. The report's net amount is authoritative.

Choose a report with the granularity you need. A summarized report cannot reconstruct individual jobs. No runner prices are hard-coded. Rows are not deduplicated. Avoid combining overlapping exports. A missing currency column assumes one currency across the file. All reports stay local. Do not commit billing exports.

## Automation

Exit 0 for success, 1 when net exceeds the optional budget, 2 for invalid input or output conflicts. CSV export refuses existing files. Test with python -m unittest discover -v.

## Contributing

Run the tests and include a small synthetic fixture in any bug report. Never share credentials or real private data. MIT license.
