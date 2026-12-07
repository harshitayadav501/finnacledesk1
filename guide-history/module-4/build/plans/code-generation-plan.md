# Code generation plan: Module 4

## Steps

- [x] Write the `_normalize_vendor()` helper function that strips, collapses spaces, and uppercases
- [x] Write the duplicate set builder: iterate `earlier_claims`, normalize vendor, parse date, add tuple to set
- [x] Write FIN-001 check: lookup grade in `rules["meal_limit"]`, compare amount, build check dict
- [x] Write FIN-003 check: parse expense_date, calculate age in days, compare to `rules["max_age_days"]`, build check dict
- [x] Write FIN-008 check: normalize claim vendor, parse claim date, check if tuple in duplicate set, build check dict
- [x] Write decision logic: if FIN-008 failed return refused/FIN-008, elif FIN-003 failed return refused/FIN-003, elif all passed return approved/AUTO-001, else return manager_review/""
- [x] Return the complete dict with decision, decided_by, and checks list
- [x] Run `uv run pytest tests/test_module4.py` and verify all tests pass
- [x] Run `uv run pytest` and verify all tests including earlier modules pass
- [x] Run `uv run check.py` and verify all checks pass
- [x] Test end-to-end: `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012` and verify "Approved automatically (AUTO-001)"
