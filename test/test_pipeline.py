import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from pipeline import clean_record, run_pipeline, to_csv


class PipelineTest(unittest.TestCase):
    def test_clean_record_normalizes(self):
        record = clean_record({"name": "  Product   A ", "price": "1.250.000 VND"})
        self.assertEqual(record["name"], "Product A")
        self.assertEqual(record["price"], 1250000.0)

    def test_unusable_records_are_dropped(self):
        self.assertIsNone(clean_record({"name": "", "price": "100"}))
        self.assertIsNone(clean_record({"name": "X", "price": "n/a"}))

    def test_pipeline_dedupes_and_sorts(self):
        records = run_pipeline([
            {"name": "B", "price": "200"},
            {"name": "A", "price": "100"},
            {"name": "a", "price": "100"},
        ])
        self.assertEqual([r["name"] for r in records], ["A", "B"])

    def test_csv_export(self):
        text = to_csv([{"name": "A", "price": 100.0, "source": "sample"}])
        self.assertIn("name,price,source", text)
        self.assertIn("A,100.0,sample", text)


if __name__ == "__main__":
    unittest.main()
