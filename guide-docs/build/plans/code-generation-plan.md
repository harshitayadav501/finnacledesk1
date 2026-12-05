# Code Generation Plan - Module 1

## Steps to implement call_gemini()

- [x] **Step 1:** Add the retry decorator above the function body  
  Use `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))` to handle retries. This catches any exception from the Gemini call and tries up to 3 times with exponential backoff (1s, 2s waits).

- [x] **Step 2:** Wrap the function body in a try-except block to catch retry exhaustion  
  After tenacity exhausts all 3 attempts, it raises the last exception. Catch it and raise `GeminiAPIError` with a message like "Gemini API failed after 3 attempts".

- [x] **Step 3:** Record the start time  
  Use `time.time()` at the beginning to measure total duration including retries.

- [x] **Step 4:** Create the Gemini client  
  Call `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))` to initialize the client.

- [x] **Step 5:** Define the inner function that makes the actual API call  
  This function will be decorated with `@retry`. It calls `client.models.generate_content()` with:
  - `model=MODEL_NAME`
  - `contents=message_text`
  - `config=types.GenerateContentConfig(system_instruction=system_instruction)`

- [x] **Step 6:** Call the inner function and get the response  
  Invoke the decorated function to make the call with retries.

- [x] **Step 7:** Extract the reply text from the response  
  Use `getattr(response, "text", "")` to safely get the text, returning `""` if the attribute is missing.

- [x] **Step 8:** Extract token counts from response.usage_metadata  
  Read `response.usage_metadata.prompt_token_count`, `candidates_token_count`, and `total_token_count`. Map them to `input_tokens`, `output_tokens`, and `total_tokens`.

- [x] **Step 9:** Calculate the duration  
  Subtract the start time from `time.time()` to get the total seconds.

- [x] **Step 10:** Build and return the result dict  
  Return a dict with three keys:
  - `reply`: the extracted text
  - `usage_metadata`: dict with `input_tokens`, `output_tokens`, `total_tokens`
  - `duration`: the calculated duration in seconds
