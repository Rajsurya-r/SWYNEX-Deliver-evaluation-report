# Original-to-Output Workflow

This document traces the reproducible data flow from the unmodified supplied SWYNEX Task 4 files to every evaluation artifact.

```mermaid
flowchart TD
    subgraph Supplied["Supplied Reference Inputs (unmodified originals)"]
        P1["practice-data.csv (24 rows)"]
        P2["mock-input.json (24 rows)"]
        P3["data-dictionary.csv (5 fields)"]
        P4["validation-template.csv (3 rows)"]
    end

    subgraph Working["inputs/ (Working Copies & Labeled Synthetic Suites)"]
        W1["inputs/practice-data.csv<br/>(supplied_practice)"]
        W2["inputs/mock-input.json<br/>(supplied_practice)"]
        W3["inputs/synthetic-adversarial-cases.csv<br/>(synthetic_extended, 20 rows)"]
        W4["inputs/synthetic-ood-cases.csv<br/>(synthetic_ood, 6 rows)"]
    end

    subgraph Engine["src/ Evaluation Pipeline (python run_evaluation.py)"]
        E1["data_loader.py<br/>SHA-256 + CSV==JSON parity<br/>no silent imputation"]
        E2["agents.py<br/>baseline_v1 (reconstructed naive)<br/>hardened_v2 (policy-gated fail-closed)"]
        E3["metrics.py<br/>Accuracy, Wilson 95% CI, P/R/F1,<br/>Confusion Matrix, Guardrail Taxonomy,<br/>Latency (perf_counter_ns)"]
        E4["validation_suite.py<br/>T01-T10 checks"]
        E5["charts.py + report_generator.py + pdf_generator.py"]
    end

    subgraph Outputs["Generated Deliverables"]
        O1["outputs/evaluation-results-detailed.csv"]
        O2["outputs/failure-cases.csv & guardrail-audit.csv"]
        O3["outputs/validation-results.csv & run-log.txt"]
        O4["outputs/evaluation-summary.json & 6 PNG charts"]
        O5["EVALUATION-REPORT.md & EVALUATION-REPORT.pdf"]
    end

    P1 --> W1
    P2 --> W2
    P3 --> E1
    P4 --> E4
    W1 --> E1
    W2 --> E1
    W3 --> E1
    W4 --> E1
    E1 --> E2 --> E3 --> E5
    E2 --> E4 --> E5
    E5 --> O1
    E5 --> O2
    E5 --> O3
    E5 --> O4
    E5 --> O5
```

## Change Log (Original → Working Output)

| Step | Input | Action / Change | Output | Rationale |
| :--- | :--- | :--- | :--- | :--- |
| 1 | 7 supplied root files | Left untouched at repository root; 4 data files copied byte-for-byte into `inputs/` | `inputs/practice-data.csv`, `mock-input.json`, `data-dictionary.csv`, `validation-template.csv` | Preserves original inputs while isolating working copies (verified by SHA-256 in `T08`) |
| 2 | None (supplemental) | Created 20 clearly labeled synthetic guardrail stress-test records (`synthetic_extended`) | `inputs/synthetic-adversarial-cases.csv` | Task Brief invites labeled synthetic examples to surface missing-input, invalid-role, conflict, injection, and drift failures |
| 3 | None (supplemental) | Created 6 clearly labeled synthetic OOD paraphrase records (`synthetic_ood`) | `inputs/synthetic-ood-cases.csv` | Honestly quantifies rule-based coverage limits (fail-closed false denials) |
| 4 | Reconstructed baseline | Implemented `baseline_v1` (naive intent-first agent) and `hardened_v2` (policy-gated fail-closed agent) | `src/agents.py` | Learning Guide step 3: reconstruct a small baseline when no prior task output file is present |
| 5 | Supplied `validation-template.csv` | Completed starter rows T01–T03 and extended to T04–T10 with observed evidence | `outputs/validation-results.csv` | Meets and exceeds the minimum 3-case validation requirement with reproducible proof |
| 6 | Full pipeline run | Generated exact metrics, charts, CSV/JSON artifacts, Markdown report, and styled PDF | `outputs/`, `EVALUATION-REPORT.md`, `EVALUATION-REPORT.pdf` | Zero hardcoded numbers; regenerated end-to-end via `python run_evaluation.py` |
