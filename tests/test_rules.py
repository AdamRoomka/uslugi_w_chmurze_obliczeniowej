import csv
import unittest
from collections import Counter
from pathlib import Path

from rules import decide, order, request_id


class RulesTests(unittest.TestCase):
    def test_limit_is_inclusive(self):
        self.assertEqual(decide({"sku": "SKU-A", "quantity": 5})["decision"], "REJECTED")
        self.assertEqual(decide({"sku": "SKU-B", "quantity": 2})["decision"], "APPROVED")

    def test_over_limit(self):
        self.assertEqual(decide({"sku": "SKU-A", "quantity": 6})["reason"], "OUT_OF_STOCK")

    def test_unknown_sku(self):
        self.assertEqual(decide({"sku": "SKU-X", "quantity": 1})["reason"], "UNKNOWN_SKU")

    def test_input_validation(self):
        for quantity in (True, 0, -1, 1.0, "1"):
            with self.subTest(quantity=quantity), self.assertRaises(ValueError):
                order({"sku": "SKU-A", "quantity": quantity})
        with self.assertRaises(ValueError):
            request_id("wrong")

    def test_course_sample(self):
        sample = Path(__file__).resolve().parents[1] / "data" / "orders.csv"
        with sample.open(newline="") as stream:
            rows = list(csv.DictReader(stream))
        self.assertEqual(Counter(row["group"] for row in rows), {"standard": 4, "retry": 4, "limit": 4})
        rejected = Counter(row["group"] for row in rows
                           if decide({"sku": row["sku"], "quantity": int(row["quantity"])})["decision"] == "REJECTED")
        self.assertEqual(rejected, {"standard": 1, "limit": 3})
