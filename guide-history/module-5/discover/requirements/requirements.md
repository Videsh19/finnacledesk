# Requirements: Module 5

## Goal
Fill in four security functions in `links.py` that enable signed approval links and ensure only the first manager decision is recorded, even when multiple clicks arrive at the same moment.

## Functional Requirements

### FR1: HMAC-SHA256 signature generation
`sign(payload, key)` returns the HMAC-SHA256 hash of the payload (UTF-8 encoded) using the given key, formatted as 64 lowercase hexadecimal characters.

**Test:** `test_the_signature_is_hmac_sha256_in_hex` verifies the signature matches the expected hex string, differs for different payloads and keys, and contains only hex characters.

### FR2: Token assembly
`make_token(claim_id, decision, expires_at, key)` assembles a token in the format `claim_id.decision.expires_at.signature`, where the signature is the result of `sign()` over the first three parts joined by dots.

**Test:** `test_a_good_link_works` verifies the token starts with "EXP-0035.approve." and has exactly 3 dots, and that `check_token()` accepts it.

### FR3: Token validation
`check_token(token, key, now)` validates the token and returns a tuple `(outcome, claim_id, decision)`:
- Returns `("ok", claim_id, decision)` when the token has valid form, correct signature, and is not expired
- Returns `("invalid", "", "")` when the token has wrong form (claim ID not matching EXP-\d+, decision not "approve" or "reject", expiry not 1-12 digits, signature not 64 hex characters) or the signature doesn't match
- Returns `("expired", claim_id, decision)` when the token is valid but now >= expires_at

**Tests:** 
- `test_a_changed_letter_is_refused` verifies changing any part invalidates the token
- `test_a_link_signed_with_another_key_is_refused` verifies wrong-key signatures are rejected
- `test_a_badly_formed_token_is_refused` verifies malformed tokens return invalid
- `test_an_expired_link_is_refused` verifies expiry boundary (now >= expires_at means expired)

### FR4: First-click-wins decision recording
`record_decision(conn, claim_id, new_status)` updates the claim's status to new_status and sets decided_by to "manager" only if the claim's status is currently "manager_review". Returns True if the update affected one row (this click was first), False if zero rows (someone already decided).

**Tests:**
- `test_the_first_click_records_the_decision` verifies the first click updates the status and decided_by
- `test_a_second_click_changes_nothing` verifies a second click (even with a different decision) returns False and leaves the status unchanged
- `test_a_claim_that_is_not_waiting_is_never_changed` verifies claims not in manager_review status are never updated

## Guardrails

### GR1: Timing-attack defense
Signature comparison uses `hmac.compare_digest()` instead of `==` to ensure constant-time comparison. This prevents attackers from measuring comparison time to deduce how many signature bytes matched.

**Enforcement:** The code generation plan will specify `hmac.compare_digest()` for signature comparison, and code review will verify this before tests run.

### GR2: Race condition prevention
The decision recording uses one atomic UPDATE with `WHERE claim_id = ? AND status = 'manager_review'`. No separate read-then-write pattern is used, because two simultaneous reads could both see "manager_review" and both proceed to write.

**Enforcement:** The code generation plan specifies the guarded UPDATE with status in the WHERE clause, and `test_a_second_click_changes_nothing` verifies the behavior.

### GR3: Transaction boundary
`record_decision()` does not commit the transaction; the caller (approvals.py) manages the transaction including potential rollback on error.

**Enforcement:** The code will call no commit methods, and approvals.py's transaction management is already tested in the given code.

### GR4: Key confidentiality
The secret key is never printed, logged, or committed to version control. `data/approval.key` is already in .gitignore.

**Enforcement:** At Finish stage, run `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` to verify no keys are staged, and verify `git check-ignore data/approval.key` confirms the key file is ignored.
