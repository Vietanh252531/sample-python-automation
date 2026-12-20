import argparse
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from sample_python_automation.cli import run_once
from sample_python_automation.pipeline import run_pipeline
from sample_python_automation.storage import RecordStore


class StorageCliTest(unittest.TestCase):
    def test_sqlite_upsert_updates_existing_record(self):
        with tempfile.TemporaryDirectory() as tmp:
            db = Path(tmp) / "records.sqlite3"
            with RecordStore(db) as store:
                store.upsert_many(run_pipeline([{"name": "A", "price": 100}]), input_count=1)
                store.upsert_many(run_pipeline([{"name": "a", "price": 120}]), input_count=1)
                rows = store.list_records()
            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0]["price"], 120.0)

    def test_cli_sample_run_writes_database_and_csv(self):
        with tempfile.TemporaryDirectory() as tmp:
            args = argparse.Namespace(
                source="sample", url=None,
                db=str(Path(tmp) / "records.sqlite3"),
                csv=str(Path(tmp) / "records.csv"),
                interval=0, log_level="INFO",
            )
            count = run_once(args)
            self.assertEqual(count, 3)
            self.assertTrue(Path(args.db).exists())
            self.assertIn("Product B", Path(args.csv).read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
