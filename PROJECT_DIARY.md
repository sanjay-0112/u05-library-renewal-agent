# Project Diary — U05: Library Renewal Eligibility with Policy-Grounded Reasoning
**Student:** Medam Sanjay Lakshman Reddy (`24WU0102035`)  
**Program:** B.Tech CSE (AI & ML) — Tigers, 2028 Cohort  
**Supervisor:** Dr. C. Rajesh Babu, Ph.D., School of Technology, Woxsen University  
**Allocation Receipt ID:** `WX-ce14a6ed-5b78-42d2-bfcc-82146528a6b2`

---

## Entry 1 — 13 December 2026 (Week 1 Plan & Submission)
- Selected Project **U05** from the Main Project Pool.
- Drafted and submitted the individual 3-page Week 1 Project Plan PDF (`24WU0102035_Week1_ProjectPlan.pdf`) covering the synthetic JSON schema, three borrower categories (`Undergraduate`, `Postgraduate`, `Faculty`), versioned policies (`POL-v1`, `POL-v2`), deterministic baseline, evaluation metrics, four-week roadmap, and references.
- Initial Microsoft Teams submission link experienced technical issues; submitted late on Teams with screenshot evidence and replied directly to Dr. Rajesh Babu's email thread.

## Entry 2 — 17–20 December 2026 (Refinements & Deterministic Baseline Checkpoint)
- **Mentor Feedback Received (13 Dec):** Add caller authorization check before record access; add policy effective dates, course-reserve, recall, and grace-period rules; separate four outcomes (`eligible`, `ineligible`, `clarification_required`, `unauthorized`); design controlled fact-equal comparison; verify ground truth independently and define metric numerators/denominators.
- **Work Completed:**
  - Created GitHub repository `sanjay-0112/u05-library-renewal-agent` (`data/`, `src/`, `results/`, `README.md`).
  - Implemented `src/oracle.py` with policy resolution by effective date and fixed rule precedence.
  - Implemented `src/run_tests.py` with 11 initial regression tests.
- **Command Run:** `python src/run_tests.py`
- **Result:** `Baseline Tests: 11/11 passed.` Saved to `results/test_results.json`.
- **Commit Reviewed by Mentor:** `3db410d22f062cea816c33ef39405189f40da30b` (independently reproduced 11/11).
- **Known Limitations Identified:**
  - `requester_id` was passed directly rather than derived from an authenticated session (simulated authorization only).
  - `load_data()` loaded all JSON records into memory before checking authorization.
  - Absent entries in `holds.json` defaulted silently to `0` active holds.
  - Only 11 regression tests existed (no boundary tests for 30 June/1 July, overlapping policies, invalid dates, or multi-restriction precedence).

## Entry 3 — 23 December 2026 (Addressing Post-Checkpoint Feedback)
- **Mentor Feedback Addressed:**
  1. Added this cumulative `PROJECT_DIARY.md`, closed the code block in `README.md`, specified Python version/dependencies, documented JSON field types/validation rules, and accurately described authorization as *simulated*.
  2. Expanded test suite (`src/run_tests.py`) to cover:
     - Policy transition boundary dates (`2026-06-30` → `POL-v1` vs. `2026-07-01` → `POL-v2`).
     - Below, at, and above renewal limits and grace-period boundaries.
     - Multi-restriction precedence cases (e.g., recalled + overdue + renewal limit exceeded).
     - Librarian access, unknown caller, and mismatched borrower/loan.
     - Invalid dates, out-of-range dates, overlapping policy intervals, and missing hold records.
  3. Explicitly documented that the synthetic loan/hold records represent point-in-time test fixtures evaluated against historical or current policy dates, not verified historical snapshots.
  4. Separated the 11 initial regression tests from the upcoming 30-dev / 120-test benchmark split.
- **Next Milestone:** Finalize the 30-dev / 120-test synthetic benchmark split and wire up the read-only local LLM explanation layer (keeping the final 120 test cases untouched during tuning) ahead of the **15 January 2027** evidence freeze.