"""Sample data-collection pipeline: parse -> clean -> validate -> export.

Works on in-memory sample records so it can be reviewed and tested
without network access or real accounts. In production the records
come from an HTTP/API source and are stored in SQL.
"""

import csv
import io
import re


def clean_record(raw):
    """Normalize one raw record; return None if it is unusable."""
    name = re.sub(r"\s+", " ", str(raw.get("name", ""))).strip()
    # Prices may arrive as "1.250.000 VND" or "990000": keep digits only.
    price_text = re.sub(r"[^0-9]", "", str(raw.get("price", "")))
    if not name or not price_text:
        return None
    price = float(price_text)
    return {"name": name, "price": price, "source": raw.get("source", "sample")}


def run_pipeline(raw_records):
    """Clean records, drop duplicates by name, sort by price."""
    seen = {}
    for raw in raw_records:
        record = clean_record(raw)
        if record and record["name"].lower() not in seen:
            seen[record["name"].lower()] = record
    return sorted(seen.values(), key=lambda r: r["price"])


def to_csv(records):
    buffer = io.StringIO()
    writer = csv.DictWriter(buffer, fieldnames=["name", "price", "source"])
    writer.writeheader()
    writer.writerows(records)
    return buffer.getvalue()


if __name__ == "__main__":
    sample = [
        {"name": "  Product   A ", "price": "1.250.000 VND"},
        {"name": "Product B", "price": "990000"},
        {"name": "product a", "price": "1250000"},
        {"name": "", "price": "100"},
    ]
    print(to_csv(run_pipeline(sample)))
