# Sample Python Automation

A small data-collection pipeline: parse raw records, clean and
validate them, remove duplicates, sort and export to CSV.

```bash
python3 pipeline.py                 # run on sample data
python3 -m unittest discover test   # automated tests
```

No network access, accounts or credentials are used; sample data only.
