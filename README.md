# Sample Python Automation

A production-style Python data-collection pipeline demonstrating source adapters, resilient HTTP fetching, validation, deduplication, SQLite storage, CSV export, structured logging, scheduled runs and automated tests. It uses only the Python standard library, so it runs anywhere Python 3.11+ is available.

## Architecture

```text
Sample / JSON API / HTML page
            |
            v
   source adapter + retries
            |
            v
 clean -> validate -> deduplicate -> sort
            |
       +----+----+
       v         v
   SQLite      CSV export
```

## Features

- JSON API source supporting list, `items`, `results` and `data` payloads
- HTML source extracting `data-name` / `data-price` product elements
- HTTP timeout, bounded retries and exponential backoff
- Record normalization and validation with typed dataclasses
- Deduplication and price sorting
- SQLite upserts plus run history
- CSV export
- Environment-based configuration and command-line options
- Optional interval scheduling for repeated collection
- Unit tests for pipeline, sources, retry behavior, storage and CLI
- GitHub Actions test matrix for Python 3.11 and 3.12

## Run the sample

```bash
PYTHONPATH=src python3 -m sample_python_automation.cli --source sample
```

Outputs:

- `data/records.sqlite3`
- `data/records.csv`

## Collect from a JSON API

```bash
PYTHONPATH=src python3 -m sample_python_automation.cli \
  --source api \
  --url https://example.com/api/products
```

## Collect from an HTML page

```bash
PYTHONPATH=src python3 -m sample_python_automation.cli \
  --source html \
  --url https://example.com/products
```

## Repeat on an interval

```bash
PYTHONPATH=src python3 -m sample_python_automation.cli --source sample --interval 3600
```

## Tests

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

## Configuration

Copy `.env.example` values into your process environment or pass command-line options. No credentials, customer data or production endpoints are included in this sample.

Copyright © 2026 Viet Anh. All rights reserved.
