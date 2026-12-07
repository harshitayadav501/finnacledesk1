# Code Generation Plan: Module 5

## Steps

### Step 1: Import the required modules
- [x] Add `import hmac` at the top of `links.py`
- [x] Add `import hashlib` at the top of `links.py`
- [x] Add `import re` at the top of `links.py` for pattern matching the token parts

### Step 2: Implement sign()
- [x] Encode the payload string as UTF-8
- [x] Compute HMAC-SHA256 using `hmac.new(key, payload_bytes, hashlib.sha256)`
- [x] Return the digest as a hexadecimal string using `.hexdigest()`
- [x] Verify the result is 64 lowercase hex characters

### Step 3: Implement make_token()
- [x] Join claim_id, decision, and expires_at with dots: `f"{claim_id}.{decision}.{expires_at}"`
- [x] Call `sign()` with this payload and the key
- [x] Append the signature: `f"{payload}.{signature}"`
- [x] Return the complete token

### Step 4: Implement check_token() — validate form
- [x] Split the token by dots; check that there are exactly 4 parts
- [x] Extract claim_id, decision, expiry_str, signature from the parts
- [x] Check claim_id matches pattern `EXP-\d{4}` using `re.fullmatch()`
- [x] Check decision is exactly "approve" or "reject"
- [x] Check expiry_str is 1-12 digits using `re.fullmatch(r'\d{1,12}', expiry_str)`
- [x] Check signature is exactly 64 lowercase hex characters using `re.fullmatch(r'[0-9a-f]{64}', signature)`
- [x] If any check fails, return `("invalid", "", "")`

### Step 5: Implement check_token() — validate signature
- [x] Reconstruct the payload: `f"{claim_id}.{decision}.{expiry_str}"`
- [x] Compute the expected signature by calling `sign(payload, key)`
- [x] Compare using `hmac.compare_digest(signature, expected_signature)`
- [x] If the comparison fails, return `("invalid", "", "")`

### Step 6: Implement check_token() — check expiry
- [x] Convert expiry_str to an integer: `expiry = int(expiry_str)`
- [x] Compare `now >= expiry`
- [x] If expired, return `("expired", claim_id, decision)`
- [x] Otherwise return `("ok", claim_id, decision)`

### Step 7: Implement record_decision()
- [x] Execute the guarded UPDATE: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`
- [x] Pass parameters `(new_status, claim_id)` to the execute call
- [x] Get the row count from the cursor: `cursor.rowcount`
- [x] Return `True` if row count is 1, `False` otherwise
- [x] Do not call `conn.commit()`

### Step 8: Run the module tests
- [x] Run `uv run pytest tests/test_module5.py -v` and verify all tests pass
- [x] Check the summary line shows "passed"

### Step 9: Run all tests
- [x] Run `uv run pytest` and verify every test from earlier modules still passes
- [x] Check the summary line shows the total passed count

### Step 10: Test from the terminal
- [x] Run `uv run approvals.py list` to show waiting claims with links
- [x] Copy one Approve link from the output
- [x] Run `uv run approvals.py decide "<approve link>"` and verify it prints "Decision recorded: approved"
- [x] Run the same command again and verify it prints "Decision already recorded"

### Step 11: Run code quality checks
- [x] Run `uv run check.py` and verify every line passes

## Notes

The steps are ordered by dependency: `sign()` is used by both `make_token()` and `check_token()`, so it comes first. `check_token()` has three phases (form, signature, expiry) that must run in that order. `record_decision()` is independent and comes last.

Each function is small and focused: `sign()` is 3 lines, `make_token()` is 2 lines, `check_token()` is about 15 lines, and `record_decision()` is 3 lines.
