# Product Data Automation

## Problem
Product data in CSV files often contains missing fields, inconsistent values, and duplicates. Checking it by hand is slow and error-prone before an import or update.

## Tech stack
Python · CSV · pytest

## Features
- Validate required fields and basic value formats
- Detect duplicate records by key fields
- Produce a dry-run report before any changes are applied
- Summarise valid, invalid, and duplicate rows
- Keep the workflow generic and file-based

## Run locally
```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python main.py --input products.csv --dry-run
```

## Tests
```bash
pytest
```
15/15 tests passing.

## What I learned
- Designing validation rules that give actionable errors
- Using dry runs to make automation safer
- Testing edge cases such as empty files and duplicate keys
- Writing clear reports for non-technical review
