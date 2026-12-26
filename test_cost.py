import io
import unittest
from actions_cost import summarize, export


class BillingTests(unittest.TestCase):
    def test_compare_dates_require_baseline(self):
        from contextlib import redirect_stderr
        from actions_cost import main

        with redirect_stderr(io.StringIO()) as error, self.assertRaises(SystemExit):
            main(["sample.csv", "--compare-until", "2026-01-04"])
        self.assertIn("require --compare", error.getvalue())

    def test_compare_date_filters(self):
        import json
        from contextlib import redirect_stdout
        from actions_cost import main

        args = ["sample.csv", "--since", "2026-01-05", "--compare", "sample.csv", "--json"]
        for flags, expected in [
            ([], "11.46"),
            (["--compare-since", "2026-01-05"], "4.11"),
            (["--compare-since", "2026-01-04", "--compare-until", "2026-01-04"], "7.35"),
        ]:
            with self.subTest(flags=flags), redirect_stdout(io.StringIO()) as output:
                main(args + flags)
                changes = json.loads(output.getvalue())["changes"]
                web = next(row for row in changes if row["group"] == "web")
                self.assertEqual(web["current"], "4.11")
                self.assertEqual(web["previous"], expected)

    def test_compare_and_dates(self):
        from actions_cost import compare
        from datetime import date
        current = summarize(io.StringIO(self.data),start=date(2026,1,5))
        previous = summarize(io.StringIO(self.data),end=date(2026,1,4))
        self.assertEqual(current["total"]["net"],"4.11")
        self.assertEqual(compare(current,previous)[-1]["delta"],"-3.24")
        self.assertRaises(ValueError,compare,current,dict(previous,currency="EUR"))

    def test_mismatch(self):
        report = summarize(io.StringIO(self.data.replace("7.35","7.99")))
        self.assertEqual(report["unreconciled_rows"],1)

    def test_added_and_removed(self):
        from actions_cost import compare
        current = summarize(io.StringIO(self.data.replace("web","new")))
        old = summarize(io.StringIO(self.data))
        self.assertEqual([x["delta"] for x in compare(current,old)],["11.46","0.00","-11.46"])

    def setUp(self):
        with open("sample.csv") as f:
            self.data=f.read()

    def test_totals(self):
        report=summarize(io.StringIO(self.data))
        self.assertEqual(report["rows"],3)
        self.assertEqual(report["total"]["net"],"11.46")
        self.assertEqual(report["groups"][0]["group"],"web")

    def test_grouping(self):
        self.assertEqual(len(summarize(io.StringIO(self.data),"sku")["groups"]),2)

    def test_formula(self):
        dest=io.StringIO()
        export(summarize(io.StringIO(self.data.replace("web","=123"))),dest)
        self.assertIn("'=123",dest.getvalue())
        for payload in ("\t=1+1", "\r=1+1"):
            dest=io.StringIO()
            export({"groups":[{"group":payload,"gross":"1","discount":"0","net":"1"}]},dest)
            self.assertIn("'" + payload, dest.getvalue())

    def test_duplicate_columns_message(self):
        dup = "product,product,repository,gross_amount,discount_amount,net_amount\n"
        with self.assertRaisesRegex(ValueError, "Duplicate CSV columns"):
            summarize(io.StringIO(dup))

    def test_invalid(self):
        for data in ("product,sku", self.data.replace("10.35","NaN"),self.data.replace("USD","EUR",1)):
            self.assertRaises(ValueError,summarize,io.StringIO(data))
