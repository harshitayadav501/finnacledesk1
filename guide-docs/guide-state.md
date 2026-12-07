# G.U.I.D.E. State: Module 5

**Current stage:** Module 5 complete

## Stages completed
1. Requirements (Discover) — approved 2026-12-07T10:28:13Z
2. Execution plan (Discover) — approved 2026-12-07T10:31:17Z
3. Code generation plan (Build) — approved 2026-12-07T10:32:50Z
4. Code and test run (Build) — approved 2026-12-07T10:43:32Z
5. Finish (Deploy) — completed 2026-12-07T10:44:38Z

## Module 5 summary

**What was built:** Four functions in `links.py` for signed approval links and "first click wins" decision recording.

**Files changed:** `links.py` only (plus guide documentation)

**Tests:** 9 module tests pass, 59 total tests pass, terminal commands work, check.py passes all lines.

**Key implementation details:**
- `sign()`: HMAC-SHA256 signature as 64 hex characters
- `make_token()`: Creates tokens with format `claim_id.decision.expiry.signature`
- `check_token()`: Validates form, signature (using `hmac.compare_digest()`), and expiry
- `record_decision()`: Guarded UPDATE with `WHERE status = 'manager_review'` for atomic "first click wins"

## Stages remaining
1. Requirements (Discover)
2. Execution plan (Discover)
3. Code generation plan (Build)
4. Code and test run (Build)
5. Finish (Deploy)
