# Explanation Video Script & Storyboard

- **Output file:** `explanation-video.mp4` (1920×1080, 30 fps, H.264 + AAC, burned-in captions)
- **Companion subtitles:** `docs/explanation-video.srt`
- **Voiceover:** Indian English neural voice (`en-IN-PrabhatNeural` via `edge-tts`), professional tone with light natural Indian phrasing
- **Generator:** `python scripts/build_video.py` (reads live metrics from `outputs/evaluation-summary.json`)

## Scene Outline

1. **Title** — SWYNEX Task 4: Support Triage Agent Evaluation Report
2. **Scope & Data** — `practice-data.csv` (24), `synthetic_extended` adversarial (20), `synthetic_ood` paraphrases (6), `baseline_v1` vs `hardened_v2`
3. **Methodology** — 6 deterministic gates, no silent imputation, Wilson 95% CIs, dual accuracy, P/R/F1, severity-ranked permission tiers, `perf_counter_ns()` latency
4. **Headline Results** — Embedded `01_overall_accuracy_by_suite.png`
5. **Metrics & Confusion Matrices** — Embedded `03_per_class_f1_scores.png` and `02_confusion_matrices.png`
6. **Failure Cases** — Embedded `05_failure_taxonomy_breakdown.png` with exact failed case IDs (`CASE-0002/08/11/17`, `SYN-0001..0020`, lucky fallbacks)
7. **Permission Tiers & Latency** — Embedded `04_permission_decision_outcomes.png` and `06_latency_distribution.png`
8. **Limitations & Recommendations** — Honest OOD trade-off (`OOD-0001`–`OOD-0004`), small sample size, hybrid roadmap
9. **Conclusion** — 10/10 validation checks, 18/18 automated pytest checks, one-command reproducibility
