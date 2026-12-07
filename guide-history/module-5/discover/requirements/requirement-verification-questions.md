# Requirement Verification Questions: Module 5

## Q1: Token validation strictness — what happens when a token has the right parts but extra dots?

A token is supposed to be `claim_id.decision.expiry.signature`. What should `check_token()` return for a string like `"EXP-0035.approve.1795755245.abc123.extra"`?

**A. Invalid** — the token must have exactly 3 dots (4 parts), no more, no fewer.  
**B. Parse it** — treat the first four parts as the token and ignore anything after the fourth dot.  
**C. Other (please describe)**

**Recommended:** A  
**Why:** The docstring says the signature is 64 hex characters, and the form is claim_id.decision.expiry.signature. Extra parts suggest tampering or a malformed token, so rejecting it is safer.

[Answer]:

---

## Q2: Claim ID validation — how strict should the claim ID pattern check be?

The docstring says claim IDs "look like EXP-0035". Should `check_token()` validate that the claim ID matches a specific pattern?

**A. Strict** — only accept claim IDs matching the pattern `EXP-` followed by 4 digits.  
**B. Flexible** — accept any claim ID, as long as the signature matches.  
**C. Moderate** — check that it starts with `EXP-` and has digits after, but don't enforce a specific length.  
**D. Other (please describe)**

**Recommended:** A  
**Why:** The docstring gives "EXP-0035" as the form, and all test examples follow the 4-digit pattern. Being strict prevents accepting tokens for claim IDs that don't exist in the system.

[Answer]:

---

## Q3: Decision validation — case sensitivity for "approve" and "reject"

Should `check_token()` accept "Approve", "APPROVE", or only lowercase "approve"?

**A. Lowercase only** — "approve" and "reject" exactly, as shown in the docstring.  
**B. Case-insensitive** — accept "Approve", "APPROVE", etc., and normalize them.  
**C. Other (please describe)**

**Recommended:** A  
**Why:** The docstring shows lowercase "approve" and "reject", and the token is machine-generated, so there's no reason to accept variations. Keeping it strict reduces the attack surface.

[Answer]:

---

## Q4: Expiry timestamp validation — maximum reasonable value

The expiry is seconds since 1970 (Unix timestamp). Should we reject timestamps that are unreasonably far in the future?

**A. No upper bound** — as long as the signature matches, accept any expiry timestamp.  
**B. Reasonable bound** — reject expiries more than, say, 10 years in the future.  
**C. Trust the signature** — the signature ensures the token came from us, so no extra check is needed.  
**D. Other (please describe)**

**Recommended:** C  
**Why:** The signature already proves the token came from the desk. If the desk issued a token with a far-future expiry, that's the desk's decision. Adding arbitrary bounds adds complexity without security benefit.

[Answer]:

---

## Q5: Race condition handling — what if two clicks arrive in separate processes?

The "first click wins" logic uses a guarded UPDATE with `WHERE status = 'manager_review'`. SQLite's default isolation level is SERIALIZABLE, but `approvals.py` uses `BEGIN IMMEDIATE`. Is there any additional locking needed in `record_decision()`?

**A. No** — `approvals.py` already handles the transaction with `BEGIN IMMEDIATE`, and the guarded UPDATE's row count tells us if we were first. That's enough.  
**B. Yes** — add a `SELECT ... FOR UPDATE` before the UPDATE to lock the row.  
**C. Other (please describe)**

**Recommended:** A  
**Why:** The guarded UPDATE is atomic. Even if two processes execute it at the same moment, SQLite's locking ensures only one UPDATE succeeds with row count 1. The other gets row count 0. This is the "first click wins" design.

[Answer]:

---

## Q6: Return value from record_decision — what if the claim_id doesn't exist?

If `record_decision()` is called with a claim_id that doesn't exist in the database, the UPDATE will return row count 0 (no rows matched). Should this return False, or should we distinguish "doesn't exist" from "already decided"?

**A. Return False** — from the caller's perspective, both mean "this click didn't record a decision", so False is correct for both.  
**B. Raise an exception** — a missing claim_id suggests a bug, so fail loudly.  
**C. Other (please describe)**

**Recommended:** A  
**Why:** The docstring says "Return True if this click was first." The only way to be first is if the row existed and had status 'manager_review'. If the row doesn't exist, or already has another status, the click isn't first, so False is correct.

[Answer]:

---

## Assumptions

Based on the given files and the module prompt, I'm making these assumptions:

1. **Token format is fixed:** The token is always `claim_id.decision.expiry.signature`, with exactly 3 dots and 4 parts.

2. **Signature is lowercase hex:** The HMAC-SHA256 digest is represented as 64 lowercase hexadecimal characters (0-9, a-f).

3. **Expiry comparison uses >=:** A token is expired when `now >= expiry`, meaning the token expires at the given second, not after it.

4. **UTF-8 encoding for signature:** The payload string is encoded as UTF-8 before computing the HMAC, as shown in the `sign()` docstring.

5. **No logging or exceptions in check_token():** Invalid tokens return `("invalid", "", "")` rather than raising exceptions, so the caller can decide how to handle them.

6. **SQLite cursor returns row count:** `conn.execute(...).rowcount` gives the number of rows affected by the UPDATE, which is how we know if the guarded UPDATE succeeded.

If any of these assumptions are wrong, let me know and I'll adjust the design.
