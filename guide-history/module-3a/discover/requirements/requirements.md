# Requirements - Module 3a: Expense Claims Tool

## Goal

Add a secure tool that lets employees view their own expense claims through the AI desk. The tool enforces data privacy: an employee can never see another employee's claims, regardless of how the question is phrased.

## Functional Requirements

### FR1: Tool Declaration
The tool `get_my_expense_claims` is added to `finnacle_mcp_server/server.py` as an MCP tool using the `@mcp.tool()` decorator, following the pattern of `search_handbook`.

**Test:** `test_the_tool_exists()` checks that the tool appears in the MCP server's tool list.

### FR2: Zero-Input Security
The tool accepts no input parameters. The Pydantic input model has no fields, so the AI model has no way to specify which employee's claims to retrieve.

**Test:** `test_the_tool_takes_no_inputs()` verifies the tool's input schema has no properties.

### FR3: Secure Identity Reading
The tool reads who is asking from `ctx.request_context.meta.asker_id` using `getattr(ctx.request_context.meta, "asker_id", None)`. If no asker is found, the tool raises a RuntimeError mentioning "asker".

**Test:** `test_a_call_with_no_asker_is_refused()` checks that calling without meta returns an error containing "asker".

### FR4: Claims Filtering
The tool reads `data/expense_claims.csv` and returns only the rows where `employee_id` matches the asker's ID. Employees with no claims get an empty list `[]`. Unknown employee IDs (like E999) also get an empty list.

**Test:** `test_an_employee_sees_only_their_own_claims()` and `test_an_unknown_employee_gets_no_claims()`.

### FR5: Newest First Ordering
Claims are sorted by `expense_date` in descending order, so the most recent expense appears first in the list.

**Test:** `test_claims_come_newest_first()` verifies E012's claims appear as EXP-0031 (2026-12-02) before EXP-0027 (2026-11-20).

### FR6: Complete Field Output
Each claim in the JSON output includes all fields from the CSV: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by`, `submitted_on`. Dates are formatted as YYYY-MM-DD strings. Amounts are numbers representing rupees.

**Test:** `test_each_claim_has_the_described_fields()` checks the required fields exist and dates match the expected format.

### FR7: AI-Readable Description
The tool's docstring describes what it returns, the format of each field (dates as YYYY-MM-DD, amounts in rupees), and explicitly states it takes no input. This docstring is what the AI model sees.

**Test:** Verified by manual inspection and the success criteria command `uv run tools_check.py --as E017`.

## Guardrails

### G1: Cross-Employee Data Leakage Prevention
The tool never uses employee_id from its arguments (because it has none). It only reads the asker from the system context. Even if the AI model hallucinates a parameter, the tool's input validation rejects it.

**Enforcement:** The Pydantic input model is empty. Any call with arguments fails validation before the tool runs.

### G2: No Output to stdout
All logging uses Python's `logging` module which writes to stderr. The MCP server communicates over stdout, so any print() would break the connection.

**Enforcement:** Code uses `logger.info()`, never `print()`.

### G3: Error on Missing Asker
If `ctx.request_context.meta.asker_id` is None, the tool raises an error immediately. It never returns claims without knowing who asked.

**Enforcement:** Explicit check at the start of the tool function: `if not asker: raise RuntimeError(...)`.

## Success Criteria

The module passes when:

1. `uv run pytest tests/test_module3a.py` — all tests pass
2. `uv run tools_check.py --as E017` — shows only EXP-0033
3. `uv run tools_check.py --as E012` — shows EXP-0031 and EXP-0027, newest first
4. `uv run check.py` — all checks pass
