from pathlib import Path
import re


def test_document_taxonomy_codes_are_unique_and_have_review_bucket():
    taxonomy_path = (
        Path(__file__).parents[2]
        / "docs"
        / "governance"
        / "document-classification-taxonomy.md"
    )
    source = taxonomy_path.read_text(encoding="utf-8")
    codes = re.findall(r"^\| ([A-Z][A-Z0-9_]*) \|", source, flags=re.MULTILINE)

    assert codes, "Taxonomy must define at least one stable category code"
    assert len(codes) == len(set(codes)), "Category codes must be unique"
    assert {"GOV", "COR", "CBA", "MTG", "LEG", "HSE", "FIN", "MEM", "EVD", "MED", "TMP"} <= set(codes)


def test_taxonomy_does_not_set_retention_periods_or_grant_access():
    taxonomy_path = (
        Path(__file__).parents[2]
        / "docs"
        / "governance"
        / "document-classification-taxonomy.md"
    )
    source = taxonomy_path.read_text(encoding="utf-8").lower()

    # Retention periods must be approved separately; classification alone
    # must never become an access-control grant.
    assert "хугацааг" in source
    assert "ангиллын код дангаараа хандалтын эрх олгохгүй" in source
