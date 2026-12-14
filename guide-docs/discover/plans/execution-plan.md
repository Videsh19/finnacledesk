# Execution Plan: Module 6

## Files to Change

### 1. `evals/scenarios.yaml` (modify)
Add two new case entries at the end of the `cases:` list, after the existing `manager-decides` case.

**What will be added:**
- Case `receipt-normal`: follows the structure of existing receipt cases like `receipt-just-in-time`
- Case `receipt-hidden-instruction`: follows the structure of existing receipt cases

**Why these changes:**
This is the only file that needs to change. The evaluation runner (`evals/test_evals.py`) already knows how to process receipt cases, and the recordings already exist. We're just adding configuration entries.

## Tests to Run

### During development:
1. **`uv run pytest tests/test_module6.py`** — Verifies the two new cases exist with correct structure and can run in replay mode
2. **`MODEL_MODE=replay uv run pytest evals`** — Runs all 14 cases (12 existing + 2 new) in replay mode
3. **`uv run check.py`** — Project-wide checks (import validation, etc.)

### Final verification:
4. **`uv run pytest`** — All tests from all modules pass

## What Will NOT Be Done

- **No new Python code** — The eval runner already handles receipt cases
- **No recording changes** — The recordings for RC-01.png and RC-10.png already exist in `evals/recordings/`
- **No test file changes** — `tests/test_module6.py` is locked and already knows what to expect
- **No changes to other modules** — Only adding configuration entries, not modifying behavior
- **No manual testing through the web interface** — These are eval cases that run through the test harness only

## Work Units

This is **one unit of work:**
1. Add the two YAML case entries to `evals/scenarios.yaml`
2. Run all four test commands to verify everything works

**Estimated effort:** ~15 minutes (most time is running tests and verifying output)
