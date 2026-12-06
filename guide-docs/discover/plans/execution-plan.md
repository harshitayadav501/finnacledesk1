# Execution plan: Module 4

## File to change
- `claim_rules.py`: Replace the `NotImplementedError` in `decide_claim()` with the implementation

## What I will build

### 1. Helper function: normalize_vendor
Create a small function that takes a vendor name and returns it normalized: stripped, internal spaces collapsed to single space, converted to uppercase. This keeps the normalization logic in one place and makes the duplicate check easier to read.

### 2. Build the duplicate detection set
Before checking any rules, create a set of (normalized_vendor, expense_date) tuples from `earlier_claims`. Parse each expense_date string to a date object as we build the set. This makes each duplicate lookup O(1) instead of O(n).

### 3. Apply FIN-001: meal limit by grade
Look up the employee's grade in `rules["meal_limit"]`. If the grade is not in the dict, the check fails (passed=False). If it is, compare the claim amount to the limit: passed is True when amount <= limit. Record what was checked in plain language.

### 4. Apply FIN-003: deadline (30 days)
Parse the claim's expense_date to a date object. Calculate the age in days as `(today - expense_date).days`. The check passes when age <= `rules["max_age_days"]` (which is 30). Record the age and the limit in the check.

### 5. Apply FIN-008: duplicate detection
Normalize the claim's vendor and parse its expense_date. Check if the (normalized_vendor, parsed_date) tuple is in the set we built. The check passes when it's not found (not a duplicate). Record the vendor and date that were checked.

### 6. Decide the outcome
- If FIN-008 failed (duplicate found), return decision="refused", decided_by="FIN-008"
- Else if FIN-003 failed (past deadline), return decision="refused", decided_by="FIN-003"
- Else if all three checks passed, return decision="approved", decided_by="AUTO-001"
- Otherwise (FIN-001 failed or anything unclear), return decision="manager_review", decided_by=""

Return the dict with decision, decided_by, and the list of three checks.

## Tests I will run
1. `uv run pytest tests/test_module4.py` — the locked tests for this module
2. `uv run pytest` — all tests including earlier modules
3. `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012` — end-to-end with RC-14
4. `uv run check.py` — the desk's code quality checks

## What I will not do
- Change any other file (the given files are locked)
- Add error handling for missing dict keys (we assume the inputs are well-formed)
- Add logging or print statements (the function is pure)
- Build extra features such as fuzzy vendor matching or amount rounding
