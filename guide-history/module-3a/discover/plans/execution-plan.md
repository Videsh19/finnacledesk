# Execution Plan - Module 3a

## Files to Change

### 1. `finnacle_mcp_server/server.py`
**Change:** Add the `get_my_expense_claims` tool after the existing `search_handbook` tool.

**What it will contain:**
- An empty Pydantic input model `GetMyExpenseClaimsInput(BaseModel)` with no fields
- The tool function `get_my_expense_claims(ctx: Context)` decorated with `@mcp.tool()`
- Logic to read asker_id from `ctx.request_context.meta` using `getattr()`
- Error handling: raise RuntimeError if asker_id is None
- CSV reading: open `data/expense_claims.csv` and filter by employee_id
- Sorting: order by expense_date descending (newest first)
- Return: JSON string of the filtered claims list
- A comprehensive docstring describing the tool for the AI model

**Why only this file:** The task specifies adding one tool to the MCP server. All other files (mcp_runtime.py, tests, data files) are given and work as-is.

## Tests to Write

No new test files. The locked test file `tests/test_module3a.py` already contains all required tests:
- Tool exists in MCP server
- Tool has no input parameters
- Employees see only their own claims
- Claims are ordered newest first
- Each claim has all required fields
- Calls without asker_id fail appropriately
- Unknown employees get empty lists

## Tests to Run

After writing the code, run in this order:

1. **`uv run pytest tests/test_module3a.py`** — Verify all locked tests pass
2. **`uv run tools_check.py --as E017`** — Confirm E017 sees only EXP-0033
3. **`uv run tools_check.py --as E012`** — Confirm E012 sees EXP-0031 and EXP-0027
4. **`uv run check.py`** — Verify all system checks pass

## What We Will Not Do

- **Not changing mcp_runtime.py:** It already passes asker_id in _meta correctly
- **Not changing the test file:** tests/test_module3a.py is locked
- **Not adding pagination:** The test data has few claims per employee
- **Not validating employee existence:** Unknown employees simply get empty lists
- **Not formatting amounts:** Return raw numbers; formatting happens in the UI
- **Not building the agent yet:** Module 3b will add the agent that decides when to call this tool
- **Not testing through the chat page:** The agent doesn't exist yet, so manual testing uses tools_check.py

## Implementation Steps

1. Read the CSV structure from `data/expense_claims.csv`
2. Create the empty Pydantic input model
3. Write the tool function with proper error handling
4. Add CSV reading and filtering logic
5. Implement date-based sorting
6. Format and return JSON
7. Run all four success criteria tests
