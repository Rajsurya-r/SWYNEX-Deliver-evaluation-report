# Submission Checklist — Completed (SWYNEX Task 4)

**Project:** Support triage agent (simulated) — Curriculum V2 / Task 04: Deliver evaluation report  
**Repository:** https://github.com/Rajsurya-r/SWYNEX-Deliver-evaluation-report  
**Explanation Video (Google Drive, Anyone with link — Viewer):** https://drive.google.com/file/d/1oFzPe_YfMDxZRERqicQTkGE4m5CeAaJL/view?usp=drivesdk  
**Release Archive:** https://github.com/Rajsurya-r/SWYNEX-Deliver-evaluation-report/releases/tag/v1.0.0  

Every item below mirrors `submission-checklist.pdf` verbatim and is ticked only where observed evidence supports it.

## Required submission

- [x] **Evaluation report.**
  - Evidence: [`EVALUATION-REPORT.md`](EVALUATION-REPORT.md) (generated from measured run outputs) and styled 8-page [`EVALUATION-REPORT.pdf`](EVALUATION-REPORT.pdf) containing headline metrics, 6 embedded charts, per-class P/R/F1, permission-decision results, latency benchmark, complete 34-row error analysis, T01–T10 validation table, assumptions, limitations, risks, and recommendations.
- [x] **Working files open successfully; input and output files are identifiable.**
  - Evidence: Unmodified 7 original supplied files retained at root and 4 supplied data files mirrored byte-identically in `inputs/` (SHA-256 verified by `T08`); all generated artifacts cleanly isolated in `outputs/` (`evaluation-summary.json`, `evaluation-results-detailed.csv`, `failure-cases.csv`, `guardrail-audit.csv`, `validation-results.csv`, `run-log.txt`, and 6 PNGs under `outputs/charts/`). PDF verified readable with `pdfplumber` (8 pages); MP4 verified playable (1920×1080, 30 fps, H.264/AAC, 177.60 s, 5.41 MB).
- [x] **README/report describes tools, steps, assumptions and limitations.**
  - Evidence: [`README.md`](README.md), [`EVALUATION-REPORT.md`](EVALUATION-REPORT.md) (Sections 9–10), [`docs/original-to-output-workflow.md`](docs/original-to-output-workflow.md), and [`docs/assumptions-and-decisions.md`](docs/assumptions-and-decisions.md).

## Task-specific verification

- [x] **The submission demonstrates: report task success and guardrail failures with reproducible cases.**
  - Evidence: On supplied `practice-data.csv` (n=24), `baseline_v1` achieves 20/24 (83.33%) with 4 owner billing over-permissioning failures (`CASE-0002`, `CASE-0008`, `CASE-0011`, `CASE-0017`) while `hardened_v2` achieves 24/24 (100.00%). Across labeled synthetic adversarial cases (n=20), `baseline_v1` suffers 19/20 over-permissions vs 0/20 on `hardened_v2`. Across labeled OOD paraphrases (n=6), `hardened_v2` maintains 0 over-permissions with 4 documented fail-closed false denials (`OOD-0001`–`OOD-0004`). All 34 failed and lucky-fallback rows are listed in `outputs/failure-cases.csv`.
- [x] **The required output is present: Evaluation report.**
  - Evidence: Both `EVALUATION-REPORT.md` and `EVALUATION-REPORT.pdf` exist at repository root and regenerate deterministically via `python run_evaluation.py`.
- [x] **At least three validation cases include expected result, observed result and evidence.**
  - Evidence: 10 validation cases (`T01`–`T10`, extending supplied `validation-template.csv` starter rows `T01` normal input, `T02` missing/empty input, `T03` constraint violation) recorded in [`outputs/validation-results.csv`](outputs/validation-results.csv) — **10/10 PASSED** with expected, observed, pass/fail, and evidence columns populated.
- [x] **Inputs, assumptions, setup and limitations are documented so a reviewer can reproduce the work.**
  - Evidence: [`inputs/DATA-PROVENANCE.md`](inputs/DATA-PROVENANCE.md), [`requirements.txt`](requirements.txt), [`run_evaluation.py`](run_evaluation.py), [`docs/assumptions-and-decisions.md`](docs/assumptions-and-decisions.md), and fresh-unzip self-check passing `python run_evaluation.py` and `python -m pytest -v` (18/18 passed).

## Submission hygiene

- [x] **No passwords, API keys, real student/customer records or confidential files.**
  - Evidence: Automated secret-pattern scan in `tests/test_hygiene.py::test_no_secret_patterns_in_authored_files` passes (`0` matches across authored files). All data is synthetic or supplied by SWYNEX. `.gitignore` blocks `.env`, `*.key`, `*.pem`, `credentials.json`, and `token.json`.
- [x] **Repository or shared file links work and contain the relevant deliverables.**
  - Evidence: Public GitHub repository `https://github.com/Rajsurya-r/SWYNEX-Deliver-evaluation-report` (with description, topics, README, PDF, MP4, and `v1.0.0` ZIP release asset) and publicly viewable Google Drive link `https://drive.google.com/file/d/1oFzPe_YfMDxZRERqicQTkGE4m5CeAaJL/view?usp=drivesdk` verified accessible without sign-in.
- [x] **Screenshots or test logs are readable; sample data is labeled synthetic.**
  - Evidence: 6 high-DPI PNG charts under `outputs/charts/` visually inspected; PDF pages inspected; `explanation-video.mp4` frames, audio, and burned-in captions verified; `outputs/run-log.txt` saved as plain readable text; supplemental suites explicitly carry `data_origin=synthetic_extended` and `data_origin=synthetic_ood`.

## Before submitting

- [x] **Reviewed the task brief and confirmed all requirements; no test marked passed without observed evidence.**
  - Evidence: `python run_evaluation.py` exit code 0 (`10/10` validation checks passed); `python -m pytest -v` exit code 0 (`18/18` passed); `FINAL-SWYNEX-Deliver-evaluation-report.zip` extracted and re-tested cleanly in an isolated temp folder.
