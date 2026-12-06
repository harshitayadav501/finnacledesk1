# Execution Plan: Module 3a - Expense Claims Tool

## Files to change

### 1. `finnacle_mcp_server/server.py`
**What:** Add the `get_my_expense_claims` tool after the existing `search_handbook` tool.

**Changes:**
- Add an empty Pydantic model `GetMyExpenseClaimsInput` with no fields (following the pattern of `SearchHandbookInput`)
- Add the tool function decorated with `@mcp.tool()`
- Write a detailed docstring describing what the tool returns, the format of each field, and that it takes no input
- Read the asker with `getattr(ctx.request_context.meta, "asker_id", None)`
- Raise a ValueError if asker_id is None
- Read and parse `data/expense_claims.csv` using Python's csv module
- Filter claims where `employee_id` matches the asker_id
- Sort the filtered claims by `expense_date` in descending order (newest first)
- Return the claims as a JSON string

**Why this file:** This is where all MCP tools are defined. The existing `search_handbook` tool shows the pattern to follow.

## Tests to run

### 1. `uv run pytest tests/test_module3a.py`
Runs all seven locked tests: tool exists, returns only own claims, sorts newest first, has correct fields, takes no inputs, rejects calls without asker, and handles unknown employees.

### 2. `uv run tools_check.py --as E017`
Manual check that E017 sees only EXP-0033.

### 3. `uv run tools_check.py --as E012`
Manual check that E012 sees only their two claims (EXP-0031, EXP-0027) in that order.

### 4. `uv run check.py`
Runs the project's linting and style checks.

## What will not be done

- No changes to `mcp_runtime.py`, `handler.py`, or any other files
- No changes to `tests/test_module3a.py` (it's locked)
- No caching of CSV data
- No validation that the employee exists in `employees.csv`
- No new dependencies (using only Python's built-in csv module)
- No integration with the chat page (that's module 3b)

## Order of work

1. Write the empty Pydantic input model
2. Write the tool function with its docstring
3. Implement the asker check and error handling
4. Implement CSV reading and parsing
5. Implement filtering and sorting
6. Test with pytest
7. Test with tools_check.py for both E017 and E012
8. Run check.py
