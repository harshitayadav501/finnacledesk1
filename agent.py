"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import StateGraph, END
from mcp import ClientSession

from model_tools import list_tools, call_model, call_tool, tool_reply, ai_step, tool_step as make_tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class State(TypedDict):
    """The agent's state: conversation, tools, tracking, and accumulators."""
    conversation: list
    tools: list
    asker_id: str
    session: ClientSession
    reply: str
    steps: list
    tool_calls: list
    ai_calls: int
    input_tokens: int
    output_tokens: int
    total_tokens: int
    tool_results: list


async def model_step(state: State) -> State:
    """Call the AI model with the conversation and tools, update state with the response."""
    result = await call_model(state["conversation"], state["tools"])
    
    # Append the model's reply to the conversation
    state["conversation"].append(result["content"])
    
    # Track the call count
    state["ai_calls"] += 1
    
    # Record what happened
    state["steps"].append(ai_step(state["ai_calls"], result))
    
    # Accumulate token counts
    state["input_tokens"] += result["usage_metadata"]["input_tokens"]
    state["output_tokens"] += result["usage_metadata"]["output_tokens"]
    state["total_tokens"] += result["usage_metadata"]["total_tokens"]
    
    # Save the reply text if one was given
    if result["text"]:
        state["reply"] = result["text"]
    # If we hit the limit without a reply, set a clear message
    elif state["ai_calls"] >= MAX_AI_CALLS and not state["reply"]:
        state["reply"] = "I've reached the processing limit for this request. Please try asking in a more specific way."
    
    # Save the tool calls for the routing edge
    state["tool_calls"] = result["tool_calls"]
    
    return state


async def tools_step(state: State) -> State:
    """Call all requested tools, update state with the results."""
    calls_and_results = []
    
    for call in state["tool_calls"]:
        start = time.time()
        try:
            result = await call_tool(state["session"], call.name, dict(call.args), state["asker_id"])
        except Exception as e:
            result = e
        
        seconds = round(time.time() - start, 2)
        
        # Record what happened
        state["steps"].append(make_tool_step(call.name, result, seconds))
        
        # Save for handler's citations
        state["tool_results"].append({"name": call.name, "data": result})
        
        # Collect for the tool reply message
        calls_and_results.append((call, result))
    
    # Build the tool reply message and append to conversation
    reply = tool_reply(calls_and_results)
    state["conversation"].append(reply)
    
    # Clear the tool calls (they've been handled)
    state["tool_calls"] = []
    
    return state


def route_after_model(state: State) -> str:
    """Decide where to go after the model responds: tools, or end."""
    # Check the limit first (even if the model requested tools)
    if state["ai_calls"] >= MAX_AI_CALLS:
        return END
    
    # If the model requested tools and we're under the limit, go to tools
    if state["tool_calls"]:
        return "tools_step"
    
    # Otherwise (the model gave a final answer), stop
    return END


async def answer(session: ClientSession, text: str, asker_id: str) -> dict:
    """Answer one message with a LangGraph StateGraph: a model step, a tool step, and a routing edge.

    Start the conversation with the employee's message:
        [types.Content(role="user", parts=[types.Part(text=text)])]
    After the model step, the edge goes to the tool step if the model asked for tools (and fewer
    than MAX_AI_CALLS calls have been made), otherwise it ends. After the tool step, go back to the
    model. Change state only inside the steps; LangGraph ignores state changed in an edge.

    Return a dict with:
    - reply: the model's final text ("" if it stopped at the limit without one);
    - steps: the "What I did" lines in the order they happened (use ai_step() and tool_step());
    - ai_calls, input_tokens, output_tokens, total_tokens: summed over the AI calls;
    - tool_results: a list of {"name": tool name, "data": what the tool returned}.
    """
    # Get the available tools
    tools = await list_tools(session)
    
    # Build the initial state
    initial_state = State(
        conversation=[types.Content(role="user", parts=[types.Part(text=text)])],
        tools=tools,
        asker_id=asker_id,
        session=session,
        reply="",
        steps=[],
        tool_calls=[],
        ai_calls=0,
        input_tokens=0,
        output_tokens=0,
        total_tokens=0,
        tool_results=[],
    )
    
    # Build the graph
    builder = StateGraph(State)
    builder.add_node("model_step", model_step)
    builder.add_node("tools_step", tools_step)
    builder.set_entry_point("model_step")
    builder.add_conditional_edges("model_step", route_after_model)
    builder.add_edge("tools_step", "model_step")
    graph = builder.compile()
    
    # Run the graph
    final_state = await graph.ainvoke(initial_state)
    
    # Return the results
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
