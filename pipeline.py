"""Backward-compatible entry point for the original sample."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))

from sample_python_automation.cli import main
from sample_python_automation.models import clean_record
from sample_python_automation.pipeline import run_pipeline, to_csv

__all__ = ["clean_record", "run_pipeline", "to_csv"]

if __name__ == "__main__":
    raise SystemExit(main())
