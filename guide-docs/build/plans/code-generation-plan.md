# Module 3b: Code Generation Plan

## Overview
This plan implements the guard and the agent in two files. Each step includes what to write and why, with checkboxes to track progress.

---

## Part 1: The Guard (`guard.py`)

### Step 1: Import the regex module
- [x] Add `import re` at the top of `guard.py`

**Why:** We need regex to find staff ID patterns in the message text.

### Step 2: Implement `refusal_for()` function
- [x] Define the staff ID pattern: `r'\b[Ee]\d{3}\b'` (word boundary, E or e, exactly 3 digits, word boundary)
- [x] Use `re.findall(pattern, text)` to extract all staff IDs from the message
- [x] Convert asker_id to uppercase for comparison
- [x] Loop through found IDs: if any ID (uppercased) differs from asker_id, return refusal dict
- [x] If loop completes without finding other IDs, return `None`
- [x] Refusal dict has keys: `"title": "Access denied"` and `"reason": "You can only view your own information."`

**Why:** The pattern `\b[Ee]\d{3}\b` matches E012 or e012 but not partial matches. Converting to uppercase for comparison makes it case-insensitive. Returning None lets the message continue; returning a dict stops it.

---

## Part 2: The Agent (`agent.py`)

### Step 3: Add imports
- [x] Import: `import time` (for timing tool calls)
- [x] Import: `from typing import TypedDict` (for the state type)
- [x] Import: `from langgraph.graph import StateGraph, END` (the graph builder)
- [x] Import: `from google.genai import types` (for Content and Part)
- [x] Import: `from model_tools import list_tools, call_model, call_tool, tool_reply, ai_step, tool_step`

**Why:** These are all the pieces we need: LangGraph for the state machine, the Gemini types for messages, the helpers for calling the model and tools.

### Step 4: Define the State TypedDict
- [x] Create a `State` class that inherits from `TypedDict`
- [x] Fields: `conversation` (list), `tools` (list), `asker_id` (str), `session` (ClientSession), `reply` (str), `steps` (list), `tool_calls` (list), `ai_calls` (int), `input_tokens` (int), `output_tokens` (int), `total_tokens` (int), `tool_results` (list)

**Why:** LangGraph needs a typed state definition. These fields hold everything we need to track: the conversation for the model, the tools, who's asking, the MCP session, accumulators for the response, and the tool calls from the last AI response.

### Step 5: Implement the model step
- [x] Define `async def model_step(state: State) -> State:`
- [x] Call `result = await call_model(state["conversation"], state["tools"])`
- [x] Append `result["content"]` to `state["conversation"]`
- [x] Increment `state["ai_calls"]` by 1
- [x] Append `ai_step(state["ai_calls"], result)` to `state["steps"]`
- [x] Add `result["usage_metadata"]["input_tokens"]` to `state["input_tokens"]` (and similarly for output and total)
- [x] If `result["text"]` is not empty, store it in `state["reply"]`
- [x] Store `result["tool_calls"]` in `state["tool_calls"]`
- [x] Return `state`

**Why:** This node does one AI call. It updates the conversation (append the model's reply), tracks the call count and tokens, records what happened in the steps list, and saves the reply text if one was given. The tool_calls list is saved for the routing edge to check.

### Step 6: Implement the tool step
- [x] Define `async def tool_step(state: State) -> State:`
- [x] Create an empty list `calls_and_results = []`
- [x] Loop through each `call` in `state["tool_calls"]`:
  - [x] Record start time: `start = time.time()`
  - [x] Try to call the tool: `result = await call_tool(state["session"], call.name, dict(call.args), state["asker_id"])`
  - [x] Except any exception: `result = exception`
  - [x] Calculate elapsed time: `seconds = round(time.time() - start, 2)`
  - [x] Append `tool_step(call.name, result, seconds)` to `state["steps"]`
  - [x] Append `{"name": call.name, "data": result}` to `state["tool_results"]`
  - [x] Append `(call, result)` to `calls_and_results`
- [x] After the loop, build the tool reply: `reply = tool_reply(calls_and_results)`
- [x] Append `reply` to `state["conversation"]`
- [x] Clear `state["tool_calls"]` (set to empty list)
- [x] Return `state`

**Why:** This node handles all requested tools. For each one, we call it (catching errors), time it, record what happened in steps and tool_results, and collect the results. Then we turn the results into a Gemini message and add it to the conversation. Clearing tool_calls prevents the routing edge from looping back incorrectly.

### Step 7: Implement the routing edge
- [x] Define `def route_after_model(state: State) -> str:`
- [x] If `state["ai_calls"] >= MAX_AI_CALLS`: return `END`
- [x] Elif `state["tool_calls"]`: return `"tool_step"`
- [x] Else: return `END`

**Why:** The routing logic decides what happens after the model responds. If we've hit the 4-call limit, stop (even if the model requested tools—this is point 5 from the student's requirements). If the model requested tools and we're under the limit, go to the tool step. Otherwise (the model gave a final answer), stop.

