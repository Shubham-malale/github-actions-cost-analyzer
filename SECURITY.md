# Security Policy

## Reporting a Vulnerability

Please use the repository **Security** tab (private vulnerability reporting) if
enabled. Otherwise, open a minimal GitHub issue asking for a private contact
channel **without** posting exploit details.

Never attach real credentials, API keys, `.env` files, billing exports, private
URLs, or unredacted logs to an issue or pull request. Always reproduce problems
with minimal synthetic fixtures.

If credentials may have been exposed, rotate them with the provider before
sharing a redacted report.

## Supported Scope

All CSV parsing, comparison, reconciliation, and export operations run strictly locally with zero network access or GitHub tokens.

Maintainers will reproduce valid reports on the latest `main` branch, verify
that outputs do not leak sensitive values, and add a synthetic regression test
before publishing a fix.