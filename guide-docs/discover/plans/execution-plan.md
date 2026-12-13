# Execution Plan: Module 4

## Files to Change

### 1. `claim_rules.py`
Fill in the `decide_claim()` function body. This is the only application code change for this module. The function signature and docstring are already written and must not change.

**What will be added:**
- Helper function `_normalize_vendor(vendor: str) -> str` to handle lowercase conversion, whitespace collapsing (spaces, tabs, etc. to single spaces), and stripping.
- Build a set of `(normalized_vendor, expense_date)` tuples from `earlier_claims` for fast duplicate lookups.
- Three rule checks in order (FIN-001, FIN-003, FIN-008), each building a check dict with `rule_id`, `name`, `checked`, and `passed`.
- Decision logic: if all pass, return "approved" with "AUTO-001"; if FIN-003 or FIN-008 fail, return "refused" with that rule ID; otherwise return "manager_review" with "".

## Tests to Run

### 1. Module 4 unit tests
`uv run pytest tests/test_module4.py` — the 11 locked tests that directly test `decide_claim()`.

### 2. Full test suite
`uv run pytest` — runs all tests from Modules 1-4 to ensure nothing broke.

### 3. Integration test through the chat page
`uv run ask.py --receipt receipts/RC-14.png --as E012` (reads the receipt and shows what was found), then `uv run ask.py "Yes, file it" --as E012` (files it). Expected output: "Approved automatically (AUTO-001)". RC-14 is ₹1,800 from Dec 8, grade 3 employee, so it passes all three rules.

### 4. Code quality checks
`uv run check.py` — runs type checking, formatting, and security pattern checks on all Python files.

## What We Will Not Do

- **Not changing the given files:** `claim_decision.py`, `claims_store.py`, `receipt_reader.py`, `receipt_flow.py`, `handler.py`, and `tests/test_module4.py` are given and work as-is.
- **Not adding new tables or fields:** The database schema is complete; we only fill in the decision logic.
- **Not adding AUTO-001 guardrails:** `claim_decision.py` already adds the desk's guardrails (meal category, automatic approval limit, no order text on the receipt) after calling `decide_claim()`. Our function only checks the three finance policy rules.
- **Not creating extra test files:** The locked tests cover the requirements completely. If we wanted to test edge cases, we could add a new file, but the module doesn't require it.

## Order of Work

1. Write the helper function to normalize vendors.
2. Implement FIN-001 (meal limit check).
3. Implement FIN-003 (deadline check).
4. Implement FIN-008 (duplicate check with the set built from `earlier_claims`).
5. Build the decision logic (which rule decides, what to return).
6. Run the tests and fix any failures.
7. Run `check.py` and clean up any formatting or type issues.
