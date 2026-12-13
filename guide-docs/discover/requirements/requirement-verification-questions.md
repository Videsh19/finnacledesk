# Requirements Verification Questions - Module 3b

## Question 1: Staff ID format matching
When checking for another employee's staff ID, should the guard match:
- A) Only exact uppercase format like `E012`, `E017` (simpler, but misses lowercase)
- B) Case-insensitive format like `E012`, `e012`, `E017`, `e017` (more robust) **[Recommended: catches both common ways people type IDs]**
- C) Partial matches like "employee 012" or "staff 012"
- D) Other (please describe)

[Answer]: B

---

## Question 2: Multiple staff IDs in one message
If a message contains multiple staff IDs (e.g., "Compare E012's and E015's claims"), should the guard:
- A) Refuse if ANY of them is not the asker's (strict privacy) **[Recommended: simplest and safest]**
- B) Allow it as long as the asker's own ID is in the list
- C) Count how many are different and refuse only if more than 1
- D) Other (please describe)

[Answer]: A

---

## Question 3: Refusal message tone
When refusing a request about another employee's data, the message should be:
- A) Brief and firm: "You can only view your own claims." **[Recommended: clear boundary]**
- B) Apologetic: "I'm sorry, but I can't show you another employee's information."
- C) Directive: "Please contact HR or the Finance team for other employees' data."
- D) Other (please describe)

[Answer]: A

---

## Question 4: Agent loop limit behavior
When the agent reaches 4 AI calls without a final answer, it should:
- A) Return an empty reply with the steps showing what it tried **[Recommended: matches test expectations]**
- B) Return a default message like "I couldn't complete that request"
- C) Return the last thing the model said, even if it was asking for a tool
- D) Other (please describe)

[Answer]: A

---

## Question 5: Tool step recording
When recording tool calls in the steps, should we:
- A) Record only successful tool calls
- B) Record all tool calls, with failures marked in the detail **[Recommended: transparency for debugging]**
- C) Stop the agent immediately if any tool fails
- D) Other (please describe)

[Answer]: B

---

## Assumptions

1. **Staff ID pattern**: Employee IDs follow the pattern `E` followed by digits (like E012, E017), based on the test examples and handler.py's employee check.

2. **Refusal happens first**: The guard's refusal check runs before opening the MCP session, as shown in handler.py line 68, so it has no session and cannot call tools.

3. **Agent state shape**: The LangGraph state will track:
   - The conversation (list of Gemini Content objects)
   - Steps taken (for the "What I did" display)
   - AI call count (to enforce the 4-call limit)
   - Token usage (input, output, total)
   - Tool results (for handler.py to extract citations)
   - Final reply text

4. **Edge routing logic**: After the model step, the edge checks (a) whether the model asked for tools AND (b) whether we're under the 4-call limit. If both are true, route to the tool step; otherwise END. After the tool step, always route back to the model step.

5. **LangGraph version**: Using `langgraph==1.2.16` as pinned in pyproject.toml. The StateGraph API in that version uses `add_node()`, `add_edge()`, and `add_conditional_edges()`.

6. **Model integration**: We use the existing `call_model()` and `call_tool()` from model_tools.py exactly as given, without wrapping them in LangGraph's native tool binding (which would change how tools are called).
