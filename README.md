# Sample Python Automation

[![Tests](https://github.com/Vietanh252531/sample-python-automation/actions/workflows/tests.yml/badge.svg)](https://github.com/Vietanh252531/sample-python-automation/actions/workflows/tests.yml)

A production-style Python data-collection pipeline demonstrating source adapters, resilient HTTP fetching, validation, deduplication, SQLite storage, CSV export, structured logging, scheduled runs and automated tests. It uses only the Python standard library, so it runs anywhere Python 3.11+ is available.

## Quick start

```bash
make test
make run
```

Expected sample output:

```text
INFO sample_python_automation.pipeline: pipeline input=5 output=3 rejected=1
INFO root: stored 3 records in data/records.sqlite3 and exported data/records.csv
```

Generated CSV:

```csv
name,price,source,collected_at
Product B,990000.0,sample,<UTC timestamp>
Product A,1250000.0,sample,<UTC timestamp>
Product C,2500000.0,sample,<UTC timestamp>
```

## Docker

```bash
make docker-run
```

The image runs as a non-root user and writes the SQLite database and CSV export to the mounted `data/` directory.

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


## Design decisions

- **Standard library only:** the sample stays portable and auditable; production adapters can be added behind the same source interface when a project needs a specific SDK or browser engine.
- **Fail visibly, retry narrowly:** network reads use timeouts, bounded retries and exponential backoff. Invalid records are rejected and counted instead of being silently coerced into misleading data.
- **Idempotent storage:** SQLite upserts use a normalized-name/source uniqueness constraint, so scheduled reruns update existing records instead of creating duplicates.
- **Separation of concerns:** source adapters, record normalization, pipeline rules, persistence and CLI orchestration are separate modules with focused tests.
- **Operational traceability:** each run records input/output counts, and structured logs show fetch failures, rejected records and output locations.

## Project layout

```text
src/sample_python_automation/
  cli.py        Command-line interface, configuration and scheduling loop
  sources.py    Sample, JSON API and HTML adapters; resilient HTTP fetching
  models.py     Typed records, price parsing and normalization
  pipeline.py   Validation, deduplication, sorting and CSV rendering
  storage.py    SQLite schema, upserts and run history
tests/          Unit and integration-style tests
examples/      Sample JSON and HTML inputs
```

## Security and data handling

- No credentials, customer data or production endpoints are included.
- Configuration is supplied through environment variables or CLI options; secrets must not be committed to the repository.
- Remote content is treated as untrusted input and validated before storage.
- Before collecting from a real website or API, confirm authorization, rate limits, robots/terms requirements and data-retention rules for that source.
- For production use, add source-specific authentication through a secret manager, alerting on repeated fetch failures, backups for the database and monitoring around scheduled runs.

## Quality gates

- 10 automated tests covering normalization, JSON/HTML parsing, retry behaviour, SQLite upserts and the CLI sample run.
- GitHub Actions runs the suite on Python 3.11 and 3.12 for every push and pull request.
- `make test` is the canonical local verification command.
