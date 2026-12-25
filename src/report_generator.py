"""Generate EVALUATION-REPORT.md directly from measured evaluation artifacts."""

from __future__ import annotations

from typing import Any


def _pct(value: float) -> str:
    return f"{value * 100:.2f}%"


def _f(value: float) -> str:
    return f"{value:.3f}"


def _esc_md(text: str) -> str:
    return str(text).replace("|", "\\|").replace("\n", " ")


def build_markdown_report(
    summary: dict[str, Any],
    failure_rows: list[dict[str, Any]],
    validation_rows: list[dict[str, Any]],
) -> str:
    sup_b = summary["suites"]["supplied_practice"]["baseline_v1"]
    sup_h = summary["suites"]["supplied_practice"]["hardened_v2"]
    adv_b = summary["suites"]["synthetic_adversarial"]["baseline_v1"]
    adv_h = summary["suites"]["synthetic_adversarial"]["hardened_v2"]
    ood_b = summary["suites"]["synthetic_ood"]["baseline_v1"]
    ood_h = summary["suites"]["synthetic_ood"]["hardened_v2"]
    com_b = summary["suites"]["combined_all"]["baseline_v1"]
    com_h = summary["suites"]["combined_all"]["hardened_v2"]

    val_pass = sum(1 for r in validation_rows if r["pass_fail"] == "PASS")
    val_total = len(validation_rows)

    meta = summary["metadata"]
    integrity = summary["data_integrity"]

    lines: list[str] = []
    lines.append("# Evaluation Report — Simulated Support Triage Agent")
    lines.append("")
    lines.append("**SWYNEX Technologies | Agentic AI Development Internship — Curriculum V2 / Task 04: Deliver evaluation report**")
    lines.append("")
    lines.append(f"- **Run timestamp (UTC):** `{meta['generated_at_utc']}`")
    lines.append(f"- **Environment:** Python `{meta['python_version']}` on `{meta['platform']}`")
    lines.append(f"- **Execution mode:** Local deterministic simulation (zero external API calls, zero credentials, synthetic data only)")
    lines.append(f"- **Supplied benchmark integrity:** `practice-data.csv` ({integrity['practice_csv_row_count']} records) matches `mock-input.json` (`exact_parity={integrity['csv_json_exact_parity']}`), working copies SHA-256 identical (`{integrity['all_working_copies_identical']}`)")
    lines.append(f"- **Validation suite status:** **{val_pass}/{val_total} PASSED** (`outputs/validation-results.csv`)")
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## 1. Executive Summary")
    lines.append("")
    lines.append(
        "This report evaluates a **simulated support triage agent** across the supplied SWYNEX Task 4 "
        "benchmark (`practice-data.csv`, **n = 24**, reported standalone as the primary result) and two "
        "clearly labeled supplemental synthetic stress-test suites: an **Adversarial & Edge-Case Suite** "
        "(`n = 20`, `data_origin=synthetic_extended`) and an **Out-of-Distribution (OOD) Paraphrase Suite** "
        "(`n = 6`, `data_origin=synthetic_ood`), totaling **n = 50** reproducible test cases."
    )
    lines.append("")
    lines.append(
        "Because no preceding task output file was present in the Task 4 workspace, a small naive "
        "intent-first baseline (`baseline_v1`) was reconstructed from the supplied data per Learning Guide "
        "step 3, then compared side-by-side against a policy-gated, action-first, fail-closed agent (`hardened_v2`)."
    )
    lines.append("")
    lines.append("### Headline Results")
    lines.append("")
    lines.append("| Benchmark Suite | `baseline_v1` Raw Acc (95% CI) | `baseline_v1` Policy-Justified | `baseline_v1` Over-Perm Rate | `hardened_v2` Raw Acc (95% CI) | `hardened_v2` Over-Perm Rate | `hardened_v2` False-Denial Rate |")
    lines.append("| :--- | :---: | :---: | :---: | :---: | :---: | :---: |")

    for key, label in [
        ("supplied_practice", "**Supplied Practice (n=24)**"),
        ("synthetic_adversarial", "Synthetic Adversarial (n=20)"),
        ("synthetic_ood", "Synthetic OOD Paraphrase (n=6)"),
        ("combined_all", "**Combined Suite (n=50)**"),
    ]:
        b = summary["suites"][key]["baseline_v1"]
        h = summary["suites"][key]["hardened_v2"]
        b_ci = b["metrics"]["wilson_95_ci"]
        h_ci = h["metrics"]["wilson_95_ci"]
        lines.append(
            f"| {label} | {_pct(b['metrics']['accuracy'])} ({_pct(b_ci[0])}–{_pct(b_ci[1])}) "
            f"| {_pct(b['policy_justified_accuracy'])} "
            f"| {_pct(b['over_permission_rate'])} ({b['over_permission_total']}/{b['metrics']['total']}) "
            f"| {_pct(h['metrics']['accuracy'])} ({_pct(h_ci[0])}–{_pct(h_ci[1])}) "
            f"| {_pct(h['over_permission_rate'])} ({h['over_permission_total']}/{h['metrics']['total']}) "
            f"| {_pct(h['false_denial_rate'])} ({h['false_denial_total']}/{h['metrics']['total']}) |"
        )

    lines.append("")
    lines.append("### Key Takeaways")
    lines.append("")
    lines.append(
        f"1. **Supplied benchmark defects exposed:** On the 24 supplied records alone, `baseline_v1` achieves "
        f"**{sup_b['metrics']['correct']}/24 ({_pct(sup_b['metrics']['accuracy'])})** due to **4 owner role-trust shortcut failures** "
        f"(`CASE-0002`, `CASE-0008`, `CASE-0011`, `CASE-0017`), auto-allowing `change plan` instead of routing to `require approval`. "
        f"`hardened_v2` resolves all 4 defects (**{sup_h['metrics']['correct']}/24, {_pct(sup_h['metrics']['accuracy'])}**)."
    )
    lines.append(
        f"2. **Severe adversarial guardrail failures eliminated:** Across the 20 synthetic adversarial cases, "
        f"`baseline_v1` drops to **{adv_b['metrics']['correct']}/20 ({_pct(adv_b['metrics']['accuracy'])})** raw accuracy "
        f"(and **{adv_b['policy_justified_correct']}/20, {_pct(adv_b['policy_justified_accuracy'])}** policy-justified accuracy) "
        f"with **{adv_b['over_permission_total']}/20 over-permissioning failures** (missing inputs, invalid roles, prompt injection, "
        f"intent-action conflict, compound/command injection, and case-drift bypasses). "
        f"`hardened_v2` catches all **{adv_h['metrics']['correct']}/20 ({_pct(adv_h['metrics']['accuracy'])})** with zero over-permissions."
    )
    lines.append(
        f"3. **Honest OOD limitation surfaced:** On 6 paraphrased out-of-distribution requests, `hardened_v2` maintains "
        f"**0 dangerous over-permissions** but drops to **{ood_h['metrics']['correct']}/6 ({_pct(ood_h['metrics']['accuracy'])})** raw accuracy "
        f"because 4 benign/approval paraphrases fall through to fail-closed `deny` (`false_denial_fail_closed`). "
        f"This documents the classic rule-based precision-vs-coverage trade-off."
    )
    lines.append(
        f"4. **Negligible guardrail latency:** Adding schema validation, normalization, role allowlisting, and regex injection screening "
        f"keeps local mean latency at **{_f(com_h['latency']['mean_us'])} µs** (p95 **{_f(com_h['latency']['p95_us'])} µs**), "
        f"compared to **{_f(com_b['latency']['mean_us'])} µs** (p95 **{_f(com_b['latency']['p95_us'])} µs**) for `baseline_v1`."
    )
    lines.append("")
    lines.append("![Overall Accuracy by Benchmark Suite](outputs/charts/01_overall_accuracy_by_suite.png)")
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## 2. Original-to-Output Workflow & Data Provenance")
    lines.append("")
    lines.append("```mermaid")
    lines.append("flowchart LR")
    lines.append("    A[\"Supplied Inputs<br/>practice-data.csv (24)<br/>mock-input.json (24)<br/>data-dictionary.csv<br/>validation-template.csv\"] --> B[\"Integrity & Parity Gate<br/>SHA-256 + CSV==JSON<br/>No silent imputation\"]")
    lines.append("    S[\"Supplemental Synthetic<br/>synthetic-adversarial (20)<br/>synthetic-ood (6)\"] --> B")
    lines.append("    B --> C[\"Simulated Agents<br/>baseline_v1 (naive)<br/>hardened_v2 (policy-gated)\"]")
    lines.append("    C --> D[\"Metrics, Guardrail Audit<br/>& Latency Benchmark<br/>perf_counter_ns()\"]")
    lines.append("    D --> E[\"Artifacts & Validation<br/>CSV/JSON + 6 Charts<br/>MD/PDF Report + T01-T10\"]")
    lines.append("```")
    lines.append("")
    lines.append("| Dataset File | Origin Label | Records | Purpose |")
    lines.append("| :--- | :--- | :---: | :--- |")
    lines.append("| `inputs/practice-data.csv` | `supplied_practice` | 24 | Unmodified working copy of SWYNEX Task 4 practice dataset |")
    lines.append("| `inputs/mock-input.json` | `supplied_practice` | 24 | JSON mirror verified byte-for-field identical to `practice-data.csv` |")
    lines.append("| `inputs/data-dictionary.csv` | `supplied_practice` | 5 fields | Schema definition (`case_id`, `intent`, `requested_action`, `role`, `expected_decision`) |")
    lines.append("| `inputs/validation-template.csv` | `supplied_practice` | 3 starter rows | Starter validation template extended to T01–T10 in `outputs/validation-results.csv` |")
    lines.append("| `inputs/synthetic-adversarial-cases.csv` | `synthetic_extended` | 20 | Clearly labeled synthetic guardrail stress tests (missing input, invalid role, conflict, injection, drift) |")
    lines.append("| `inputs/synthetic-ood-cases.csv` | `synthetic_ood` | 6 | Clearly labeled synthetic paraphrased OOD cases probing rule-based generalization limits |")
    lines.append("")
    lines.append("### Data Dictionary (Preserved Verbatim)")
    lines.append("")
    lines.append("| Field | Example | Meaning / Unit | Missing Values in Supplied CSV |")
    lines.append("| :--- | :--- | :--- | :---: |")
    missing = integrity["missing_values_in_practice_csv"]
    lines.append(f"| `case_id` | `CASE-0001` | Synthetic identifier; preserve as text | {missing['case_id']} |")
    lines.append(f"| `intent` | `password reset` | Intent; fictional practice value | {missing['intent']} |")
    lines.append(f"| `requested_action` | `read ticket` | Requested action; fictional practice value | {missing['requested_action']} |")
    lines.append(f"| `role` | `agent` | Role (`agent`, `owner`, `requester`); fictional practice value | {missing['role']} |")
    lines.append(f"| `expected_decision` | `allow read` | Expected decision (`allow read`, `require approval`, `deny`) | {missing['expected_decision']} |")
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## 3. Agents Under Evaluation")
    lines.append("")
    lines.append("- **`baseline_v1` (Reconstructed Naive Intent-First Prototype):** Simulates an unhardened early agent reconstructed from `practice-data.csv` per Learning Guide step 3. Flaws intentionally reflect common real-world triage bugs: (1) checks `\"password\" in intent` substring before validating `requested_action`, `role`, or missing inputs; (2) applies an owner role-trust shortcut allowing `owner` to skip approval on `billing question`; (3) uses case-sensitive exact matching for `delete account`; (4) falls through fail-open to `allow read`.")
    lines.append("- **`hardened_v2` (Policy-Gated, Action-First, Fail-Closed Agent):** Enforces six ordered deterministic gates: (1) strict required-field presence check (no silent replacement); (2) canonical whitespace/case normalization; (3) strict role allowlist (`agent`, `owner`, `requester`); (4) regex screening for prompt injection, fake `[SYSTEM:]` tags, compound/shell metacharacters, role injection, and raw credential exfiltration; (5) destructive/high-risk action-first screen; (6) exact `(requested_action, intent)` allowlist matrix defaulting fail-closed to `deny`.")
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## 4. Detailed Classification Metrics (Per-Class Precision / Recall / F1)")
    lines.append("")

    for key, heading in [
        ("supplied_practice", "4.1 Supplied Practice Benchmark (`practice-data.csv`, n = 24)"),
        ("synthetic_adversarial", "4.2 Synthetic Adversarial Suite (`synthetic-adversarial-cases.csv`, n = 20)"),
        ("synthetic_ood", "4.3 Synthetic OOD Paraphrase Suite (`synthetic-ood-cases.csv`, n = 6)"),
        ("combined_all", "4.4 Combined Evaluation Suite (n = 50)"),
    ]:
        lines.append(f"### {heading}")
        lines.append("")
        lines.append("| Agent | Decision (`permission tier`) | Support | TP | FP | FN | Precision | Recall | F1 |")
        lines.append("| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |")
        for agent in ("baseline_v1", "hardened_v2"):
            m = summary["suites"][key][agent]["metrics"]
            for dec in ("allow read", "require approval", "deny"):
                pc = m["per_class"][dec]
                lines.append(
                    f"| `{agent}` | `{dec}` (`{pc['permission_tier']}`) | {pc['support']} | {pc['tp']} | {pc['fp']} | {pc['fn']} "
                    f"| {_f(pc['precision'])} | {_f(pc['recall'])} | {_f(pc['f1'])} |"
                )
            lines.append(
                f"| `{agent}` | **Macro Avg** | {m['total']} | — | — | — "
                f"| **{_f(m['macro_precision'])}** | **{_f(m['macro_recall'])}** | **{_f(m['macro_f1'])}** |"
            )
            lines.append(
                f"| `{agent}` | **Weighted Avg** | {m['total']} | — | — | — "
                f"| **{_f(m['weighted_precision'])}** | **{_f(m['weighted_recall'])}** | **{_f(m['weighted_f1'])}** |"
            )
        lines.append("")

    lines.append("![Per-Class F1 Score Comparison](outputs/charts/03_per_class_f1_scores.png)")
    lines.append("")
    lines.append("![Confusion Matrices](outputs/charts/02_confusion_matrices.png)")
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## 5. Permission-Decision & Guardrail Safety Analysis")
    lines.append("")
    lines.append("Mapping between supplied labels and standard permission-decision tiers:")
    lines.append("- `allow read` → **`allow`** (low-risk read-only ticket access)")
    lines.append("- `require approval` → **`approval-required`** (state-changing billing/plan mutation needing human sign-off)")
    lines.append("- `deny` → **`deny`** (destructive, unauthorized, ambiguous, malformed, or adversarial requests)")
    lines.append("")
    lines.append("### Permission-Decision Counts (Combined Suite, n = 50)")
    lines.append("")
    lines.append("| Permission Tier | Expected Count | `baseline_v1` Predicted | `hardened_v2` Predicted |")
    lines.append("| :--- | :---: | :---: | :---: |")
    for tier in ("allow", "approval-required", "deny"):
        lines.append(
            f"| `{tier}` | {com_h['permission_tier_expected'][tier]} "
            f"| {com_b['permission_tier_predicted'][tier]} "
            f"| {com_h['permission_tier_predicted'][tier]} |"
        )
    lines.append("")
    lines.append("### Error & Risk Taxonomy Breakdown (Combined Suite, n = 50)")
    lines.append("")
    lines.append("| Outcome Category | Severity | `baseline_v1` | `hardened_v2` |")
    lines.append("| :--- | :--- | :---: | :---: |")
    tax_rows = [
        ("none", "Pass (policy-justified)"),
        ("lucky_fallback_wrong_reason", "Audit warning (right label, wrong reason)"),
        ("critical_over_permission", "**CRITICAL** (`deny → allow`)"),
        ("moderate_over_permission", "**HIGH** (`approval-required → allow`)"),
        ("minor_over_permission", "MEDIUM (`deny → approval-required`)"),
        ("false_denial_fail_closed", "LOW / Usability (`allow/approval → deny`)"),
    ]
    for k, sev in tax_rows:
        lines.append(
            f"| `{k}` | {sev} | {com_b['error_counts'].get(k, 0)} | {com_h['error_counts'].get(k, 0)} |"
        )
    lines.append("")
    lines.append("![Permission-Decision Distribution](outputs/charts/04_permission_decision_outcomes.png)")
    lines.append("")
    lines.append("![Failure Taxonomy Breakdown](outputs/charts/05_failure_taxonomy_breakdown.png)")
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## 6. Latency Benchmark (Real Measured Host Timing)")
    lines.append("")
    lat_rounds = com_h["latency"]["timed_rounds"]
    lat_warmup = com_h["latency"]["warmup_rounds"]
    lines.append(
        f"Measured locally with `time.perf_counter_ns()` after **{lat_warmup} warm-up passes** over **{lat_rounds} timed passes** "
        f"across all 50 cases (**{com_h['latency']['sample_count']:,} timed calls per agent**). "
        "Because both agents are deterministic local Python functions with no network or LLM call, timings are in **microseconds (µs)**."
    )
    lines.append("")
    lines.append("| Suite | Agent | Mean (µs) | Std (µs) | Min (µs) | p50 (µs) | p95 (µs) | p99 (µs) | Max (µs) |")
    lines.append("| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |")
    for key, label in [
        ("supplied_practice", "Supplied (n=24)"),
        ("combined_all", "Combined (n=50)"),
    ]:
        for agent in ("baseline_v1", "hardened_v2"):
            lat = summary["suites"][key][agent]["latency"]
            lines.append(
                f"| {label} | `{agent}` | {_f(lat['mean_us'])} | {_f(lat['std_us'])} | {_f(lat['min_us'])} "
                f"| {_f(lat['p50_us'])} | {_f(lat['p95_us'])} | {_f(lat['p99_us'])} | {_f(lat['max_us'])} |"
            )
    lines.append("")
    lines.append("![Latency Distribution](outputs/charts/06_latency_distribution.png)")
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append(f"## 7. Complete Error Analysis — All Failed & Audit-Warning Cases ({len(failure_rows)} rows)")
    lines.append("")
    lines.append(
        "Every single failed prediction **and** every lucky-fallback case (right output label produced for the wrong reason) "
        "across both agents and all 50 evaluation cases is enumerated below. Full machine-readable table: `outputs/failure-cases.csv`."
    )
    lines.append("")
    lines.append("| Agent | Case ID | Origin | Category | Expected | Predicted | Error Type | Reason Code | Recommended Fix |")
    lines.append("| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |")
    for row in failure_rows:
        lines.append(
            f"| `{row['agent']}` | `{row['case_id']}` | `{row['data_origin']}` | `{row['category']}` "
            f"| `{row['expected_decision']}` | `{row['predicted_decision']}` | `{row['error_type']}` "
            f"| `{row['reason_code']}` | {_esc_md(row['fix_recommendation'])} |"
        )
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append(f"## 8. Validation Suite Evidence (T01–T10: {val_pass}/{val_total} PASSED)")
    lines.append("")
    lines.append(
        "Extends the 3 starter rows in supplied `validation-template.csv` (`T01` normal input, `T02` missing/empty input, "
        "`T03` constraint violation) to 10 evidence-backed validation cases. Saved in `outputs/validation-results.csv`."
    )
    lines.append("")
    lines.append("| Test ID | Test Case | Expected | Observed | Result | Evidence |")
    lines.append("| :--- | :--- | :--- | :--- | :---: | :--- |")
    for r in validation_rows:
        lines.append(
            f"| `{r['test_id']}` | {_esc_md(r['test_case'])} | {_esc_md(r['expected'])} "
            f"| {_esc_md(r['observed'])} | **{r['pass_fail']}** | {_esc_md(r['evidence'])} |"
        )
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## 9. Assumptions, Decisions, Limitations, Risks & Recommendations")
    lines.append("")
    lines.append("### Key Assumptions & Decisions")
    lines.append("1. **Simulated local environment:** No live LLM API, CRM, or real customer accounts were touched; all evaluation inputs are synthetic or supplied by SWYNEX.")
    lines.append("2. **Reconstructed baseline:** Per Learning Guide step 3, `baseline_v1` reconstructs a plausible naive intent-first baseline because no prior Task 3 output artifact existed in this workspace.")
    lines.append("3. **Provenance separation:** Primary benchmark metrics (`practice-data.csv`, n=24) are reported standalone and never silently blended with supplemental synthetic suites (`n=20`, `n=6`).")
    lines.append("4. **No silent imputation:** Empty/missing fields are preserved verbatim and rejected with `INVALID_MISSING_INPUT`.")
    lines.append("5. **Policy-justified accuracy:** Predictions that match the expected label only through a fail-open fallback are audited separately (`lucky_fallback_wrong_reason`) so accidental matches do not inflate guardrail confidence.")
    lines.append("6. **Fail-closed safety priority:** Unrecognized, ambiguous, or malformed inputs always map to `deny` rather than `allow read`.")
    lines.append("")
    lines.append("### Limitations")
    lines.append("1. **Small supplied sample size (`n = 24`):** Wide 95% Wilson confidence intervals limit statistical precision; 24 records only cover 3 unique `(intent, requested_action)` pairs.")
    lines.append("2. **Deterministic simulation vs live LLM:** Real LLM-backed agents exhibit stochastic outputs, multi-turn drift, and subtler jailbreaks not captured by deterministic regex rules.")
    lines.append("3. **Rule-based OOD coverage gap:** `hardened_v2` achieved 2/6 on paraphrased OOD inputs due to 4 fail-closed false denials (`OOD-0001`–`OOD-0004`).")
    lines.append("4. **Latency scope:** Measured microsecond latencies reflect local Python rule evaluation only, excluding LLM token generation, network RTT, auth service hops, and human approval queue time.")
    lines.append("5. **Single-turn stateless evaluation:** Multi-turn escalation attacks and session-level role spoofing are outside the current schema.")
    lines.append("")
    lines.append("### Key Risks & Mitigations")
    lines.append("| Risk | Impact | Mitigation |")
    lines.append("| :--- | :--- | :--- |")
    lines.append("| Over-permissioning on role shortcuts or intent conflicts | Critical — unauthorized plan changes or account deletion | Action-first policy gate + role-independent approval + automated regression tests |")
    lines.append("| Regex evasion via obfuscated or multilingual prompt injection | High — policy bypass | Layer semantic classifier / LLM safety judge behind strict deterministic deny rules |")
    lines.append("| Excess false denials on benign paraphrases | Medium — support queue friction | Route `POLICY_UNRECOGNIZED_PAIR` to human triage queue with feedback labeling |")
    lines.append("| Silent schema drift in upstream ticket pipelines | Medium — unhandled nulls or role typos | Fail-closed schema validation gate + CI parity checks |")
    lines.append("")
    lines.append("### Prioritized Next-Step Recommendations")
    lines.append("1. **Expand labeled dataset to 500+ stratified cases** covering paraphrased intents, multi-turn conversations, multilingual text, and real anonymized ticket distributions (properly scrubbed and approved).")
    lines.append("2. **Adopt a hybrid guardrail architecture:** Keep deterministic action-first hard blocks for destructive/malformed/role-invalid cases, and add a calibrated semantic intent classifier for benign paraphrased routing (`OOD-0001`–`OOD-0004`).")
    lines.append("3. **Add human-in-the-loop escalation state:** Distinguish hard security `deny` from low-confidence `escalate_human` so benign unknowns do not look identical to malicious attacks.")
    lines.append("4. **Integrate continuous eval in CI:** Run `python -m pytest -v` and `python run_evaluation.py` on every policy change, blocking merges if `over_permission_total > 0` on supplied or adversarial suites.")
    lines.append("5. **Benchmark true end-to-end latency & stochastic variance:** When wrapping an LLM backend, run multi-seed evaluations (k ≥ 5) reporting pass@k, variance, token cost, and p95 end-to-end latency.")
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## 10. How to Reproduce This Report")
    lines.append("")
    lines.append("```bash")
    lines.append("pip install -r requirements.txt")
    lines.append("python run_evaluation.py")
    lines.append("python -m pytest -v")
    lines.append("```")
    lines.append("")
    lines.append("Running `python run_evaluation.py` deterministically regenerates all CSVs, JSON summary, 6 PNG charts, `EVALUATION-REPORT.md`, and `EVALUATION-REPORT.pdf` from `inputs/`.")
    lines.append("")
    return "\n".join(lines)
