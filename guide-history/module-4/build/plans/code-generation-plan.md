# Code Generation Plan: Module 4

## Steps

- [x] 1. Add helper function `_normalize_vendor(vendor: str) -> str` above `decide_claim()` to convert vendor to lowercase, collapse all whitespace (spaces, tabs, newlines) to single spaces using `re.sub(r'\s+', ' ', ...)`, and strip leading/trailing whitespace.

- [x] 2. Inside `decide_claim()`, parse `claim["expense_date"]` from string "YYYY-MM-DD" to a `date` object using `date.fromisoformat()`.

- [x] 3. Build the duplicate detection set: iterate through `earlier_claims`, normalize each vendor, and add `(normalized_vendor, expense_date)` tuple to a set. This happens once at the start.

- [x] 4. Initialize an empty list `checks = []` to collect the three check dicts.

- [x] 5. Implement FIN-001 (meal limit check):
   - Get the limit from `rules["meal_limit"].get(claim["grade"])` (returns `None` if grade not found).
   - If limit exists, check passes if `claim["amount"] <= limit`, fails otherwise.
   - If limit is `None`, check fails (no known limit for this grade).
   - Append check dict: `{"rule_id": "FIN-001", "name": "Meal limit for grade", "checked": "<amount> against limit <limit> for grade <grade>", "passed": <bool>}`.

- [x] 6. Implement FIN-003 (deadline check):
   - Calculate `age_days = (today - expense_date).days`.
   - Check passes if `age_days <= rules["max_age_days"]`.
   - Append check dict: `{"rule_id": "FIN-003", "name": "Expense within deadline", "checked": "<date> is <age_days> days old, limit <max_age_days>", "passed": <bool>}`.

- [x] 7. Implement FIN-008 (duplicate check):
   - Normalize the claim's vendor.
   - Check if `(normalized_vendor, claim["expense_date"])` is in the duplicate set.
   - Check passes if **not** in the set (not a duplicate), fails if in the set (is a duplicate).
   - Append check dict: `{"rule_id": "FIN-008", "name": "Not a duplicate", "checked": "vendor '<vendor>' on <date> against <n> earlier claims", "passed": <bool>}`.

- [x] 8. Determine the decision and decided_by:
   - Start with `decision = "approved"` and `decided_by = "AUTO-001"`.
   - If FIN-003 failed (check[1]["passed"] is False), set `decision = "refused"`, `decided_by = "FIN-003"`.
   - If FIN-008 failed (check[2]["passed"] is False), set `decision = "refused"`, `decided_by = "FIN-008"` (this overwrites FIN-003 if both failed).
   - If FIN-001 failed but decision is still "approved" (over limit or no known limit), set `decision = "manager_review"`, `decided_by = ""`.
   - Return `{"decision": decision, "decided_by": decided_by, "checks": checks}`.

- [x] 9. Add `import re` at the top of the file for the whitespace regex in `_normalize_vendor()`.

- [x] 10. Run `uv run pytest tests/test_module4.py` and verify all 11 tests pass.

- [x] 11. Run `uv run pytest` and verify all earlier tests still pass.

- [x] 12. Run the integration test: `uv run ask.py --receipt receipts/RC-14.png --as E012`, then `uv run ask.py "Yes, file it" --as E012`, verify output shows "Approved automatically (AUTO-001)".

- [x] 13. Run `uv run check.py` and fix any type, format, or security issues.
