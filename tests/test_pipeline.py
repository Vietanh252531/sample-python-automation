import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from sample_python_automation.models import clean_record
from sample_python_automation.pipeline import run_pipeline, to_csv


class PipelineTest(unittest.TestCase):
    def test_clean_record_normalizes(self):
        record = clean_record({"name": "  Product   A ", "price": "1.250.000 VND"})
        self.assertEqual(record.name, "Product A")
        self.assertEqual(record.price, 1250000.0)

    def test_unusable_records_are_dropped(self):
        self.assertIsNone(clean_record({"name": "", "price": "100"}))
        self.assertIsNone(clean_record({"name": "X", "price": "n/a"}))
        self.assertIsNone(clean_record({"name": "X", "price": "-1"}))

    def test_pipeline_dedupes_and_sorts(self):
        records = run_pipeline([
            {"name": "B", "price": "200"},
            {"name": "A", "price": "100"},
            {"name": "a", "price": "100"},
        ])
        self.assertEqual([r.name for r in records], ["A", "B"])

    def test_csv_export(self):
        text = to_csv(run_pipeline([{"name": "A", "price": 100}]))
        self.assertIn("name,price,source,collected_at", text)
        self.assertIn("A,100.0,sample", text)


if __name__ == "__main__":
    unittest.main()
