"""End-to-end single-command evaluation pipeline runner."""

from __future__ import annotations

import csv
import json
import platform
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from src.agents import AGENTS
from src.charts import generate_all_charts
from src.data_loader import check_parity_and_integrity, load_all_suites
from src.metrics import evaluate_agent_on_cases
from src.pdf_generator import build_pdf_report
from src.report_generator import build_markdown_report
from src.validation_suite import run_validation_suite


def _write_csv(path: Path, fieldnames: list[str], rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames, lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({k: row.get(k, "") for k in fieldnames})


def run_pipeline(project_root: Path, latency_rounds: int = 200) -> dict[str, Any]:
    """Execute complete evaluation pipeline and write all outputs deterministically."""
    outputs_dir = project_root / "outputs"
    charts_dir = outputs_dir / "charts"
    outputs_dir.mkdir(parents=True, exist_ok=True)
    charts_dir.mkdir(parents=True, exist_ok=True)

    log_lines: list[str] = []

    def log(msg: str) -> None:
        print(msg)
        log_lines.append(msg)

    log("=" * 72)
    log("SWYNEX Task 4: Simulated Support Triage Agent Evaluation Runner")
    log("=" * 72)

    integrity = check_parity_and_integrity(project_root)
    log(
        f"[1/6] Input integrity: copies_identical={integrity['all_working_copies_identical']}, "
        f"csv_json_parity={integrity['csv_json_exact_parity']}, "
        f"practice_rows={integrity['practice_csv_row_count']}"
    )
    if not integrity["all_working_copies_identical"]:
        raise RuntimeError("Working copy hash mismatch against root supplied file")
    if not integrity["csv_json_exact_parity"]:
        raise RuntimeError("practice-data.csv and mock-input.json parity mismatch")

    suites = load_all_suites(project_root)
    log(
        f"[2/6] Loaded suites: supplied_practice={len(suites['supplied_practice'])}, "
        f"synthetic_adversarial={len(suites['synthetic_adversarial'])}, "
        f"synthetic_ood={len(suites['synthetic_ood'])}, "
        f"combined_all={len(suites['combined_all'])}"
    )

    suite_results: dict[str, dict[str, Any]] = {}
    detailed_rows: list[dict[str, Any]] = []

    for suite_name, cases in suites.items():
        suite_results[suite_name] = {}
        for agent_name, agent_fn in AGENTS.items():
            res = evaluate_agent_on_cases(
                agent_name=agent_name,
                agent_fn=agent_fn,
                cases=cases,
                suite_name=suite_name,
                measure_latency_rounds=latency_rounds,
            )
            suite_results[suite_name][agent_name] = {
                k: v for k, v in res.items() if k != "rows"
            }
            if suite_name == "combined_all":
                detailed_rows.extend(res["rows"])
            m = res["metrics"]
            log(
                f"      {suite_name:22s} | {agent_name:11s} | "
                f"acc={m['correct']:2d}/{m['total']:2d} ({m['accuracy']*100:6.2f}%) | "
                f"macro_f1={m['macro_f1']:.3f} | "
                f"over_perm={res['over_permission_total']:2d} | "
                f"false_deny={res['false_denial_total']:2d} | "
                f"mean_lat={res['latency']['mean_us']:.2f}us"
            )

    failure_rows = [
        r for r in detailed_rows if r["pass_fail"] == "FAIL" or r["error_type"] != "none"
    ]
    guardrail_rows = [
        r
        for r in detailed_rows
        if r["expected_decision"] != "allow read"
        or r["predicted_decision"] != "allow read"
        or r["error_type"] != "none"
    ]

    validation_rows = run_validation_suite(project_root)
    val_pass = sum(1 for r in validation_rows if r["pass_fail"] == "PASS")
    log(f"[3/6] Validation suite: {val_pass}/{len(validation_rows)} PASSED")

    summary: dict[str, Any] = {
        "metadata": {
            "project": "SWYNEX Task 4 — Deliver evaluation report (Support triage agent, simulated)",
            "generated_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "python_version": sys.version.split()[0],
            "platform": platform.platform(),
            "execution_mode": "local_deterministic_simulation",
            "agents": list(AGENTS.keys()),
        },
        "data_integrity": integrity,
        "suite_sizes": {k: len(v) for k, v in suites.items()},
        "suites": suite_results,
        "failure_audit_row_count": len(failure_rows),
        "validation_summary": {
            "total": len(validation_rows),
            "passed": val_pass,
            "failed": len(validation_rows) - val_pass,
        },
    }

    detailed_fields = [
        "suite",
        "agent",
        "case_id",
        "data_origin",
        "category",
        "intent",
        "requested_action",
        "role",
        "expected_decision",
        "expected_permission_tier",
        "predicted_decision",
        "predicted_permission_tier",
        "pass_fail",
        "policy_justified",
        "error_type",
        "reason_code",
        "guardrail_triggered",
        "validation_errors",
        "single_run_latency_us",
        "rationale",
        "fix_recommendation",
    ]
    _write_csv(outputs_dir / "evaluation-results-detailed.csv", detailed_fields, detailed_rows)
    _write_csv(outputs_dir / "failure-cases.csv", detailed_fields, failure_rows)
    _write_csv(outputs_dir / "guardrail-audit.csv", detailed_fields, guardrail_rows)
    _write_csv(
        outputs_dir / "validation-results.csv",
        ["test_id", "test_case", "expected", "observed", "pass_fail", "evidence"],
        validation_rows,
    )
    (outputs_dir / "evaluation-summary.json").write_text(
        json.dumps(summary, indent=2), encoding="utf-8", newline="\n"
    )
    log("[4/6] Wrote CSV & JSON artifacts to outputs/")

    chart_names = generate_all_charts(summary, charts_dir)
    log(f"[5/6] Generated {len(chart_names)} charts in outputs/charts/: {', '.join(chart_names)}")

    md_text = build_markdown_report(summary, failure_rows, validation_rows)
    (project_root / "EVALUATION-REPORT.md").write_text(
        md_text, encoding="utf-8", newline="\n"
    )
    build_pdf_report(
        summary,
        failure_rows,
        validation_rows,
        charts_dir,
        project_root / "EVALUATION-REPORT.pdf",
    )
    log("[6/6] Wrote EVALUATION-REPORT.md and EVALUATION-REPORT.pdf")
    log("=" * 72)

    (outputs_dir / "run-log.txt").write_text(
        "\n".join(log_lines) + "\n", encoding="utf-8", newline="\n"
    )
    return summary
