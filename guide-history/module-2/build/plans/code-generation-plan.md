# Code Generation Plan - Module 2: RAG over the Handbook

## Step 1: Fill `split_into_rules()` in `build_index.py`
- [x] Use `RULE_ID_PATTERN.finditer(text)` to find all matches (each match has groups: rule_id and title)
- [x] For each match, record its start position and extract rule_id and title from groups
- [x] Calculate text boundaries: from end of current heading line to start of next heading (or end of string)
- [x] Extract and strip the rule text for each rule
- [x] Build full_content as `f"{rule_id} {title}\n\n{text}"`
- [x] Return list of dicts with rule_id, title, text, full_content

**Why:** This parses the handbook into 12 searchable passages, one per rule. Each passage includes the metadata needed for search results and the full_content that gets embedded.

---

## Step 2: Fill `search()` in `handbook_search.py`
- [x] Call `embed_question(question)` to get the query vector (a list of floats)
- [x] Call `open_collection()` to get the Chroma collection
- [x] Call `collection.query(query_embeddings=[vector], n_results=TOP_K)` to search
- [x] Extract ids, distances, and metadatas from the query result
- [x] For each result (zip ids, distances, metadatas together), build a passage dict
- [x] Compute score as `max(0.0, min(1.0, 1 - distance))` (clamped to [0, 1])
- [x] Include rule_id, title, text, source from metadata, plus the computed score
- [x] Return the list of passage dicts (already sorted best-first by Chroma)

**Why:** This turns a natural language question into a vector, finds the 5 most similar rule passages using cosine distance, and formats them with scores for the handler.

---

## Step 3: Fill `found_rule_ids()` in `handbook_search.py`
- [x] Use `RULE_ID.findall(reply)` to extract all rule IDs mentioned in the reply text
- [x] Build a set of rule IDs from passages: `{p["rule_id"] for p in passages}`
- [x] Iterate through the found IDs from the reply, keeping only those in the passages set
- [x] Track IDs already added (using a set) to avoid duplicates
- [x] Preserve the order of first mention in the reply
- [x] Return the filtered list of rule IDs

**Why:** This ensures only rule IDs that the search actually found appear as sources. Hallucinated IDs like FIN-099 are filtered out because they're not in the passages list.

---

## Step 4: Run unit tests
- [x] Run `uv run pytest tests/test_module2.py -v`
- [x] Verify all tests pass (the live test should be skipped)
- [x] Check test output for any warnings or failures

**Why:** Confirms the three functions work correctly with the fake embedder and throwaway index.

---

## Step 5: Build the handbook index
- [x] Run `uv run build_index.py`
- [x] Verify it downloads/uses the handbook
- [x] Verify it splits into 12 rules
- [x] Verify it embeds all passages
- [x] Verify it ends with "Rules indexed: 12"

**Why:** Creates the real Chroma index needed for integration testing. This uses your Gemini API key to embed the handbook.

---

## Step 6: Run integration tests
- [x] Run `uv run ask.py "What is my meal limit?" --as E012`
- [x] Verify the reply mentions FIN-001 (Meals rule)
- [x] Verify citations list includes only FIN-001 or other rules the reply names
- [x] Run `uv run ask.py "What does rule FIN-099 say?" --as E012`
- [x] Verify no citation appears for FIN-099 (since it doesn't exist)

**Why:** Tests the full RAG pipeline end-to-end with real Gemini embeddings and generation.

---

## Step 7: Run code quality checks
- [x] Run `uv run check.py`
- [x] Verify all checks pass (imports, linting, setup)

**Why:** Ensures code quality and that the environment is correctly configured.
  
---

## Verification Checklist

After all steps:
- [x] `split_into_rules()` returns exactly 12 rules, each with all required fields
- [x] `search()` returns up to TOP_K passages, sorted by score descending, all scores in [0, 1]
- [x] `found_rule_ids()` filters out IDs not in passages, preserves first-mention order
- [x] All unit tests pass
- [x] Index builds successfully with "Rules indexed: 12"
- [x] Meal question cites FIN-001
- [x] FIN-099 question shows no citation for the made-up rule
- [x] `check.py` passes all checks
