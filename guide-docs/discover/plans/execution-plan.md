# Execution Plan - Module 1

## Files to change

**`gemini_client.py`** — Replace the `NotImplementedError` in the body of `call_gemini()` with the working implementation. The function will:
1. Record the start time
2. Create the Gemini client with the API key from `.env`
3. Call `generate_content()` with retry logic (tenacity decorator: 3 attempts, exponential backoff)
4. Extract the answer text and token counts from the response
5. Calculate the duration
6. Return a dict with `reply`, `usage_metadata`, and `duration`

The retry decorator will catch any exception and try again up to 3 times total. If all attempts fail, tenacity will let the exception through, and we'll catch it to raise `GeminiAPIError` instead.

## Files that will NOT change

- **Given files:** `handler.py`, `main.py`, `ask.py`, `check.py`, `ui/` — These already work and expect `call_gemini()` to return the structure we're building.
- **Locked test file:** `tests/test_module1.py` — We don't modify this; it defines the behavior we must match.
- **Config and imports in `gemini_client.py`:** The imports, `MODEL_NAME`, `GeminiAPIError`, and the `@traceable` line above the function stay as they are.

## Tests to run

1. **`uv run pytest tests/test_module1.py`** — All 6 tests with the fake Gemini must pass. The 7th test (marked `live`) is skipped.
2. **`uv run ask.py "What is FinnacleDesk?" --as E012`** — Must print a reply with real token counts > 0.
3. **`uv run check.py`** — All 7 checks must pass, including the Gemini API call and the chat endpoint.

## What we will NOT do

- We won't add input validation for the API key — if it's missing, the call fails naturally.
- We won't add logging inside `call_gemini()` — the existing logger setup and the `@traceable` decorator handle observability.
- We won't handle conversation history — that's for Module 3; this module only sends the current message.
- We won't add image support — `handler.py` already rejects images before calling `call_gemini()`.
- We won't create extra test files — the given tests are sufficient.
