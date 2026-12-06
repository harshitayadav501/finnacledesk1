# Requirement Verification Questions - Module 3a

## Question 1: Return format for dates
The expense_claims.csv file has dates in YYYY-MM-DD format (e.g., "2026-12-07"). Should the tool return these dates in the same format, or convert them?

**A.** Keep them as YYYY-MM-DD strings (simplest, matches the data file)  
**B.** Convert to ISO 8601 datetime with timezone  
**C.** Convert to epoch timestamp  
**D.** Other (please describe)

**Recommended:** A — the tests check for YYYY-MM-DD, and the description says dates are in YYYY-MM-DD format.

[Answer]: A


## Question 2: Return format for amounts
The amounts in expense_claims.csv are integers (e.g., 650, 900, 4200). Should they be returned as integers or floats?

**A.** Return as integers (matches the CSV, rupees don't need decimals for these values)  
**B.** Return as floats with 2 decimal places (e.g., 650.00)  
**C.** Return as strings to preserve exact formatting  
**D.** Other (please describe)

**Recommended:** A — the data is already integers, and Indian rupee amounts in business contexts are typically whole numbers.

[Answer]: A


## Question 3: Sorting "newest first"
The requirement says "newest first". Which date field should be used for sorting?

**A.** expense_date (when the expense occurred)  
**B.** submitted_on (when the claim was submitted)  
**C.** Either is fine  
**D.** Other (please describe)

**Recommended:** B — "newest" in a claims context typically means most recently submitted, since that's when the system learns about it.

[Answer]: A


## Question 4: Return format structure
How should the tool return multiple claims?

**A.** A JSON array of claim objects  
**B.** A JSON object with a "claims" key containing the array  
**C.** A CSV-formatted string  
**D.** Other (please describe)

**Recommended:** A — the tests expect a list directly, and that matches how `search_handbook` returns results.

[Answer]: A


## Question 5: Handling unknown employees
If the asker_id doesn't exist in employees.csv (e.g., "E999"), should the tool:

**A.** Return an empty list (no claims found)  
**B.** Raise an error saying the employee doesn't exist  
**C.** Return null/None  
**D.** Other (please describe)

**Recommended:** A — the test expects an empty list for E999, and an empty result is clearer than an error when someone simply has no claims.

[Answer]: A


## Question 6: CSV parsing library
The tool needs to read expense_claims.csv. Which approach should it use?

**A.** Python's built-in csv module  
**B.** pandas (not currently a dependency)  
**C.** Read and parse manually  
**D.** Other (please describe)

**Recommended:** A — the csv module is part of Python's standard library, no new dependency needed, and it's simple for this use case.

[Answer]: A


## Assumptions

I'm making these assumptions unless you tell me otherwise:

1. **All CSV fields are returned:** Every field from expense_claims.csv (claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on) goes into each claim object.

2. **The CSV path is relative to the server's working directory:** `data/expense_claims.csv` will be found from where the MCP server runs (the project root, based on `mcp_runtime.py`).

3. **Empty fields are returned as empty strings:** The CSV has empty values for decided_by in pending claims. These become empty strings in the JSON, not null.

4. **UTF-8 encoding:** The CSV files are UTF-8 encoded (standard for modern Python projects).

5. **The CSV structure won't change:** The fields and their order in expense_claims.csv are stable for this module.

6. **Performance isn't critical yet:** With only 6 claims in the dataset, reading and parsing the entire CSV on each call is acceptable. No caching needed for module 3a.

If any of these assumptions are wrong, please let me know in your answers.
