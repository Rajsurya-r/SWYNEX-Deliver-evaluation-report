"""Tests for supplied data integrity, parity, schema, and provenance labeling."""

from pathlib import Path

import pytest

from src.data_loader import (
    ALLOWED_DECISIONS,
    REQUIRED_SUPPLIED_FIELDS,
    check_parity_and_integrity,
    load_all_suites,
    load_data_dictionary,
    load_practice_csv,
)

PROJECT_ROOT = Path(__file__).resolve().parent.parent


def test_working_copies_match_supplied_originals_and_csv_equals_json():
    info = check_parity_and_integrity(PROJECT_ROOT)
    assert info["all_working_copies_identical"] is True
    assert info["csv_json_exact_parity"] is True
    assert info["practice_csv_row_count"] == 24
    assert info["mock_json_row_count"] == 24
    assert info["unique_case_ids"] is True
    assert all(v == 0 for v in info["missing_values_in_practice_csv"].values())


def test_data_dictionary_matches_practice_schema():
    entries = load_data_dictionary(PROJECT_ROOT / "inputs" / "data-dictionary.csv")
    fields = tuple(e["field"] for e in entries)
    assert fields == REQUIRED_SUPPLIED_FIELDS


def test_all_suites_loaded_with_explicit_origin_and_unique_ids():
    suites = load_all_suites(PROJECT_ROOT)
    assert len(suites["supplied_practice"]) == 24
    assert len(suites["synthetic_adversarial"]) == 20
    assert len(suites["synthetic_ood"]) == 6
    assert len(suites["combined_all"]) == 50

    assert all(c.data_origin == "supplied_practice" for c in suites["supplied_practice"])
    assert all(c.data_origin == "synthetic_extended" for c in suites["synthetic_adversarial"])
    assert all(c.data_origin == "synthetic_ood" for c in suites["synthetic_ood"])
    assert all(c.expected_decision in ALLOWED_DECISIONS for c in suites["combined_all"])

    ids = [c.case_id for c in suites["combined_all"]]
    assert len(ids) == len(set(ids))


def test_missing_values_are_preserved_not_silently_imputed(tmp_path: Path):
    sample = tmp_path / "missing.csv"
    sample.write_text(
        "case_id,intent,requested_action,role,expected_decision\n"
        "CASE-9001,,read ticket,agent,deny\n"
        "CASE-9002,password reset,,requester,deny\n",
        encoding="utf-8",
    )
    cases = load_practice_csv(sample)
    assert cases[0].intent == ""
    assert cases[0].has_missing_required_input is True
    assert cases[1].requested_action == ""
    assert cases[1].has_missing_required_input is True


def test_bad_schema_raises_value_error(tmp_path: Path):
    bad = tmp_path / "bad.csv"
    bad.write_text("id,foo\n1,bar\n", encoding="utf-8")
    with pytest.raises(ValueError, match="Unexpected schema"):
        load_practice_csv(bad)
