"""Summarize GitHub usage report CSVs locally. No credentials required."""
import argparse
import csv
import json
import re
from datetime import date, datetime, timedelta, timezone
from collections import defaultdict
from decimal import Decimal, InvalidOperation


def money(raw):
    value = raw.strip()
    if not re.fullmatch(r"[+-]?(?:[0-9]{1,15}(?:\.[0-9]{0,12})?|\.[0-9]{1,12})", value):
        raise ValueError("Use a plain decimal amount")
    return Decimal(value)


def last_month(today):
    end = today.replace(day=1) - timedelta(days=1)
    return end.replace(day=1), end


def summarize(stream, group="repository", start=None, end=None):
    if start and end and start > end:
        raise ValueError("Start must not follow end")
    reader = csv.DictReader(stream, strict=True)
    fields = reader.fieldnames or []
    required = {"product", "date" if group == "month" else group, "gross_amount", "discount_amount", "net_amount"}
    if start or end:
        required.add("date")
    missing = required.difference(fields)
    if len(fields) != len(set(fields)):
        raise ValueError("Duplicate CSV columns")
    if missing:
        raise ValueError("Missing required fields: " + ", ".join(sorted(missing)))
    buckets = defaultdict(lambda: [Decimal(0)] * 3)
    count = 0
    mismatches = 0
    currencies = set()
    for row in reader:
        if None in row or None in row.values():
            raise ValueError(f"Malformed CSV near line {reader.line_num}")
        if row["product"].strip().lower() not in ("actions","github actions"):
            continue
        if start or end or group == "month":
            day = date.fromisoformat(row["date"].strip())
            if (start and day < start) or (end and day > end):
                continue
        currency = row.get("currency","").strip().upper()
        if currency and not re.fullmatch("[A-Z]{3}", currency):
            raise ValueError("Invalid currency code")
        currencies.add(currency)
        if len(currencies)>1:
            raise ValueError("Separate currencies before totaling")
        label = day.isoformat()[:7] if group == "month" else row[group].strip()
        bucket = buckets[label or "(unassigned)"]
        amounts = []
        for i, key in enumerate(("gross_amount","discount_amount","net_amount")):
            try:
                amount = money(row[key])
            except (InvalidOperation, ValueError):
                raise ValueError(f"Invalid {key} near line {reader.line_num}") from None
            bucket[i] += amount
            amounts.append(amount)
        if amounts[0] - amounts[1] != amounts[2]:
            mismatches += 1
        count += 1
    if not count:
        raise ValueError("No Actions rows in this report")
    def record(name, amounts):
        return dict(zip(("group","gross","discount","net"), [name]+[format(x,"f") for x in amounts]))
    return {"rows":count, "currency":currencies.pop() or "report units", "unreconciled_rows":mismatches,
            "total":record("TOTAL",map(sum,zip(*buckets.values()))),
            "groups":[record(key,val) for key,val in sorted(buckets.items(),key=lambda pair:-pair[1][2])]}


def compare(current, previous):
    if current["currency"] != previous["currency"]:
        raise ValueError("Currency mismatch between reports")
    def totals(report):
        return {row["group"]: Decimal(row["net"]) for row in report["groups"]}
    old, new = totals(previous), totals(current)
    changes = []
    for name in sorted(old.keys() | new.keys()):
        before, after = old.get(name, Decimal(0)), new.get(name, Decimal(0))
        places = max(2, -before.as_tuple().exponent, -after.as_tuple().exponent)
        changes.append({"group":name, "previous":format(before,f".{places}f"),
                        "current":format(after,f".{places}f"), "delta":format(after-before,f".{places}f")})
    return sorted(changes, key=lambda row: -Decimal(row["delta"]))


def export(result, stream):
    writer = csv.writer(stream)
    writer.writerow(["group","gross","discount","net"])
    for row in result["groups"]:
        name = row["group"]
        if name.startswith(("\t", "\r")) or name.lstrip().startswith(("=","+","-","@")):
            name = "'" + name
        writer.writerow([name,row["gross"],row["discount"],row["net"]])


def main(argv=None):
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("report")
    cli.add_argument("--group",choices=["month","repository","sku","date","organization","workflow_path"], default="repository")
    cli.add_argument("--csv")
    cli.add_argument("--json",action="store_true")
    cli.add_argument("--budget",type=money)
    cli.add_argument("--last-month", action="store_true",
                     help="Use the last complete calendar month in UTC")
    cli.add_argument("--since",type=date.fromisoformat)
    cli.add_argument("--until",type=date.fromisoformat)
    cli.add_argument("--compare", metavar="PREVIOUS_CSV")
    cli.add_argument("--compare-since", type=date.fromisoformat, metavar="YYYY-MM-DD",
                     help="First date to include from --compare")
    cli.add_argument("--compare-until", type=date.fromisoformat, metavar="YYYY-MM-DD",
                     help="Last date to include from --compare")
    cli.add_argument("--strict",action="store_true",help="Reject net amount discrepancies")
    a = cli.parse_args(argv)
    if a.last_month:
        if a.since or a.until:
            cli.error("--last-month cannot be combined with --since or --until")
        a.since, a.until = last_month(datetime.now(timezone.utc).date())
    if (a.compare_since or a.compare_until) and not a.compare:
        cli.error("--compare-since and --compare-until require --compare")
    try:
        if a.budget is not None and a.budget < 0:
            cli.error("Invalid budget")
        with open(a.report, encoding="utf-8-sig",newline="") as data:
            result = summarize(data,a.group,a.since,a.until)
        if a.group == "month":
            result["groups"].sort(key=lambda row: row["group"])
        if a.last_month:
            result["period"] = a.since.isoformat()[:7]
            if not a.json:
                print("Report month:", result["period"])
        if a.compare:
            with open(a.compare, encoding="utf-8-sig",newline="") as data:
                previous = summarize(data,a.group,a.compare_since,a.compare_until)
            result["changes"] = compare(result,previous)
            result["previous_unreconciled_rows"] = previous["unreconciled_rows"]
        discrepancies = result["unreconciled_rows"] + result.get("previous_unreconciled_rows",0)
        if discrepancies and a.strict:
            cli.error("Gross minus discount does not match net. Review the source report.")
        if a.csv:
            with open(a.csv,"x",encoding="utf-8",newline="") as target:
                export(result,target)
        if a.json:
            print(json.dumps(result,ensure_ascii=True,indent=2))
        else:
            if discrepancies:
                print(f"Warning: {discrepancies} unreconciled rows across input reports")
            print(f"{result['rows']} Actions rows | {result['currency']}")
            print("      Gross    Discount          Net    Group")
            for row in [result["total"]]+result["groups"]:
                print(f"{row['gross']:>11} {row['discount']:>11} {row['net']:>12}    {ascii(row['group'])}")
            if "changes" in result:
                print("Net change vs previous (current minus previous)")
                for row in result["changes"]:
                    print(f"{row['delta']:>12}    {ascii(row['group'])}")
        if a.budget is not None:
            if not a.budget.is_finite() or a.budget < 0:
                cli.error("Invalid budget")
            if Decimal(result["total"]["net"]) > a.budget:
                return 1
        return 0
    except (ValueError,OSError,csv.Error) as error:
        cli.error(str(error))


if __name__ == "__main__":
    raise SystemExit(main())
