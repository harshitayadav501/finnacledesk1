# Requirements verification questions: Module 4

## Question 1: Order of rule evaluation
When a claim fails multiple rules (for example, both a duplicate and past the deadline), which rule's refusal do we report?

A. FIN-008 (duplicate) always wins  
B. FIN-003 (deadline) always wins  
C. The first rule that fails in the order FIN-001, FIN-003, FIN-008  
D. **The order specified in the docstring: check in order, but duplicates (FIN-008) take precedence over deadline (FIN-003)** ✓ Recommended — the test `test_a_duplicate_wins_over_the_deadline` confirms this  

[Answer]: D

## Question 2: Vendor normalization for duplicate detection
How do we normalize vendor names when comparing for duplicates?

A. **Strip leading/trailing spaces, collapse internal spaces to single space, convert to uppercase** ✓ Recommended — handles "Cafe  Aroma " vs "CAFE AROMA"  
B. Remove all spaces completely  
C. Only lowercase conversion  
D. Other (please describe)

[Answer]: A

## Question 3: Date comparison for FIN-003 deadline
An expense is 30 days old on the day that is exactly 30 days after the expense date. Does a 30-day-old claim pass?

A. **Yes, 30 days passes, 31 days fails** ✓ Recommended — the docstring and test `test_thirty_days_old_passes` confirm this  
B. No, only 29 days or less passes  
C. Other (please describe)

[Answer]: A

## Question 4: Unknown grade handling
When an employee's grade is empty string or not in the meal_limit dictionary, what happens?

A. **Goes to manager_review with no decided_by, the FIN-001 check shows as failed** ✓ Recommended — "anything not clearly fine goes to manager review"  
B. Use a default limit of ₹1500  
C. Refuse the claim  
D. Other (please describe)

[Answer]: A

## Question 5: Amount exactly at the limit
When the claim amount equals the meal limit exactly, does it pass FIN-001?

A. **Yes, at or under the limit passes** ✓ Recommended — the docstring says "at or under" and test confirms  
B. No, must be strictly under  
C. Other (please describe)

[Answer]: A

## Question 6: Date string parsing
The expense_date arrives as a string "YYYY-MM-DD". How do we convert it to a date object?

A. **Use datetime.date.fromisoformat(expense_date)** ✓ Recommended — handles ISO format directly  
B. Use datetime.strptime with format string  
C. Parse manually by splitting on "-"  
D. Other (please describe)

[Answer]: A

---

## Assumptions

1. The `rules` dict always contains "meal_limit" (a dict) and "max_age_days" (an int).
2. The `claim` dict always contains all required fields (employee_id, grade, vendor, expense_date, amount).
3. Each item in `earlier_claims` always has "vendor" and "expense_date" fields.
4. All amounts are numeric (int or float).
5. The `today` parameter is a datetime.date object, not a string.
6. Vendor names can have varying whitespace but are otherwise exact (no typo tolerance like "Cafe" vs "Caffe").
