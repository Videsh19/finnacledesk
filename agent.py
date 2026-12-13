"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import StateGraph, START, END
from mcp import ClientSession

from model_tools import call_model, call_tool, tool_reply, ai_step, tool_step as make_tool_step, list_tools

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class State(TypedDict):
    """The agent's state, updated by each step."""
    conversation: list[types.Content]  # Gemini conversation history
    tools: list[dict]  # MCP tool definitions
    asker_id: str  # Who is asking
    session: ClientSession  # MCP session for calling tools
    steps: list[dict]  # "What I did" entries for the UI
    ai_calls: int  # Count of AI calls made
    input_tokens: int  # Total input tokens
    output_tokens: int  # Total output tokens
    total_tokens: int  # Total tokens
    tool_results: list[dict]  # Tool results for citation extraction
    reply: str  # Final text answer


async def model_step(state: State) -> State:
    """Call the AI model with the conversation and tools. Update state with the result."""
    result = await call_model(state["conversation"], state["tools"])
    
    # Increment AI call counter
    state["ai_calls"] += 1
    
    # Append the model's reply to the conversation
    state["conversation"].append(result["content"])
    
    # Add token usage
    usage = result["usage_metadata"]
    state["input_tokens"] += usage["input_tokens"]
    state["output_tokens"] += usage["output_tokens"]
    state["total_tokens"] += usage["total_tokens"]
    
    # Add step for the UI
    state["steps"].append(ai_step(state["ai_calls"], result))
    
    # Store the text reply if the model gave one
    if result["text"]:
        state["reply"] = result["text"]
    
    return state


async def tools_node(state: State) -> State:
    """Call the tools the model requested. Update state with results."""
    # Get the last message (the model's request)
    last_message = state["conversation"][-1]
    
    # Extract tool calls from the message
    tool_calls = [p.function_call for p in last_message.parts if p.function_call]
    
    # Call each tool and collect results
    calls_and_results = []
    for call in tool_calls:
        start = time.time()
        try:
            result = await call_tool(state["session"], call.name, call.args, state["asker_id"])
            # Record successful tool result
            state["tool_results"].append({"name": call.name, "data": result})
        except Exception as e:
            # Record the error
            result = e
        
        seconds = time.time() - start
        
        # Add step for the UI (handles both success and failure)
        state["steps"].append(make_tool_step(call.name, result, seconds))
        
        # Collect for the tool reply message
        calls_and_results.append((call, result))
    
    # Build the tool reply message for Gemini
    reply_msg = tool_reply(calls_and_results)
    state["conversation"].append(reply_msg)
    
    return state


def should_continue(state: State) -> str:
    """Decide where to go after the model step: to tools, or END.
    
    This is the routing edge. It only returns a string; it does not modify state.
    LangGraph ignores any state changes made in an edge function.
    """
    # Enforce the 4-call limit
    if state["ai_calls"] >= MAX_AI_CALLS:
        return END
    
    # Check if the model asked for tools
    last_message = state["conversation"][-1]
    has_tool_calls = any(p.function_call for p in last_message.parts)
    
    if has_tool_calls:
        return "tools"
    else:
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
    # Get the available tools from the MCP server
    tools = await list_tools(session)
    
    # Build the initial state
    initial_state: State = {
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "tools": tools,
        "asker_id": asker_id,
        "session": session,
        "steps": [],
        "ai_calls": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "tool_results": [],
        "reply": "",
    }
    
    # Build the LangGraph agent
    graph = StateGraph(State)
    
    # Add the two nodes: model step and tool step
    graph.add_node("model", model_step)
    graph.add_node("tools", tools_node)
    
    # Add edges: start -> model, model -> (tools or END), tools -> model
    graph.add_edge(START, "model")
    graph.add_conditional_edges("model", should_continue, {"tools": "tools", END: END})
    graph.add_edge("tools", "model")
    
    # Compile and run
    app = graph.compile()
    final_state = await app.ainvoke(initial_state)
    
    # Return the result in the shape handler.py expects
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
