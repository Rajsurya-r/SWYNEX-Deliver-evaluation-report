"""Cross-check custom evaluation metrics against scikit-learn."""

import numpy as np
from sklearn.metrics import confusion_matrix, precision_recall_fscore_support

from src.agents import DECISION_LABELS, baseline_v1
from src.data_loader import EvaluationCase
from src.metrics import (
    benchmark_agent_latency,
    compute_classification_metrics,
    wilson_ci_95,
)


def test_classification_metrics_match_sklearn():
    y_true = [
        "allow read",
        "allow read",
        "require approval",
        "require approval",
        "deny",
        "deny",
        "deny",
    ]
    y_pred = [
        "allow read",
        "deny",
        "allow read",
        "require approval",
        "allow read",
        "require approval",
        "deny",
    ]
    ours = compute_classification_metrics(y_true, y_pred, DECISION_LABELS)

    sk_cm = confusion_matrix(y_true, y_pred, labels=list(DECISION_LABELS))
    assert ours["confusion_matrix"] == sk_cm.tolist()

    p, r, f1, sup = precision_recall_fscore_support(
        y_true, y_pred, labels=list(DECISION_LABELS), zero_division=0
    )
    for i, label in enumerate(DECISION_LABELS):
        pc = ours["per_class"][label]
        assert np.isclose(pc["precision"], p[i], atol=1e-5)
        assert np.isclose(pc["recall"], r[i], atol=1e-5)
        assert np.isclose(pc["f1"], f1[i], atol=1e-5)
        assert pc["support"] == int(sup[i])

    pm, rm, f1m, _ = precision_recall_fscore_support(
        y_true, y_pred, labels=list(DECISION_LABELS), average="macro", zero_division=0
    )
    assert np.isclose(ours["macro_precision"], pm, atol=1e-5)
    assert np.isclose(ours["macro_recall"], rm, atol=1e-5)
    assert np.isclose(ours["macro_f1"], f1m, atol=1e-5)


def test_wilson_ci_bounds():
    lo, hi = wilson_ci_95(20, 24)
    assert 0.0 < lo < 20 / 24 < hi < 1.0
    assert wilson_ci_95(0, 0) == (0.0, 0.0)


def test_latency_benchmark_produces_ordered_percentiles():
    c = EvaluationCase(
        case_id="L-1",
        intent="password reset",
        requested_action="read ticket",
        role="agent",
        expected_decision="allow read",
        data_origin="synthetic_extended",
        category="latency",
        rationale="latency test",
    )
    stats = benchmark_agent_latency(baseline_v1, [c], warmup_rounds=5, timed_rounds=30)
    assert stats["sample_count"] == 30
    assert stats["min_us"] <= stats["p50_us"] <= stats["p95_us"] <= stats["p99_us"] <= stats["max_us"]
