from datetime import date
import io
import unittest
from contextlib import redirect_stderr
from actions_cost import last_month, summarize, main


class Months(unittest.TestCase):
    def test_boundaries(self):
        self.assertEqual(last_month(date(2024,3,1)), (date(2024,2,1),date(2024,2,29)))
        self.assertEqual(last_month(date(2026,1,31)), (date(2025,12,1),date(2025,12,31)))

    def test_group_without_repository(self):
        rows = "date,product,gross_amount,discount_amount,net_amount\n"
        rows += "2025-12-31,Actions,1.01,0,1.01\n2026-01-01,Actions,1,.25,.75\n2026-01-31,Actions,.1,0,.1\n"
        report = summarize(io.StringIO(rows), "month")
        self.assertEqual({g["group"]:g["net"] for g in report["groups"]},
                         {"2025-12":"1.01", "2026-01":"0.85"})

    def test_conflict(self):
        with self.assertRaises(SystemExit), redirect_stderr(io.StringIO()):
            main(["sample.csv","--last-month","--until","2025-01-01"])
