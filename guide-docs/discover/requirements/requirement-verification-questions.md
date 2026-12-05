# Requirement Verification Questions - Module 1

## Question 1: Retry wait times
When Gemini returns an error (like "503 The model is overloaded"), how long should we wait before trying again?

A. Use tenacity's `wait_exponential(multiplier=1, min=1, max=4)` — waits 1 second after first failure, 2 seconds after second failure  
B. Fixed 2-second wait between each retry  
C. Use tenacity's `wait_exponential(multiplier=2, min=2, max=10)` — longer waits (2, 4, 8 seconds)  
D. Other (please describe)

**Recommended:** A — Matches the prompt's example and is reasonable for API rate limits  
**Why:** The prompt specifies this pattern explicitly; it gives Gemini time to recover without making the user wait too long.

[Answer]: A

---

## Question 2: What counts as a retriable error?
Should we retry on all exceptions from Gemini, or only specific ones?

A. Retry on any exception (network errors, 503s, timeouts, etc.)  
B. Only retry on specific HTTP status codes (429, 503, 500-series)  
C. Only retry on `RuntimeError` (as the test shows)  
D. Other (please describe)

**Recommended:** A — Retry on any exception  
**Why:** The test uses a plain `RuntimeError`, and real network calls can fail in many ways (connection drops, timeouts). Being generous with retries makes the desk more reliable.

[Answer]: A

---

## Question 3: Empty response handling
If Gemini returns a response object but the `text` attribute is empty or missing, what should we do?

A. Return an empty string `""` for the reply (the docstring says "'' if there is none")  
B. Raise `GeminiAPIError` because we didn't get a useful answer  
C. Retry the call, treating it as a failure  
D. Other (please describe)

**Recommended:** A — Return an empty string  
**Why:** The docstring explicitly says to return `""` if there is no text. The handler can decide how to respond to the user.

[Answer]: A

---

## Question 4: Duration measurement
The function must return how long the call took. Should this include retry waits, or only the successful call?

A. Include all retry attempts and their wait times — total time from start to finish  
B. Only measure the final successful call  
C. Measure the successful call but add a note about retries  
D. Other (please describe)

**Recommended:** A — Total time including retries  
**Why:** The docstring says "the seconds the call took, including any retries." The user needs to know the real end-to-end time.

[Answer]: A

---

## Question 5: Token count field names
The response's `usage_metadata` has `prompt_token_count`, `candidates_token_count`, and `total_token_count`. What should we name these in the returned dict?

A. Use different names: `input_tokens`, `output_tokens`, `total_tokens` (as the docstring specifies)  
B. Keep Gemini's names: `prompt_token_count`, `candidates_token_count`, `total_token_count`  
C. Shorten to `in`, `out`, `total`  
**Recommended:** A — Use `input_tokens`, `output_tokens`, `total_tokens`  
**Why:** The docstring explicitly requires these names, and they match what `handler.py` expects (`tokens["input_tokens"]`).

[Answer]: A 

---

## Assumptions

Based on the code and tests, I'm assuming:

1. **The `@traceable` decorator is already configured correctly** — I won't modify it or the imports around it.

2. **`MODEL_NAME` and `GeminiAPIError` are already defined** — I'll use them as-is.

3. **The key comes from `os.getenv("GEMINI_API_KEY")`** — I won't add validation or fallbacks; if it's missing, the call will fail and raise an error.

4. **LangSmith reads token counts from the `usage_metadata` key in the returned dict** — So the dict I return must include `usage_metadata` with `input_tokens`, `output_tokens`, and `total_tokens`.

5. **The test's `FakeClient` structure matches the real `genai.Client` API** — Specifically, `Client(api_key=...).models.generate_content(...)` returns an object with `.text` and `.usage_metadata` attributes.

6. **Tenacity is already imported** — I'll use `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))` as a decorator.

If any of these assumptions are wrong, please let me know.
