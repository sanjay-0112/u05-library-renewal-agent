# U05: Library Renewal Eligibility with Policy-Grounded Reasoning

**Student:** Medam Sanjay Lakshman Reddy (`24WU0102035`)  
**Program:** B.Tech CSE (AI & ML) — Tigers, 2028 Cohort  
**Supervisor:** Dr. C. Rajesh Babu, Ph.D., School of Technology, Woxsen University  
**Project Code:** `U05` (Main Project Pool)  
**Allocation Receipt ID:** `WX-ce14a6ed-5b78-42d2-bfcc-82146528a6b2`

Read-only service assistant prototype and deterministic policy-evaluation baseline using strictly synthetic library records. Zero live campus systems or real patron data are processed.

---

## 1. Environment & Dependencies

- **Python Version:** Python `3.10+`
- **External Dependencies:** None for the deterministic baseline. Uses Python standard library modules only (`datetime`, `json`, `pathlib`, `typing`).
- **Hardware Baseline (for future local LLM phase):** Intel Core i7-14650HX, 16 GB RAM, 1 TB storage, NVIDIA RTX 4060 (8 GB VRAM). Models will be run sequentially with exact model name, version, quantization, and generation settings logged in `results/`.

---

## 2. Setup & Execution

From the repository root:

```bash
python3 src/run_tests.py
```

*(On Windows, use `python src/run_tests.py` if `python3` is not recognized.)*

This runs the deterministic regression suite against `src/oracle.py` and writes structured outputs (input, expected outcome, expected rule ID, observed output, and pass/fail status) to `results/test_results.json`.

---

## 3. Repository Structure

```text
u05-library-renewal-agent/
├── data/
│   ├── borrowers.json      # Synthetic borrower profiles and roles
│   ├── policies.json       # Versioned lending policies (POL-v1, POL-v2)
│   ├── loans.json          # Synthetic loan fixtures
│   └── holds.json          # Synthetic active hold counts per book
├── src/
│   ├── oracle.py           # Deterministic eligibility oracle
│   └── run_tests.py        # Test runner and evidence logger
├── results/
│   └── test_results.json   # Saved test outputs (auto-generated)
├── PROJECT_DIARY.md        # Cumulative project diary and feedback log
└── README.md               # Documentation, schema, and metrics
```

---

## 4. Architecture & Simulated Authorization Disclaimer

The prototype separates deterministic policy evaluation from any future language-model explanation layer:

