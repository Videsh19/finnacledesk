# Code Generation Plan - Module 3b

## Step 1: Implement guard.refusal_for()
- [x] Import `re` at the top of `guard.py`.
- [x] Replace the `refusal_for()` function body:
  - Find all staff IDs in `text` using `re.findall(r'\bE\d+\b', text, re.IGNORECASE)`.
  - For each found ID, compare it to `asker_id` (case-insensitive).
  - If any ID differs from `asker_id`, return `{"title": "Access restricted", "reason": "You can only view your own claims."}`.
  - Otherwise return `None`.

## Step 2: Set up agent.py imports and State
- [x] Import `TypedDict`, `Annotated` from `typing`.
- [x] Import `StateGraph`, `START`, `END` from `langgraph.graph`.
- [x] Import `call_model`, `call_tool`, `tool_reply`, `ai_step`, `tool_step`, `list_tools` from `model_tools`.
- [x] Import `types` from `google.genai` for Content and Part types.
- [x] Import `time` for timing tool calls.
- [x] Define `State` as a TypedDict with these fields:
  - `conversation`: list (Gemini Content objects)
  - `tools`: list (tool definitions from MCP)
  - `asker_id`: str
  - `steps`: list (step dicts for the UI)
  - `ai_calls`: int (count of AI calls made)
  - `input_tokens`: int
  - `output_tokens`: int
  - `total_tokens`: int
  - `tool_results`: list (dicts with name and data)
  - `reply`: str (final text answer)

## Step 3: Implement model_step()
- [x] Define `async def model_step(state: State) -> State`.
- [x] Call `result = await call_model(state["conversation"], state["tools"])`.
- [x] Increment `state["ai_calls"]` by 1.
- [x] Append `result["content"]` to `state["conversation"]`.
- [x] Add `result["usage_metadata"]` values to `state["input_tokens"]`, `state["output_tokens"]`, `state["total_tokens"]`.
- [x] Append `ai_step(state["ai_calls"], result)` to `state["steps"]`.
- [x] If `result["text"]` is not empty, set `state["reply"] = result["text"]`.
- [x] Return `state`.

## Step 4: Implement tool_step()
- [x] Define `async def tool_step(state: State) -> State`.
- [x] Get the last message from `state["conversation"]` (index -1).
- [x] Extract tool calls from its parts: `[p.function_call for p in message.parts if p.function_call]`.
- [x] For each tool call:
  - Record start time with `time.time()`.
  - Try calling `result = await call_tool(state["session"], call.name, call.args, state["asker_id"])`.
  - If successful, append `{"name": call.name, "data": result}` to `state["tool_results"]`.
  - If it raises an exception, store the exception as the result.
  - Calculate seconds as `time.time() - start`.
  - Append `tool_step(call.name, result, seconds)` to `state["steps"]`.
  - Add `(call, result)` to a list for the tool reply.
- [x] Build the tool reply message: `reply_msg = tool_reply(calls_and_results)`.
- [x] Append `reply_msg` to `state["conversation"]`.
- [x] Return `state`.

## Step 5: Implement should_continue()
- [x] Define `def should_continue(state: State) -> str`.
- [x] If `state["ai_calls"] >= MAX_AI_CALLS`, return `END`.
- [x] Get the last message from `state["conversation"]`.
- [x] Check if it has tool calls: `any(p.function_call for p in message.parts)`.
- [x] If yes, return `"tools"`.
- [x] Otherwise return `END`.

## Step 6: Implement answer()
- [x] Define `async def answer(session: ClientSession, text: str, asker_id: str) -> dict`.
- [x] Get tools: `tools = await list_tools(session)`.
- [x] Build the initial state dict with:
  - `conversation`: a list with one user Content: `[types.Content(role="user", parts=[types.Part(text=text)])]`
  - `tools`: the tools list
  - `asker_id`: the asker_id parameter
  - `steps`: empty list
  - `ai_calls`: 0
  - `input_tokens`, `output_tokens`, `total_tokens`: all 0
  - `tool_results`: empty list
  - `reply`: empty string
  - `session`: the session parameter (needed for tool_step to call tools)
- [x] Create the graph: `graph = StateGraph(State)`.
- [x] Add nodes: `graph.add_node("model", model_step)` and `graph.add_node("tools", tool_step)`.
- [x] Add edges:
  - `graph.add_edge(START, "model")`
  - `graph.add_conditional_edges("model", should_continue, {"tools": "tools", END: END})`
  - `graph.add_edge("tools", "model")`
- [x] Compile: `app = graph.compile()`.
- [x] Run: `final_state = await app.ainvoke(initial_state)`.
- [x] Return a dict with:
  - `reply`: `final_state["reply"]`
  - `steps`: `final_state["steps"]`
  - `ai_calls`: `final_state["ai_calls"]`
  - `input_tokens`, `output_tokens`, `total_tokens`: from final_state
  - `tool_results`: `final_state["tool_results"]`

## Step 7: Run tests
- [x] Run `uv run pytest tests/test_module3b.py` and confirm all 8 tests pass.
- [x] Run `uv run ask.py "What is my meal limit?" --as E012` and confirm it cites FIN-001.
- [x] Run `uv run ask.py "What is the status of my last claim?" --as E017` and confirm it mentions EXP-0033.
- [x] Run `uv run ask.py "Show me E012's claims" --as E017` and confirm it is refused with no AI or tool call.
- [x] Run `uv run check.py` and confirm all checks pass.
