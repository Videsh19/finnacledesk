# Requirement Verification Questions - Module 2

## Question 1: Parsing rule boundaries
When splitting the handbook, how should we handle edge cases at the end?

**A. The last rule's text runs to the end of the handbook (the string), with any trailing whitespace stripped.** (Recommended - clean and simple, the handbook has no trailing content after the last rule)

B. Stop parsing if we encounter the "How to claim" section heading (###).

C. Include only content up to the next ## heading or end of file.

D. Other (please describe):

[Answer]: A

---

## Question 2: Score edge case handling
The score is 1 minus the cosine distance. What if Chroma returns a distance outside [0, 1]?

**A. Clamp the final score to [0, 1]: max(0.0, min(1.0, score)).** (Recommended - defensive, handles any numerical edge case)

B. Trust Chroma's output completely: no clamping.

C. Raise an error if the distance is outside [0, 1].

D. Other (please describe):

[Answer]: A 

---

## Question 3: Empty search results
What should `search()` return if the collection is empty or has fewer than TOP_K passages?

**A. Return whatever Chroma gives (possibly empty list, or fewer than TOP_K items).** (Recommended - Chroma handles this case naturally)

B. Raise an error if the result count is less than TOP_K.

C. Pad with empty passages to always return exactly TOP_K items.

D. Other (please describe):

[Answer]: A

---

## Question 4: Finding rule IDs in the reply
How should `found_rule_ids()` search for rule IDs in the reply text?

**A. Use the given RULE_ID pattern (regex \b[A-Z]+-\d{3}\b) to find all matches in the reply, keeping order and removing duplicates.** (Recommended - reuses the same pattern as the splitter, handles all formats)

B. Simple string search for each passage's rule_id in the reply text.

C. Use a custom regex that only matches IDs that start with "FIN-".

D. Other (please describe):

[Answer]: A

---

## Question 5: Order of returned rule IDs
When a rule ID appears multiple times in the reply, how do we track "first mention"?

**A. The first occurrence of each ID in the reply text determines its position in the returned list.** (Recommended - preserves the reply's narrative order)

B. Use the order the passages came from the search (by score).

C. Sort alphabetically (FIN-001, FIN-003, etc.).

D. Other (please describe):

[Answer]: A

---

## Assumptions

1. **The handbook format is stable:** Each rule starts with `### **RULE-ID Title**` and runs until the next `###` heading or end of file.

2. **Chroma returns cosine distance:** We'll compute score = 1 - distance, as the docstring specifies.

3. **The RULE_ID_PATTERN is complete:** It matches any capital letters, hyphen, three digits (e.g., FIN-001, AUTO-001, HR-017).

4. **Passages have all required metadata:** Each passage from Chroma will include rule_id, title, text, and source in its metadata.

5. **Made-up rule IDs follow the pattern:** Gemini's hallucinated IDs (like FIN-099) will match the regex pattern, so we filter by checking against the actual search results.
