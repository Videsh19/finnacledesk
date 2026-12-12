# Execution Plan - Module 1: The Gemini Call

## Files to Change

### 1. `gemini_client.py`
**What changes:** Fill in the body of `call_gemini(message_text, system_instruction)` function.

**Why:** This is the only empty piece in the desk. Everything else (handler, server, CLI, UI) is already working and expects this function to return a dict with reply, usage_metadata, and duration.

**What stays the same:**
- All imports at the top
- `MODEL_NAME = "gemini-3.5-flash-lite"`
- `GeminiAPIError` class definition
- `@traceable` decorator line above the function
- The function signature and docstring

**What we add:**
- Helper function `_make_api_call()` that makes the actual Gemini API call, decorated with `@retry` from tenacity for retry logic
- Implementation inside `call_gemini()` that:
  - Records start time
  - Creates Gemini client with API key from environment
  - Calls the helper function
  - Extracts reply text (or empty string if none)
  - Reads token counts from response.usage_metadata
  - Calculates duration
  - Returns the dict
- Exception handling that catches all failures after retries and raises GeminiAPIError

## Tests to Run

### 1. Unit tests - `uv run pytest tests/test_module1.py`
Runs 7 tests total using a fake Gemini client (no real API key needed):
- Returns the answer text
- Returns real token counts from response
- Sends question and system instruction correctly
- Reports call duration
- Retries on failure
- Gives up after 3 attempts
- Live test (skipped unless RUN_LIVE=1)

**Expected result:** 6 passed, 1 skipped

### 2. Integration test via CLI - `uv run ask.py "What is FinnacleDesk?" --as E012`
Calls the real Gemini API with a real question, through the handler.

**Expected result:** JSON output with "reply" containing an answer, and "usage" showing real token counts > 0

### 3. Full system check - `uv run check.py`
Runs 7 checks including environment settings, endpoints, Gemini API, LangSmith tracing, and handler function.

**Expected result:** All 7 checks PASS

## What We Will NOT Do

- **Not changing** any other files: `handler.py`, `main.py`, `ask.py`, `check.py`, `ui/` files all stay as given
- **Not modifying** `tests/test_module1.py` - it's locked
- **Not adding** conversation history support (that's for Module 3)
- **Not adding** image/multimodal support (not in this module's scope)
- **Not changing** library versions in `pyproject.toml`
- **Not creating** new configuration files or environment variables

## Order of Work

1. Write the helper function `_make_api_call()` with the `@retry` decorator
2. Implement the main `call_gemini()` function body
3. Run unit tests to verify logic
4. Run CLI integration test with real API
5. Run full system check
6. Fix any issues found
7. Report results with real output
