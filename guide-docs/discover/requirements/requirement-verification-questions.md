# Module 3b: Requirements Verification Questions

Before writing the requirements, I need to clarify a few design choices:

## Question 1: Staff ID pattern matching
When detecting staff IDs like E012 or e012, should the guard:
- **A. Match exactly the pattern E followed by 3 digits (case-insensitive)** ✓ Recommended
- B. Match E followed by any number of digits
- C. Match any pattern that starts with E and has digits
- D. Other (please describe)

**Why A:** The employee data shows IDs like E012, E017, E033, all with exactly 3 digits. This is specific enough to avoid false positives.

[Answer]:

## Question 2: Multiple staff IDs in one message
If a message contains multiple staff IDs (e.g., "Compare E012's and E013's claims"), should the guard:
- **A. Refuse if ANY ID other than the asker's is mentioned** ✓ Recommended
- B. Refuse only if ALL IDs are different from the asker's
- C. Allow if the asker's ID is included among others
- D. Other (please describe)

**Why A:** The guardrail's purpose is privacy—mentioning any other employee's ID should be refused before reaching the AI.

[Answer]:

## Question 3: LangGraph state structure
For the agent's state graph, what should the state TypedDict contain:
- **A. conversation (list of Content), tools (list), asker_id (str), reply (str), steps (list), counters for tokens and calls** ✓ Recommended
- B. Just the conversation and reply
- C. All the above plus error tracking
- D. Other (please describe)

**Why A:** This covers everything the agent needs to build the response dict: the conversation for the model, the tools list, tracking for the limits, and accumulators for the return values.

[Answer]:

## Question 4: Stopping condition in the routing edge
The agent stops after 4 AI calls OR when the model gives a text answer. Should the routing logic:
- **A. Count AI calls in state, check the limit AND check if tool_calls is empty** ✓ Recommended
- B. Only check the AI call limit
- C. Check the limit and also verify that reply text exists
- D. Other (please describe)

**Why A:** The model's response can have text="" when it only requests tools, or tool_calls=[] when it answers. We route to tools if calls were requested AND we're under the limit, else END.

[Answer]:

## Question 5: Tool step behavior with multiple tool calls
If the model requests multiple tools in one response (e.g., both search_handbook and get_my_expense_claims), should the tool step:
- **A. Call all requested tools, collect their results, and return them all to the model** ✓ Recommended
- B. Call only the first tool
- C. Call tools one at a time with separate model calls
- D. Other (please describe)

**Why A:** Gemini can request multiple tools in one turn. The tool step should handle all of them, then give all results back to the model in the next turn via `tool_reply()`.

[Answer]:

## Question 6: Error handling in tool calls
If a tool call fails (e.g., the tool raises an exception), should the agent:
- **A. Catch the error, include it in the tool results, and let the model see it** ✓ Recommended
- B. Stop immediately and return an error response
- C. Retry the tool call
- D. Other (please describe)

**Why A:** `tool_reply()` accepts exceptions. The model can then explain the problem to the user or try a different approach.

[Answer]:

---

## Assumptions

Based on the given files and tests, I am assuming:

1. **Staff IDs are always uppercase E + 3 digits in the data**, but users may type them in any case (e.g., e012, E012).

2. **The refusal check is case-insensitive**: "Show me E012's claims" and "show me e012's claims" should both be refused.

3. **The agent uses the given helpers only**: `list_tools()`, `call_model()`, `call_tool()`, `tool_reply()`, `ai_step()`, `tool_step()` from `model_tools.py`.

4. **The agent returns exactly the dict structure shown in the tests**: reply, steps, ai_calls, input_tokens, output_tokens, total_tokens, and tool_results.

5. **LangGraph version is 1.2.16**: I will use the API as it exists in that version (StateGraph, add_node, add_edge, add_conditional_edges, compile, invoke).

6. **The agent is async**: because `answer()` is async and `call_model()` and `call_tool()` are both async.

7. **State mutations happen in nodes only**: edges return the name of the next node as a string; they do not modify state.

Please review these questions and assumptions. I'll write the requirements document once you've answered.
