# Execution Plan: Module 5

## Files to change

### links.py
Fill in four functions:

1. **sign(payload, key)** - Import `hmac` and `hashlib`, create HMAC-SHA256, return as hex string
2. **make_token(claim_id, decision, expires_at, key)** - Join first three parts with dots, call sign(), append signature
3. **check_token(token, key, now)** - Parse and validate token format, verify signature with hmac.compare_digest(), check expiry
4. **record_decision(conn, claim_id, new_status)** - Execute guarded UPDATE with WHERE clause checking status

## Order of implementation

1. **sign()** - Foundation for the other functions; test with test_the_signature_is_hmac_sha256_in_hex
2. **make_token()** - Uses sign(); test with test_a_good_link_works
3. **check_token()** - Uses sign() for verification; test with all validation tests
4. **record_decision()** - Independent of token functions; test with first-click-wins tests

## Tests to run

After implementing all four functions:
- `uv run pytest tests/test_module5.py` - Run the 10 locked tests
- `uv run pytest` - Verify no earlier tests broke
- `uv run check.py` - Code quality checks

## What we will NOT do

- We will not change `approvals.py`, `approval_pages.py`, or `tests/test_module5.py` (given files)
- We will not add imports beyond `hmac`, `hashlib`, `sqlite3` (already imported), and `re` (for validation)
- We will not add logging, print statements, or commit operations
- We will not create extra test files unless tests fail and we need to debug (not planned)
- We will not modify the token format or add extra validation beyond what the docstrings specify
