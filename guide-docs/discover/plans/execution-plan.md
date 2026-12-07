# Execution Plan: Module 5

## Files to change

### `links.py`
Fill in the four functions:
1. `sign(payload, key)` — compute HMAC-SHA256 and return as 64 hex characters
2. `make_token(claim_id, decision, expires_at, key)` — join the parts with dots and add the signature
3. `check_token(token, key, now)` — validate form, signature, and expiry; return (outcome, claim_id, decision)
4. `record_decision(conn, claim_id, new_status)` — run the guarded UPDATE and return True if row count is 1

This is the only file that changes in this module.

## Tests to run

1. **Module 5 tests:** `uv run pytest tests/test_module5.py` — the locked tests for the four functions
2. **All tests:** `uv run pytest` — ensure earlier modules still pass
3. **Terminal list:** `uv run approvals.py list` — show waiting claims with Approve and Reject links
4. **Terminal decide:** `uv run approvals.py decide "<approve link>"` — record the decision once; running again prints "already recorded"
5. **Code quality:** `uv run check.py` — passes every line

## What I will not do

- I will not change `approvals.py`, `approval_pages.py`, or `tests/test_module5.py` (they are given and locked).
- I will not add web routes or modify the manager's pages (those are already complete).
- I will not add logging or error messages to the four functions (they return structured outcomes; the caller decides what to show).
- I will not create or manage the secret key in `data/approval.key` (`approvals.py` already does that).
- I will not change how `approvals.py` manages transactions (it uses `BEGIN IMMEDIATE` and handles commit/rollback).

## Implementation notes

The four functions are independent: `sign()` and `make_token()` create tokens; `check_token()` validates them; `record_decision()` updates the database. They share no state and can be implemented in order.

The imports needed are `hmac`, `hashlib`, `re` (for pattern matching), and `sqlite3` (already imported in the file).

The work is one unit: fill in four functions in one file, then test them together.
