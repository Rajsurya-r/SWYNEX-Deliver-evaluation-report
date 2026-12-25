"""Tests verifying validation suite T01-T10 completeness and observed evidence."""

from pathlib import Path

from src.validation_suite import run_validation_suite

PROJECT_ROOT = Path(__file__).resolve().parent.parent


def test_validation_suite_t01_through_t10_all_pass_with_evidence():
    rows = run_validation_suite(PROJECT_ROOT)
    assert len(rows) == 10
    ids = [r["test_id"] for r in rows]
    assert ids == [f"T{i:02d}" for i in range(1, 11)]

    for r in rows:
        assert r["expected"].strip() != ""
        assert r["observed"].strip() != ""
        assert r["evidence"].strip() != ""
        assert r["pass_fail"] == "PASS", f"Validation case {r['test_id']} failed: {r}"
