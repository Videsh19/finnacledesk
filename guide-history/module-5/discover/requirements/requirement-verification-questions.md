# Requirements Verification Questions: Module 5

## 1. Token expiry timestamp interpretation
When the current time (now) equals the expiry timestamp exactly, should the token be treated as expired or still valid?

**Options:**
- A. Expired (at or after means now >= expires_at)
- B. Still valid (only after means now > expires_at)
- C. Either is acceptable as long as it's consistent
- D. Other (please describe)

**Recommended:** A. Expired (at or after means now >= expires_at)

**Reason:** The test `test_an_expired_link_is_refused` explicitly checks that `make_token("EXP-0035", "reject", NOW, KEY)` checked at time `NOW` returns expired, confirming that when now == expires_at the token should be expired.

[Answer]: A


## 2. Claim ID format validation
Should check_token() validate that claim IDs follow the pattern EXP-\d+ (like EXP-0035)?

**Options:**
- A. Yes, validate the claim ID format and return invalid if it doesn't match
- B. No, any string is acceptable as a claim ID
- C. Validate but only for logging purposes, still process it
- D. Other (please describe)

**Recommended:** A. Yes, validate the claim ID format and return invalid if it doesn't match

**Reason:** The docstring explicitly says "wrong form: claim IDs look like EXP-0035" should result in "invalid", and test_a_badly_formed_token_is_refused tests various malformed tokens.

[Answer]: A


## 3. Whitespace handling in tokens
Should check_token() trim whitespace from the token string before processing?

**Options:**
- A. Yes, strip leading and trailing whitespace (this is what approvals.py does with `.strip()`)
- B. No, any whitespace makes the token invalid
- C. Only strip if the signature still validates
- D. Other (please describe)

**Recommended:** A. Yes, strip leading and trailing whitespace

**Reason:** The given code in approvals.py calls `(token or "").strip()` before passing to check_token, suggesting whitespace tolerance is expected at the boundary.

[Answer]: A


## 4. Empty or None token handling
When token is None or empty string, should check_token() handle it gracefully?

**Options:**
- A. Yes, treat as invalid and return ("invalid", "", "")
- B. Raise an exception
- C. Return a special error code
- D. Other (please describe)

**Recommended:** A. Yes, treat as invalid and return ("invalid", "", "")

**Reason:** test_a_badly_formed_token_is_refused includes "" as a test case expecting ("invalid", "", ""), and approvals.py uses `(token or "").strip()` suggesting defensive handling.

[Answer]: A


## 5. Expiry timestamp format
Should check_token() validate that the expiry timestamp contains only digits (no negative numbers, no decimals)?

**Options:**
- A. Yes, validate that expiry is 1-12 digits (the TOKEN_PATTERN in approvals.py uses \d{1,12})
- B. Accept any numeric string
- C. Try to parse it and treat parse failures as invalid
- D. Other (please describe)

**Recommended:** A. Yes, validate that expiry is 1-12 digits

**Reason:** The TOKEN_PATTERN in approvals.py defines expiry as `\d{1,12}`, and the docstring mentions "the expiry is digits" as part of "wrong form" validation.

[Answer]: A


## 6. Decision value validation
Should check_token() strictly validate that decision is exactly "approve" or "reject"?

**Options:**
- A. Yes, only "approve" and "reject" are valid; anything else makes the token invalid
- B. Accept any string and let the caller handle it
- C. Accept case-insensitive variants (Approve, REJECT, etc.)
- D. Other (please describe)

**Recommended:** A. Yes, only "approve" and "reject" are valid

**Reason:** The docstring specifies "the decision is approve or reject" as part of the "wrong form" check, and test_a_badly_formed_token_is_refused tests "EXP-0035.pay.1800172800." + "a" * 64 (where "pay" is not a valid decision).

[Answer]: A


---

## Assumptions

Based on the given files and tests, I am making these assumptions:

1. **HMAC encoding**: The payload string will be encoded to UTF-8 bytes before hashing (this is standard practice and matches the sign() docstring).

2. **Signature format**: The signature will be 64 lowercase hexadecimal characters (this matches the test expectations and TOKEN_PATTERN).

3. **Token structure**: The token format is strictly `claim_id.decision.expiry.signature` with exactly 3 dots and 4 parts.

4. **record_decision() behavior**: When the guarded UPDATE affects 0 rows (claim not in manager_review status), return False. When it affects 1 row, return True. The function assumes the claim_id exists in the database.

5. **Transaction management**: record_decision() will not catch or handle database exceptions; the caller (approvals.py) manages error handling and rollback.

6. **Concurrency**: The guarded UPDATE with status check in the WHERE clause is sufficient for "first click wins" because SQLite's write lock prevents simultaneous updates to the same row.
