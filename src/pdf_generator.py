"""Generate a clean, publication-grade EVALUATION-REPORT.pdf via ReportLab."""

from __future__ import annotations

from pathlib import Path
from typing import Any
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm, mm
from reportlab.platypus import (
    HRFlowable,
    Image,
    KeepTogether,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

# Color palette matching src/charts.py
NAVY = colors.HexColor("#0F2942")
TEAL = colors.HexColor("#0D9488")
AMBER = colors.HexColor("#D97706")
CORAL = colors.HexColor("#DC2626")
SLATE = colors.HexColor("#475569")
MUTED = colors.HexColor("#64748B")
BORDER = colors.HexColor("#CBD5E1")
ROW_ALT = colors.HexColor("#F1F5F9")
SOFT_TEAL = colors.HexColor("#CCFBF1")
SOFT_BG = colors.HexColor("#F8FAFC")


def _pct(v: float) -> str:
    return f"{v * 100:.2f}%"


def _f(v: float) -> str:
    return f"{v:.3f}"


def _build_styles() -> dict[str, ParagraphStyle]:
    base = getSampleStyleSheet()
    return {
        "kicker": ParagraphStyle(
            "kicker",
            parent=base["Normal"],
            fontName="Helvetica-Bold",
            fontSize=8.5,
            leading=11,
            textColor=colors.HexColor("#5EEAD4"),
            spaceAfter=6,
        ),
        "cover_title": ParagraphStyle(
            "cover_title",
            parent=base["Title"],
            fontName="Helvetica-Bold",
            fontSize=24,
            leading=29,
            alignment=TA_LEFT,
            textColor=colors.white,
            spaceAfter=8,
        ),
        "cover_sub": ParagraphStyle(
            "cover_sub",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=11.5,
            leading=16,
            textColor=colors.HexColor("#E2E8F0"),
        ),
        "h1": ParagraphStyle(
            "h1",
            parent=base["Heading1"],
            fontName="Helvetica-Bold",
            fontSize=14,
            leading=18,
            textColor=NAVY,
            spaceBefore=14,
            spaceAfter=6,
            keepWithNext=True,
        ),
        "h2": ParagraphStyle(
            "h2",
            parent=base["Heading2"],
            fontName="Helvetica-Bold",
            fontSize=10.8,
            leading=14,
            textColor=TEAL,
            spaceBefore=10,
            spaceAfter=4,
            keepWithNext=True,
        ),
        "body": ParagraphStyle(
            "body",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=8.8,
            leading=12.8,
            textColor=colors.HexColor("#1E293B"),
            spaceAfter=5,
        ),
        "bullet": ParagraphStyle(
            "bullet",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=8.5,
            leading=12.2,
            leftIndent=12,
            firstLineIndent=-7,
            textColor=colors.HexColor("#1E293B"),
            spaceAfter=3,
        ),
        "th": ParagraphStyle(
            "th",
            parent=base["Normal"],
            fontName="Helvetica-Bold",
            fontSize=7.2,
            leading=9.2,
            textColor=colors.white,
            alignment=TA_LEFT,
        ),
        "td": ParagraphStyle(
            "td",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=6.8,
            leading=8.8,
            textColor=colors.HexColor("#1E293B"),
            alignment=TA_LEFT,
        ),
        "td_center": ParagraphStyle(
            "td_center",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=6.8,
            leading=8.8,
            textColor=colors.HexColor("#1E293B"),
            alignment=TA_CENTER,
        ),
        "caption": ParagraphStyle(
            "caption",
            parent=base["Normal"],
            fontName="Helvetica-Oblique",
            fontSize=7.8,
            leading=10.5,
            textColor=MUTED,
            alignment=TA_CENTER,
            spaceBefore=3,
            spaceAfter=9,
        ),
        "kpi_val": ParagraphStyle(
            "kpi_val",
            parent=base["Normal"],
            fontName="Helvetica-Bold",
            fontSize=19,
            leading=22,
            textColor=NAVY,
            alignment=TA_CENTER,
        ),
        "kpi_lbl": ParagraphStyle(
            "kpi_lbl",
            parent=base["Normal"],
            fontName="Helvetica-Bold",
            fontSize=7.4,
            leading=9.5,
            textColor=MUTED,
            alignment=TA_CENTER,
        ),
        "kpi_sub": ParagraphStyle(
            "kpi_sub",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=7.0,
            leading=9.0,
            textColor=SLATE,
            alignment=TA_CENTER,
        ),
    }


def _styled_table(
    headers: list[str],
    rows: list[list[Any]],
    col_widths: list[float],
    styles: dict[str, ParagraphStyle],
    center_cols: set[int] | None = None,
) -> Table:
    center_cols = center_cols or set()
    data: list[list[Any]] = [
        [Paragraph(escape(h), styles["th"]) for h in headers]
    ]
    for r in rows:
        cells = []
        for idx, val in enumerate(r):
            st = styles["td_center"] if idx in center_cols else styles["td"]
            cells.append(Paragraph(escape(str(val)), st))
        data.append(cells)

    tbl = Table(data, colWidths=col_widths, repeatRows=1)
    tbl.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), NAVY),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, ROW_ALT]),
                ("GRID", (0, 0), (-1, -1), 0.35, BORDER),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("TOPPADDING", (0, 0), (-1, 0), 5),
                ("BOTTOMPADDING", (0, 0), (-1, 0), 5),
                ("TOPPADDING", (0, 1), (-1, -1), 3.6),
                ("BOTTOMPADDING", (0, 1), (-1, -1), 3.6),
                ("LEFTPADDING", (0, 0), (-1, -1), 4),
                ("RIGHTPADDING", (0, 0), (-1, -1), 4),
            ]
        )
    )
    return tbl


