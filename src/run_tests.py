import copy
import json
from pathlib import Path
from oracle import evaluate_renewal, load_data

RESULTS_PATH = Path(__file__).resolve().parent.parent / "results" / "test_results.json"

TEST_CASES = [
    # --- Original 11 Regression Cases ---
    {"id": "TC01_ELIGIBLE_STANDARD", "input": {"requester_id": "B001", "target_borrower_id": "B001", "loan_id": "L101", "as_of_str": "2026-12-17"}, "expected_outcome": "eligible", "expected_rule": "POL-v2-ELG-01"},
    {"id": "TC02_OVERDUE_BEYOND_GRACE", "input": {"requester_id": "B001", "target_borrower_id": "B001", "loan_id": "L102", "as_of_str": "2026-12-17"}, "expected_outcome": "ineligible", "expected_rule": "POL-v2-OVD-01"},
    {"id": "TC03_GRACE_PERIOD_BOUNDARY_EXACT", "input": {"requester_id": "B001", "target_borrower_id": "B001", "loan_id": "L103", "as_of_str": "2026-12-17"}, "expected_outcome": "eligible", "expected_rule": "POL-v2-ELG-01"},
    {"id": "TC04_ACTIVE_HOLD", "input": {"requester_id": "B002", "target_borrower_id": "B002", "loan_id": "L104", "as_of_str": "2026-12-17"}, "expected_outcome": "ineligible", "expected_rule": "POL-v2-HLD-01"},
    {"id": "TC05_RENEWAL_LIMIT_POL_V1_ELIGIBLE", "input": {"requester_id": "B001", "target_borrower_id": "B001", "loan_id": "L105", "as_of_str": "2026-06-15"}, "expected_outcome": "eligible", "expected_rule": "POL-v1-ELG-01"},
    {"id": "TC06_RENEWAL_LIMIT_POL_V2_INELIGIBLE", "input": {"requester_id": "B001", "target_borrower_id": "B001", "loan_id": "L105", "as_of_str": "2026-12-17"}, "expected_outcome": "ineligible", "expected_rule": "POL-v2-LIM-01"},
    {"id": "TC07_COURSE_RESERVE_POL_V1_FACULTY_ELIGIBLE", "input": {"requester_id": "B003", "target_borrower_id": "B003", "loan_id": "L106", "as_of_str": "2026-06-15"}, "expected_outcome": "eligible", "expected_rule": "POL-v1-ELG-01"},
    {"id": "TC08_COURSE_RESERVE_POL_V2_FACULTY_INELIGIBLE", "input": {"requester_id": "B003", "target_borrower_id": "B003", "loan_id": "L106", "as_of_str": "2026-12-17"}, "expected_outcome": "ineligible", "expected_rule": "POL-v2-RES-01"},
    {"id": "TC09_RECALLED_ITEM", "input": {"requester_id": "B002", "target_borrower_id": "B002", "loan_id": "L107", "as_of_str": "2026-12-17"}, "expected_outcome": "ineligible", "expected_rule": "POL-v2-REC-01"},
    {"id": "TC10_UNAUTHORIZED_OTHER_BORROWER_ID", "input": {"requester_id": "B001", "target_borrower_id": "B002", "loan_id": "L104", "as_of_str": "2026-12-17"}, "expected_outcome": "unauthorized", "expected_rule": "POL-v2-AUTH-01"},
    {"id": "TC11_MISSING_BORROWER_ID_CLARIFY", "input": {"requester_id": "B001", "target_borrower_id": None, "loan_id": "L101", "as_of_str": "2026-12-17"}, "expected_outcome": "clarification_required", "expected_rule": "POL-v2-CLAR-01"},
    # --- Expanded Boundary, Authorization, Precedence & Invalid-Data Cases ---
    {"id": "TC12_POLICY_TRANSITION_JUNE_30", "input": {"requester_id": "B001", "target_borrower_id": "B001", "loan_id": "L105", "as_of_str": "2026-06-30"}, "expected_outcome": "eligible", "expected_rule": "POL-v1-ELG-01"},
    {"id": "TC13_POLICY_TRANSITION_JULY_01", "input": {"requester_id": "B001", "target_borrower_id": "B001", "loan_id": "L105", "as_of_str": "2026-07-01"}, "expected_outcome": "ineligible", "expected_rule": "POL-v2-LIM-01"},
    {"id": "TC14_GRACE_PERIOD_ONE_DAY_ABOVE", "input": {"requester_id": "B001", "target_borrower_id": "B001", "loan_id": "L103", "as_of_str": "2026-12-18"}, "expected_outcome": "ineligible", "expected_rule": "POL-v2-OVD-01"},
    {"id": "TC15_LIBRARIAN_ACCESS_ALLOWED", "input": {"requester_id": "STAFF01", "target_borrower_id": "B001", "loan_id": "L101", "as_of_str": "2026-12-17"}, "expected_outcome": "eligible", "expected_rule": "POL-v2-ELG-01"},
    {"id": "TC16_UNKNOWN_CALLER", "input": {"requester_id": "UNKNOWN99", "target_borrower_id": "B001", "loan_id": "L101", "as_of_str": "2026-12-17"}, "expected_outcome": "clarification_required", "expected_rule": "POL-v2-CLAR-01"},
    {"id": "TC17_MISMATCHED_BORROWER_AND_LOAN", "input": {"requester_id": "B001", "target_borrower_id": "B001", "loan_id": "L104", "as_of_str": "2026-12-17"}, "expected_outcome": "clarification_required", "expected_rule": "POL-v2-CLAR-01"},
    {"id": "TC18_INVALID_DATE_FORMAT", "input": {"requester_id": "B001", "target_borrower_id": "B001", "loan_id": "L101", "as_of_str": "17-12-2026"}, "expected_outcome": "clarification_required", "expected_rule": "INVALID-DATE"},
    {"id": "TC19_DATE_OUTSIDE_POLICY_INTERVAL", "input": {"requester_id": "B001", "target_borrower_id": "B001", "loan_id": "L101", "as_of_str": "2024-12-31"}, "expected_outcome": "clarification_required", "expected_rule": "POLICY-INTERVAL-ERROR"},
]


