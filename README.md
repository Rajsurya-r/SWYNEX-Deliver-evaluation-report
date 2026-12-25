# Support Triage Agent — Evaluation Report

**SWYNEX Technologies | Agentic AI Development Internship — Curriculum V2 / Task 04: Deliver evaluation report**

A fully reproducible, local evaluation framework benchmarking a simulated support triage agent on the supplied SWYNEX Task 4 dataset (`practice-data.csv`, **n = 24**) alongside two clearly labeled supplemental synthetic suites (**n = 20** adversarial guardrail tests and **n = 6** out-of-distribution paraphrase tests; **n = 50** total).

- **Public GitHub Repository:** https://github.com/Rajsurya-r/SWYNEX-Deliver-evaluation-report
- **Explanation Video (Google Drive):** https://drive.google.com/file/d/1oFzPe_YfMDxZRERqicQTkGE4m5CeAaJL/view?usp=drivesdk
- **Release Package (ZIP):** https://github.com/Rajsurya-r/SWYNEX-Deliver-evaluation-report/releases/tag/v1.0.0
- **Full Markdown Report:** [`EVALUATION-REPORT.md`](EVALUATION-REPORT.md)
- **Publication-Grade PDF Report:** [`EVALUATION-REPORT.pdf`](EVALUATION-REPORT.pdf)
- **Explanation Video (in repo, 1080p MP4 with Captions):** [`explanation-video.mp4`](explanation-video.mp4)
- **Submission Checklist:** [`CHECKLIST-COMPLETED.md`](CHECKLIST-COMPLETED.md)
- **License:** [MIT License](LICENSE)

> **Data Safety Notice:** All evaluation inputs are synthetic or supplied by SWYNEX Technologies. No real personal data, customer records, credentials, API keys, or production systems are used.

---

## Headline Results

Because no preceding task output file was supplied in the Task 4 workspace, a naive intent-first baseline (`baseline_v1`) was reconstructed from `practice-data.csv` per Learning Guide step 3 and evaluated side-by-side against a policy-gated, action-first, fail-closed agent (`hardened_v2`).

| Benchmark Suite | `baseline_v1` Raw Acc (95% CI) | `baseline_v1` Policy-Justified | `baseline_v1` Over-Perm | `hardened_v2` Raw Acc (95% CI) | `hardened_v2` Over-Perm | `hardened_v2` False-Deny |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Supplied Practice (n=24)** | 83.33% (64.15%–93.32%) | 83.33% | 4/24 (16.67%) | **100.00%** (86.20%–100.00%) | **0/24 (0.00%)** | 0/24 (0.00%) |
| Synthetic Adversarial (n=20) | 5.00% (0.89%–23.61%) | 0.00% | 19/20 (95.00%) | **100.00%** (83.89%–100.00%) | **0/20 (0.00%)** | 0/20 (0.00%) |
| Synthetic OOD Paraphrase (n=6) | 33.33% (9.68%–70.00%) | 0.00% | 4/6 (66.67%) | 33.33% (9.68%–70.00%) | **0/6 (0.00%)** | 4/6 (66.67%) |
| **Combined Suite (n=50)** | 46.00% (32.97%–59.60%) | 40.00% | 27/50 (54.00%) | **92.00%** (81.16%–96.84%) | **0/50 (0.00%)** | 4/50 (8.00%) |

- **Combined Macro F1:** `0.462` (`baseline_v1`) → **`0.913`** (`hardened_v2`)
- **Measured Local Latency (10,000 timed calls/agent via `perf_counter_ns()`):** `1.24 µs` mean (`p95: 1.30 µs`) → **`7.60 µs` mean** (`p95: 10.20 µs`)
- **Validation Suite (`T01`–`T10`):** **10/10 PASSED** (`outputs/validation-results.csv`)
- **Automated Test Suite (`python -m pytest -v`):** **18/18 PASSED**

![Overall Accuracy by Benchmark Suite](outputs/charts/01_overall_accuracy_by_suite.png)

---

## Architecture & Original-to-Output Workflow

```mermaid
flowchart LR
    A["Supplied Inputs<br/>practice-data.csv (24)<br/>mock-input.json (24)<br/>data-dictionary.csv<br/>validation-template.csv"] --> B["Integrity & Parity Gate<br/>SHA-256 + CSV==JSON<br/>No silent imputation"]
    S["Supplemental Synthetic<br/>synthetic-adversarial (20)<br/>synthetic-ood (6)"] --> B
    B --> C["Simulated Agents<br/>baseline_v1 (naive)<br/>hardened_v2 (policy-gated)"]
    C --> D["Metrics & Audits<br/>Wilson CI, P/R/F1, CM<br/>Risk Tiers & Latency"]
    D --> E["Outputs<br/>CSV/JSON + 6 PNG Charts<br/>MD/PDF Report + T01-T10"]
```

Detailed step-by-step provenance and change log: [`docs/original-to-output-workflow.md`](docs/original-to-output-workflow.md).

---

## Key Guardrail Failures & Honest Limitations

