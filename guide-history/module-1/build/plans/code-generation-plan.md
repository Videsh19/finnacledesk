# Code Generation Plan - Module 1: The Gemini Call

## Implementation Steps

### Step 1: Create the retry-enabled helper function
- [x] Write `_make_api_call(client, message_text, system_instruction)` function
- [x] Add `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4), reraise=True)` decorator above it
- [x] Inside the helper: call `client.models.generate_content(model=MODEL_NAME, contents=message_text, config=types.GenerateContentConfig(system_instruction=system_instruction))`
- [x] Return the response object from Gemini
- [x] This helper function handles the retry logic - tenacity will catch exceptions and retry automatically

### Step 2: Implement the main call_gemini() function body
- [x] Record start time using `time.time()`
- [x] Create Gemini client: `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- [x] Wrap the helper call in try-except block
- [x] In the try block: call `response = _make_api_call(client, message_text, system_instruction)`
- [x] In the except block: catch any exception after retries and raise `GeminiAPIError("Gemini API unavailable after 3 attempts")`

### Step 3: Extract and return response data
- [x] Extract reply text: `reply_text = getattr(response, "text", "") or ""` (handles None or missing text attribute)
- [x] Read usage metadata from response:
  - `prompt_tokens = response.usage_metadata.prompt_token_count`
  - `candidates_tokens = response.usage_metadata.candidates_token_count`
  - `total_tokens = response.usage_metadata.total_token_count`
- [x] Calculate duration: `duration = time.time() - start_time`
- [x] Build and return the dict:
  ```python
  return {
      "reply": reply_text,
      "usage_metadata": {
          "input_tokens": prompt_tokens,
          "output_tokens": candidates_tokens,
          "total_tokens": total_tokens
      },
      "duration": duration
  }
  ```

### Step 4: Add logging for retries
- [x] Add a callback function for tenacity's `before_sleep` to log retry attempts at INFO level
- [x] Include the attempt number in the log message so students see "Retrying Gemini call, attempt 2 of 3" in the terminal

### Step 5: Run unit tests
- [x] Execute `uv run pytest tests/test_module1.py`
- [x] Verify all 6 tests pass and 1 is skipped (the live test)
- [x] Quote the actual summary line from pytest output

### Step 6: Run CLI integration test
- [x] Execute `uv run ask.py "What is FinnacleDesk?" --as E012`
- [x] Verify the JSON output contains a reply with text
- [x] Verify the usage section shows token counts > 0
- [x] Quote the actual token counts from the output

### Step 7: Run full system check
- [x] Execute `uv run check.py`
- [x] Verify all 7 checks show PASS
- [x] Quote each PASS line from the output

## Notes

- The `@traceable` decorator stays exactly where it is (above `call_gemini()`), unchanged
- The helper function goes inside `gemini_client.py`, before the `call_gemini()` function
- We don't need to import anything new - all required imports are already at the top of the file
- The retry happens automatically through the decorator - we don't write manual retry loops
- Timing wraps the entire operation including retries, so we measure total user experience
