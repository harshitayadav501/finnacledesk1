# Requirements - Module 1: The Gemini Call

## Goal
Build `call_gemini(message_text, system_instruction)` to send questions to Google's Gemini AI and return the answer with accurate token counts. The function must retry when Gemini is busy and report the real end-to-end time, so the desk is reliable and can track AI costs.

## Functional Requirements

### FR1: Send question to Gemini and return answer
Call Gemini using `genai.Client(api_key=os.getenv("GEMINI_API_KEY")).models.generate_content()` with the model name, the user's message, and the system instruction. Return the answer text, or an empty string if Gemini returns no text.

**Test:** `test_it_returns_the_answer()` and `test_it_sends_the_question_and_the_instruction()` verify the answer comes back and the right parameters are sent.

### FR2: Return real token counts from Gemini
Read `usage_metadata.prompt_token_count`, `usage_metadata.candidates_token_count`, and `usage_metadata.total_token_count` from the response. Return them as `input_tokens`, `output_tokens`, and `total_tokens` in the `usage_metadata` key of the result dict. Never estimate or invent these numbers.

**Test:** `test_it_returns_the_real_token_counts()` checks that the counts match what Gemini returned (12, 5, 17 from the fake client).

### FR3: Retry failed calls up to 3 attempts total
If the call raises any exception, retry it. Allow at most 3 attempts in all. Use tenacity's `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)` to wait 1 second after the first failure, 2 seconds after the second. If all 3 attempts fail, raise `GeminiAPIError` with a short message.

**Test:** `test_a_failure_is_retried()` verifies that one failure is retried and succeeds. `test_it_gives_up_after_three_attempts()` verifies that after 3 failures, `GeminiAPIError` is raised and no fourth attempt is made.

### FR4: Report total duration including retries
Measure the time from the start of the first attempt to the end of the successful call (or the final failure). Include all retry waits in this duration. Return it as `duration` in seconds.

**Test:** `test_it_reports_how_long_the_call_took()` checks that `duration` is a number >= 0.

## Guardrails

### G1: API key stays in .env
The key is read from `os.getenv("GEMINI_API_KEY")` only. The code never prints it, logs it, or writes it to any file.

**How enforced:** The code uses `os.getenv("GEMINI_API_KEY")` once, with no print or log statements that expose the value. The finish stage runs `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` to confirm no key appears in staged files.

### G2: Keep given code unchanged
The `@traceable` decorator line, the imports, `MODEL_NAME`, `GeminiAPIError`, and all given files (`handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`, `tests/test_module1.py`) remain as they are. Only the body of `call_gemini()` is written.

**How enforced:** The execution plan lists only `gemini_client.py` as changing. The code generation plan modifies only the function body. The finish stage checks that given files are unchanged.

### G3: Return structure matches what handler expects
The returned dict has three keys: `reply` (string), `usage_metadata` (dict with `input_tokens`, `output_tokens`, `total_tokens`), and `duration` (number). This matches what `handler.py` reads (`result["reply"]`, `result["usage_metadata"]`, `result["duration"]`).

**How enforced:** The function's return statement builds a dict with exactly these keys and types. The tests verify the structure, and `uv run check.py` confirms the handler works end-to-end.

## How Requirements Are Tested

- **Unit tests:** `uv run pytest tests/test_module1.py` runs 6 tests with a fake Gemini client. They check the answer, token counts, retry behavior, duration, and that the right API calls are made. All must pass (the 7th test, marked `live`, is skipped unless `RUN_LIVE=1`).

- **Integration test:** `uv run ask.py "What is FinnacleDesk?" --as E012` sends a real question through the handler to Gemini and prints the reply with token usage. The output must show real token counts above zero.

- **Full system check:** `uv run check.py` runs 7 checks including calling the handler, the chat endpoint, and Gemini directly. All must pass.
