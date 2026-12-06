# Requirements: Module 4 — decide_claim()

## Goal
Implement `decide_claim()` in `claim_rules.py` to decide whether a confirmed expense claim is approved, refused, or sent to manager review, using three financial rules in plain Python with no AI calls, file access, or database queries.

## Functional requirements

### FR1: Apply FIN-001 meal limit by grade
Check the claim amount against the meal limit for the employee's grade. An amount at or under the limit passes. If the grade has no known limit, the check fails and the claim goes to manager review.

### FR2: Apply FIN-003 deadline (30-day rule)
Check the claim's expense date against today. An expense that is at most 30 days old passes. An expense that is 31 days old or older fails and the claim is refused with decided_by "FIN-003".

### FR3: Apply FIN-008 duplicate detection
Check the claim's vendor and expense date against all earlier claims from the same employee. Vendors match when normalized (strip spaces, collapse internal spaces, uppercase). If a match is found, refuse the claim with decided_by "FIN-008". Duplicates take precedence over deadline refusals.

### FR4: Return decision and checks
Return a dict with "decision" (approved, refused, or manager_review), "decided_by" (the rule ID or empty string), and "checks" (a list of dicts, one per rule, each with rule_id, name, checked description, and passed boolean).

### FR5: Approve only when all rules pass
A claim is "approved" with decided_by "AUTO-001" only when FIN-001, FIN-003, and FIN-008 all pass. Anything uncertain goes to "manager_review" with no decided_by.

## Guardrails

### GR1: Pure function
`decide_claim()` makes no AI calls, reads no files, queries no database, and reads no clock. Everything it needs arrives as function arguments. This makes the decision verifiable, testable, and impossible to manipulate through receipt text.

### GR2: Efficient duplicate detection
Build a set of normalized (vendor, date) pairs once from earlier_claims before checking. Each duplicate check is then one set lookup, not a loop, so performance stays constant regardless of how many claims the employee has filed.

### GR3: Type-safe date comparison
Parse expense_date as `datetime.date.fromisoformat(expense_date)` and compare dates as date objects, never as strings. This prevents bugs where "2026-11-9" would sort incorrectly against "2026-11-10".

### GR4: Conservative approval
When a grade has no known limit, or when anything else is unclear, return "manager_review", never "approved". Only claims that clearly pass all three rules reach automatic approval.

## How each requirement will be tested

- **FR1 (meal limit):** `test_exactly_at_the_meal_limit_passes`, `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval`, `test_the_limit_depends_on_the_grade`, `test_no_known_limit_for_the_grade_goes_to_the_manager`
- **FR2 (deadline):** `test_thirty_days_old_passes`, `test_thirty_one_days_old_is_refused_by_fin_003`
- **FR3 (duplicates):** `test_a_duplicate_is_refused_by_fin_008`, `test_same_vendor_on_another_day_is_not_a_duplicate`, `test_a_duplicate_wins_over_the_deadline`
- **FR4 (checks):** `test_each_check_says_what_was_compared`
- **FR5 (approval only when all pass):** `test_a_claim_that_passes_all_three_rules_is_approved`
- **All requirements together:** `uv run pytest tests/test_module4.py` passes all tests, `uv run pytest` passes every earlier test, the end-to-end test with RC-14 gives "Approved automatically (AUTO-001)", and `uv run check.py` passes every line.
