# Code Generation Plan: Module 3a - Expense Claims Tool

## Steps to complete

### Step 1: Add the empty Pydantic input model
- [x] Add `GetMyExpenseClaimsInput` class after `SearchHandbookInput`
- [x] It inherits from `BaseModel`
- [x] It has no fields (empty class body with just a docstring)
- [x] Docstring: "The checked input of get_my_expense_claims (no fields)."

**Why:** The Pydantic model enforces at the type level that this tool accepts no input. The AI model cannot specify an employee ID in the arguments.

### Step 2: Import the csv module
- [x] Add `import csv` at the top with the other imports
- [x] Add `from pathlib import Path` if not already imported

**Why:** We need csv to read the expense_claims.csv file, and Path to build the file path relative to the server's working directory.

### Step 3: Write the tool function signature and docstring
- [x] Add `@mcp.tool()` decorator
- [x] Function name: `get_my_expense_claims`
- [x] Parameters: `ctx: Context` only (no other parameters)
- [x] Return type: `str`
- [x] Docstring describes: what the tool returns, that it takes no input, each field's name and format (dates as YYYY-MM-DD, amounts in rupees), and that claims are sorted newest first by expense_date

**Why:** The docstring is what the AI model sees when deciding whether to call this tool. It must be clear and complete.

### Step 4: Read and validate the asker
- [x] Get asker_id with `getattr(ctx.request_context.meta, "asker_id", None)`
- [x] Log the call with `logger.info("get_my_expense_claims called by %s", asker_id)`
- [x] If asker_id is None, raise `ValueError("Asker ID is required to retrieve expense claims")`

**Why:** This enforces guardrail G3. The tool must know who is asking, and that information comes from the system's metadata, never from the model.

### Step 5: Read and parse the CSV file
- [x] Build the path: `csv_path = Path(__file__).parent.parent / "data" / "expense_claims.csv"`
- [x] Open the file with `open(csv_path, "r", encoding="utf-8", newline="")`
- [x] Use `csv.DictReader` to read it
- [x] Store all rows in a list

**Why:** DictReader gives us each row as a dictionary with the CSV headers as keys, which makes it easy to filter and return as JSON.

### Step 6: Filter claims for the asker
- [x] Filter the list to only rows where `row["employee_id"] == asker_id`
- [x] Store the filtered claims in a new list

**Why:** This enforces guardrail G1. An employee sees only their own claims, never anyone else's.

### Step 7: Sort claims newest first by expense_date
- [x] Sort the filtered claims by `expense_date` in descending order
- [x] Use `sorted(claims, key=lambda c: c["expense_date"], reverse=True)`

**Why:** "Newest first" means the most recent expense_date appears first, so "my last claim" refers to the most recent expense.

### Step 8: Convert amounts to integers
- [x] For each claim in the result, convert `claim["amount"]` from string to int
- [x] Handle this in a list comprehension or loop

**Why:** The CSV stores amounts as strings, but the requirement and tests expect integers.

### Step 9: Return the result as JSON
- [x] Use `json.dumps(claims, ensure_ascii=False)` to convert the list to a JSON string
- [x] Return the JSON string

**Why:** MCP tools return strings. The `ensure_ascii=False` preserves any Unicode characters in vendor names.

### Step 10: Run the tests
- [x] Run `uv run pytest tests/test_module3a.py` and verify all tests pass
- [x] Run `uv run tools_check.py --as E017` and verify only EXP-0033 is returned
- [x] Run `uv run tools_check.py --as E012` and verify EXP-0031 and EXP-0027 are returned in that order
- [x] Run `uv run check.py` and verify all checks pass

**Why:** These are the success criteria. All must pass before the module is done.
