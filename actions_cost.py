"""Summarize GitHub usage report CSVs locally. No credentials required."""
import argparse
import csv
import json
from collections import defaultdict
from decimal import Decimal, InvalidOperation


def summarize(stream, group="repository"):
    reader = csv.DictReader(stream)
    fields = reader.fieldnames or []
    required = {"product", group, "gross_amount", "discount_amount", "net_amount"}
    missing = required.difference(fields)
    if missing or len(fields) != len(set(fields)):
        raise ValueError("Check duplicate columns or missing fields: " + ", ".join(sorted(missing)))
    buckets = defaultdict(lambda: [Decimal(0)] * 3)
    count = 0
    currencies = set()
    for row in reader:
        if None in row or None in row.values():
            raise ValueError(f"Malformed CSV near line {reader.line_num}")
        if row["product"].strip().lower() not in ("actions","github actions"):
            continue
        currencies.add(row.get("currency","").strip().upper())
        if len(currencies)>1:
            raise ValueError("Separate currencies before totaling")
        bucket = buckets[row[group].strip() or "(unassigned)"]
        for i, key in enumerate(("gross_amount","discount_amount","net_amount")):
            try:
                amount = Decimal(row[key])
                if not amount.is_finite():
                    raise InvalidOperation
            except InvalidOperation:
                raise ValueError(f"Invalid {key} near line {reader.line_num}") from None
            bucket[i] += amount
        count += 1
    if not count:
        raise ValueError("No Actions rows in this report")
    def record(name, amounts):
        return dict(zip(("group","gross","discount","net"), [name]+[format(x,"f") for x in amounts]))
    return {"rows":count, "currency":currencies.pop() or "report units",
            "total":record("TOTAL",map(sum,zip(*buckets.values()))),
            "groups":[record(key,val) for key,val in sorted(buckets.items(),key=lambda pair:-pair[1][2])]}


def export(result, stream):
    writer = csv.writer(stream)
    writer.writerow(["group","gross","discount","net"])
    for row in result["groups"]:
        name = row["group"]
        if name.lstrip().startswith(("=","+","-","@")):
            name = "'" + name
        writer.writerow([name,row["gross"],row["discount"],row["net"]])


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("report")
    cli.add_argument("--group",choices=["repository","sku","date","organization","workflow_path"], default="repository")
    cli.add_argument("--csv")
    cli.add_argument("--json",action="store_true")
    cli.add_argument("--budget",type=Decimal)
    a = cli.parse_args()
    try:
        with open(a.report, encoding="utf-8-sig",newline="") as data:
            result = summarize(data,a.group)
        if a.csv:
            with open(a.csv,"x",encoding="utf-8",newline="") as target:
                export(result,target)
        if a.json:
            print(json.dumps(result,ensure_ascii=True,indent=2))
        else:
            print(f"{result['rows']} Actions rows | {result['currency']}")
            print("      Gross    Discount          Net    Group")
            for row in [result["total"]]+result["groups"]:
                print(f"{row['gross']:>11} {row['discount']:>11} {row['net']:>12}    {ascii(row['group'])}")
        if a.budget is not None:
            if not a.budget.is_finite() or a.budget < 0:
                cli.error("Invalid budget")
            if Decimal(result["total"]["net"]) > a.budget:
                raise SystemExit(1)
    except (ValueError,OSError,csv.Error) as error:
        cli.error(str(error))
