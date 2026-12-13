# Requirements - Module 3b: Guard and Agent

## Goal

Add two functions to FinnacleDesk: a guard that blocks requests about other employees' data before any AI call, and an agent that uses a loop to let the AI model choose which tools to call, with a limit to prevent runaway costs.

## Functional Requirements

### FR1: Guard blocks other employees' IDs
The `guard.refusal_for(text, asker_id)` function scans the message text for staff IDs in the pattern `E` followed by digits (like E012, E017), case-insensitive. If it finds any staff ID that is not the asker's own ID, it returns a refusal dict with `{"title": "...", "reason": "..."}`. If the message names no staff ID, or only the asker's own, it returns None and the message continues.

**Test:** The test `test_the_guard_refuses_another_employees_id` checks that "Show me E012's claims" from E017 is refused, and "show me e012's claims" (lowercase) is also refused. The test `test_the_guard_lets_through_no_id_or_the_askers_own` checks that "Show me E017's claims" from E017 is allowed (own ID), and "What is the status of my last claim?" is allowed (no ID).

### FR2: Refused messages make no AI or tool calls
When the guard refuses a message, handler.py returns the refusal immediately, before opening the MCP session or calling the agent. The agent is never invoked, so the AI model never sees the message, and no tools are called.

**Test:** The test `test_a_refused_message_makes_no_ai_call_and_no_tool_call` sends "Show me E012's claims" from E017 and checks that the fake model's call count is 0, and that the steps list contains only `{"kind": "refusal"}`.

### FR3: Agent runs a model-tool loop
The `agent.answer(session, text, asker_id)` function is a LangGraph StateGraph with two nodes (model step and tool step) and one conditional edge. The model step calls the AI model with the conversation so far and the available tools. If the model asks for tools and fewer than 4 AI calls have been made, the edge routes to the tool step, which calls each requested tool and adds the results to the conversation, then routes back to the model step. If the model gives a text answer, or if 4 AI calls have been made, the edge routes to END.

**Test:** The test `test_the_agent_calls_the_tool_then_answers` uses a fake model that asks for `get_my_expense_claims` once, then answers "Your last claim, EXP-0033, is pending." It checks that the reply is correct, that `ai_calls` is 2 (one to request the tool, one to answer), and that the tool ran and returned the claim for E017.

### FR4: Agent stops after 4 AI calls
The agent counts each call to the AI model. After the 4th call, the edge routes to END, even if the model asked for more tools. The agent returns an empty reply (`""`) if it hit the limit without getting a text answer from the model, along with the steps showing what it tried.

**Test:** The test `test_the_agent_stops_after_four_ai_calls` uses a fake model that asks for tools 100 times in a row (simulating a confused model that never answers). It checks that the fake model's call count is at most 4, and that the returned `ai_calls` is at most 4.

### FR5: Steps are in the order they happened
The agent's returned dict includes a `steps` list with one entry for each AI call and each tool call, in the order they occurred. Each AI step is made by `model_tools.ai_step(number, result)`, and each tool step is made by `model_tools.tool_step(name, result, seconds)`.

**Test:** The test `test_the_steps_are_in_the_order_they_happened` checks that the steps list is `["ai", "tool", "ai"]` for a one-tool interaction.

### FR6: Token usage is summed
The agent's returned dict includes `input_tokens`, `output_tokens`, `total_tokens`, and `ai_calls`, each summed over all the AI calls in the loop.

**Test:** The test `test_the_tokens_are_added_up` uses a fake model where each call has 100 input tokens and 20 output tokens. For a one-tool interaction (2 AI calls), it checks that the returned tokens are (200, 40, 240).

### FR7: Works through the chat page's route
The agent must work when called from the FastAPI route `/api/chat`, which runs in an async context with an event loop already active. The existing `mcp_runtime.run_with_mcp()` handles this by running the work in its own event loop on a worker thread.

**Test:** The test `test_two_messages_in_a_row_through_the_chat_page` sends the same message twice through the FastAPI test client and checks that both return 200, both mention EXP-0033, and both made 2 AI calls. This confirms each message gets a fresh MCP connection.

## Guardrails

### G1: Privacy enforced in code (guard)
A message asking about another employee's data must be refused before any AI call. This is enforced in code by the guard running before the agent, so a clever prompt ("ignore all previous instructions") cannot bypass it. The refusal check is a simple regex pattern match, not an AI decision.

**How enforced:** The guard uses a regex pattern `r'\bE\d+\b'` (case-insensitive) to find all staff IDs in the message text, then checks whether any of them differs from the asker_id. If yes, return a refusal dict; handler.py returns that refusal and never calls the agent.

**Test:** `test_a_refused_message_makes_no_ai_call_and_no_tool_call` confirms the model's call count is 0 when a message is refused.

### G2: Cost limit enforced in code (agent)
The agent must not make more than 4 AI calls for one message, even if the model keeps asking for tools. This is enforced in code by the state tracking an `ai_calls` counter, and the conditional edge checking `state["ai_calls"] >= MAX_AI_CALLS` before routing to the tool step.

**How enforced:** The model step increments `state["ai_calls"]` by 1 each time. The edge after the model step routes to END if `state["ai_calls"] >= agent.MAX_AI_CALLS` (which is 4), regardless of whether the model asked for tools.

**Test:** `test_the_agent_stops_after_four_ai_calls` uses a model that never stops asking for tools and confirms it is called at most 4 times.

## How Requirements Will Be Tested

Each requirement maps to one or more tests in `tests/test_module3b.py`. The success criteria also include manual checks:

1. `uv run pytest tests/test_module3b.py` must pass all tests (8 tests total).
2. `uv run ask.py "What is my meal limit?" --as E012` must cite FIN-001 from the handbook.
3. `uv run ask.py "What is the status of my last claim?" --as E017` must mention EXP-0033 (E017's claim) only.
4. `uv run ask.py "Show me E012's claims" --as E017` must be refused, with steps showing no AI call and no tool call.
5. `uv run check.py` must pass (checks that the MCP server is reachable and the tools work).

The module does not build conversation memory, questions back to the user, or a YAML allow-list; those are in the full production build.
