# Requirement Verification Questions: Module 4

## Question 1: Duplicate check timing
When checking for duplicates (FIN-008), should the function look at claims with any status (approved, refused, manager_review), or only approved claims?

A. Any status — a duplicate is a duplicate, whatever happened to the first one
B. Only approved claims — if the first was refused, the employee can try again
C. Approved and manager_review — pending decisions block new ones
D. Only approved and other automatically approved claims
E. Other (please describe)

**Recommended:** A. The tests show `earlier_claims` with no status filter, and a duplicate of a refused claim would still be suspicious.

[Answer]:A

---

## Question 2: What "checked" text should each rule show?
Each check needs a "checked" field showing what was compared. How detailed should these be?

A. Just the values: "2600 against limit 2500"
B. Full sentences: "The claim amount of ₹2,600 was compared against the grade 3 meal limit of ₹2,500"
C. Short with units: "₹2,600 vs meal limit ₹2,500 (grade 3)"
D. Minimal: "amount: 2600, limit: 2500"
E. Other (please describe)

**Recommended:** A or C. The tests check that `check["checked"]` exists and is truthy, but don't specify format. Keep it concise since these appear in the chat page.

[Answer]:A & C

---

## Question 3: Date comparison for the deadline
FIN-003 says "30 days passes, 31 fails". Should this be:

A. Inclusive: `(today - expense_date).days <= 30` (expense on Nov 9, today Dec 9 = 30 days, passes)
B. Strict: `(today - expense_date).days < 31` (same calculation, same result)
C. Other (please describe)

**Recommended:** A or B — they're equivalent. The tests show Nov 9 passes and Nov 8 fails when today is Dec 9, which is 30 and 31 days respectively.

[Answer]: A

---

## Question 4: Vendor normalization details
The docstring says vendors match "ignoring capitals and extra spaces". Should normalization also handle:

A. Only lowercase and collapse multiple spaces to one: "Cafe  Aroma " becomes "cafe aroma"
B. Also strip leading/trailing spaces: " Cafe Aroma " becomes "cafe aroma"
C. Also handle tabs and other whitespace: "Cafe\tAroma" becomes "cafe aroma"
D. Other (please describe)

**Recommended:** B or C. The tests show "Cafe  Aroma " (with trailing space) matching "CAFE AROMA", so at minimum we need lowercase, collapse, and strip.

[Answer]:B & C 

---

## Assumptions

1. **Rule order matters:** The docstring lists rules in order (FIN-001, FIN-003, FIN-008), and the tests expect checks in that order. If multiple rules fail, the latest failure (FIN-008 over FIN-003) determines `decided_by`.

2. **Empty grade is unknown:** A grade of `""` has no limit in the rules dict, so the claim goes to manager_review. This matches test `test_no_known_limit_for_the_grade_goes_to_the_manager`.

3. **Exact limit is fine:** The tests show `amount=2500` with `limit=2500` for grade 3 passes. The check is `<=`, not `<`.

4. **Date strings are YYYY-MM-DD:** The `expense_date` in the claim dict is a string like "2026-12-07". We parse it to compare with `today`, which is already a `date` object.

5. **Return shape is strict:** The result must have `decision`, `decided_by`, and `checks` as keys. Each check is a dict with `rule_id`, `name`, `checked`, and `passed`.
