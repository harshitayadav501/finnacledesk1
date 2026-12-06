# Requirements: Module 3a - Expense Claims Tool

## Goal

Add a tool `get_my_expense_claims` to the MCP server that returns an employee's own expense claims. The tool must enforce a critical security rule: an employee sees only their own claims, never anyone else's. The tool learns who is asking from the system's metadata, not from the AI model, so the model has no way to request another employee's data.

## Functional Requirements

### FR1: Return only the asker's claims
The tool returns all expense claims where `employee_id` matches the asker's ID from `ctx.request_context.meta.asker_id`. Claims are sorted newest first by `expense_date`. Each claim includes all fields from the CSV: claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, and submitted_on.

**How tested:** Call the tool as E017 and verify it returns only EXP-0033. Call as E012 and verify it returns EXP-0031 and EXP-0027 in that order.

### FR2: The tool accepts no input
The tool has zero parameters. A Pydantic model with no fields validates this. The AI model cannot specify an employee ID or any other filter.

**How tested:** Inspect the tool's input schema via MCP and confirm it has no properties.

### FR3: Read the asker from metadata
The tool reads the asker with `getattr(ctx.request_context.meta, "asker_id", None)`. If `asker_id` is missing (None), the tool raises an error stating the asker is missing.

**How tested:** Call the tool without setting `_meta.asker_id` and verify it returns an error mentioning "asker".

### FR4: Return data in the specified format
Dates are returned as YYYY-MM-DD strings. Amounts are integers (rupees). The result is a JSON array of claim objects. An unknown employee (e.g., E999) or an employee with no claims gets an empty array `[]`.

**How tested:** Call the tool as E017 and verify `expense_date` is "2026-12-07" (string) and `amount` is 4200 (integer). Call as E999 and verify the result is `[]`.

### FR5: Follow the existing tool pattern
The tool is declared with `@mcp.tool()` in `finnacle_mcp_server/server.py`, following the same structure as `search_handbook`: a docstring describing what it returns, logging to stderr with the asker ID, and returning JSON as a string.

**How tested:** Run `uv run pytest tests/test_module3a.py` and confirm all tests pass. Run `uv run check.py` to verify code style.

## Guardrails

### G1: No cross-employee data leakage
The tool uses the asker from metadata, never from model input. An employee ID in the AI model's arguments would let it request anyone's claims. The empty Pydantic input model enforces this at the type level.

**How enforced in code:** The input Pydantic model has no fields. The tool reads `asker_id` with `getattr(ctx.request_context.meta, "asker_id", None)`. The CSV is filtered to `employee_id == asker_id` before returning.

### G2: No output to stdout
The MCP server communicates over stdout using JSON-RPC. A single `print()` to stdout breaks the protocol. All logging goes to stderr using Python's `logging` module.

**How enforced in code:** Use `logger.info()` for logging, never `print()`. The logger is already configured to write to stderr in the server module.

### G3: Calls without an asker are rejected
If `asker_id` is None (the metadata wasn't set), the tool raises a clear error. This prevents accidental calls that would return no data or the wrong data.

**How enforced in code:** Check `if asker_id is None: raise ValueError("Asker ID is required")` at the start of the tool function.

## What will not be built in this module

- No caching of CSV data (the dataset is tiny, 6 claims).
- No filtering by status, date range, or category (the tool returns all of the asker's claims).
- No aggregation or summary statistics.
- No integration with the chat page's agent (that's module 3b).
- No validation that the asker exists in employees.csv (an unknown employee simply gets an empty list).
