"""Extra test for the 4-call limit edge case.

This test verifies that when the agent hits the 4-call limit without getting a reply,
it returns a clear message to the user. It also verifies that the tool requested by
the fourth AI call is not executed.
"""

import pytest
from google.genai import types

import agent
import model_tools
from mcp_runtime import run_with_mcp


class ModelThatOnlyRequestsTools:
    """A model that always requests tools, never gives a text answer."""
    
    def __init__(self):
        self.calls = 0
    
    async def __call__(self, contents, tools):
        self.calls += 1
        call = types.FunctionCall(name="get_my_expense_claims", args={}, id=f"call-{self.calls}")
        content = types.Content(role="model", parts=[types.Part(function_call=call)])
        return {
            "content": content,
            "text": "",  # No text, only tool requests
            "tool_calls": [call],
            "usage_metadata": {"input_tokens": 100, "output_tokens": 20, "total_tokens": 120},
            "seconds": 0.01
        }


@pytest.fixture
def install_tool_only_model(monkeypatch):
    model = ModelThatOnlyRequestsTools()
    monkeypatch.setattr(model_tools, "call_model", model)
    monkeypatch.setattr(agent, "call_model", model, raising=False)
    return model


def test_four_calls_with_no_reply_returns_limit_message(install_tool_only_model):
    """When the agent hits the 4-call limit without getting a reply, it returns a clear message."""
    model = install_tool_only_model
    result = run_with_mcp(lambda session: agent.answer(session, "What's the status?", "E017"))
    
    # Verify exactly 4 AI calls happened
    assert result["ai_calls"] == 4, "Should make exactly 4 AI calls"
    assert model.calls == 4, "The model should have been called exactly 4 times"
    
    # Verify the reply mentions the limit
    assert result["reply"], "Should have a reply even when limit is hit"
    assert "processing limit" in result["reply"].lower(), "Should mention the processing limit"
    
    # Verify exactly 4 AI steps (and no 5th call)
    ai_steps = [s for s in result["steps"] if s["kind"] == "ai"]
    assert len(ai_steps) == 4, "Should have exactly 4 AI steps"
    
    # Verify only 3 tool executions (the first 3 calls request tools, then those execute)
    # The 4th call requests a tool but it's not executed
    tool_steps = [s for s in result["steps"] if s["kind"] == "tool"]
    assert len(tool_steps) == 3, "Should have only 3 tool executions (4th call's tool is not executed)"
    
    # Verify the step order: ai, tool, ai, tool, ai, tool, ai (no tool after 4th ai)
    step_kinds = [s["kind"] for s in result["steps"]]
    assert step_kinds == ["ai", "tool", "ai", "tool", "ai", "tool", "ai"], (
        "Steps should be: ai, tool, ai, tool, ai, tool, ai (the 4th AI call's tool is not executed)"
    )
    
    # Verify tool_results has only 3 entries (from the 3 executed tools)
    assert len(result["tool_results"]) == 3, "Should have 3 tool results (4th call's tool not executed)"
