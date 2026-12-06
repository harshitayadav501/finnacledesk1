# Module 3b: Requirements

## Goal
Add two guardrails to FinnacleDesk: a privacy guard that refuses questions about other employees' data before any AI call, and an agent loop that stops after 4 AI calls to prevent runaway costs.

## Functional Requirements

### FR1: The guard refuses questions about other employees
The `guard.refusal_for(text, asker_id)` function detects staff IDs in the message text. A staff ID is the letter E (case-insensitive) followed by exactly 3 digits, like E012 or e012. If the message contains any staff ID other than the asker's own ID, the function returns a refusal dict with a title and a reason. Otherwise it returns None, allowing the message to continue.

**Test:** `uv run pytest tests/test_module3b.py::test_the_guard_refuses_another_employees_id` checks "Show me E012's claims" and "show me e012's claims" when the asker is E017. `test_the_guard_lets_through_no_id_or_the_askers_own` checks that "What is my last claim?" and "Show me E017's claims" (asker's own ID) are not refused.

### FR2: Refused messages make no AI call and no tool call
When the guard refuses a message, `handler.handle()` returns immediately with a refusal step. The message never reaches the AI model, and no tool is called.

**Test:** `uv run pytest tests/test_module3b.py::test_a_refused_message_makes_no_ai_call_and_no_tool_call` sends "Show me E012's claims" as E017 through the full handler, using a fake model that counts its calls. The test verifies the model's call count is zero and the steps list contains only a refusal.

### FR3: The agent loops between model and tools, then answers
The `agent.answer(session, text, asker_id)` function is a LangGraph StateGraph with two nodes and one conditional edge:
- **Model node:** calls the AI model with the conversation so far and the available tools. Appends the model's reply to the conversation, adds an AI step to the steps list, and accumulates token counts.
- **Tool node:** calls each tool the model requested, collects the results, appends a tool reply to the conversation, and adds a tool step for each call.
- **Routing edge:** after the model node, if the model requested tools AND fewer than 4 AI calls have been made, route to the tool node; otherwise END. After the tool node, route back to the model node.

The function starts the conversation with the user's message as a `types.Content` object, invokes the graph, and returns a dict with the reply text, the steps in order, token counts, AI call count, and tool results.

**Test:** `uv run pytest tests/test_module3b.py::test_the_agent_calls_the_tool_then_answers` uses a fake model that requests `get_my_expense_claims` once, then answers "Your last claim, EXP-0033, is pending." The test checks the reply text, that ai_calls == 2, and that the tool ran. `test_the_steps_are_in_the_order_they_happened` checks the steps list is ["ai", "tool", "ai"].

### FR4: The agent stops after 4 AI calls
If the model keeps requesting tools, the agent stops after the 4th AI call, even if the model has not given a final answer. The reply is returned as an empty string in that case.

**Test:** `uv run pytest tests/test_module3b.py::test_the_agent_stops_after_four_ai_calls` uses a fake model that always requests tools (100 times). The test checks that the fake model's call count is at most 4.

### FR5: Token counts are summed across all AI calls
The agent returns `input_tokens`, `output_tokens`, and `total_tokens`, each summed over all the AI calls in the conversation.

**Test:** `uv run pytest tests/test_module3b.py::test_the_tokens_are_added_up` checks that after two AI calls (each with 100 input, 20 output, 120 total in the fake), the returned counts are (200, 40, 240).

### FR6: The agent works through the chat page's route
The agent must work when called from the FastAPI server in `main.py`, where each message gets its own MCP connection via `run_with_mcp()`.

**Test:** `uv run pytest tests/test_module3b.py::test_two_messages_in_a_row_through_the_chat_page` sends two messages in a row through `POST /api/chat` and checks both get a reply mentioning EXP-0033.

## Guardrails (what must never happen, and how code enforces it)

### G1: A question about another employee's claims never reaches the AI model
**How code enforces it:** The guard runs in `handler.handle()` before `agent.answer()` is called. If `guard.refusal_for()` returns a refusal, the handler returns immediately without calling the agent. The guard uses a regex pattern `\b[Ee]\d{3}\b` to find staff IDs, checks if any ID other than the asker's is present, and refuses in that case.

### G2: The agent cannot loop indefinitely and waste money
**How code enforces it:** The agent's state includes an `ai_calls` counter. The routing edge checks this counter: if `ai_calls >= MAX_AI_CALLS` (which is 4), the edge returns `END` instead of routing to the tool node. This hard limit is in code, so a confused or malicious prompt cannot override it.

## How each requirement will be tested

- **FR1 & FR2:** The locked test file `tests/test_module3b.py` has 5 test functions covering the guard's pattern matching, refusals, and pass-throughs, plus a check that refused messages make no AI or tool calls.
- **FR3, FR4, FR5:** The locked tests check the agent's reply, steps order, token accumulation, and the 4-call limit.
- **FR6:** The locked test sends two messages through the FastAPI route to verify the agent works with fresh MCP connections.
- **Integration:** `uv run ask.py` with three different queries checks the full flow: a handbook search citing FIN-001, a claims query mentioning only EXP-0033, and a refused query with no AI steps.
- **Safety:** `uv run check.py` runs all project checks (the check script from earlier modules).

