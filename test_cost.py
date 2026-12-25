import io
import unittest
from actions_cost import summarize, export


class BillingTests(unittest.TestCase):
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

    def test_invalid(self):
        for data in ("product,sku", self.data.replace("10.35","NaN"),self.data.replace("USD","EUR",1)):
            self.assertRaises(ValueError,summarize,io.StringIO(data))
