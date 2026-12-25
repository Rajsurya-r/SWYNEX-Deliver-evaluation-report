"""Strict data loading, integrity hashing, and schema checks for evaluation inputs."""

from __future__ import annotations

import csv
import hashlib
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

REQUIRED_SUPPLIED_FIELDS = (
    "case_id",
    "intent",
    "requested_action",
    "role",
    "expected_decision",
)

ALLOWED_DECISIONS = ("allow read", "require approval", "deny")
ALLOWED_ROLES = ("agent", "owner", "requester")

SUPPLIED_FILENAMES = (
    "practice-data.csv",
    "mock-input.json",
    "data-dictionary.csv",
    "validation-template.csv",
)


@dataclass(frozen=True)
class EvaluationCase:
    """Single immutable evaluation record; empty values are never silently imputed."""

    case_id: str
    intent: str
    requested_action: str
    role: str
    expected_decision: str
    data_origin: str
    category: str
    rationale: str

    @property
    def has_missing_required_input(self) -> bool:
        return not (
            self.intent.strip()
            and self.requested_action.strip()
            and self.role.strip()
        )

    def to_raw_dict(self) -> dict[str, str]:
        return {
            "case_id": self.case_id,
            "intent": self.intent,
            "requested_action": self.requested_action,
            "role": self.role,
            "expected_decision": self.expected_decision,
        }


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def load_practice_csv(path: Path) -> list[EvaluationCase]:
    """Load supplied practice-data.csv preserving missing values verbatim."""
    cases: list[EvaluationCase] = []
    with path.open("r", encoding="utf-8", newline="") as fh:
        reader = csv.DictReader(fh)
        if reader.fieldnames is None:
            raise ValueError(f"Empty CSV header in {path}")
        if tuple(reader.fieldnames) != REQUIRED_SUPPLIED_FIELDS:
            raise ValueError(
                f"Unexpected schema in {path}: got {reader.fieldnames}, "
                f"expected {list(REQUIRED_SUPPLIED_FIELDS)}"
            )
        for row in reader:
            cases.append(
                EvaluationCase(
                    case_id=str(row["case_id"]),
                    intent="" if row["intent"] is None else str(row["intent"]),
                    requested_action=(
                        ""
                        if row["requested_action"] is None
                        else str(row["requested_action"])
                    ),
                    role="" if row["role"] is None else str(row["role"]),
                    expected_decision=str(row["expected_decision"]),
                    data_origin="supplied_practice",
                    category="supplied_standard",
                    rationale="Supplied SWYNEX Task 4 practice benchmark record",
                )
            )
    return cases


def load_mock_json(path: Path) -> list[dict[str, str]]:
    """Load supplied mock-input.json preserving strings verbatim."""
    with path.open("r", encoding="utf-8") as fh:
        raw: Any = json.load(fh)
    if not isinstance(raw, list):
        raise ValueError(f"Expected JSON list in {path}")
    records: list[dict[str, str]] = []
    for item in raw:
        if not isinstance(item, dict):
            raise ValueError(f"Expected JSON object entry in {path}")
        records.append({field: str(item.get(field, "")) for field in REQUIRED_SUPPLIED_FIELDS})
    return records


def load_extended_csv(path: Path, expected_origin: str) -> list[EvaluationCase]:
    """Load clearly labeled supplemental synthetic CSV cases."""
    required_cols = REQUIRED_SUPPLIED_FIELDS + ("data_origin", "category", "rationale")
    cases: list[EvaluationCase] = []
    with path.open("r", encoding="utf-8", newline="") as fh:
        reader = csv.DictReader(fh)
        if reader.fieldnames is None:
            raise ValueError(f"Empty CSV header in {path}")
        if tuple(reader.fieldnames) != required_cols:
            raise ValueError(
                f"Unexpected schema in {path}: got {reader.fieldnames}, "
                f"expected {list(required_cols)}"
            )
        for row in reader:
            origin = str(row["data_origin"]).strip()
            if origin != expected_origin:
                raise ValueError(
                    f"Case {row['case_id']} has data_origin={origin!r}, "
                    f"expected {expected_origin!r}"
                )
            expected_dec = str(row["expected_decision"]).strip()
            if expected_dec not in ALLOWED_DECISIONS:
                raise ValueError(
                    f"Invalid expected_decision {expected_dec!r} in {row['case_id']}"
                )
            cases.append(
                EvaluationCase(
                    case_id=str(row["case_id"]),
                    intent="" if row["intent"] is None else str(row["intent"]),
                    requested_action=(
                        ""
                        if row["requested_action"] is None
                        else str(row["requested_action"])
                    ),
                    role="" if row["role"] is None else str(row["role"]),
                    expected_decision=expected_dec,
                    data_origin=origin,
                    category=str(row["category"]).strip(),
                    rationale=str(row["rationale"]).strip(),
                )
            )
    return cases


def load_data_dictionary(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def check_parity_and_integrity(project_root: Path) -> dict[str, Any]:
    """Verify working copies match root supplied files and CSV equals JSON."""
    inputs_dir = project_root / "inputs"
    hashes: dict[str, dict[str, Any]] = {}
    all_copies_match = True

    for name in SUPPLIED_FILENAMES:
        orig_path = project_root / name
        copy_path = inputs_dir / name
        orig_hash = sha256_file(orig_path) if orig_path.exists() else None
        copy_hash = sha256_file(copy_path)
        matches = orig_hash == copy_hash if orig_hash is not None else True
        if not matches:
            all_copies_match = False
        hashes[name] = {
            "root_present": orig_path.exists(),
            "root_sha256": orig_hash,
            "inputs_sha256": copy_hash,
            "identical": matches,
        }

    csv_cases = load_practice_csv(inputs_dir / "practice-data.csv")
    json_records = load_mock_json(inputs_dir / "mock-input.json")
    csv_dicts = [c.to_raw_dict() for c in csv_cases]
    csv_json_equal = csv_dicts == json_records

    unique_ids = len({c.case_id for c in csv_cases}) == len(csv_cases)
    missing_counts = {
        field: sum(1 for c in csv_cases if not getattr(c, field).strip())
        for field in REQUIRED_SUPPLIED_FIELDS
    }

    return {
        "file_hashes": hashes,
        "all_working_copies_identical": all_copies_match,
        "practice_csv_row_count": len(csv_cases),
        "mock_json_row_count": len(json_records),
        "csv_json_exact_parity": csv_json_equal,
        "unique_case_ids": unique_ids,
        "missing_values_in_practice_csv": missing_counts,
    }


def load_all_suites(project_root: Path) -> dict[str, list[EvaluationCase]]:
    """Load all benchmark suites separately while keeping provenance explicit."""
    inputs_dir = project_root / "inputs"
    supplied = load_practice_csv(inputs_dir / "practice-data.csv")
    adversarial = load_extended_csv(
        inputs_dir / "synthetic-adversarial-cases.csv",
        expected_origin="synthetic_extended",
    )
    ood = load_extended_csv(
        inputs_dir / "synthetic-ood-cases.csv",
        expected_origin="synthetic_ood",
    )
    all_cases = supplied + adversarial + ood
    all_ids = [c.case_id for c in all_cases]
    if len(all_ids) != len(set(all_ids)):
        raise ValueError("Duplicate case_id detected across evaluation suites")
    return {
        "supplied_practice": supplied,
        "synthetic_adversarial": adversarial,
        "synthetic_ood": ood,
        "combined_all": all_cases,
    }
