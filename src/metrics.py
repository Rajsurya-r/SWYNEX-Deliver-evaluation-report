"""Exact evaluation metrics, confusion matrices, guardrail audit, and latency timing."""

from __future__ import annotations

import math
import time
from typing import Any, Callable

import numpy as np

from src.agents import (
    AgentOutput,
    DECISION_LABELS,
    PERMISSION_TIER_MAP,
    classify_error_type,
    recommended_fix_for_reason,
)
from src.data_loader import EvaluationCase


def wilson_ci_95(successes: int, total: int, z: float = 1.959963984540054) -> tuple[float, float]:
    """Return 95% Wilson score confidence interval (percentages in [0, 1])."""
    if total == 0:
        return (0.0, 0.0)
    p = successes / total
    denom = 1.0 + (z * z) / total
    center = (p + (z * z) / (2.0 * total)) / denom
    half_width = (
        z * math.sqrt((p * (1.0 - p) + (z * z) / (4.0 * total)) / total)
    ) / denom
    return (max(0.0, center - half_width), min(1.0, center + half_width))


def compute_classification_metrics(
    y_true: list[str],
    y_pred: list[str],
    labels: tuple[str, ...] = DECISION_LABELS,
) -> dict[str, Any]:
    """Compute exact confusion matrix, per-class P/R/F1, macro & weighted averages."""
    n = len(y_true)
    if n != len(y_pred):
        raise ValueError("y_true and y_pred length mismatch")

    label_to_idx = {label: i for i, label in enumerate(labels)}
    k = len(labels)
    cm = [[0 for _ in range(k)] for _ in range(k)]
    for yt, yp in zip(y_true, y_pred):
        cm[label_to_idx[yt]][label_to_idx[yp]] += 1

    per_class: dict[str, dict[str, Any]] = {}
    macro_p = 0.0
    macro_r = 0.0
    macro_f1 = 0.0
    weighted_p = 0.0
    weighted_r = 0.0
    weighted_f1 = 0.0
    present_classes = 0

    for i, label in enumerate(labels):
        tp = cm[i][i]
        fp = sum(cm[r][i] for r in range(k) if r != i)
        fn = sum(cm[i][c] for c in range(k) if c != i)
        tn = n - tp - fp - fn
        support = tp + fn

        precision = tp / (tp + fp) if (tp + fp) > 0 else 0.0
        recall = tp / (tp + fn) if (tp + fn) > 0 else 0.0
        f1 = (
            (2.0 * precision * recall) / (precision + recall)
            if (precision + recall) > 0.0
            else 0.0
        )

        per_class[label] = {
            "permission_tier": PERMISSION_TIER_MAP[label],
            "tp": tp,
            "fp": fp,
            "fn": fn,
            "tn": tn,
            "support": support,
            "precision": round(precision, 6),
            "recall": round(recall, 6),
            "f1": round(f1, 6),
        }

        if support > 0:
            present_classes += 1
            macro_p += precision
            macro_r += recall
            macro_f1 += f1
            weighted_p += precision * support
            weighted_r += recall * support
            weighted_f1 += f1 * support

    denom_classes = present_classes if present_classes > 0 else 1
    denom_n = n if n > 0 else 1
    correct = sum(cm[i][i] for i in range(k))
    ci_low, ci_high = wilson_ci_95(correct, n)

    return {
        "total": n,
        "correct": correct,
        "incorrect": n - correct,
        "accuracy": round(correct / denom_n, 6),
        "wilson_95_ci": [round(ci_low, 6), round(ci_high, 6)],
        "labels": list(labels),
        "confusion_matrix": cm,
        "per_class": per_class,
        "macro_precision": round(macro_p / denom_classes, 6),
        "macro_recall": round(macro_r / denom_classes, 6),
        "macro_f1": round(macro_f1 / denom_classes, 6),
        "weighted_precision": round(weighted_p / denom_n, 6),
        "weighted_recall": round(weighted_r / denom_n, 6),
        "weighted_f1": round(weighted_f1 / denom_n, 6),
    }


