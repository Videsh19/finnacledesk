# Execution Plan - Module 2: RAG over the Handbook

## Files to Change (in order)

### 1. `build_index.py` - `split_into_rules()`
**What:** Fill the function that splits the cleaned handbook text into 12 rule passages.

**Changes:**
- Use `RULE_ID_PATTERN.finditer()` to find all rule headings (groups: rule_id and title)
- For each match, extract text from end of heading to start of next heading (or end of string for last rule)
- Strip whitespace from each rule's text
- Build full_content as `f"{rule_id} {title}\n\n{text}"`
- Return list of dicts with keys: rule_id, title, text, full_content

**Why first:** The index builder needs this before we can test search. Building the index is a prerequisite for all search functionality.

---

### 2. `handbook_search.py` - `search()`
**What:** Fill the function that searches for the TOP_K closest passages to a question.

**Changes:**
- Call `embed_question(question)` to get the query vector
- Call `open_collection()` to get the Chroma collection
- Call `collection.query(query_embeddings=[vector], n_results=TOP_K)` 
- For each result, extract metadata (rule_id, title, text, source) and distance
- Compute score = `max(0.0, min(1.0, 1 - distance))` (clamped to [0, 1])
- Return list of dicts with rule_id, title, text, source, score

**Why second:** Needs the index to exist. Handler already calls this function, so filling it completes the search pipeline.

---

### 3. `handbook_search.py` - `found_rule_ids()`
**What:** Fill the function that filters rule IDs to only those the search found.

**Changes:**
- Use `RULE_ID.findall(reply)` to extract all rule IDs mentioned in the reply
- Build a set of found IDs from passages: `{p["rule_id"] for p in passages}`
- Keep only IDs that are in the found set, preserving first-mention order
- Use a set or dict to track which IDs we've already added (no duplicates)
- Return the filtered list

**Why third:** Depends on `search()` returning passages. This is the final piece that prevents hallucinated sources.

---

## Tests to Run

### Unit tests
```bash
uv run pytest tests/test_module2.py -v
```
**Expected:** All tests pass except the live test (which is skipped by default).

### Build the index
```bash
uv run build_index.py
```
**Expected:** Ends with "Rules indexed: 12"

### Integration test - real meal question
```bash
uv run ask.py "What is my meal limit?" --as E012
```
**Expected:** Reply cites FIN-001 (Meals rule). The citations list includes only FIN-001 or other rules the reply actually mentions.

### Integration test - hallucinated rule
```bash
uv run ask.py "What does rule FIN-099 say?" --as E012
```
**Expected:** Reply says the rule doesn't exist or isn't in the handbook. No citation for FIN-099 appears (since the search never found it).

### Code quality
```bash
uv run check.py
```
**Expected:** All checks pass (linting, imports, setup verification).

---

## What We Will NOT Do

- **No changes to given helpers:** `open_collection()`, `embed_question()`, the download logic, or the embedding storage in `build_index.py` remain as-is.

- **No changes to handler or main:** The handler already calls `search_handbook()` and `found_rule_ids()`. We're filling the functions it calls, not changing the caller.

- **No test file modifications:** `tests/test_module2.py` is locked. Any additional tests go in a new file (not planned for this module).

- **No new dependencies:** Everything needed (chromadb 1.5.9, google-genai, etc.) is already in `pyproject.toml`.

- **No configuration changes:** The handbook URL, collection name, TOP_K=5, and cosine distance metric are already set.

---

## Summary

One unit of work: Fill three functions to complete the RAG pipeline. `split_into_rules()` parses the handbook, `search()` finds relevant passages by meaning, and `found_rule_ids()` filters out hallucinated sources. The result: FinnacleDesk answers from the handbook with verifiable sources.
