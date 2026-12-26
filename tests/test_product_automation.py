import csv
from product_automation import enrich, process, slugify, validate_rows


def row(**kw):
    base = {"sku": "SKU-1", "title": "Blue Widget", "price": "19.99"}
    base.update(kw)
    return base


def test_valid_row_has_no_errors():
    assert validate_rows([row()]) == []


def test_duplicate_sku_flagged():
    errors = validate_rows([row(), row(title="Other")])
    assert any("duplicate sku" in e for e in errors)


def test_missing_and_bad_price_flagged():
    errors = validate_rows([row(title="", price="-1")])
    assert any("missing title" in e for e in errors)
    assert any("positive" in e for e in errors)


def test_compare_at_below_price_flagged():
    errors = validate_rows([row(compare_at_price="9.99")])
    assert any("compare_at_price" in e for e in errors)


def test_slugify_and_seo_enrichment():
    assert slugify("Blue Widget (Large)!") == "blue-widget-large"
    enriched = enrich([row(description="A sturdy widget.")])[0]
    assert enriched["handle"] == "blue-widget"
    assert enriched["seo_title"] == "Blue Widget"


def test_dry_run_writes_nothing(tmp_path, capsys):
    src = tmp_path / "in.csv"
    out = tmp_path / "out.csv"
    with open(src, "w", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=["sku", "title", "price"])
        writer.writeheader()
        writer.writerow(row())
    assert process(src, out, dry_run=True) == []
    assert not out.exists()
    assert "DRY RUN" in capsys.readouterr().out
