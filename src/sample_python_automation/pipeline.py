from __future__ import annotations

import csv
import io
import logging

from .models import Record, clean_record

log = logging.getLogger(__name__)


def run_pipeline(raw_records: list[dict[str, object]], *, source: str = "sample") -> list[Record]:
    """Clean, validate, deduplicate by normalized name, and sort by price."""
    cleaned: dict[str, Record] = {}
    rejected = 0
    for raw in raw_records:
        record = clean_record(raw, source=source)
        if record is None:
            rejected += 1
            continue
        cleaned.setdefault(record.name.lower(), record)
    result = sorted(cleaned.values(), key=lambda record: (record.price, record.name.lower()))
    log.info("pipeline input=%s output=%s rejected=%s", len(raw_records), len(result), rejected)
    return result


def to_csv(records: list[Record]) -> str:
    buffer = io.StringIO()
    writer = csv.DictWriter(buffer, fieldnames=["name", "price", "source", "collected_at"])
    writer.writeheader()
    writer.writerows(record.as_dict() for record in records)
    return buffer.getvalue()
