# Requirement Verification Questions - Module 1

## Question 1: Error handling scope
When a Gemini API call fails (network issue, overloaded model, rate limit), which exceptions should trigger a retry?

A. Only RuntimeError exceptions (Recommended)  
B. All exceptions including ValueError and KeyError  
C. Only exceptions with "503" or "overload" in the message  
D. Only google.genai specific exceptions  
E. Other (please describe)

**Why A is recommended:** The test file shows `RuntimeError("503 The model is overloaded")` as the retry case. This covers typical API failures (503, 429, network timeouts) while letting programming errors (KeyError, ValueError) fail fast so we can fix them.

[Answer]:A

---

## Question 2: Response text extraction
If Gemini's response has no text (empty or None), what should `call_gemini()` return for the "reply" field?

A. Empty string "" (Recommended)  
B. Raise GeminiAPIError  
C. The string "No response"  
D. None  
E. Other (please describe)

**Why A is recommended:** The docstring says return "" if there is no text. The handler expects a string for the reply field, and an empty string lets the handler decide how to present it to the user.

[Answer]:A

---

## Question 3: Timing measurement
The function must return how long the call took. Should this duration include retry wait times?

A. Yes, include all retries and waits (Recommended)  
B. No, only the successful call's time  
C. Sum of only the actual API call times, excluding waits  
D. Time of the first attempt only  
E. Other (please describe)

**Why A is recommended:** The user (and LangSmith trace) wants to know the total time their question took. If Gemini is slow and we retry twice, that full delay is what the employee experiences.

[Answer]: A

---

## Question 4: Retry wait pattern
The rules say "wait a little longer each time" with tenacity's `wait_exponential(multiplier=1, min=1, max=4)`. Is this configuration acceptable?

A. Yes, use those exact parameters (Recommended)  
B. Use different parameters: multiplier=2, min=2, max=8  
C. Use fixed wait: 2 seconds every time  
D. Use random jitter instead of exponential  
E. Other (please describe)

**Why A is recommended:** The module prompt specifies these exact parameters. First retry waits ~1 second, second retry ~2 seconds, capped at 4 seconds. This balances fast recovery with not hammering the API.

[Answer]:A

---

## Question 5: Logging during retries
Should `call_gemini()` log when it retries after a failure?

A. Yes, log at INFO level before each retry (Recommended)  
B. No, stay silent; tenacity will log if configured  
C. Yes, but only log at DEBUG level  
D. Log only the final failure, not retries  
E. Other (please describe)

**Why A is recommended:** As a student, seeing "Retry attempt 2/3" in the terminal helps you understand what's happening when Gemini is slow. It's also useful for debugging in production.

[Answer]:A

---

## Question 6: GeminiAPIError message content
When all 3 attempts fail, what message should GeminiAPIError contain?

A. "Gemini API unavailable after 3 attempts" - short and clear (Recommended)  
B. The full traceback and exception details from the last failure  
C. Just "API Error" with no details  
D. The original exception message only  
E. Other (please describe)

**Why A is recommended:** The module rules say "raise GeminiAPIError with a short message." The handler shows this as "AI call failed after 3 retries" to the user, so our message should be brief and explain what happened without technical details.

[Answer]:A

---

## Assumptions

1. **Tenacity decorator placement:** The `@retry` decorator from tenacity will be placed directly above the internal function that makes the actual API call, not on the outer `call_gemini()` function. This keeps the timing measurement and structure clean.

2. **API key validation:** We assume the API key exists in `.env` because `check.py` already validates it. `call_gemini()` doesn't need to check if the key is present; it will fail naturally if missing, and the handler catches that.

3. **Response structure:** We assume Gemini's response always has a `usage_metadata` object with the three token count fields. The tests confirm this structure.

4. **Thread safety:** This module handles one message at a time, so no thread-safety measures are needed in `call_gemini()`.

5. **Model name:** We use the `MODEL_NAME` constant already defined in `gemini_client.py` ("gemini-3.5-flash-lite"). We don't modify it.
