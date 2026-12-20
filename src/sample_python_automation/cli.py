from __future__ import annotations

import argparse
import logging
import os
import time
from pathlib import Path

from .pipeline import run_pipeline, to_csv
from .sources import load_records
from .storage import RecordStore


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Collect, clean, store and export structured records")
    parser.add_argument("--source", choices=["sample", "api", "html"], default=os.getenv("SOURCE", "sample"))
    parser.add_argument("--url", default=os.getenv("SOURCE_URL"), help="API or HTML URL for --source api/html")
    parser.add_argument("--db", default=os.getenv("DATABASE_PATH", "data/records.sqlite3"))
    parser.add_argument("--csv", default=os.getenv("CSV_PATH", "data/records.csv"))
    parser.add_argument("--interval", type=int, default=0, help="Repeat every N seconds; 0 runs once")
    parser.add_argument("--log-level", default=os.getenv("LOG_LEVEL", "INFO"))
    return parser


def run_once(args: argparse.Namespace) -> int:
    raw = load_records(args.source, args.url)
    records = run_pipeline(raw, source=args.source)
    with RecordStore(args.db) as store:
        store.upsert_many(records, input_count=len(raw))
    csv_path = Path(args.csv)
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    csv_path.write_text(to_csv(records), encoding="utf-8")
    logging.info("stored %s records in %s and exported %s", len(records), args.db, csv_path)
    return len(records)


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    logging.basicConfig(level=args.log_level.upper(), format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    while True:
        run_once(args)
        if args.interval <= 0:
            return 0
        logging.info("sleeping %s seconds before next run", args.interval)
        time.sleep(args.interval)


if __name__ == "__main__":
    raise SystemExit(main())
