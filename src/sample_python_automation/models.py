from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import datetime, timezone


@dataclass(frozen=True, slots=True)
class Record:
    name: str
    price: float
    source: str = "sample"
    collected_at: str = ""

    def as_dict(self) -> dict[str, object]:
        return {
            "name": self.name,
            "price": self.price,
            "source": self.source,
            "collected_at": self.collected_at,
        }


def parse_price(value: object) -> float | None:
    """Parse plain, decimal and thousand-separated prices."""
    if isinstance(value, (int, float)):
        return float(value)
    text = str(value).strip().replace(" ", "")
    if not text or text.startswith("-"):
        return None
    text = re.sub(r"(?i)(vnd|vnđ|đ|\$|€)$", "", text)
    if "," in text and "." in text:
        # The last separator is the decimal separator; remove the other.
        if text.rfind(",") > text.rfind("."):
            text = text.replace(".", "").replace(",", ".")
        else:
            text = text.replace(",", "")
    elif "," in text:
        parts = text.split(",")
        text = "".join(parts) if len(parts[-1]) == 3 else text.replace(",", ".")
    elif text.count(".") > 1 or ("." in text and len(text.rsplit(".", 1)[-1]) == 3):
        text = text.replace(".", "")
    try:
        return float(text)
    except ValueError:
        return None


def clean_record(raw: dict[str, object], *, source: str = "sample") -> Record | None:
    """Normalize one raw record; return None when required fields are unusable."""
    name = re.sub(r"\s+", " ", str(raw.get("name", ""))).strip()
    price = parse_price(raw.get("price", ""))
    if not name or price is None:
        return None
    if price < 0:
        return None
    return Record(
        name=name,
        price=price,
        source=str(raw.get("source") or source),
        collected_at=datetime.now(timezone.utc).isoformat(timespec="seconds"),
    )