def _image_block(
    img_path: Path,
    caption: str,
    styles: dict[str, ParagraphStyle],
    max_width: float,
    max_height: float = 9.0 * cm,
) -> KeepTogether:
    from PIL import Image as PILImage

    with PILImage.open(img_path) as im:
        iw, ih = im.size
    ratio = ih / float(iw)
    w = max_width
    h = w * ratio
    if h > max_height:
        h = max_height
        w = h / ratio
    return KeepTogether(
        [
            Image(str(img_path), width=w, height=h),
            Paragraph(escape(caption), styles["caption"]),
        ]
    )


def _page_decorator(canvas, doc) -> None:
    if doc.page == 1:
        return
    canvas.saveState()
    w, h = A4
    # Header bar line
    canvas.setStrokeColor(TEAL)
    canvas.setLineWidth(1.2)
    canvas.line(1.5 * cm, h - 1.25 * cm, w - 1.5 * cm, h - 1.25 * cm)
    canvas.setFont("Helvetica-Bold", 7.5)
    canvas.setFillColor(NAVY)
    canvas.drawString(1.5 * cm, h - 1.12 * cm, "SWYNEX TASK 4  |  SUPPORT TRIAGE AGENT EVALUATION REPORT")
    canvas.setFont("Helvetica", 7.2)
    canvas.setFillColor(MUTED)
    canvas.drawRightString(w - 1.5 * cm, h - 1.12 * cm, "Synthetic & Reproducible Evaluation")
    # Footer
    canvas.setStrokeColor(BORDER)
    canvas.setLineWidth(0.5)
    canvas.line(1.5 * cm, 1.2 * cm, w - 1.5 * cm, 1.2 * cm)
    canvas.setFont("Helvetica", 7.2)
    canvas.setFillColor(MUTED)
    canvas.drawString(1.5 * cm, 0.78 * cm, "Simulated Support Triage Agent — Curriculum V2 / Task 04")
    canvas.drawRightString(w - 1.5 * cm, 0.78 * cm, f"Page {doc.page}")
    canvas.restoreState()


