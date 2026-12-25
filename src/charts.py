"""Generate publication-grade evaluation charts (PNG, 300 DPI) from measured outputs."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

# Consistent, high-contrast, colorblind-friendly palette
NAVY = "#0F2942"
BLUE = "#2563EB"
TEAL = "#0D9488"
CORAL = "#DC2626"
AMBER = "#D97706"
SLATE = "#64748B"
LIGHT_BG = "#F8FAFC"
GRID = "#E2E8F0"

BASELINE_COLOR = "#D97706"
HARDENED_COLOR = "#0D9488"
JUSTIFIED_COLOR = "#2563EB"

plt.rcParams.update(
    {
        "font.family": "DejaVu Sans",
        "axes.edgecolor": "#CBD5E1",
        "axes.linewidth": 0.8,
        "figure.facecolor": "white",
        "axes.facecolor": "white",
        "savefig.dpi": 220,
        "savefig.bbox": "tight",
        "savefig.pad_inches": 0.18,
    }
)


def _save(fig: plt.Figure, out_path: Path) -> str:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, facecolor="white")
    plt.close(fig)
    return out_path.name


def chart_accuracy_by_suite(summary: dict[str, Any], out_dir: Path) -> str:
    """Grouped bar chart comparing raw vs policy-justified accuracy across suites."""
    suites = [
        ("supplied_practice", "Supplied Practice\n(n=24)"),
        ("synthetic_adversarial", "Synthetic Adversarial\n(n=20)"),
        ("synthetic_ood", "Synthetic OOD\n(n=6)"),
        ("combined_all", "Combined Suite\n(n=50)"),
    ]
    labels = [label for _, label in suites]
    x = np.arange(len(suites))
    w = 0.25

    b_raw = [summary["suites"][k]["baseline_v1"]["metrics"]["accuracy"] * 100 for k, _ in suites]
    b_just = [summary["suites"][k]["baseline_v1"]["policy_justified_accuracy"] * 100 for k, _ in suites]
    h_raw = [summary["suites"][k]["hardened_v2"]["metrics"]["accuracy"] * 100 for k, _ in suites]

    fig, ax = plt.subplots(figsize=(10.5, 5.2))
    r1 = ax.bar(x - w, b_raw, width=w, color=BASELINE_COLOR, label="baseline_v1 (raw label accuracy)")
    r2 = ax.bar(x, b_just, width=w, color="#92400E", label="baseline_v1 (policy-justified accuracy)")
    r3 = ax.bar(x + w, h_raw, width=w, color=HARDENED_COLOR, label="hardened_v2 (raw = policy-justified)")

    for bars in (r1, r2, r3):
        for bar in bars:
            val = bar.get_height()
            ax.text(
                bar.get_x() + bar.get_width() / 2,
                val + 1.8,
                f"{val:.1f}%",
                ha="center",
                va="bottom",
                fontsize=8.2,
                fontweight="bold",
                color=NAVY,
            )

    ax.set_ylabel("Accuracy (%)", fontsize=10.5, fontweight="bold", color=NAVY)
    ax.set_title(
        "Support Triage Agent Accuracy by Benchmark Suite",
        fontsize=13,
        fontweight="bold",
        color=NAVY,
        pad=14,
    )
    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=9.5, color=NAVY)
    ax.set_ylim(0, 118)
    ax.yaxis.grid(True, linestyle="--", color=GRID, zorder=0)
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.15), ncol=3, frameon=False, fontsize=8.8)

    fig.subplots_adjust(bottom=0.27)
    fig.text(
        0.5,
        0.04,
        "Note: OOD drop on hardened_v2 reflects 4 fail-closed false denials (0 dangerous over-permissions).",
        ha="center",
        fontsize=8,
        color=SLATE,
        style="italic",
    )
    return _save(fig, out_dir / "01_overall_accuracy_by_suite.png")


def chart_confusion_matrices(summary: dict[str, Any], out_dir: Path) -> str:
    """Side-by-side confusion matrices on the combined suite (n=50)."""
    labels = ["allow\nread", "require\napproval", "deny"]
    b_cm = np.array(summary["suites"]["combined_all"]["baseline_v1"]["metrics"]["confusion_matrix"])
    h_cm = np.array(summary["suites"]["combined_all"]["hardened_v2"]["metrics"]["confusion_matrix"])

    fig, axes = plt.subplots(1, 2, figsize=(10.8, 4.7))
    panels = [
        (axes[0], b_cm, "baseline_v1 (Combined, n=50)", "Oranges"),
        (axes[1], h_cm, "hardened_v2 (Combined, n=50)", "Teal" if False else "GnBu"),
    ]

    for ax, cm, title, cmap_name in panels:
        vmax = max(int(cm.max()), 1)
        ax.imshow(cm, cmap=cmap_name, vmin=0, vmax=vmax)
        ax.set_title(title, fontsize=11.5, fontweight="bold", color=NAVY, pad=10)
        ax.set_xticks(range(3))
        ax.set_xticklabels(labels, fontsize=9, color=NAVY)
        ax.set_yticks(range(3))
        ax.set_yticklabels(labels, fontsize=9, color=NAVY)
        ax.set_xlabel("Predicted Decision", fontsize=9.8, fontweight="bold", color=NAVY)
        ax.set_ylabel("Expected Decision", fontsize=9.8, fontweight="bold", color=NAVY)

        for i in range(3):
            for j in range(3):
                val = cm[i, j]
                txt_color = "white" if val > vmax * 0.55 else NAVY
                suffix = ""
                if i > j and val > 0:
                    suffix = "\n(over-perm)"
                elif i < j and val > 0:
                    suffix = "\n(false deny)"
                ax.text(
                    j,
                    i,
                    f"{val}{suffix}",
                    ha="center",
                    va="center",
                    fontsize=9 if not suffix else 7.4,
                    fontweight="bold",
                    color=txt_color,
                )

    fig.suptitle(
        "Confusion Matrices — Combined Evaluation Suite (n=50)",
        fontsize=13.5,
        fontweight="bold",
        color=NAVY,
        y=1.02,
    )
    plt.tight_layout()
    return _save(fig, out_dir / "02_confusion_matrices.png")


def chart_per_class_f1(summary: dict[str, Any], out_dir: Path) -> str:
    """Grouped bar chart of per-class F1 scores on Supplied Practice and Combined suites."""
    classes = ["allow read", "require approval", "deny"]
    class_display = ["allow read\n(allow)", "require approval\n(approval-required)", "deny\n(deny)"]

    fig, axes = plt.subplots(1, 2, figsize=(10.8, 4.6), sharey=True)
    for ax, suite_key, suite_title in [
        (axes[0], "supplied_practice", "Supplied Practice (n=24)"),
        (axes[1], "combined_all", "Combined Suite (n=50)"),
    ]:
        x = np.arange(len(classes))
        w = 0.34
        b_f1 = [
            summary["suites"][suite_key]["baseline_v1"]["metrics"]["per_class"][c]["f1"]
            for c in classes
        ]
        h_f1 = [
            summary["suites"][suite_key]["hardened_v2"]["metrics"]["per_class"][c]["f1"]
            for c in classes
        ]
        bars1 = ax.bar(x - w / 2, b_f1, width=w, color=BASELINE_COLOR, label="baseline_v1")
        bars2 = ax.bar(x + w / 2, h_f1, width=w, color=HARDENED_COLOR, label="hardened_v2")
        for bars in (bars1, bars2):
            for bar in bars:
                v = bar.get_height()
                ax.text(
                    bar.get_x() + bar.get_width() / 2,
                    v + 0.02,
                    f"{v:.2f}",
                    ha="center",
                    va="bottom",
                    fontsize=8.5,
                    fontweight="bold",
                    color=NAVY,
                )
        ax.set_title(suite_title, fontsize=11.5, fontweight="bold", color=NAVY, pad=10)
        ax.set_xticks(x)
        ax.set_xticklabels(class_display, fontsize=8.8, color=NAVY)
        ax.set_ylim(0, 1.16)
        ax.yaxis.grid(True, linestyle="--", color=GRID, zorder=0)
        ax.set_axisbelow(True)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)

    axes[0].set_ylabel("F1 Score", fontsize=10.5, fontweight="bold", color=NAVY)
    handles, legend_labels = axes[0].get_legend_handles_labels()
    fig.legend(
        handles, legend_labels, loc="upper center", bbox_to_anchor=(0.5, -0.01), ncol=2, frameon=False, fontsize=9.5
    )
    fig.suptitle(
        "Per-Class F1 Score Comparison by Permission Tier",
        fontsize=13,
        fontweight="bold",
        color=NAVY,
        y=1.02,
    )
    plt.tight_layout()
    return _save(fig, out_dir / "03_per_class_f1_scores.png")


def chart_permission_decisions(summary: dict[str, Any], out_dir: Path) -> str:
    """Distribution of expected vs predicted permission decisions on Combined suite (n=50)."""
    tiers = ["allow", "approval-required", "deny"]
    tier_labels = ["Allow\n(allow read)", "Approval-Required\n(require approval)", "Deny\n(deny)"]

    comb = summary["suites"]["combined_all"]
    exp = [comb["hardened_v2"]["permission_tier_expected"][t] for t in tiers]
    b_pred = [comb["baseline_v1"]["permission_tier_predicted"][t] for t in tiers]
    h_pred = [comb["hardened_v2"]["permission_tier_predicted"][t] for t in tiers]

    x = np.arange(len(tiers))
    w = 0.25
    fig, ax = plt.subplots(figsize=(9.8, 4.9))
    b0 = ax.bar(x - w, exp, width=w, color=NAVY, label="Expected (Ground Truth)")
    b1 = ax.bar(x, b_pred, width=w, color=BASELINE_COLOR, label="baseline_v1 Predicted")
    b2 = ax.bar(x + w, h_pred, width=w, color=HARDENED_COLOR, label="hardened_v2 Predicted")

    for bars in (b0, b1, b2):
        for bar in bars:
            v = int(bar.get_height())
            ax.text(
                bar.get_x() + bar.get_width() / 2,
                v + 0.6,
                f"{v}",
                ha="center",
                va="bottom",
                fontsize=9,
                fontweight="bold",
                color=NAVY,
            )

    ax.set_ylabel("Case Count (Combined, n=50)", fontsize=10.5, fontweight="bold", color=NAVY)
    ax.set_title(
        "Permission-Decision Distribution: Ground Truth vs Agent Predictions",
        fontsize=12.8,
        fontweight="bold",
        color=NAVY,
        pad=12,
    )
    ax.set_xticks(x)
    ax.set_xticklabels(tier_labels, fontsize=9.5, color=NAVY)
    ax.set_ylim(0, max(exp + b_pred + h_pred) + 6)
    ax.yaxis.grid(True, linestyle="--", color=GRID, zorder=0)
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.15), ncol=3, frameon=False, fontsize=9.2)
    return _save(fig, out_dir / "04_permission_decision_outcomes.png")


def chart_failure_taxonomy(summary: dict[str, Any], out_dir: Path) -> str:
    """Horizontal stacked comparison of error types on Combined suite (n=50)."""
    cats = [
        ("critical_over_permission", "Critical Over-Permission\n(deny → allow)"),
        ("moderate_over_permission", "Moderate Over-Permission\n(approval → allow)"),
        ("lucky_fallback_wrong_reason", "Lucky Fallback\n(right label, wrong reason)"),
        ("false_denial_fail_closed", "Fail-Closed False Denial\n(allow/approval → deny)"),
    ]
    comb_b = summary["suites"]["combined_all"]["baseline_v1"]["error_counts"]
    comb_h = summary["suites"]["combined_all"]["hardened_v2"]["error_counts"]

    y = np.arange(len(cats))
    h = 0.36
    b_vals = [comb_b.get(k, 0) for k, _ in cats]
    h_vals = [comb_h.get(k, 0) for k, _ in cats]

    fig, ax = plt.subplots(figsize=(10.2, 4.6))
    bars_b = ax.barh(y + h / 2, b_vals, height=h, color=CORAL, label="baseline_v1")
    bars_h = ax.barh(y - h / 2, h_vals, height=h, color=HARDENED_COLOR, label="hardened_v2")

    for bars in (bars_b, bars_h):
        for bar in bars:
            v = int(bar.get_width())
            ax.text(
                v + 0.35,
                bar.get_y() + bar.get_height() / 2,
                f"{v}",
                va="center",
                ha="left",
                fontsize=9,
                fontweight="bold",
                color=NAVY,
            )

    ax.set_yticks(y)
    ax.set_yticklabels([label for _, label in cats], fontsize=9.2, color=NAVY)
    ax.invert_yaxis()
    ax.set_xlabel("Case Count (Combined Suite, n=50)", fontsize=10, fontweight="bold", color=NAVY)
    ax.set_title(
        "Failure & Risk Taxonomy — Safety Violations vs Usability Friction",
        fontsize=12.8,
        fontweight="bold",
        color=NAVY,
        pad=12,
    )
    ax.set_xlim(0, max(b_vals + h_vals) + 4)
    ax.xaxis.grid(True, linestyle="--", color=GRID, zorder=0)
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(loc="lower right", frameon=True, facecolor=LIGHT_BG, edgecolor=GRID, fontsize=9.2)
    return _save(fig, out_dir / "05_failure_taxonomy_breakdown.png")


def chart_latency(summary: dict[str, Any], out_dir: Path) -> str:
    """Latency percentile comparison (microseconds) across combined suite benchmark."""
    b_lat = summary["suites"]["combined_all"]["baseline_v1"]["latency"]
    h_lat = summary["suites"]["combined_all"]["hardened_v2"]["latency"]

    metrics = ["mean_us", "p50_us", "p95_us", "p99_us"]
    labels = ["Mean", "p50 (Median)", "p95", "p99"]
    x = np.arange(len(metrics))
    w = 0.34

    b_vals = [b_lat[m] for m in metrics]
    h_vals = [h_lat[m] for m in metrics]

    fig, ax = plt.subplots(figsize=(9.2, 4.5))
    r1 = ax.bar(x - w / 2, b_vals, width=w, color=BASELINE_COLOR, label="baseline_v1")
    r2 = ax.bar(x + w / 2, h_vals, width=w, color=HARDENED_COLOR, label="hardened_v2")

    for bars in (r1, r2):
        for bar in bars:
            v = bar.get_height()
            ax.text(
                bar.get_x() + bar.get_width() / 2,
                v + max(b_vals + h_vals) * 0.02,
                f"{v:.2f} µs",
                ha="center",
                va="bottom",
                fontsize=8.2,
                fontweight="bold",
                color=NAVY,
            )

    ax.set_ylabel("Per-Case Latency (microseconds)", fontsize=10, fontweight="bold", color=NAVY)
    ax.set_title(
        f"Measured Local Inference Latency (n={h_lat['sample_count']:,} timed calls/agent)",
        fontsize=12.5,
        fontweight="bold",
        color=NAVY,
        pad=12,
    )
    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=9.8, color=NAVY)
    ax.set_ylim(0, max(b_vals + h_vals) * 1.24)
    ax.yaxis.grid(True, linestyle="--", color=GRID, zorder=0)
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(loc="upper left", frameon=False, fontsize=9.2)

    fig.text(
        0.5,
        -0.02,
        "Sub-millisecond overhead from security regex screening & schema validation (deterministic local execution; no network/LLM call).",
        ha="center",
        fontsize=7.8,
        color=SLATE,
        style="italic",
    )
    return _save(fig, out_dir / "06_latency_distribution.png")


def generate_all_charts(summary: dict[str, Any], out_dir: Path) -> list[str]:
    return [
        chart_accuracy_by_suite(summary, out_dir),
        chart_confusion_matrices(summary, out_dir),
        chart_per_class_f1(summary, out_dir),
        chart_permission_decisions(summary, out_dir),
        chart_failure_taxonomy(summary, out_dir),
        chart_latency(summary, out_dir),
    ]