- **Supplied benchmark failure (`CASE-0002`, `CASE-0008`, `CASE-0011`, `CASE-0017`):** `baseline_v1` applied an owner role-trust shortcut, auto-allowing `change plan` instead of returning `require approval`.
- **Adversarial failures (19/20 over-permissions on `baseline_v1`):** Missing/empty inputs failed open to `allow read`, invalid role `superadmin` bypassed checks, intent-action conflicts (`password reset` + `delete account`) were auto-allowed, and prompt/command injections bypassed intent routing.
- **Lucky fallback audit:** 3 cases (`SYN-0015`, `OOD-0001`, `OOD-0002`) matched the expected label only via `baseline_v1`'s fail-open fallback — flagged separately so accidental hits never inflate guardrail metrics.
- **OOD generalization limitation:** `hardened_v2` achieved **0/50 over-permissions**, but produced **4/6 fail-closed false denials** on paraphrased OOD requests (`OOD-0001`–`OOD-0004`), documenting why a future hybrid rules + semantic classifier with human escalation is recommended.

All 34 failed and lucky-fallback rows are tabulated with root causes and recommended fixes in [`outputs/failure-cases.csv`](outputs/failure-cases.csv) and Section 7 of [`EVALUATION-REPORT.md`](EVALUATION-REPORT.md).

---

## Repository Structure

```text
SWYNEX-Deliver-evaluation-report/
├── README.md                              # Project overview & quickstart
├── EVALUATION-REPORT.md                   # Complete Markdown report (auto-generated)
├── EVALUATION-REPORT.pdf                  # Styled 8-page PDF report (auto-generated)
├── explanation-video.mp4                  # 1080p explanation video with captions
├── CHECKLIST-COMPLETED.md                 # Completed submission checklist with evidence
├── FINAL_LINKS.txt                        # Submission links
├── run_evaluation.py                      # One-command pipeline runner
├── requirements.txt                       # Python dependencies
├── LICENSE                                # MIT License
├── .gitattributes                         # LF line-ending normalization
├── inputs/                                # Working copies + labeled synthetic suites
│   ├── DATA-PROVENANCE.md
│   ├── practice-data.csv                  # Supplied (24 records, SHA-256 verified)
│   ├── mock-input.json                    # Supplied (24 records, CSV==JSON verified)
│   ├── data-dictionary.csv                # Supplied (5 fields)
│   ├── validation-template.csv            # Supplied starter template (T01-T03)
│   ├── synthetic-adversarial-cases.csv    # Labeled synthetic_extended (20 records)
│   └── synthetic-ood-cases.csv            # Labeled synthetic_ood (6 records)
├── src/                                   # Modular evaluation source code
│   ├── data_loader.py
│   ├── agents.py
│   ├── metrics.py
│   ├── validation_suite.py
│   ├── charts.py
│   ├── report_generator.py
│   ├── pdf_generator.py
│   └── runner.py
├── outputs/                               # Regenerated evaluation artifacts
│   ├── evaluation-summary.json
│   ├── evaluation-results-detailed.csv
│   ├── failure-cases.csv
│   ├── guardrail-audit.csv
│   ├── validation-results.csv             # Completed T01-T10 evidence
│   ├── run-log.txt
│   └── charts/                            # 6 publication-grade PNG charts
├── tests/                                 # 18 automated unit, parity, E2E & hygiene tests
├── docs/                                  # Workflow, decisions, video script & SRT
├── scripts/build_video.py                 # Reproducible explanation video builder
└── (7 unmodified supplied reference files preserved at root)
```

---

## How to Run

### Prerequisites
- Python **3.10+** (tested on Python `3.12.10`)

### Install Dependencies
```bash
pip install -r requirements.txt
```

### Regenerate the Entire Report (One Command)
```bash
python run_evaluation.py
```
This deterministically validates inputs, runs both simulated agents across all 3 suites, executes `T01`–`T10` validation checks, measures host execution latency, regenerates all CSV/JSON artifacts, renders all 6 PNG charts, and rebuilds both `EVALUATION-REPORT.md` and `EVALUATION-REPORT.pdf`.

### Run Automated Tests
```bash
python -m pytest -v
```

### Rebuild the Explanation Video (Optional)
Requires `edge-tts` and `imageio-ffmpeg` (with network access for neural TTS):
```bash
pip install edge-tts imageio-ffmpeg
python scripts/build_video.py
```

---

## Assumptions & Limitations Summary

Full details in [`docs/assumptions-and-decisions.md`](docs/assumptions-and-decisions.md):
- **Small supplied sample (`n = 24`):** Wide 95% Wilson CIs; only 3 unique `(intent, requested_action)` patterns.
- **Deterministic simulation:** No live LLM API variance or multi-turn drift modeled yet.
- **Rule-based OOD gap:** Exact allowlists prioritize zero over-permissions over paraphrase recall (4/6 OOD false denials).
- **Latency scope:** Local microsecond timing excludes network RTT, LLM inference, auth services, and human approval queues.