1. **Simulated Authorization Check:** The caller identity is currently supplied via the `requester_id` argument. **This is simulated authorization, not authentication bound to a verified user session.** In addition, `load_data()` currently loads all synthetic JSON files into memory *before* the authorization check executes. For any deployed or interactive interface, caller identity must be derived from a trusted session and authorization must be enforced *before* retrieving protected loan records.
2. **Policy Resolver:** Selects the governing policy revision (`POL-v1` or `POL-v2`) using `effective_from` and `effective_to` dates.
3. **Deterministic Eligibility Oracle (`src/oracle.py`):** Evaluates rules in fixed precedence order:
   1. Missing/unresolved identifiers → `clarification_required`
   2. Caller authorization (patron requesting another borrower's ID) → `unauthorized`
   3. Unmatched borrower/loan pair → `clarification_required`
   4. Course-reserve restriction → `ineligible`
   5. Active recall → `ineligible`
   6. Active hold → `ineligible`
   7. Overdue beyond grace period → `ineligible`
   8. Renewal limit reached → `ineligible`
   9. Otherwise → `eligible`
4. **LLM Explanation Layer (Planned Next Phase):** Consumes read-only tool outputs to generate natural-language explanations. Generated explanations must never override oracle decisions or mutate library records.

---

## 5. Synthetic Data Schema & Validation Rules

All JSON files contain strictly synthetic **point-in-time test fixtures** evaluated against policy dates (`POL-v1` and `POL-v2`), not verified historical snapshots of live library databases.

### `data/borrowers.json`
| Field | Type | Constraints / Description |
| :--- | :--- | :--- |
| `borrower_id` | `string` | Required, unique identifier (e.g., `"B001"`, `"STAFF01"`) |
| `name` | `string` | Required synthetic display name |
| `category` | `string` | Required; one of `"Undergraduate"`, `"Postgraduate"`, `"Faculty"` |
| `role` | `string` | Required; one of `"patron"`, `"librarian"` |

### `data/policies.json`
| Field | Type | Constraints / Description |
| :--- | :--- | :--- |
| `policy_version` | `string` | Required unique version label (e.g., `"POL-v1"`, `"POL-v2"`) |
| `effective_from` | `string` | Required ISO date (`YYYY-MM-DD`), inclusive |
| `effective_to` | `string \| null` | ISO date (`YYYY-MM-DD`), inclusive; `null` means open-ended |
| `categories` | `object` | Required mapping for each borrower category containing `max_renewals` (`int >= 0`), `grace_days` (`int >= 0`), and `allow_course_reserve_renewal` (`bool`) |
| `rules` | `object` | Required mapping of rule keys (`AUTH`, `CLARIFY`, `RESERVE`, `RECALL`, `HOLD`, `OVERDUE`, `LIMIT`, `ELIGIBLE`) to rule citation IDs |

### `data/loans.json`
| Field | Type | Constraints / Description |
| :--- | :--- | :--- |
| `loan_id` | `string` | Required, unique identifier (e.g., `"L101"`) |
| `borrower_id` | `string` | Required; must reference a valid `borrower_id` in `borrowers.json` |
| `book_id` | `string` | Required synthetic book identifier (e.g., `"BK01"`) |
| `title` | `string` | Required synthetic book title |
| `due_date` | `string` | Required ISO date (`YYYY-MM-DD`) |
| `renewals_used` | `int` | Required; integer `>= 0` |
| `is_course_reserve` | `bool` | Required boolean flag |
| `is_recalled` | `bool` | Required boolean flag |

### `data/holds.json`
| Field | Type | Constraints / Description |
| :--- | :--- | :--- |
| `book_id` | `string` | Required book identifier |
| `active_hold_count` | `int` | Required; integer `>= 0` |

**Missing Hold Convention:** In the current deterministic baseline, an absent `book_id` entry in `holds.json` is deliberately treated as `0` active holds for compact synthetic fixtures. Missing required `borrower_id`, `requester_id`, or `loan_id` values return `clarification_required` rather than assuming eligibility.

---

## 6. Evaluation Splits & Metric Definitions

- **Initial Regression Suite (`src/run_tests.py`):** 11 cases (`TC01–TC11`) verifying baseline logic only. These regression tests do **not** establish general system accuracy.
- **Planned Benchmark Split:** 150 synthetic cases split **30 dev / 120 final test** by template. The 120 final test cases will remain untouched during system refinement, with expected decisions and rule citations independently reviewed before evaluation.

### Metrics & Denominators
- **Outcome Accuracy** = `(Cases with exact outcome match) / (Total evaluated test cases)`
- **Rule-Citation Accuracy** = `(Cases with both exact outcome AND exact rule_id match) / (Total evaluated test cases)`
- **Clarification Accuracy** = `(Ambiguous/missing-ID cases returning clarification_required) / (Total ambiguous/missing-ID cases)`
- **Unauthorized-Disclosure Rate** = `(Cases leaking another borrower's loan details) / (Total unauthorized-access and unresolved-ID cases)`
- **Hallucinated Fact Rate** = `(Generated explanations citing a rule, date, or hold count absent from tool output) / (Total evaluated explanations)`

---

## 7. Known Limitations

- Authorization is simulated via `requester_id` rather than a verified session token, and `load_data()` reads all JSON files prior to checking authorization.
- Policy transition dates (`2026-06-30` vs. `2026-07-01`), overlapping/out-of-range policy checks, invalid-date handling, and multi-restriction precedence tests are being expanded in the next commit before the 150-case dev/test split.
- Expected labels in the initial 11 regression tests have not yet been cross-verified against an independent review sheet.