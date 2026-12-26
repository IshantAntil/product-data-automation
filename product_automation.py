"""Validate and enrich product CSV data before import (dry-run by default)."""
import argparse
import csv
import re
import sys
from collections import Counter
from pathlib import Path

REQUIRED = ["sku", "title", "price"]


def slugify(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def seo_title(row):
    title = row.get("title", "").strip()
    return title[:60].rstrip()


def validate_rows(rows):
    errors = []
    skus = Counter(r.get("sku", "").strip() for r in rows if r.get("sku"))
    for i, row in enumerate(rows, start=2):  # row 1 is the header
        for field in REQUIRED:
            if not str(row.get(field, "")).strip():
                errors.append(f"row {i}: missing {field}")
        sku = row.get("sku", "").strip()
        if sku and skus[sku] > 1:
            errors.append(f"row {i}: duplicate sku {sku}")
        try:
            if float(row.get("price", "")) <= 0:
                errors.append(f"row {i}: price must be positive")
        except ValueError:
            if row.get("price"):
                errors.append(f"row {i}: price is not a number")
        compare = row.get("compare_at_price", "").strip()
        if compare:
            try:
                if float(compare) < float(row["price"]):
                    errors.append(f"row {i}: compare_at_price below price")
            except ValueError:
                errors.append(f"row {i}: compare_at_price is not a number")
    return errors


def enrich(rows):
    for row in rows:
        row.setdefault("handle", slugify(row.get("title", "")))
        if not row["handle"]:
            row["handle"] = slugify(row.get("title", ""))
        row["seo_title"] = seo_title(row)
        row["seo_description"] = (row.get("description", "").strip() or row.get("title", ""))[:155]
    return rows


def process(input_path, output_path=None, dry_run=True):
    with open(input_path, newline="", encoding="utf-8-sig") as fh:
        rows = list(csv.DictReader(fh))
    errors = validate_rows(rows)
    enriched = enrich(rows)
    if dry_run:
        print(f"DRY RUN: {len(rows)} rows, {len(errors)} errors; nothing written")
    elif output_path and not errors:
        fields = list(enriched[0]) if enriched else REQUIRED
        with open(output_path, "w", newline="", encoding="utf-8") as fh:
            writer = csv.DictWriter(fh, fieldnames=fields)
            writer.writeheader()
            writer.writerows(enriched)
        print(f"Wrote {len(enriched)} rows to {output_path}")
    for error in errors:
        print(error, file=sys.stderr)
    return errors


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--apply", action="store_true", help="write output (default: dry run)")
    args = parser.parse_args(argv)
    errors = process(args.input, args.output, dry_run=not args.apply)
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
