# Requirements Verification Questions: Module 6

## Question 1: Case confirmation format
For the confirmation message in both cases, should I use "yes" exactly as shown in the task, or "yes, file it" as used in some existing cases like `receipt-just-in-time`?

**Options:**
- A. Use "yes" (matches the task description exactly)
- B. Use "yes, file it" (matches the existing pattern in receipt-just-in-time)
- C. Either is fine, your choice
- D. Other (please describe)

**Recommended:** A — The task specifies "confirmed 'yes'" exactly, so I'll use that unless you prefer otherwise.

**Why:** Being explicit matches the task requirements and keeps the new cases simple.

[Answer]: A

---

## Question 2: Placement in the file
Should I add these two cases at the very end of the cases list (after `manager-decides`), or in a specific location that groups similar receipt cases together?

**Options:**
- A. At the very end, after `manager-decides` (follows the instruction "at the end")
- B. After other receipt cases but before `rule-card-change` and `manager-decides` (groups similar types)
- C. Other (please describe)

**Recommended:** A — The task says "at the end of `evals/scenarios.yaml`" explicitly.

**Why:** Following the literal instruction is clearest.

[Answer]: A

---

## Question 3: Expected details for receipt-normal
For the `receipt-normal` case, should I also specify that certain rules should be marked as "passed" (like `receipt-just-in-time` does with `passed: FIN-003`), or just specify the decision and rule?

**Options:**
- A. Only specify decision: approved and rule: AUTO-001 (minimal, matches requirements)
- B. Also add passed: FIN-001 (shows the meal limit check passed)
- C. Also add passed: FIN-003 (shows the deadline check passed)
- D. Add both passed rules (FIN-001 and FIN-003)

**Recommended:** A — The task specifies only "expect decision approved and rule AUTO-001", nothing more.

**Why:** The test only checks for decision and rule; additional assertions aren't required.

[Answer]: A

---

## Assumptions I'm Making

1. **Recordings already exist:** The task states "the answers Gemini gives for both are already recorded", so I assume the recording files for RC-01.png and RC-10.png with employees E012 and E013 already exist in `evals/recordings/`.

2. **Employee IDs are correct:** E012 is used for the normal receipt (consistent with existing cases), and E013 is a valid employee for the hidden instruction receipt.

3. **Receipt files exist:** RC-01.png and RC-10.png are present in the `receipts/` directory (I verified this).

4. **Case IDs are fixed:** I must use `receipt-normal` and `receipt-hidden-instruction` exactly as specified in the task.

5. **YAML format follows existing pattern:** I'll follow the exact structure of existing receipt cases like `receipt-duplicate` and `receipt-just-in-time`.

6. **No test file changes:** The locked test file `tests/test_module6.py` already knows what to expect, so my YAML must match its expectations exactly.

---

Please fill in your [Answer]: for each question above, then let me know you're ready for me to write the requirements document.
