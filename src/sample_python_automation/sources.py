from __future__ import annotations

import json
import logging
import time
import urllib.error
import urllib.request
from html.parser import HTMLParser
from typing import Callable

log = logging.getLogger(__name__)

SAMPLE_RECORDS: list[dict[str, object]] = [
    {"name": "  Product   A ", "price": "1.250.000 VND"},
    {"name": "Product B", "price": "990000"},
    {"name": "product a", "price": "1250000"},
    {"name": "", "price": "100"},
    {"name": "Product C", "price": "2.500.000 VND"},
]


class FetchError(RuntimeError):
    pass


def fetch_text(
    url: str,
    *,
    timeout: float = 15.0,
    retries: int = 3,
    backoff_seconds: float = 0.5,
    opener: Callable[..., object] = urllib.request.urlopen,
    sleep: Callable[[float], None] = time.sleep,
) -> str:
    """Fetch UTF-8 text with bounded retries and exponential backoff."""
    last_error: Exception | None = None
    for attempt in range(1, retries + 1):
        request = urllib.request.Request(
            url,
            headers={"User-Agent": "sample-python-automation/1.0", "Accept": "application/json,text/html"},
        )
        try:
            with opener(request, timeout=timeout) as response:  # type: ignore[attr-defined]
                charset = response.headers.get_content_charset() or "utf-8"
                return response.read().decode(charset, errors="replace")
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            last_error = exc
            log.warning("fetch attempt %s/%s failed for %s: %s", attempt, retries, url, exc)
            if attempt < retries:
                sleep(backoff_seconds * (2 ** (attempt - 1)))
    raise FetchError(f"could not fetch {url}: {last_error}")


def parse_json_records(text: str) -> list[dict[str, object]]:
    """Accept either a JSON list or an object containing items/results/data."""
    payload = json.loads(text)
    if isinstance(payload, dict):
        for key in ("items", "results", "data"):
            if isinstance(payload.get(key), list):
                payload = payload[key]
                break
    if not isinstance(payload, list):
        raise ValueError("JSON payload must be a list or contain items/results/data")
    return [item for item in payload if isinstance(item, dict)]


class _ProductHTMLParser(HTMLParser):
    """Extract elements carrying data-name/data-price attributes."""

    def __init__(self) -> None:
        super().__init__()
        self.records: list[dict[str, object]] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = dict(attrs)
        if values.get("data-name") and values.get("data-price"):
            self.records.append({"name": values["data-name"], "price": values["data-price"]})


def parse_html_records(text: str) -> list[dict[str, object]]:
    parser = _ProductHTMLParser()
    parser.feed(text)
    return parser.records


def load_records(source: str, url: str | None = None) -> list[dict[str, object]]:
    if source == "sample":
        return list(SAMPLE_RECORDS)
    if not url:
        raise ValueError(f"--url is required for source {source!r}")
    text = fetch_text(url)
    if source == "api":
        return parse_json_records(text)
    if source == "html":
        return parse_html_records(text)
    raise ValueError(f"unknown source: {source}")
