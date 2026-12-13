# Execution Plan - Module 3b: Guard and Agent

## Files to Change

### 1. guard.py
**Current state:** Empty `refusal_for()` function that raises NotImplementedError.

**Changes:**
- Import `re` for regex matching.
- Implement `refusal_for(text, asker_id)`:
  - Use regex pattern `r'\bE\d+\b'` with `re.IGNORECASE` to find all staff IDs in the text.
  - Check if any found ID differs from `asker_id` (case-insensitive comparison).
  - If yes, return `{"title": "Access restricted", "reason": "You can only view your own claims."}`.
  - If no, return `None`.

**Why this order:** The guard is simpler (one function, 10 lines) and has no dependencies on other code. Building it first lets us test the refusal path immediately.

### 2. agent.py
**Current state:** Empty `answer()` function that raises NotImplementedError. `MAX_AI_CALLS = 4` is already defined.

**Changes:**
- Import `TypedDict`, `Annotated` from typing, and `StateGraph`, `START`, `END` from langgraph.graph.
- Import `call_model`, `call_tool`, `tool_reply`, `ai_step`, `tool_step`, `list_tools` from model_tools.
- Define a `State` TypedDict with:
  - `conversation`: list of Gemini Content objects
  - `tools`: list of tool definitions
  - `asker_id`: string
  - `steps`: list of step dicts
  - `ai_calls`: int (count of AI calls made)
  - `input_tokens`, `output_tokens`, `total_tokens`: ints
  - `tool_results`: list of `{"name": str, "data": any}` dicts
  - `reply`: string (final text answer)
- Implement `model_step(state: State) -> State`:
  - Call `call_model(state["conversation"], state["tools"])`.
  - Increment `state["ai_calls"]` by 1.
  - Append the model's reply Content to `state["conversation"]`.
  - Add token counts to the state's totals.
  - Append `ai_step(state["ai_calls"], result)` to `state["steps"]`.
  - If the model returned text, store it in `state["reply"]`.
  - Return the updated state.
- Implement `tool_step(state: State) -> State`:
  - For each tool call in the last message's parts:
    - Call `call_tool(session, name, arguments, state["asker_id"])`.
    - Record the result (or error if it failed) in `state["tool_results"]`.
    - Append `tool_step(name, result, seconds)` to `state["steps"]`.
  - Build the tool reply message with `tool_reply(calls_and_results)`.
  - Append that message to `state["conversation"]`.
  - Return the updated state.
- Implement `should_continue(state: State) -> str`:
  - If `state["ai_calls"] >= MAX_AI_CALLS`, return `END`.
  - Get the last message from `state["conversation"]`.
  - If it has tool calls (function_call parts), return `"tools"`.
  - Otherwise return `END`.
- Implement `answer(session, text, asker_id)`:
  - Get the tools with `await list_tools(session)`.
  - Build the initial state with the user's message as the conversation start.
  - Create a `StateGraph(State)`.
  - Add nodes: `graph.add_node("model", model_step)` and `graph.add_node("tools", tool_step)`.
  - Add edges: `graph.add_edge(START, "model")`, `graph.add_conditional_edges("model", should_continue)`, `graph.add_edge("tools", "model")`.
  - Compile: `app = graph.compile()`.
  - Invoke: `final = await app.ainvoke(initial_state)`.
  - Return the dict with reply, steps, ai_calls, tokens, tool_results.

**Why this order:** The agent depends on the helper functions in model_tools.py (which are given) and the MCP session (which mcp_runtime.py provides). It's the last piece.

## Tests to Write

No new test files. The locked test file `tests/test_module3b.py` already has 8 tests covering all requirements. I will not change that file.

## What I Will Not Do

1. **Conversation memory**: The agent starts each message with a fresh conversation containing only the user's question. Memory across messages is in the full production build.

2. **Questions back to the user**: The agent does not ask clarifying questions; it answers from the tools or says it cannot answer. Clarification is in the full build.

3. **YAML allow-list**: The agent does not filter which tools the model can request. An allow-list that restricts tools per employee role is in the full build.

4. **Custom error messages per tool failure**: Tool failures are recorded in the steps with their error text truncated to 120 characters (as `tool_step()` already does). Custom handling per tool type is out of scope.

5. **Partial ID matching**: The guard only matches the exact pattern `E` followed by digits (like E012), case-insensitive. It does not match "employee 012" or "staff 012" without the E prefix.

6. **Logging and monitoring**: The agent does not log each tool call or AI call beyond what LangSmith tracing already captures. Production logging is out of scope.

## Summary

Two files change: `guard.py` (10 lines) and `agent.py` (~100 lines). The guard is a regex check; the agent is a LangGraph StateGraph with two nodes and one conditional edge. The existing test file has 8 tests that will verify all requirements. No new tests are needed.
