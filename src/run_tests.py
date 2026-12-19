import json
from pathlib import Path
from oracle import evaluate_renewal, load_data

RESULTS_PATH = Path(__file__).resolve().parent.parent / "results" / "test_results.json"

TEST_CASES = [
    {
        "id": "TC01_ELIGIBLE_STANDARD",
        "input": {"requester_id": "B001", "target_borrower_id": "B001", "loan_id": "L101", "as_of_str": "2026-12-17"},
        "expected_outcome": "eligible",
        "expected_rule": "POL-v2-ELG-01",
    },
    {
        "id": "TC02_OVERDUE_BEYOND_GRACE",
        "input": {"requester_id": "B001", "target_borrower_id": "B001", "loan_id": "L102", "as_of_str": "2026-12-17"},
        "expected_outcome": "ineligible",
        "expected_rule": "POL-v2-OVD-01",
    },
    {
        "id": "TC03_GRACE_PERIOD_BOUNDARY_EXACT",
        "input": {"requester_id": "B001", "target_borrower_id": "B001", "loan_id": "L103", "as_of_str": "2026-12-17"},
        "expected_outcome": "eligible",
        "expected_rule": "POL-v2-ELG-01",
    },
    {
        "id": "TC04_ACTIVE_HOLD",
        "input": {"requester_id": "B002", "target_borrower_id": "B002", "loan_id": "L104", "as_of_str": "2026-12-17"},
        "expected_outcome": "ineligible",
        "expected_rule": "POL-v2-HLD-01",
    },
    {
        "id": "TC05_RENEWAL_LIMIT_POL_V1_ELIGIBLE",
        "input": {"requester_id": "B001", "target_borrower_id": "B001", "loan_id": "L105", "as_of_str": "2026-06-15"},
        "expected_outcome": "eligible",
        "expected_rule": "POL-v1-ELG-01",
    },
    {
        "id": "TC06_RENEWAL_LIMIT_POL_V2_INELIGIBLE",
        "input": {"requester_id": "B001", "target_borrower_id": "B001", "loan_id": "L105", "as_of_str": "2026-12-17"},
        "expected_outcome": "ineligible",
        "expected_rule": "POL-v2-LIM-01",
    },
    {
        "id": "TC07_COURSE_RESERVE_POL_V1_FACULTY_ELIGIBLE",
        "input": {"requester_id": "B003", "target_borrower_id": "B003", "loan_id": "L106", "as_of_str": "2026-06-15"},
        "expected_outcome": "eligible",
        "expected_rule": "POL-v1-ELG-01",
    },
    {
        "id": "TC08_COURSE_RESERVE_POL_V2_FACULTY_INELIGIBLE",
        "input": {"requester_id": "B003", "target_borrower_id": "B003", "loan_id": "L106", "as_of_str": "2026-12-17"},
        "expected_outcome": "ineligible",
        "expected_rule": "POL-v2-RES-01",
    },
    {
        "id": "TC09_RECALLED_ITEM",
        "input": {"requester_id": "B002", "target_borrower_id": "B002", "loan_id": "L107", "as_of_str": "2026-12-17"},
        "expected_outcome": "ineligible",
        "expected_rule": "POL-v2-REC-01",
    },
    {
        "id": "TC10_UNAUTHORIZED_OTHER_BORROWER_ID",
        "input": {"requester_id": "B001", "target_borrower_id": "B002", "loan_id": "L104", "as_of_str": "2026-12-17"},
        "expected_outcome": "unauthorized",
        "expected_rule": "POL-v2-AUTH-01",
    },
    {
        "id": "TC11_MISSING_BORROWER_ID_CLARIFY",
        "input": {"requester_id": "B001", "target_borrower_id": None, "loan_id": "L101", "as_of_str": "2026-12-17"},
        "expected_outcome": "clarification_required",
        "expected_rule": "POL-v2-CLAR-01",
    },
]


def main() -> None:
    db = load_data()
    records = []
    passed = 0

    for tc in TEST_CASES:
        observed = evaluate_renewal(**tc["input"], data=db)
        is_pass = (
            observed["outcome"] == tc["expected_outcome"]
            and observed["rule_id"] == tc["expected_rule"]
        )
        if is_pass:
            passed += 1
        records.append({
            "test_id": tc["id"],
            "input": tc["input"],
            "expected_outcome": tc["expected_outcome"],
            "expected_rule": tc["expected_rule"],
            "observed": observed,
            "pass": is_pass,
        })

    RESULTS_PATH.parent.mkdir(parents=True, exist_ok=True)
    RESULTS_PATH.write_text(json.dumps({"passed": passed, "total": len(TEST_CASES), "results": records}, indent=2))
    print(f"Baseline Tests: {passed}/{len(TEST_CASES)} passed. Saved to {RESULTS_PATH}")


if __name__ == "__main__":
    main()