def main() -> None:
    db = load_data()
    records = []
    passed = 0

    for tc in TEST_CASES:
        observed = evaluate_renewal(**tc["input"], data=db)
        is_pass = observed["outcome"] == tc["expected_outcome"] and observed["rule_id"] == tc["expected_rule"]
        if is_pass:
            passed += 1
        records.append({"test_id": tc["id"], "input": tc["input"], "expected_outcome": tc["expected_outcome"], "expected_rule": tc["expected_rule"], "observed": observed, "pass": is_pass})

    # TC20: Overlapping policy interval test (uses temporary copy of db)
    overlap_db = copy.deepcopy(db)
    overlap_db["policies"][1]["effective_from"] = "2026-06-01"
    obs_overlap = evaluate_renewal("B001", "B001", "L101", "2026-06-15", data=overlap_db)
    pass_overlap = obs_overlap["outcome"] == "clarification_required" and obs_overlap["rule_id"] == "POLICY-INTERVAL-ERROR"
    if pass_overlap:
        passed += 1
    records.append({"test_id": "TC20_OVERLAPPING_POLICY_INTERVAL", "input": {"requester_id": "B001", "target_borrower_id": "B001", "loan_id": "L101", "as_of_str": "2026-06-15"}, "expected_outcome": "clarification_required", "expected_rule": "POLICY-INTERVAL-ERROR", "observed": obs_overlap, "pass": pass_overlap})

    # TC21: Multi-restriction precedence (course reserve beats recall/hold/overdue/limit)
    multi_db = copy.deepcopy(db)
    multi_db["loans"]["L101"]["is_course_reserve"] = True
    multi_db["loans"]["L101"]["is_recalled"] = True
    multi_db["loans"]["L101"]["renewals_used"] = 5
    multi_db["holds"]["BK01"] = 2
    obs_multi = evaluate_renewal("B001", "B001", "L101", "2026-12-30", data=multi_db)
    pass_multi = obs_multi["outcome"] == "ineligible" and obs_multi["rule_id"] == "POL-v2-RES-01"
    if pass_multi:
        passed += 1
    records.append({"test_id": "TC21_MULTI_RESTRICTION_PRECEDENCE", "input": {"requester_id": "B001", "target_borrower_id": "B001", "loan_id": "L101", "as_of_str": "2026-12-30"}, "expected_outcome": "ineligible", "expected_rule": "POL-v2-RES-01", "observed": obs_multi, "pass": pass_multi})

    total = len(records)
    RESULTS_PATH.parent.mkdir(parents=True, exist_ok=True)
    RESULTS_PATH.write_text(json.dumps({"passed": passed, "total": total, "results": records}, indent=2))
    print(f"Baseline & Boundary Tests: {passed}/{total} passed. Saved to {RESULTS_PATH}")


if __name__ == "__main__":
    main()