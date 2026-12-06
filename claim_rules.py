"""Module 4: the claim decision, in plain Python. No AI call, no files, no database.

claim_decision.py (given) gathers everything this function needs and calls it.
"""

from datetime import date


def _normalize_vendor(vendor: str) -> str:
    """Normalize vendor name: strip spaces, collapse internal spaces, uppercase."""
    return " ".join(vendor.split()).upper()


def decide_claim(claim: dict, rules: dict, earlier_claims: list[dict], today: date) -> dict:
    """Decide one confirmed claim with three rules.

    claim: employee_id, grade (a text such as "3", or "" if unknown), vendor,
           expense_date (YYYY-MM-DD), amount (rupees, a number).
    rules: {"meal_limit": {"1": 1500.0, "2": 2000.0, "3": 2500.0}, "max_age_days": 30}
    earlier_claims: this employee's claims already on file, each with vendor and expense_date.
    today: the course's business date.

    The three rules, in this order:
    - FIN-001 meal limit: amount at or under the limit for the employee's grade passes.
    - FIN-003 deadline: an expense at most max_age_days old passes (30 days passes, 31 fails).
    - FIN-008 duplicate: refused if an earlier claim has the same vendor and date. Vendors match
      ignoring capitals and extra spaces ("Cafe  Aroma" is "CAFE AROMA"). Build a set of
      (vendor, date) pairs from earlier_claims, so each check is one lookup.

    Return {"decision": ..., "decided_by": ..., "checks": [...]}:
    - "refused" with decided_by "FIN-008" if a duplicate, else "FIN-003" if past the deadline;
    - "approved" with decided_by "AUTO-001" only if all three rules pass;
    - otherwise "manager_review" with decided_by "" (for example over the meal limit, or no
      limit known for the grade): anything not clearly fine goes to a person, never to approval.
    Each check is {"rule_id": ..., "name": ..., "checked": "<what was compared>", "passed": True/False}.
    """
    # Build duplicate detection set: (normalized_vendor, date) pairs
    duplicate_set = set()
    for earlier in earlier_claims:
        norm_vendor = _normalize_vendor(earlier["vendor"])
        earlier_date = date.fromisoformat(earlier["expense_date"])
        duplicate_set.add((norm_vendor, earlier_date))
    
    # FIN-001: Check meal limit by grade
    grade = claim["grade"]
    amount = float(claim["amount"])
    meal_limits = rules["meal_limit"]
    
    if grade in meal_limits:
        limit = meal_limits[grade]
        fin001_passed = amount <= limit
        fin001_checked = f"₹{amount:,.2f} against grade {grade} limit of ₹{limit:,.2f}"
    else:
        fin001_passed = False
        fin001_checked = f"grade '{grade}' has no known meal limit"
    
    fin001_check = {
        "rule_id": "FIN-001",
        "name": "Meal limit for grade",
        "checked": fin001_checked,
        "passed": fin001_passed
    }
    
    # FIN-003: Check deadline (30 days)
    expense_date = date.fromisoformat(claim["expense_date"])
    age_days = (today - expense_date).days
    max_age = rules["max_age_days"]
    fin003_passed = age_days <= max_age
    fin003_checked = f"{age_days} days old (expense date {expense_date}) against limit of {max_age} days"
    
    fin003_check = {
        "rule_id": "FIN-003",
        "name": "Claim deadline",
        "checked": fin003_checked,
        "passed": fin003_passed
    }
    
    # FIN-008: Check for duplicate
    claim_vendor_norm = _normalize_vendor(claim["vendor"])
    claim_date = date.fromisoformat(claim["expense_date"])
    is_duplicate = (claim_vendor_norm, claim_date) in duplicate_set
    fin008_passed = not is_duplicate
    fin008_checked = f"vendor '{claim['vendor']}' on {claim['expense_date']}"
    
    fin008_check = {
        "rule_id": "FIN-008",
        "name": "No duplicate claim",
        "checked": fin008_checked,
        "passed": fin008_passed
    }
    
    checks = [fin001_check, fin003_check, fin008_check]
    
    # Decide outcome: duplicates take precedence over deadline
    if not fin008_passed:
        decision = "refused"
        decided_by = "FIN-008"
    elif not fin003_passed:
        decision = "refused"
        decided_by = "FIN-003"
    elif fin001_passed and fin003_passed and fin008_passed:
        decision = "approved"
        decided_by = "AUTO-001"
    else:
        decision = "manager_review"
        decided_by = ""
    
    return {
        "decision": decision,
        "decided_by": decided_by,
        "checks": checks
    }
