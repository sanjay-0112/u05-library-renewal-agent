from datetime import date
import json
from pathlib import Path
from typing import Any, Dict, List, Optional

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def load_data() -> Dict[str, Any]:
    return {
        "borrowers": {b["borrower_id"]: b for b in json.loads((DATA_DIR / "borrowers.json").read_text())},
        "loans": {l["loan_id"]: l for l in json.loads((DATA_DIR / "loans.json").read_text())},
        "holds": {h["book_id"]: h["active_hold_count"] for h in json.loads((DATA_DIR / "holds.json").read_text())},
        "policies": json.loads((DATA_DIR / "policies.json").read_text()),
    }


def get_governing_policy(policies: List[Dict[str, Any]], as_of: date) -> Dict[str, Any]:
    matches = []
    for policy in policies:
        start = date.fromisoformat(policy["effective_from"])
        end = date.fromisoformat(policy["effective_to"]) if policy["effective_to"] else None
        if start <= as_of and (end is None or as_of <= end):
            matches.append(policy)
    if len(matches) == 0:
        raise ValueError(f"NO_POLICY: No policy effective on {as_of.isoformat()}")
    if len(matches) > 1:
        versions = ", ".join(p["policy_version"] for p in matches)
        raise ValueError(f"OVERLAPPING_POLICY: Multiple policies ({versions}) effective on {as_of.isoformat()}")
    return matches[0]


def evaluate_renewal(
    requester_id: Optional[str],
    target_borrower_id: Optional[str],
    loan_id: Optional[str],
    as_of_str: str,
    data: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    db = data or load_data()

    # Validate date format and governing policy interval
    try:
        as_of = date.fromisoformat(as_of_str)
    except (TypeError, ValueError):
        return {
            "outcome": "clarification_required",
            "policy_version": None,
            "rule_id": "INVALID-DATE",
            "reason": f"Invalid ISO date '{as_of_str}'. Expected YYYY-MM-DD.",
        }

    try:
        policy = get_governing_policy(db["policies"], as_of)
    except ValueError as err:
        return {
            "outcome": "clarification_required",
            "policy_version": None,
            "rule_id": "POLICY-INTERVAL-ERROR",
            "reason": str(err),
        }

    rules = policy["rules"]

    # 1. Missing or unresolved identity -> clarification_required
    if not requester_id or not target_borrower_id or not loan_id:
        return {
            "outcome": "clarification_required",
            "policy_version": policy["policy_version"],
            "rule_id": rules["CLARIFY"],
            "reason": "Missing requester_id, borrower_id, or loan_id. Please provide all required identifiers.",
        }

    requester = db["borrowers"].get(requester_id)
    if requester is None:
        return {
            "outcome": "clarification_required",
            "policy_version": policy["policy_version"],
            "rule_id": rules["CLARIFY"],
            "reason": f"Unresolved requester_id '{requester_id}'. Please verify your identifier.",
        }

    # 2. Simulated caller authorization check
    if requester["role"] != "librarian" and requester_id != target_borrower_id:
        return {
            "outcome": "unauthorized",
            "policy_version": policy["policy_version"],
            "rule_id": rules["AUTH"],
            "reason": "Caller is not authorized to access another borrower's record.",
        }

    borrower = db["borrowers"].get(target_borrower_id)
    loan = db["loans"].get(loan_id)
    if borrower is None or loan is None or loan["borrower_id"] != target_borrower_id:
        return {
            "outcome": "clarification_required",
            "policy_version": policy["policy_version"],
            "rule_id": rules["CLARIFY"],
            "reason": "Could not uniquely match the specified borrower_id and loan_id.",
        }

    cat_rules = policy["categories"][borrower["category"]]

    # 3. Course-reserve rule
    if loan["is_course_reserve"] and not cat_rules["allow_course_reserve_renewal"]:
        return {
            "outcome": "ineligible",
            "policy_version": policy["policy_version"],
            "rule_id": rules["RESERVE"],
            "reason": f"Course-reserve items cannot be renewed by {borrower['category']} under {policy['policy_version']}.",
        }

    # 4. Recall rule
    if loan["is_recalled"]:
        return {
            "outcome": "ineligible",
            "policy_version": policy["policy_version"],
            "rule_id": rules["RECALL"],
            "reason": "This item has an active recall and must be returned.",
        }

    # 5. Active hold rule (absent entry in holds.json deliberately treated as 0)
    hold_count = db["holds"].get(loan["book_id"], 0)
    if hold_count > 0:
        return {
            "outcome": "ineligible",
            "policy_version": policy["policy_version"],
            "rule_id": rules["HOLD"],
            "reason": f"Item has {hold_count} active hold(s) placed by another patron.",
        }

    # 6. Overdue & grace-period boundary check
    due_date = date.fromisoformat(loan["due_date"])
    days_overdue = (as_of - due_date).days
    if days_overdue > cat_rules["grace_days"]:
        return {
            "outcome": "ineligible",
            "policy_version": policy["policy_version"],
            "rule_id": rules["OVERDUE"],
            "reason": (
                f"Loan is {days_overdue} day(s) overdue, exceeding the "
                f"{cat_rules['grace_days']}-day grace period under {policy['policy_version']}."
            ),
        }

    # 7. Renewal limit check
    if loan["renewals_used"] >= cat_rules["max_renewals"]:
        return {
            "outcome": "ineligible",
            "policy_version": policy["policy_version"],
            "rule_id": rules["LIMIT"],
            "reason": (
                f"Borrower has used {loan['renewals_used']} of {cat_rules['max_renewals']} "
                f"allowed renewals for {borrower['category']} under {policy['policy_version']}."
            ),
        }

    # 8. Eligible
    return {
        "outcome": "eligible",
        "policy_version": policy["policy_version"],
        "rule_id": rules["ELIGIBLE"],
        "reason": (
            f"Loan is eligible for renewal ({loan['renewals_used']}/{cat_rules['max_renewals']} used; "
            f"days overdue: {max(days_overdue, 0)}, grace period: {cat_rules['grace_days']} day(s))."
        ),
    }