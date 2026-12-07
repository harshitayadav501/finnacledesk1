# Requirements: Module 5 — Signed approval links and "first click wins"

## Goal
Implement four functions in `links.py` that create and verify signed Approve/Reject links for manager decisions, ensuring links cannot be forged and that only the first decision is recorded, even if two clicks arrive at the same moment.

## Functional requirements

### FR1: Generate HMAC-SHA256 signatures
`sign(payload, key)` computes the HMAC-SHA256 of the payload string (encoded as UTF-8) using the given key, and returns it as 64 lowercase hexadecimal characters. This signature proves the token came from the desk and hasn't been altered.

### FR2: Create tokens with signatures
`make_token(claim_id, decision, expires_at, key)` builds a token in the form `claim_id.decision.expires_at.signature`, where the signature is `sign()` of the first three parts joined by dots. The token encodes both the manager's intended decision and when the link expires.

### FR3: Validate token form and signature
`check_token(token, key, now)` returns `(outcome, claim_id, decision)`. It checks that the token has exactly 3 dots (4 parts), that the claim_id matches `EXP-` followed by 4 digits, that the decision is exactly "approve" or "reject" (lowercase), that the expiry is 1 to 12 digits, and that the signature is 64 lowercase hex characters. It then recomputes the signature and compares it with `hmac.compare_digest()`. If anything is wrong, outcome is "invalid" and claim_id and decision are empty strings.

### FR4: Check expiry
If the token's form and signature are valid, `check_token()` compares `now` with the expiry. If `now >= expiry`, outcome is "expired". Otherwise outcome is "ok". Even expired tokens return the claim_id and decision, so the caller can show a useful message.

### FR5: Record the first decision only
`record_decision(conn, claim_id, new_status)` runs one UPDATE statement: `SET status = new_status, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`. The UPDATE's row count is 1 if a row was changed (this click was first) or 0 if no row matched (the claim was already decided, or doesn't exist). The function returns True if row count is 1, False otherwise. It does not commit; `approvals.py` manages the transaction.

## Guardrails

### GR1: Constant-time signature comparison
Signatures are compared with `hmac.compare_digest()`, never with `==`. The `==` operator stops at the first differing byte, so the time taken reveals how much of a forged signature was correct. `compare_digest()` always takes the same time, preventing timing attacks where an attacker tries millions of signatures and measures response times to guess the correct one byte by byte.

### GR2: Atomic "first click wins"
The guarded UPDATE with `WHERE status = 'manager_review'` is atomic: SQLite's locking ensures that if two processes execute the UPDATE at the same moment, only one sees row count 1; the other sees 0. No separate read-then-write, because two clicks could both pass the read and both write. The WHERE clause is the lock.

### GR3: No commit in record_decision()
`record_decision()` leaves the transaction open. `approvals.py` runs it inside `BEGIN IMMEDIATE ... COMMIT`, and updates its own `approval_requests` table in the same transaction. If anything fails, the whole transaction rolls back, so the claims table and the requests table stay consistent.

### GR4: Strict validation prevents confused deputy attacks
By validating the claim ID pattern, decision case, and signature length, `check_token()` refuses tokens that might be accepted by one part of the system but mean something different to another part. For example, a token with an extra dot or uppercase decision could bypass a check somewhere else. Strict validation means the token's meaning is unambiguous.

## How each requirement will be tested

- **FR1 (signature):** `test_the_signature_is_hmac_sha256_in_hex` checks that `sign()` produces the expected 64-character hex digest, that different payloads and keys give different signatures, and that all characters are hex digits.
- **FR2 (make_token):** `test_a_good_link_works` checks that the token starts with the claim ID and decision, has 3 dots, and passes `check_token()`.
- **FR3 (validation):** `test_a_changed_letter_is_refused`, `test_a_link_signed_with_another_key_is_refused`, and `test_a_badly_formed_token_is_refused` check that any change to the token, a wrong key, or a malformed token returns "invalid".
- **FR4 (expiry):** `test_an_expired_link_is_refused` checks that a token with `now >= expiry` returns "expired", and that the claim_id and decision are still returned.
- **FR5 (first click wins):** `test_the_first_click_records_the_decision` checks that the first call returns True and updates the row. `test_a_second_click_changes_nothing` checks that the second call returns False and the status stays as the first decision. `test_a_claim_that_is_not_waiting_is_never_changed` checks that a claim with another status is not changed.
- **All requirements together:** `uv run pytest tests/test_module5.py` passes all tests, `uv run pytest` passes every earlier test, `uv run approvals.py list` shows waiting claims with links, `uv run approvals.py decide "<link>"` records the decision once, and `uv run check.py` passes every line.
