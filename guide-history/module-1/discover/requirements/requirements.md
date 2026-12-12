# Requirements - Module 1: The Gemini Call

## Goal
Implement `call_gemini(message_text, system_instruction)` to send a question to Google's Gemini API and return the answer with accurate token usage data. The function must handle temporary API failures by retrying, and must report the real token counts that Gemini charges so LangSmith can calculate costs correctly.

## Functional Requirements

### FR1: Send question to Gemini and return response
The function takes a message text and system instruction, calls Gemini's API using `genai.Client` and `generate_content()`, and returns a dict containing:
- `reply`: the answer text from Gemini (empty string if none)
- `usage_metadata`: dict with `input_tokens`, `output_tokens`, `total_tokens` read from the response's `usage_metadata` fields (`prompt_token_count`, `candidates_token_count`, `total_token_count`)
- `duration`: total seconds the call took, including any retry waits

**Test:** Run `uv run pytest tests/test_module1.py::test_it_returns_the_answer` - passes, showing the function returns Gemini's text.

### FR2: Retry on API failures
When a call fails with RuntimeError (indicating API overload, rate limit, or network issue), retry up to 3 attempts total. Use exponential backoff: wait ~1 second before the second attempt, ~2 seconds before the third, capped at 4 seconds (tenacity's `stop_after_attempt(3)`, `wait_exponential(multiplier=1, min=1, max=4)`). Log each retry at INFO level. If all 3 attempts fail, raise `GeminiAPIError` with the message "Gemini API unavailable after 3 attempts".

**Test:** Run `uv run pytest tests/test_module1.py::test_a_failure_is_retried` and `test_it_gives_up_after_three_attempts` - both pass, confirming retry logic works and stops at 3 attempts.

### FR3: Report accurate token counts
Read token counts directly from the response's `usage_metadata`. Never estimate or invent token values. These numbers determine the cost LangSmith reports.

**Test:** Run `uv run pytest tests/test_module1.py::test_it_returns_the_real_token_counts` - passes, verifying the function reads the actual values (12, 5, 17) from the response.

### FR4: Measure total duration
The `duration` field includes the time for all retry attempts and waits, not just the final successful call. This shows the employee how long their question actually took.

**Test:** Run `uv run pytest tests/test_module1.py::test_it_reports_how_long_the_call_took` - passes, confirming duration is a positive number.

## Guardrails

### G1: API key never exposed
The API key is read from `os.getenv("GEMINI_API_KEY")` only. The key is never logged, printed to console, or written to any file.

**Enforcement:** The key is passed directly to `genai.Client(api_key=...)` with no intermediate variable that could be accidentally logged. Before commit, run `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` on staged files - should find nothing.

### G2: Given code unchanged
The imports, `MODEL_NAME`, `GeminiAPIError` class, `@traceable` decorator, and library versions in `pyproject.toml` remain exactly as given. Only the body of `call_gemini()` changes.

**Enforcement:** Code review before commit confirms no modifications to given elements.

### G3: Tests remain locked
The file `tests/test_module1.py` is not modified. Any additional tests go in a separate file.

**Enforcement:** `git status` shows `tests/test_module1.py` is not changed.

## Success Criteria
1. `uv run pytest tests/test_module1.py` - all tests pass (live test skipped)
2. `uv run ask.py "What is FinnacleDesk?" --as E012` - prints reply with real token counts > 0
3. `uv run check.py` - all checks PASS
