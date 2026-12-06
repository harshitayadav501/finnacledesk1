# Module 3b: Execution Plan

## Overview
This module implements two functions: `guard.refusal_for()` in `guard.py` and `agent.answer()` in `agent.py`. No other files will be modified. The guard provides privacy protection by refusing questions about other employees before any AI call. The agent provides cost protection by limiting the conversation to 4 AI calls maximum.

## Files to Change (in order)

### 1. `guard.py`
**What changes:** Replace the `NotImplementedError` in `refusal_for()` with the implementation.

**Implementation approach:**
- Use regex pattern `r'\b[Ee]\d{3}\b'` to find all staff IDs in the text (the pattern matches word boundaries, so "E012" or "e012" but not "1E012" or "E0123")
- Extract all matches from the message text
- Check if any matched ID (uppercased for comparison) differs from the asker_id
- If yes: return `{"title": "Access denied", "reason": "You can only view your own information."}`
- If no: return `None`

**Why this order:** The guard is simpler and has no dependencies. Building it first lets us verify the privacy guardrail works before tackling the agent's complexity.

### 2. `agent.py`
**What changes:** Replace the `NotImplementedError` in `answer()` with a LangGraph StateGraph implementation.

**Implementation approach:**

**State structure** (TypedDict):
- `conversation`: list of `types.Content` objects (the message history for the model)
- `tools`: list of tool dicts (from `list_tools(session)`)
- `asker_id`: string (who is asking, for tool calls)
- `session`: the MCP ClientSession (needed for tool calls)
- `reply`: string (the model's final answer text)
- `steps`: list of dicts (the "What I did" records, in order)
- `ai_calls`: int (count of AI calls made so far)
- `input_tokens`, `output_tokens`, `total_tokens`: ints (accumulated across AI calls)
- `tool_results`: list of dicts with "name" and "data" (for handler.py's citations)

**Model node** (`model_step`):
1. Call `await call_model(state["conversation"], state["tools"])`
2. Append the returned `content` to `state["conversation"]`
3. Increment `state["ai_calls"]` by 1
4. Add `ai_step(state["ai_calls"], result)` to `state["steps"]`
5. Accumulate the usage metadata into the token counters
6. If the result has a text reply (not just tool requests), store it in `state["reply"]`
7. Store the `tool_calls` list in state (for the routing edge to check)
8. Return the modified state

**Tool node** (`tool_step`):
1. For each tool call in `state["tool_calls"]`:
   - Time the call with `time.time()`
   - Call `await call_tool(state["session"], call.name, dict(call.args), state["asker_id"])`
   - Catch any exception and store it as the result
   - Add `tool_step(call.name, result, seconds)` to `state["steps"]`
   - Append `{"name": call.name, "data": result}` to `state["tool_results"]`
2. Build the tool reply message with `tool_reply(calls_and_results)` and append it to `state["conversation"]`
3. Clear `state["tool_calls"]` (they've been handled)
4. Return the modified state

**Routing edge** (`route_after_model`):
- If `state["ai_calls"] >= MAX_AI_CALLS`: return `END` (hit the limit)
- Elif `state["tool_calls"]`: return `"tool_step"` (model requested tools)
- Else: return `END` (model gave a final answer)

**Graph structure:**
1. Create `StateGraph(State)` where State is the TypedDict
2. Add nodes: `.add_node("model_step", model_step)` and `.add_node("tool_step", tool_step)`
3. Set entry point: `.set_entry_point("model_step")`
4. Add conditional edge: `.add_conditional_edges("model_step", route_after_model)` (the values "tool_step" and END are the destinations)
5. Add edge: `.add_edge("tool_step", "model_step")` (after tools, go back to the model)
6. Compile: `graph = builder.compile()`

**Invocation:**
1. Get the tools: `tools = await list_tools(session)`
2. Build initial state with the user's message: `conversation=[types.Content(role="user", parts=[types.Part(text=text)])]`, plus empty accumulators
3. Invoke: `final_state = await graph.ainvoke(initial_state)`
4. Return dict with `reply`, `steps`, `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`, `tool_results` from final_state

**Why this order:** The agent depends on the guard's concept (privacy checks happen first), so building it second makes logical sense. It's also more complex, so having the simpler guard done first builds confidence.

## Tests to Run

After implementing both functions, run these in order:

1. **Unit tests:** `uv run pytest tests/test_module3b.py -v`
   - Checks guard refusals and pass-throughs
   - Checks agent loop, steps order, token accumulation, 4-call limit
   - Checks integration through the FastAPI route

2. **Integration test 1:** `uv run ask.py "What is my meal limit?" --as E012`
   - Should cite FIN-001 from the handbook

3. **Integration test 2:** `uv run ask.py "What is the status of my last claim?" --as E017`
   - Should mention only EXP-0033 (E017's claim)

4. **Integration test 3:** `uv run ask.py "Show me E012's claims" --as E017`
   - Should be refused with no AI call and no tool call

5. **Safety check:** `uv run check.py`
   - Runs all project checks from earlier modules

## What Will NOT Be Done

Following the module scope and the student's explicit instructions:

- **No conversation memory across messages:** Each message is independent. The full build has memory; this module does not.
- **No questions back to the user:** If the model needs clarification, it answers with what it has. The full build can ask follow-ups; this module does not.
- **No YAML allow-list for approved employee pairs:** The guard refuses all cross-employee queries. The full build has an allow-list (e.g., managers can see their reports' claims); this module does not.
- **No modifications to given files:** `mcp_runtime.py`, `model_tools.py`, `handler.py` remain unchanged.
- **No modifications to locked tests:** `tests/test_module3b.py` remains unchanged. If we add tests, they go in a new file.
- **No new dependencies:** LangGraph 1.2.16 is already pinned in `pyproject.toml`.

## Explicit Coverage of Student's 8 Points

1. ✓ **Only implement `guard.refusal_for()` and `agent.answer()`** — These are the only two functions that change.
2. ✓ **Do not modify given files or tests** — `mcp_runtime.py`, `model_tools.py`, `handler.py`, and `tests/test_module3b.py` remain unchanged.
3. ✓ **Guard refuses before AI/tool calls** — `guard.py` runs first in `handler.handle()` and returns `None` or a refusal dict; handler returns immediately on refusal.
4. ✓ **Agent makes at most 4 AI calls** — The routing edge checks `ai_calls >= MAX_AI_CALLS` (4) and returns `END` if the limit is hit.
5. ✓ **If 4th call requests tools, stop without executing** — The routing edge checks the limit BEFORE checking if tools were requested, so at 4 calls it goes to `END` even if `tool_calls` is non-empty.
6. ✓ **Preserve steps in execution order** — Each node appends its step dict to `state["steps"]` as it runs; the model node adds AI steps, the tool node adds tool steps, and the final `steps` list reflects the actual order.
7. ✓ **Use existing helpers** — The agent uses `list_tools()`, `call_model()`, `call_tool()`, `tool_reply()`, `ai_step()`, `tool_step()` from `model_tools.py`, and the MCP session comes from `mcp_runtime.run_with_mcp()`.
8. ✓ **Use LangGraph 1.2.16** — The plan uses `StateGraph`, `add_node`, `add_edge`, `add_conditional_edges`, `set_entry_point`, `compile`, and `ainvoke`, all part of LangGraph 1.2.16's API.

## Summary

**Files changed:** 2 (`guard.py`, `agent.py`)  
**Tests added:** 0 (using the locked tests only)  
**Dependencies added:** 0 (LangGraph already pinned)  
**Units of work:** 2 (guard, then agent)
