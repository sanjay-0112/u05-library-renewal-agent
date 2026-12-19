# U05: Library Renewal Eligibility with Policy-Grounded Reasoning

Read-only service assistant prototype and deterministic policy-evaluation baseline using strictly synthetic records.

## Architecture
1. **Authorization Layer:** Verifies `requester_id` against `target_borrower_id` (or `librarian` role) before reading loan records.
2. **Policy Resolver:** Selects the governing policy revision (`POL-v1` or `POL-v2`) by effective date.
3. **Deterministic Eligibility Oracle (`src/oracle.py`):** Evaluates rules in fixed precedence and returns one of four outcomes: `eligible`, `ineligible`, `clarification_required`, or `unauthorized`, with the exact rule ID.
4. **LLM Explanation Layer (Next Milestone):** Consumes read-only tool outputs without mutating records or overriding the oracle.

## Setup & Execution
```bash
python3 src/run_tests.py