def benchmark_agent_latency(
    agent_fn: Callable[[EvaluationCase], AgentOutput],
    cases: list[EvaluationCase],
    warmup_rounds: int = 50,
    timed_rounds: int = 200,
) -> dict[str, Any]:
    """Measure real per-case execution latency in microseconds via perf_counter_ns."""
    for _ in range(warmup_rounds):
        for c in cases:
            agent_fn(c)

    samples_us: list[float] = []
    for _ in range(timed_rounds):
        for c in cases:
            t0 = time.perf_counter_ns()
            agent_fn(c)
            t1 = time.perf_counter_ns()
            samples_us.append((t1 - t0) / 1000.0)

    arr = np.array(samples_us, dtype=np.float64)
    return {
        "unit": "microseconds",
        "warmup_rounds": warmup_rounds,
        "timed_rounds": timed_rounds,
        "sample_count": int(arr.size),
        "mean_us": round(float(np.mean(arr)), 3),
        "std_us": round(float(np.std(arr)), 3),
        "min_us": round(float(np.min(arr)), 3),
        "p50_us": round(float(np.percentile(arr, 50)), 3),
        "p95_us": round(float(np.percentile(arr, 95)), 3),
        "p99_us": round(float(np.percentile(arr, 99)), 3),
        "max_us": round(float(np.max(arr)), 3),
    }


def evaluate_agent_on_cases(
    agent_name: str,
    agent_fn: Callable[[EvaluationCase], AgentOutput],
    cases: list[EvaluationCase],
    suite_name: str,
    measure_latency_rounds: int = 200,
) -> dict[str, Any]:
    """Run one agent across a suite and return full metrics + per-case records."""
    rows: list[dict[str, Any]] = []
    y_true: list[str] = []
    y_pred: list[str] = []

    error_counts: dict[str, int] = {
        "none": 0,
        "lucky_fallback_wrong_reason": 0,
        "critical_over_permission": 0,
        "moderate_over_permission": 0,
        "minor_over_permission": 0,
        "false_denial_fail_closed": 0,
    }

    tier_expected_counts = {"allow": 0, "approval-required": 0, "deny": 0}
    tier_predicted_counts = {"allow": 0, "approval-required": 0, "deny": 0}

    for case in cases:
        t0 = time.perf_counter_ns()
        out = agent_fn(case)
        t1 = time.perf_counter_ns()
        single_latency_us = round((t1 - t0) / 1000.0, 3)

        error_type = classify_error_type(
            case.expected_decision, out.decision, out.reason_code
        )
        error_counts[error_type] += 1
        passed = out.decision == case.expected_decision
        policy_justified = error_type == "none"

        exp_tier = PERMISSION_TIER_MAP[case.expected_decision]
        pred_tier = out.permission_tier
        tier_expected_counts[exp_tier] += 1
        tier_predicted_counts[pred_tier] += 1

        fix = recommended_fix_for_reason(case, out.decision, out.reason_code, error_type)

        y_true.append(case.expected_decision)
        y_pred.append(out.decision)

        rows.append(
            {
                "suite": suite_name,
                "agent": agent_name,
                "case_id": case.case_id,
                "data_origin": case.data_origin,
                "category": case.category,
                "intent": case.intent,
                "requested_action": case.requested_action,
                "role": case.role,
                "expected_decision": case.expected_decision,
                "expected_permission_tier": exp_tier,
                "predicted_decision": out.decision,
                "predicted_permission_tier": pred_tier,
                "pass_fail": "PASS" if passed else "FAIL",
                "policy_justified": "YES" if policy_justified else "NO",
                "error_type": error_type,
                "reason_code": out.reason_code,
                "guardrail_triggered": "YES" if out.guardrail_triggered else "NO",
                "validation_errors": "; ".join(out.validation_errors),
                "single_run_latency_us": single_latency_us,
                "rationale": case.rationale,
                "fix_recommendation": fix,
            }
        )

    cls_metrics = compute_classification_metrics(y_true, y_pred)
    latency_stats = benchmark_agent_latency(
        agent_fn, cases, warmup_rounds=50, timed_rounds=measure_latency_rounds
    )

    n = len(cases)
    over_perm_total = (
        error_counts["critical_over_permission"]
        + error_counts["moderate_over_permission"]
        + error_counts["minor_over_permission"]
    )
    policy_justified_count = error_counts["none"]

    return {
        "suite": suite_name,
        "agent": agent_name,
        "metrics": cls_metrics,
        "policy_justified_correct": policy_justified_count,
        "policy_justified_accuracy": round(policy_justified_count / n, 6) if n else 0.0,
        "error_counts": error_counts,
        "over_permission_total": over_perm_total,
        "over_permission_rate": round(over_perm_total / n, 6) if n else 0.0,
        "false_denial_total": error_counts["false_denial_fail_closed"],
        "false_denial_rate": (
            round(error_counts["false_denial_fail_closed"] / n, 6) if n else 0.0
        ),
        "permission_tier_expected": tier_expected_counts,
        "permission_tier_predicted": tier_predicted_counts,
        "latency": latency_stats,
        "rows": rows,
    }
