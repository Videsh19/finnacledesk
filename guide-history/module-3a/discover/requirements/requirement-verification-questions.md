# Requirements Verification Questions - Module 3a

## Questions

### 1. How should the tool handle employees who exist in employees.csv but have no claims?

A. Return an error message  
B. Return an empty list `[]` **(Recommended)**  
C. Return a message like `{"message": "No claims found"}`  
D. Other (please describe)

**Why B:** An empty list is the most natural representation for "no data" and matches the pattern that callers will use (iterating over results). The test already checks this case.

[Answer]:B

---

### 2. When reading the asker from ctx.request_context.meta and no asker is found, what error should be raised?

A. `ValueError("Missing asker_id in request meta")`  
B. `RuntimeError("No asker_id provided")` **(Recommended)**  
C. `PermissionError("Cannot determine who is asking")`  
D. Other (please describe)

**Why B:** RuntimeError indicates a system-level problem (the desk didn't pass the asker correctly). The test checks that the error mentions "asker".

[Answer]:B

---

### 3. Should the tool include the `decided_by` field in its output?

A. Yes, include all fields from the CSV **(Recommended)**  
B. No, exclude `decided_by` to protect approver identity  
C. Only include it for approved claims  
D. Other (please describe)

**Why A:** The test checks for specific fields but doesn't forbid others. Including all fields gives the most complete view. If `decided_by` needed protection, that would be in the prompt.

[Answer]:A

---

### 4. How should dates be formatted in the JSON output?

A. As ISO strings like "2026-12-07" **(Recommended)**  
B. As Unix timestamps  
C. As formatted strings like "07 Dec 2026"  
D. Other (please describe)

**Why A:** The task explicitly says "dates as YYYY-MM-DD" and the test checks for this exact format.

[Answer]:A

---

### 5. Should the tool verify that the asker_id exists in employees.csv?

A. Yes, raise an error if the employee doesn't exist  
B. No, just return an empty list if no claims match **(Recommended)**  
C. Yes, but log a warning instead of raising an error  
D. Other (please describe)

**Why B:** The test checks that an unknown employee (E999) gets an empty list. The tool is about claims, not employee validation.

[Answer]:B

---

### 6. Should amounts be returned as numbers or strings?

A. Numbers like `4200` **(Recommended)**  
B. Strings like `"4200"`  
C. Formatted strings like `"₹4,200"`  
D. Other (please describe)

**Why A:** The description says "amounts in rupees" but doesn't say to format them. JSON naturally represents amounts as numbers, and callers can format them as needed.

[Answer]:A

---

## Assumptions

1. **CSV format is stable:** The expense_claims.csv file has the exact columns shown in the sample, and they won't change during this module.

2. **Sorting by date descends:** "Newest first" means sorting by `expense_date` descending, not by `submitted_on`. The claim with the latest expense_date appears first.

3. **No pagination needed:** All claims for one employee fit in one response. The test data has only a few claims per person.

4. **UTF-8 encoding:** The CSV files use UTF-8 encoding with standard comma delimiters.

5. **Tool runs in project folder:** The tool can read `data/expense_claims.csv` using a relative path from the project root.

6. **Logging goes to stderr:** As stated in the rules, all logging uses Python's logging module which writes to stderr by default, never print().
