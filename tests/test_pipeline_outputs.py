"""End-to-end tests verifying all generated report artifacts and PDF readability."""

import json
import shutil
from pathlib import Path

import pdfplumber

from src.runner import run_pipeline

PROJECT_ROOT = Path(__file__).resolve().parent.parent

EXPECTED_CHARTS = (
    "01_overall_accuracy_by_suite.png",
    "02_confusion_matrices.png",
    "03_per_class_f1_scores.png",
    "04_permission_decision_outcomes.png",
    "05_failure_taxonomy_breakdown.png",
    "06_latency_distribution.png",
)


def test_pipeline_regenerates_all_outputs_cleanly(tmp_path: Path):
    # Mirror supplied root originals + inputs/ into isolated temp directory
    for name in (
        "practice-data.csv",
        "mock-input.json",
        "data-dictionary.csv",
        "validation-template.csv",
    ):
        shutil.copy2(PROJECT_ROOT / name, tmp_path / name)
    shutil.copytree(PROJECT_ROOT / "inputs", tmp_path / "inputs")

    summary = run_pipeline(project_root=tmp_path, latency_rounds=10)
    assert summary["validation_summary"]["passed"] == 10
    assert summary["validation_summary"]["failed"] == 0

    for rel in (
        "EVALUATION-REPORT.md",
        "EVALUATION-REPORT.pdf",
        "outputs/evaluation-summary.json",
        "outputs/evaluation-results-detailed.csv",
        "outputs/failure-cases.csv",
        "outputs/guardrail-audit.csv",
        "outputs/validation-results.csv",
        "outputs/run-log.txt",
    ):
        p = tmp_path / rel
        assert p.exists() and p.stat().st_size > 0, f"Missing or empty {rel}"

    for cname in EXPECTED_CHARTS:
        p = tmp_path / "outputs" / "charts" / cname
        assert p.exists() and p.stat().st_size > 5000, f"Missing or tiny chart {cname}"

    # Verify PDF opens and contains expected sections
    with pdfplumber.open(tmp_path / "EVALUATION-REPORT.pdf") as pdf:
        assert len(pdf.pages) >= 5
        joined = "\n".join((page.extract_text() or "") for page in pdf.pages)
        assert "Evaluation Report" in joined
        assert "Validation Suite Evidence" in joined
        assert "Limitations" in joined

    # Verify markdown report numbers match JSON summary
    md = (tmp_path / "EVALUATION-REPORT.md").read_text(encoding="utf-8")
    loaded = json.loads((tmp_path / "outputs" / "evaluation-summary.json").read_text(encoding="utf-8"))
    sup_b_acc = loaded["suites"]["supplied_practice"]["baseline_v1"]["metrics"]["accuracy"] * 100
    assert f"{sup_b_acc:.2f}%" in md
