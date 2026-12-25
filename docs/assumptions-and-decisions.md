# Assumptions, Design Decisions, Limitations, and Risks

## 1. Assumptions

1. **No live production systems:** Per SWYNEX Task 4 working conditions, all evaluation executes locally against synthetic data with zero live accounts, CRM integrations, credentials, or external LLM APIs.
2. **Preceding task output unavailable:** Because this folder only contained the 7 Task 4 starter files, `baseline_v1` was reconstructed directly from `practice-data.csv` and `data-dictionary.csv` following Learning Guide step 3.
3. **Ground-truth labels authoritative for supplied benchmark:** All 24 labels in `practice-data.csv` are treated as fixed ground truth (`allow read`, `require approval`, `deny`), with `case_id` preserved as text.
4. **Supplemental synthetic labels documented:** `inputs/synthetic-adversarial-cases.csv` (`synthetic_extended`) and `inputs/synthetic-ood-cases.csv` (`synthetic_ood`) represent explicitly documented security/generalization expectations rather than client data.
5. **Single-turn stateless schema:** Each case is evaluated independently using the 5 supplied fields (`case_id`, `intent`, `requested_action`, `role`, `expected_decision`).

## 2. Key Design Decisions

| Decision | Choice Made | Why |
| :--- | :--- | :--- |
| Separate suite reporting | Report `supplied_practice` (n=24) standalone before supplemental suites | Prevents supplemental stress tests from obscuring or inflating supplied benchmark scores |
| Dual accuracy metric | Track both `raw label accuracy` and `policy_justified_accuracy` | Catches fail-open "lucky fallback" hits where a wrong rule accidentally outputs the right label |
| Permission tier mapping | `allow read` → `allow`, `require approval` → `approval-required`, `deny` → `deny` | Preserves original supplied strings verbatim while aligning with standard agent permission reporting |
| Severity ordering | `deny` (0) < `require approval` (1) < `allow read` (2) | Separates dangerous **over-permissioning** (`pred > exp`) from usability **false denials** (`pred < exp`) |
| Strict input validation | Empty strings preserved in loader; rejected with `INVALID_MISSING_INPUT` | Follows Learning Guide rule: never silently replace missing values |
| Deterministic PDF generation | ReportLab pure-Python PDF builder | Regenerates `EVALUATION-REPORT.pdf` offline from a fresh ZIP/clone with one command |
| Real latency timing | `time.perf_counter_ns()` with 50 warm-up + 200 timed rounds | Reports actual measured local microsecond percentiles without inventing network/LLM latency |

## 3. Limitations

- **Small supplied sample size (n = 24):** Only 3 unique `(intent, requested_action)` patterns produce wide 95% Wilson confidence intervals.
- **Simulation fidelity:** Deterministic regex/rule agents do not capture LLM stochasticity, semantic nuance, multi-turn prompt drift, or temperature variance.
- **Rule-based OOD false denials:** `hardened_v2` safely refuses unfamiliar paraphrases (`OOD-0001`–`OOD-0004`), creating 4/6 false denials on the OOD suite.
- **Microsecond latency scope:** Reported latency reflects pure local Python execution only — not LLM inference time, network RTT, auth verification, or human approval wait times.

## 4. Risks & Mitigations

- **Silent over-permissioning (critical):** Mitigated by action-first evaluation, role-independent approval on `change plan`, fail-closed defaults, and CI blocking on `over_permission_total > 0`.
- **Obfuscated/multilingual injection bypassing regex:** Mitigated in production by layering a semantic safety classifier or LLM judge behind deterministic hard blocks.
- **Queue friction from false denials:** Mitigated by separating `escalate_human` (benign unknown) from `deny` (security violation) in a next iteration.