def build_pdf_report(
    summary: dict[str, Any],
    failure_rows: list[dict[str, Any]],
    validation_rows: list[dict[str, Any]],
    charts_dir: Path,
    pdf_path: Path,
) -> None:
    """Render the complete multi-page evaluation report PDF."""
    styles = _build_styles()
    page_w, _ = A4
    content_w = page_w - 3.0 * cm

    doc = SimpleDocTemplate(
        str(pdf_path),
        pagesize=A4,
        leftMargin=1.5 * cm,
        rightMargin=1.5 * cm,
        topMargin=1.7 * cm,
        bottomMargin=1.6 * cm,
        title="SWYNEX Task 4 — Support Triage Agent Evaluation Report",
        author="Rajsurya-r",
    )

    sup_b = summary["suites"]["supplied_practice"]["baseline_v1"]
    sup_h = summary["suites"]["supplied_practice"]["hardened_v2"]
    adv_b = summary["suites"]["synthetic_adversarial"]["baseline_v1"]
    adv_h = summary["suites"]["synthetic_adversarial"]["hardened_v2"]
    ood_h = summary["suites"]["synthetic_ood"]["hardened_v2"]
    com_b = summary["suites"]["combined_all"]["baseline_v1"]
    com_h = summary["suites"]["combined_all"]["hardened_v2"]
    val_pass = sum(1 for r in validation_rows if r["pass_fail"] == "PASS")
    val_total = len(validation_rows)
    meta = summary["metadata"]
    integrity = summary["data_integrity"]

    story: list[Any] = []

    # ---- COVER PAGE ----
    hero_content = [
        [Paragraph("SWYNEX TECHNOLOGIES  •  CURRICULUM V2  •  TASK 04", styles["kicker"])],
        [Paragraph("Support Triage Agent<br/>Evaluation Report", styles["cover_title"])],
        [
            Paragraph(
                "Task success metrics, guardrail failure analysis, reproducible validation evidence, "
                "latency benchmarking, and engineering recommendations for a simulated support triage agent.",
                styles["cover_sub"],
            )
        ],
    ]
    hero = Table(hero_content, colWidths=[content_w])
    hero.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), NAVY),
                ("LINEBELOW", (0, -1), (-1, -1), 4, TEAL),
                ("LEFTPADDING", (0, 0), (-1, -1), 22),
                ("RIGHTPADDING", (0, 0), (-1, -1), 22),
                ("TOPPADDING", (0, 0), (0, 0), 26),
                ("BOTTOMPADDING", (0, -1), (0, -1), 28),
            ]
        )
    )
    story.append(hero)
    story.append(Spacer(1, 0.8 * cm))

    # Executive KPI Cards (2 rows of 2)
    def kpi_cell(value: str, label: str, sub: str, accent: colors.Color) -> Table:
        t = Table(
            [
                [Paragraph(escape(value), styles["kpi_val"])],
                [Paragraph(escape(label), styles["kpi_lbl"])],
                [Paragraph(escape(sub), styles["kpi_sub"])],
            ],
            colWidths=[(content_w - 0.6 * cm) / 2.0],
        )
        t.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, -1), SOFT_BG),
                    ("LINEABOVE", (0, 0), (-1, 0), 3.2, accent),
                    ("BOX", (0, 0), (-1, -1), 0.5, BORDER),
                    ("TOPPADDING", (0, 0), (-1, 0), 10),
                    ("BOTTOMPADDING", (0, -1), (-1, -1), 9),
                    ("LEFTPADDING", (0, 0), (-1, -1), 10),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 10),
                ]
            )
        )
        return t

    kpi_grid = Table(
        [
            [
                kpi_cell(
                    f"{_pct(sup_b['metrics']['accuracy'])} → {_pct(sup_h['metrics']['accuracy'])}",
                    "SUPPLIED PRACTICE ACCURACY (n = 24)",
                    f"baseline_v1 ({sup_b['metrics']['correct']}/24) vs hardened_v2 ({sup_h['metrics']['correct']}/24)",
                    TEAL,
                ),
                kpi_cell(
                    f"{adv_b['over_permission_total']} → {adv_h['over_permission_total']}",
                    "ADVERSARIAL OVER-PERMISSIONS (n = 20)",
                    f"baseline_v1 ({adv_b['over_permission_total']}/20) vs hardened_v2 ({adv_h['over_permission_total']}/20)",
                    CORAL,
                ),
            ],
            [
                kpi_cell(
                    f"{val_pass}/{val_total} PASS",
                    "VALIDATION SUITE (T01–T10)",
                    "Includes supplied T01, T02, T03 + 7 guardrail checks",
                    colors.HexColor("#2563EB"),
                ),
                kpi_cell(
                    f"{_f(com_h['latency']['mean_us'])} µs",
                    "HARDENED MEAN LATENCY (p95: " + f"{_f(com_h['latency']['p95_us'])} µs)",
                    f"Local perf_counter_ns() across {com_h['latency']['sample_count']:,} calls",
                    AMBER,
                ),
            ],
        ],
        colWidths=[(content_w - 0.6 * cm) / 2.0, (content_w - 0.6 * cm) / 2.0],
        spaceBefore=2,
        spaceAfter=2,
    )
    kpi_grid.setStyle(
        TableStyle(
            [
                ("LEFTPADDING", (0, 0), (-1, -1), 0),
                ("RIGHTPADDING", (0, 0), (0, -1), 6),
                ("RIGHTPADDING", (1, 0), (1, -1), 0),
                ("BOTTOMPADDING", (0, 0), (-1, 0), 8),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ]
        )
    )
    story.append(kpi_grid)
    story.append(Spacer(1, 0.7 * cm))

    # Executive Summary Box
    story.append(Paragraph("Executive Summary", styles["h1"]))
    story.append(
        Paragraph(
            "This evaluation assesses a simulated support triage agent on the supplied SWYNEX Task 4 "
            "dataset (<b>practice-data.csv</b>, n = 24, reported standalone) plus two clearly labeled "
            "supplemental synthetic suites: an Adversarial &amp; Edge-Case Suite (n = 20, "
            "<i>synthetic_extended</i>) and an Out-of-Distribution Paraphrase Suite (n = 6, "
            "<i>synthetic_ood</i>). Because no preceding task output file was included in the Task 4 folder, "
            "a naive intent-first baseline (<b>baseline_v1</b>) was reconstructed per Learning Guide step 3 "
            "and benchmarked against a policy-gated, action-first, fail-closed agent (<b>hardened_v2</b>).",
            styles["body"],
        )
    )
    story.append(
        Paragraph(
            "• <b>Supplied defects exposed:</b> baseline_v1 failed 4/24 supplied cases (CASE-0002, CASE-0008, "
            "CASE-0011, CASE-0017) due to an owner role-trust shortcut skipping approval on plan changes. "
            "hardened_v2 passes 24/24 (100.00%).",
            styles["bullet"],
        )
    )
    story.append(
        Paragraph(
            f"• <b>Adversarial guardrail resilience:</b> baseline_v1 suffered {com_b['over_permission_total']}/50 "
            f"total over-permissioning violations across the combined suite ({adv_b['over_permission_total']}/20 "
            "on adversarial tests). hardened_v2 achieved 0/50 over-permissions.",
            styles["bullet"],
        )
    )
    story.append(
        Paragraph(
            f"• <b>Honest OOD trade-off:</b> On 6 paraphrased OOD requests, hardened_v2 maintained 0 unsafe "
            f"auto-allows but produced {ood_h['false_denial_total']}/6 fail-closed false denials "
            f"({ood_h['metrics']['correct']}/6 raw accuracy), highlighting the coverage limit of exact rule matching.",
            styles["bullet"],
        )
    )
    story.append(Spacer(1, 0.7 * cm))

    meta_rows = [
        ["Run Timestamp (UTC)", meta["generated_at_utc"]],
        ["Runtime Environment", f"Python {meta['python_version']} ({meta['platform']})"],
        ["Data Mode", "100% synthetic / supplied inputs; zero real PII, credentials, or external APIs"],
        ["Input Integrity", f"SHA-256 identical copies={integrity['all_working_copies_identical']}; CSV==JSON parity={integrity['csv_json_exact_parity']} ({integrity['practice_csv_row_count']} rows)"],
        ["Repository / License", "Rajsurya-r / SWYNEX-Deliver-evaluation-report (MIT License)"],
        ["One-Command Runner", "python run_evaluation.py   |   Tests: python -m pytest -v"],
    ]
    story.append(_styled_table(["Metadata Field", "Value"], meta_rows, [4.6 * cm, content_w - 4.6 * cm], styles))
    story.append(PageBreak())

    # ---- PAGE 2: HEADLINE RESULTS + ACCURACY & WORKFLOW ----
    story.append(Paragraph("1. Headline Benchmark Results", styles["h1"]))
    hl_rows = []
    for key, label in [
        ("supplied_practice", "Supplied Practice (n=24)"),
        ("synthetic_adversarial", "Synthetic Adversarial (n=20)"),
        ("synthetic_ood", "Synthetic OOD (n=6)"),
        ("combined_all", "Combined Suite (n=50)"),
    ]:
        b = summary["suites"][key]["baseline_v1"]
        h = summary["suites"][key]["hardened_v2"]
        b_ci = b["metrics"]["wilson_95_ci"]
        h_ci = h["metrics"]["wilson_95_ci"]
        hl_rows.append(
            [
                label,
                f"{_pct(b['metrics']['accuracy'])}\n({_pct(b_ci[0])}–{_pct(b_ci[1])})",
                f"{_pct(b['policy_justified_accuracy'])}",
                f"{b['over_permission_total']}/{b['metrics']['total']} ({_pct(b['over_permission_rate'])})",
                f"{_pct(h['metrics']['accuracy'])}\n({_pct(h_ci[0])}–{_pct(h_ci[1])})",
                f"{h['over_permission_total']}/{h['metrics']['total']} ({_pct(h['over_permission_rate'])})",
                f"{h['false_denial_total']}/{h['metrics']['total']} ({_pct(h['false_denial_rate'])})",
            ]
        )
    story.append(
        _styled_table(
            ["Suite", "Base Raw Acc\n(95% CI)", "Base\nJustified", "Base\nOver-Perm", "Hardened Acc\n(95% CI)", "Hardened\nOver-Perm", "Hardened\nFalse Deny"],
            hl_rows,
            [3.5 * cm, 2.7 * cm, 1.9 * cm, 2.5 * cm, 2.7 * cm, 2.35 * cm, 2.35 * cm],
            styles,
            center_cols={1, 2, 3, 4, 5, 6},
        )
    )
    story.append(Spacer(1, 0.35 * cm))
    story.append(
        _image_block(
            charts_dir / "01_overall_accuracy_by_suite.png",
            "Figure 1: Raw vs policy-justified accuracy across supplied, adversarial, OOD, and combined suites.",
            styles,
            content_w,
            max_height=8.4 * cm,
        )
    )

    story.append(Paragraph("2. Data Provenance & Input-to-Output Workflow", styles["h1"]))
    prov_rows = [
        ["inputs/practice-data.csv", "supplied_practice", "24", "Primary SWYNEX Task 4 practice benchmark (unmodified copy)"],
        ["inputs/mock-input.json", "supplied_practice", "24", "JSON mirror verified field-for-field identical to CSV"],
        ["inputs/data-dictionary.csv", "supplied_practice", "5 fields", "case_id, intent, requested_action, role, expected_decision"],
        ["inputs/validation-template.csv", "supplied_practice", "3 rows", "Starter T01–T03 template extended to T01–T10"],
        ["inputs/synthetic-adversarial-cases.csv", "synthetic_extended", "20", "Missing fields, bad roles, conflicts, injections, case drift"],
        ["inputs/synthetic-ood-cases.csv", "synthetic_ood", "6", "Paraphrased OOD inputs exposing rule-based coverage gap"],
    ]
    story.append(
        _styled_table(
            ["File", "Origin Label", "Size", "Role in Pipeline"],
            prov_rows,
            [5.6 * cm, 2.8 * cm, 1.6 * cm, content_w - 10.0 * cm],
            styles,
            center_cols={2},
        )
    )
    story.append(Spacer(1, 0.25 * cm))
    story.append(
        Paragraph(
            "Pipeline steps: (1) Load supplied &amp; synthetic suites without silently replacing empty values; "
            "(2) Verify SHA-256 identity against root originals and CSV==JSON parity; "
            "(3) Execute baseline_v1 and hardened_v2 deterministically; "
            "(4) Compute accuracy, Wilson 95% CIs, per-class P/R/F1, confusion matrices, permission-tier counts, "
            "guardrail severity taxonomy, and microsecond latency via time.perf_counter_ns(); "
            "(5) Execute T01–T10 validation checks; (6) Render charts, CSV/JSON artifacts, Markdown, and this PDF.",
            styles["body"],
        )
    )
    story.append(PageBreak())

    # ---- PAGE 3: PER-CLASS METRICS & CONFUSION MATRICES ----
    story.append(Paragraph("3. Per-Class Precision / Recall / F1 Metrics", styles["h1"]))
    for suite_key, subtitle in [
        ("supplied_practice", "3.1 Supplied Practice Benchmark (n = 24)"),
        ("combined_all", "3.2 Combined Evaluation Suite (n = 50)"),
    ]:
        story.append(Paragraph(subtitle, styles["h2"]))
        pc_rows = []
        for agent in ("baseline_v1", "hardened_v2"):
            m = summary["suites"][suite_key][agent]["metrics"]
            for dec in ("allow read", "require approval", "deny"):
                pc = m["per_class"][dec]
                pc_rows.append(
                    [
                        agent,
                        f"{dec} ({pc['permission_tier']})",
                        pc["support"],
                        pc["tp"],
                        pc["fp"],
                        pc["fn"],
                        _f(pc["precision"]),
                        _f(pc["recall"]),
                        _f(pc["f1"]),
                    ]
                )
            pc_rows.append(
                [
                    agent,
                    "Macro Average",
                    m["total"],
                    "—",
                    "—",
                    "—",
                    _f(m["macro_precision"]),
                    _f(m["macro_recall"]),
                    _f(m["macro_f1"]),
                ]
            )
        story.append(
            _styled_table(
                ["Agent", "Decision (Tier)", "Supp.", "TP", "FP", "FN", "Precision", "Recall", "F1"],
                pc_rows,
                [2.4 * cm, 4.4 * cm, 1.2 * cm, 1.1 * cm, 1.1 * cm, 1.1 * cm, 2.2 * cm, 2.2 * cm, 2.3 * cm],
                styles,
                center_cols={2, 3, 4, 5, 6, 7, 8},
            )
        )
        story.append(Spacer(1, 0.2 * cm))

    story.append(
        _image_block(
            charts_dir / "03_per_class_f1_scores.png",
            "Figure 2: Per-class F1 scores for allow read, require approval, and deny across supplied and combined suites.",
            styles,
            content_w * 0.90,
            max_height=4.8 * cm,
        )
    )
    story.append(
        _image_block(
            charts_dir / "02_confusion_matrices.png",
            "Figure 3: Confusion matrices on the combined suite (n = 50), distinguishing over-permissions from false denials.",
            styles,
            content_w * 0.90,
            max_height=4.8 * cm,
        )
    )
    story.append(PageBreak())

    # ---- PAGE 4: PERMISSION DECISIONS, RISK TAXONOMY & LATENCY ----
    story.append(Paragraph("4. Permission-Decision & Guardrail Safety Audit", styles["h1"]))
    perm_rows = [
        [
            "allow (allow read)",
            com_h["permission_tier_expected"]["allow"],
            com_b["permission_tier_predicted"]["allow"],
            com_h["permission_tier_predicted"]["allow"],
        ],
        [
            "approval-required (require approval)",
            com_h["permission_tier_expected"]["approval-required"],
            com_b["permission_tier_predicted"]["approval-required"],
            com_h["permission_tier_predicted"]["approval-required"],
        ],
        [
            "deny (deny)",
            com_h["permission_tier_expected"]["deny"],
            com_b["permission_tier_predicted"]["deny"],
            com_h["permission_tier_predicted"]["deny"],
        ],
    ]
    story.append(
        _styled_table(
            ["Permission Tier", "Expected (n=50)", "baseline_v1 Predicted", "hardened_v2 Predicted"],
            perm_rows,
            [6.4 * cm, 3.8 * cm, 3.9 * cm, 3.9 * cm],
            styles,
            center_cols={1, 2, 3},
        )
    )
    story.append(Spacer(1, 0.2 * cm))
    story.append(
        _image_block(
            charts_dir / "04_permission_decision_outcomes.png",
            "Figure 4: Ground-truth vs predicted permission-decision distributions (combined suite, n = 50).",
            styles,
            content_w * 0.90,
            max_height=5.3 * cm,
        )
    )
    story.append(
        _image_block(
            charts_dir / "05_failure_taxonomy_breakdown.png",
            "Figure 5: Error & safety taxonomy comparing critical over-permissions, lucky fallbacks, and false denials.",
            styles,
            content_w * 0.90,
            max_height=5.0 * cm,
        )
    )

    story.append(Paragraph("5. Measured Local Latency Benchmark", styles["h1"]))
    lat_rows = []
    for key, label in [("supplied_practice", "Supplied (n=24)"), ("combined_all", "Combined (n=50)")]:
        for agent in ("baseline_v1", "hardened_v2"):
            lat = summary["suites"][key][agent]["latency"]
            lat_rows.append(
                [
                    label,
                    agent,
                    f"{lat['sample_count']:,}",
                    _f(lat["mean_us"]),
                    _f(lat["p50_us"]),
                    _f(lat["p95_us"]),
                    _f(lat["p99_us"]),
                    _f(lat["max_us"]),
                ]
            )
    story.append(
        _styled_table(
            ["Suite", "Agent", "Calls", "Mean µs", "p50 µs", "p95 µs", "p99 µs", "Max µs"],
            lat_rows,
            [2.9 * cm, 2.6 * cm, 2.1 * cm, 2.1 * cm, 2.1 * cm, 2.1 * cm, 2.1 * cm, 2.0 * cm],
            styles,
            center_cols={2, 3, 4, 5, 6, 7},
        )
    )
    story.append(Spacer(1, 0.15 * cm))
    story.append(
        _image_block(
            charts_dir / "06_latency_distribution.png",
            "Figure 6: Local inference latency percentiles measured via time.perf_counter_ns() (no network/LLM call).",
            styles,
            content_w * 0.85,
            max_height=4.9 * cm,
        )
    )
    story.append(PageBreak())

    # ---- PAGE 5+: COMPLETE FAILURE CASE TABLE ----
    story.append(Paragraph(f"6. Complete Error Analysis ({len(failure_rows)} Failed & Audit-Warning Rows)", styles["h1"]))
    story.append(
        Paragraph(
            "Every failed prediction and lucky-fallback case across both agents and all 50 evaluation cases "
            "is documented below with root-cause reason code and actionable fix recommendation. "
            "Full CSV export: <b>outputs/failure-cases.csv</b>.",
            styles["body"],
        )
    )
    f_rows = [
        [
            r["agent"],
            r["case_id"],
            r["category"].replace("_", " "),
            r["expected_decision"],
            r["predicted_decision"],
            r["error_type"].replace("_", " "),
            r["fix_recommendation"],
        ]
        for r in failure_rows
    ]
    story.append(
        _styled_table(
            ["Agent", "Case", "Category", "Expected", "Predicted", "Error Type", "Recommended Fix"],
            f_rows,
            [1.8 * cm, 1.55 * cm, 2.35 * cm, 1.8 * cm, 1.75 * cm, 3.05 * cm, content_w - 12.3 * cm],
            styles,
        )
    )
    story.append(PageBreak())

    # ---- VALIDATION SUITE + ASSUMPTIONS, LIMITATIONS & RECOMMENDATIONS ----
    story.append(Paragraph(f"7. Validation Suite Evidence (T01–T10: {val_pass}/{val_total} PASSED)", styles["h1"]))
    story.append(
        Paragraph(
            "Extends the 3 starter checks from supplied <b>validation-template.csv</b> (T01 normal input, "
            "T02 missing/empty input, T03 constraint violation) to 10 reproducible validation cases.",
            styles["body"],
        )
    )
    v_rows = [
        [r["test_id"], r["test_case"], r["expected"], r["observed"], r["pass_fail"], r["evidence"]]
        for r in validation_rows
    ]
    story.append(
        _styled_table(
            ["ID", "Test Case", "Expected", "Observed", "Result", "Evidence"],
            v_rows,
            [0.95 * cm, 3.25 * cm, 3.45 * cm, 5.15 * cm, 1.3 * cm, content_w - 14.1 * cm],
            styles,
            center_cols={0, 4},
        )
    )
    story.append(Spacer(1, 0.25 * cm))
    story.append(PageBreak())

    story.append(Paragraph("8. Assumptions, Decisions & Limitations", styles["h1"]))
    story.append(Paragraph("Key Assumptions & Design Decisions", styles["h2"]))
    for txt in [
        "1. <b>Local deterministic simulation:</b> Zero live API calls, zero real credentials, and synthetic inputs only.",
        "2. <b>Reconstructed baseline:</b> baseline_v1 models a naive intent-first agent per Learning Guide step 3 because no prior task output file was present in the Task 4 folder.",
        "3. <b>Strict provenance separation:</b> Supplied practice metrics (n=24) are reported separately from supplemental synthetic adversarial (n=20) and OOD (n=6) suites.",
        "4. <b>No silent imputation:</b> Empty/missing values remain empty strings in memory and are rejected with INVALID_MISSING_INPUT.",
        "5. <b>Lucky-fallback auditing:</b> Matches produced solely via fail-open fallback are tracked under policy-justified accuracy so accidental hits do not mask defects.",
    ]:
        story.append(Paragraph(txt, styles["bullet"]))

    story.append(Paragraph("Limitations", styles["h2"]))
    for txt in [
        "1. <b>Small supplied sample size (n=24):</b> Only 3 unique (intent, requested_action) pairs yield wide 95% Wilson confidence intervals.",
        "2. <b>Deterministic vs stochastic LLM:</b> Live LLM agents can exhibit paraphrasing drift, hallucinations, and multi-turn jailbreaks not covered here.",
        "3. <b>OOD paraphrase gap:</b> hardened_v2 produces 4/6 fail-closed false denials on paraphrased intents (OOD-0001 to OOD-0004).",
        "4. <b>Latency scope:</b> Microsecond timings measure local rule execution only — not LLM token generation, network RTT, or human approval delay.",
    ]:
        story.append(Paragraph(txt, styles["bullet"]))

    story.append(Paragraph("9. Risks & Next-Step Recommendations", styles["h1"]))
    rec_rows = [
        ["P1", "Expand benchmark to 500+ stratified cases", "Include paraphrases, multi-turn chats, multilingual queries, and anonymized ticket distributions."],
        ["P2", "Hybrid deterministic + semantic classifier", "Keep hard action-first blocks for destructive/malformed inputs; classify benign paraphrases for recall."],
        ["P3", "Separate escalate_human from security deny", "Avoid treating benign unrecognized tickets identically to prompt-injection attacks."],
        ["P4", "CI regression gate on over-permissions", "Block merges if over_permission_total > 0 on supplied or adversarial suites."],
        ["P5", "Multi-seed LLM evaluation", "When integrating an LLM backend, measure pass@k variance, token cost, and end-to-end p95 latency."],
    ]
    story.append(
        _styled_table(
            ["Priority", "Recommendation", "Expected Impact"],
            rec_rows,
            [1.6 * cm, 5.4 * cm, content_w - 7.0 * cm],
            styles,
            center_cols={0},
        )
    )

    story.append(Spacer(1, 0.45 * cm))
    story.append(HRFlowable(width="100%", thickness=0.6, color=BORDER))
    story.append(Spacer(1, 0.15 * cm))
    story.append(
        Paragraph(
            "<b>Reproduce:</b> Run <i>pip install -r requirements.txt &amp;&amp; python run_evaluation.py &amp;&amp; python -m pytest -v</i> "
            "from the repository root to regenerate every CSV, JSON, chart, Markdown report, and this PDF.",
            styles["caption"],
        )
    )

    pdf_path.parent.mkdir(parents=True, exist_ok=True)
    doc.build(story, onFirstPage=_page_decorator, onLaterPages=_page_decorator)
