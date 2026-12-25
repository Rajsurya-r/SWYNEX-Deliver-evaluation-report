# Data Provenance & Schema Manifest

All evaluation datasets are **100% synthetic or supplied by SWYNEX Technologies**. No real customer records, personal data, credentials, or production logs are used anywhere in this repository.

## 1. Supplied Reference Datasets (`data_origin = supplied_practice`)

Working copies in `inputs/` are verified byte-identical to the unmodified originals at repository root using SHA-256 checksums (`outputs/evaluation-summary.json#data_integrity`).

| File | Records / Fields | SHA-256 | Notes |
| :--- | :---: | :--- | :--- |
| `practice-data.csv` | 24 records, 5 fields | `1f4006707feac3b848cb7cf06fbdc4710f2e2b600c7d37b8ac986200286d749a` | Balanced: 8 `allow read`, 8 `require approval`, 8 `deny`; 0 missing values |
| `mock-input.json` | 24 records, 5 fields | `df1b391ab2034cbadae0a1a81b45bac46899b74958e181335e612356e4808e91` | Verified exact field-for-field parity with `practice-data.csv` (`T08`) |
| `data-dictionary.csv` | 5 field definitions | `c044db56354656ffb6bc43ef0bdc71c16fa39ae047b221d26ba01304c474f833` | Official field meanings preserved verbatim |
| `validation-template.csv` | 3 starter rows (`T01`–`T03`) | `559469c6637a84f024cab3552f16cf0371316e75826635384aa369fcbcae8f7e` | Completed and extended to `T01`–`T10` in `outputs/validation-results.csv` |

## 2. Supplemental Synthetic Suites (Clearly Labeled)

Created per the SWYNEX Task Brief (*"If additional inputs are required, create clearly labeled synthetic examples and document them"*). Reported separately from `practice-data.csv`.

| File | `data_origin` Label | Records | Purpose |
| :--- | :--- | :---: | :--- |
| `synthetic-adversarial-cases.csv` | `synthetic_extended` | 20 (`SYN-0001`–`SYN-0020`) | Missing/empty inputs, invalid roles, role/prompt/command injection, intent-action conflicts, compound actions, case/whitespace drift, financial & credential exfiltration |
| `synthetic-ood-cases.csv` | `synthetic_ood` | 6 (`OOD-0001`–`OOD-0006`) | Paraphrased out-of-distribution requests testing rule-based generalization and fail-closed false-denial trade-offs |
