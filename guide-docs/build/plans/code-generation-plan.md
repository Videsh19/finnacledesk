# Code Generation Plan - Module 3a

## Steps

### Step 1: Import csv module
- [x] Add `import csv` at the top of `finnacle_mcp_server/server.py` with the other imports
- [x] Add `from pathlib import Path` for file path handling

### Step 2: Create empty Pydantic input model
- [x] Define `GetMyExpenseClaimsInput(BaseModel)` class
- [x] Add a docstring: "Empty input model: this tool takes no parameters."
- [x] Leave the class body with only `pass` (no fields)

### Step 3: Write the tool function signature and decorator
- [x] Define `get_my_expense_claims(ctx: Context) -> str:`
- [x] Add the `@mcp.tool()` decorator above it
- [x] Add comprehensive docstring for the AI model describing:
  - What the tool returns (employee's own expense claims)
  - That it takes no input
  - Each field in the output: claim_id, employee_id, expense_date (YYYY-MM-DD), vendor, category, amount (rupees as number), status, decided_by, submitted_on (YYYY-MM-DD)
  - That claims are ordered newest first

### Step 4: Read and validate the asker
- [x] Use `asker = asker_id_from(ctx)` to get who is asking
- [x] Check if asker is None: `if not asker:`
- [x] Raise `RuntimeError("No asker_id provided in request meta")` if None
- [x] Log the call: `logger.info("get_my_expense_claims called by %s", asker)`

### Step 5: Read and parse the CSV
- [x] Build the file path: `Path(__file__).parent.parent / "data" / "expense_claims.csv"`
- [x] Open the file with UTF-8 encoding
- [x] Use `csv.DictReader` to read rows as dictionaries
- [x] Convert to a list to allow sorting

### Step 6: Filter claims for the asker
- [x] Filter the list to include only rows where `row["employee_id"] == asker`
- [x] Store the filtered results in a variable

### Step 7: Sort by expense_date descending
- [x] Sort the filtered claims by `expense_date` field in reverse order (newest first)
- [x] Use `sorted(claims, key=lambda c: c["expense_date"], reverse=True)`

### Step 8: Convert amounts to numbers
- [x] For each claim, convert the `amount` field from string to int
- [x] Handle the conversion in a list comprehension or loop

### Step 9: Return JSON
- [x] Use `json.dumps(claims, ensure_ascii=False)` to serialize the list
- [x] Return the JSON string

### Step 10: Run pytest tests
- [x] Execute `uv run pytest tests/test_module3a.py`
- [x] Verify all tests pass
- [x] Quote the summary line showing test results

### Step 11: Run tools_check for E017
- [x] Execute `uv run tools_check.py --as E017`
- [x] Verify output shows only EXP-0033
- [x] Quote the actual output

### Step 12: Run tools_check for E012
- [x] Execute `uv run tools_check.py --as E012`
- [x] Verify output shows EXP-0031 and EXP-0027 in that order
- [x] Quote the actual output

### Step 13: Run full system check
- [x] Execute `uv run check.py`
- [x] Verify every line shows PASS
- [x] Quote the results summary
