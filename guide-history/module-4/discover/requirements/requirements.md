# Requirements: Module 4 — Claim Decision in Code

## Goal

Implement `decide_claim()` in `claim_rules.py`: a pure Python function that applies three finance policy rules to decide whether a confirmed claim is approved, refused, or sent to a manager. The function takes the claim details, the rule card, the employee's earlier claims, and today's date as arguments, and returns a decision with a trail of checks. No AI call, no file access, no database query inside this function: everything it needs arrives as arguments, which makes it easy to test and impossible to fool.

## Functional Requirements

### FR1: Check meal limit by grade (FIN-001)
The claim amount must be at or under the meal limit for the employee's grade. The limits are in `rules["meal_limit"]` as a dict keyed by grade string: `{"1": 1500.0, "2": 2000.0, "3": 2500.0}`. A claim for ₹2,500 with grade "3" passes; ₹2,501 fails. If the grade is empty or not in the dict, there is no known limit: the claim goes to manager review, never to approval.

**Test:** `uv run pytest tests/test_module4.py::test_exactly_at_the_meal_limit_passes`, `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval`, `test_the_limit_depends_on_the_grade`, `test_no_known_limit_for_the_grade_goes_to_the_manager`.

### FR2: Check the deadline (FIN-003)
The expense date must be at most `rules["max_age_days"]` calendar days old, counting from `today` back to the expense date. With `max_age_days=30` and today Dec 9, an expense on Nov 9 (30 days ago) passes; Nov 8 (31 days) fails and is refused. Parse `claim["expense_date"]` (a string "YYYY-MM-DD") to a date object, then check `(today - expense_date).days <= max_age_days`.

**Test:** `test_thirty_days_old_passes`, `test_thirty_one_days_old_is_refused_by_fin_003`.

### FR3: Check for duplicates (FIN-008)
If an earlier claim from this employee has the same vendor and expense date, the new claim is a duplicate and is refused. Check all earlier claims regardless of their status (approved, refused, or manager_review): a duplicate is suspicious even if the first was refused. Build a set of `(normalized_vendor, expense_date)` pairs from `earlier_claims` once at the start, then each check is a single lookup. Normalize vendors by converting to lowercase, collapsing all whitespace (spaces, tabs, etc.) to a single space, and stripping leading and trailing whitespace: "Cafe  Aroma ", "CAFE AROMA", and " cafe\taroma" all become "cafe aroma". Compare dates as strings (they are already in YYYY-MM-DD format). A claim with the same vendor on a different date is not a duplicate.

**Test:** `test_a_duplicate_is_refused_by_fin_008`, `test_same_vendor_on_another_day_is_not_a_duplicate`.

### FR4: Return shape and decision logic
Return a dict with three keys:
- `"decision"`: one of "approved", "refused", or "manager_review".
- `"decided_by"`: "AUTO-001" if approved, "FIN-008" if refused as duplicate, "FIN-003" if refused as late, or "" for manager review.
- `"checks"`: a list of three check dicts in order (FIN-001, FIN-003, FIN-008), each with `"rule_id"`, `"name"` (a short description), `"checked"` (what was compared, as a string), and `"passed"` (boolean).

The "checked" field shows what was compared in simple, clear terms: "2600 against limit 2500" or "2026-11-08 is 31 days old" (you can add units like "₹2,600 vs meal limit ₹2,500 (grade 3)" if it helps clarity). If a claim is refused by both FIN-003 and FIN-008 (a late duplicate), FIN-008 wins because it is checked last. If all three rules pass, the claim is approved with `decided_by="AUTO-001"`. If a rule fails but is not a refusal (over the limit, no known grade limit), the decision is "manager_review" with `decided_by=""`. Anything not clearly approved goes to a person.

**Test:** `test_a_claim_that_passes_all_three_rules_is_approved`, `test_a_duplicate_wins_over_the_deadline`, `test_each_check_says_what_was_compared`.

## Guardrails

**G1: Pure function, no side effects.** `decide_claim()` must not call an AI, read a file, query a database, or check the system clock. It only reads its arguments and returns a result. This isolation makes the function testable in milliseconds and immune to prompt injection: an AI can be talked into anything, but `if amount > limit` cannot.

**G2: Conservative on approval.** The function approves a claim only if all three rules pass and the grade has a known limit. Any ambiguity (empty grade, missing rule, unexpected data shape) goes to "manager_review", never "approved". A human reviews edge cases; the code handles only the clear path.

**Test:** The function runs with no environment, no network, and no database (the locked tests pass with only the function itself). A claim with grade `""` goes to manager review, not approval.

## How Requirements Will Be Tested

1. **Unit tests:** `uv run pytest tests/test_module4.py` passes all 11 locked tests covering each rule, edge cases (exact limit, unknown grade, 30 vs 31 days, duplicate detection), decision logic (which rule wins), and the return shape.

2. **Integration test:** Filing RC-14 as E012 through the chat page (`uv run ask.py --receipt receipts/RC-14.png --as E012`, then `uv run ask.py "Yes, file it" --as E012`) shows "Approved automatically (AUTO-001)". RC-14 is a ₹1,800 meal from Dec 8 for a grade-3 employee: under the limit, within 30 days, not a duplicate.

3. **All earlier tests still pass:** `uv run pytest` with no arguments runs the full suite from Modules 1-4.

4. **Code quality:** `uv run check.py` checks types, format, and security patterns. Every line passes.