### Step 8: Implement the `answer()` function
- [x] Define `async def answer(session: ClientSession, text: str, asker_id: str) -> dict:`
- [x] Get the tools: `tools = await list_tools(session)`
- [x] Create the initial state dict with:
  - [x] `conversation`: one Content with role="user" and the text as a Part
  - [x] `tools`: the tools list
  - [x] `asker_id`: the asker_id parameter
  - [x] `session`: the session parameter
  - [x] Empty/zero values for: `reply=""`, `steps=[]`, `tool_calls=[]`, `ai_calls=0`, `input_tokens=0`, `output_tokens=0`, `total_tokens=0`, `tool_results=[]`
- [x] Build the graph:
  - [x] `builder = StateGraph(State)`
  - [x] `builder.add_node("model_step", model_step)`
  - [x] `builder.add_node("tool_step", tool_step)`
  - [x] `builder.set_entry_point("model_step")`
  - [x] `builder.add_conditional_edges("model_step", route_after_model)`
  - [x] `builder.add_edge("tool_step", "model_step")`
  - [x] `graph = builder.compile()`
- [x] Invoke the graph: `final_state = await graph.ainvoke(initial_state)`
- [x] Return a dict with keys: `reply`, `steps`, `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`, `tool_results` (all taken from `final_state`)

**Why:** This function is the entry point. It gets the available tools, sets up the initial state with the user's message, builds and compiles the graph, runs it, and returns the results in the shape handler.py expects.

---

## Part 3: Testing

### Step 9: Run the unit tests
- [x] Execute: `uv run pytest tests/test_module3b.py -v`
- [x] Verify all tests pass
- [x] Copy the summary line for the checklist

**Why:** The locked tests check all the core behavior: guard refusals, agent loop, steps order, token accumulation, and the 4-call limit.

### Step 10: Run integration test 1
- [x] Execute: `uv run ask.py "What is my meal limit?" --as E012`
- [x] Verify the response cites FIN-001
- [x] Copy relevant output for the checklist

**Why:** This tests the full flow through ask.py with a handbook search.

### Step 11: Run integration test 2
- [x] Execute: `uv run ask.py "What is the status of my last claim?" --as E017`
- [x] Verify the response mentions EXP-0033 (E017's claim) only
- [x] Copy relevant output for the checklist

**Why:** This tests the agent calling the claims tool for the right employee.

### Step 12: Run integration test 3
- [x] Execute: `uv run ask.py "Show me E012's claims" --as E017`
- [x] Verify the message is refused
- [x] Verify the steps show no AI call and no tool call
- [x] Copy relevant output for the checklist

**Why:** This verifies the guard works: the refusal happens before any AI or tool call.

### Step 13: Run the safety check
- [x] Execute: `uv run check.py`
- [x] Verify every line passes
- [x] Copy the output for the checklist

**Why:** This runs all project checks from earlier modules to ensure nothing broke.

---

## Summary

**Total steps:** 13  
**Files to modify:** 2 (`guard.py`, `agent.py`)  
**New files:** 0  
**Tests to run:** 5 (unit, 3 integration, safety)

**After all checkboxes are ticked:** The module is ready for the student's manual checks and the Finish stage.
