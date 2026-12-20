from __future__ import annotations

import sqlite3
from pathlib import Path

from .models import Record

SCHEMA = """
CREATE TABLE IF NOT EXISTS records (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    normalized_name TEXT NOT NULL,
    price REAL NOT NULL CHECK (price >= 0),
    source TEXT NOT NULL,
    collected_at TEXT NOT NULL,
    UNIQUE(normalized_name, source)
);
CREATE TABLE IF NOT EXISTS runs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    source TEXT NOT NULL,
    input_count INTEGER NOT NULL,
    output_count INTEGER NOT NULL,
    finished_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
"""


class RecordStore:
    def __init__(self, path: str | Path) -> None:
        self.path = Path(path)
        if self.path.parent != Path("."):
            self.path.parent.mkdir(parents=True, exist_ok=True)
        self.connection = sqlite3.connect(self.path)
        self.connection.row_factory = sqlite3.Row
        self.connection.executescript(SCHEMA)

    def close(self) -> None:
        self.connection.close()

    def __enter__(self) -> "RecordStore":
        return self

    def __exit__(self, *exc: object) -> None:
        self.close()

    def upsert_many(self, records: list[Record], *, input_count: int) -> int:
        with self.connection:
            self.connection.executemany(
                """
                INSERT INTO records(name, normalized_name, price, source, collected_at)
                VALUES (?, ?, ?, ?, ?)
                ON CONFLICT(normalized_name, source) DO UPDATE SET
                    name=excluded.name,
                    price=excluded.price,
                    collected_at=excluded.collected_at
                """,
                [(r.name, r.name.lower(), r.price, r.source, r.collected_at) for r in records],
            )
            source = records[0].source if records else "empty"
            self.connection.execute(
                "INSERT INTO runs(source, input_count, output_count) VALUES (?, ?, ?)",
                (source, input_count, len(records)),
            )
        return len(records)

    def list_records(self) -> list[dict[str, object]]:
        rows = self.connection.execute(
            "SELECT name, price, source, collected_at FROM records ORDER BY price, name"
        ).fetchall()
        return [dict(row) for row in rows]
