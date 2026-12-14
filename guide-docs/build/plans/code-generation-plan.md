# Code Generation Plan: Module 5

## Step 1: Import the required modules
- [x] Add imports at the top of links.py: `import hmac`, `import hashlib`, `import re`

## Step 2: Implement sign()
- [x] Create HMAC object using `hmac.new(key, payload.encode('utf-8'), hashlib.sha256)`
- [x] Get digest and convert to hex: `.hexdigest()`
- [x] Return the 64-character lowercase hex string

## Step 3: Implement make_token()
- [x] Build the payload string: `f"{claim_id}.{decision}.{expires_at}"`
- [x] Call `sign(payload, key)` to get the signature
- [x] Return payload concatenated with signature: `f"{payload}.{signature}"`

## Step 4: Implement check_token()
- [x] Handle empty/None tokens: if not token or not token.strip(), return `("invalid", "", "")`
- [x] Strip whitespace from token
- [x] Split token by dots: `parts = token.split(".")`
- [x] Verify exactly 4 parts: if `len(parts) != 4`, return `("invalid", "", "")`
- [x] Extract: `claim_id, decision, expiry_str, provided_sig = parts`
- [x] Validate claim ID format: use regex `^EXP-\d+$`; if no match, return invalid
- [x] Validate decision: if not in `["approve", "reject"]`, return invalid
- [x] Validate expiry format: use regex `^\d{1,12}$`; if no match, return invalid
- [x] Validate signature format: use regex `^[0-9a-f]{64}$`; if no match, return invalid
- [x] Convert expiry to int: `expires_at = int(expiry_str)`
- [x] Check expiry: if `now >= expires_at`, return `("expired", claim_id, decision)`
- [x] Compute expected signature: `expected = sign(f"{claim_id}.{decision}.{expiry_str}", key)`
- [x] Compare signatures using `hmac.compare_digest(provided_sig, expected)`
- [x] If signatures match, return `("ok", claim_id, decision)`; else return `("invalid", "", "")`

## Step 5: Implement record_decision()
- [x] Execute UPDATE with guarded WHERE clause: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`
- [x] Bind parameters: `(new_status, claim_id)`
- [x] Get the row count from cursor: `cursor.rowcount`
- [x] Return `True` if rowcount == 1 (first click), `False` otherwise (already decided or not waiting)

## Step 6: Run Module 5 tests
- [x] Run `uv run pytest tests/test_module5.py -v`
- [x] Verify all 10 tests pass

## Step 7: Run all tests
- [x] Run `uv run pytest`
- [x] Verify all tests from earlier modules still pass

## Step 8: Run code quality checks
- [x] Run `uv run check.py`
- [x] Verify all checks pass
