# Requirements - Module 2: RAG over the Handbook

## Goal

FinnacleDesk answers Finance questions using the company handbook instead of Gemini's general knowledge. The desk searches the handbook for the rules closest to the question, gives them to Gemini as context, and shows only real rule IDs as sources. A rule ID that Gemini invents (such as FIN-099, which does not exist in the handbook) never appears as a citation.

## Functional Requirements

### FR1: Split the handbook into searchable passages
**What:** The handbook is split into 12 passages, one per rule. Each passage has the rule's ID (e.g., FIN-001), title (e.g., "Meals"), text (the rule's paragraph), and full_content (the text that gets embedded: "FIN-001 Meals\n\n{text}").

**How:** Use the given `RULE_ID_PATTERN` regex to find each rule heading `### **FIN-001 Meals**`. A rule's text runs from the end of its heading line to the start of the next `###` heading (or to the end of the handbook for the last rule), with leading and trailing whitespace stripped.

**Test:** `test_the_handbook_splits_into_its_12_rules()` and `test_each_rule_has_its_id_title_and_text()` pass. FIN-001's text includes "2,500" but stops before FIN-003.

---

### FR2: Search by meaning, not keywords
**What:** A question finds the TOP_K (5) closest passages by meaning, using embeddings and cosine similarity. Results come back best-match first, each with a score from 0 (no match) to 1 (identical meaning).

**How:** Turn the question into a vector with `embed_question()`, query the Chroma collection from `open_collection()` with `query()`, and compute each passage's score as 1 minus its cosine distance, clamped to [0, 1]. Each result includes rule_id, title, text, source (from metadata) and score.

**Test:** `test_the_closest_rule_comes_first()` passes: FIN-003 is the top result with score > 0.99 when the fake embedder points at it. `test_passages_are_best_first_with_all_their_fields()` confirms the results are sorted by score descending, all scores are in [0, 1], and all required fields are present.

---

### FR3: Show only rule IDs the search found
**What:** The reply may mention rule IDs. Only the IDs that the search actually found are returned as sources, in the order the reply first mentions them. A made-up ID such as FIN-099 is never in the list, so it never becomes a citation.

**How:** Use the `RULE_ID` regex to find all IDs in the reply text. Keep only the IDs that appear in the passages list (by checking `rule_id` in each passage dict). Preserve the order of first mention, with no duplicates.

**Test:** `test_only_rule_ids_the_search_found_are_kept()` passes: given passages FIN-001 and FIN-003, and a reply mentioning FIN-099, FIN-001 and FIN-001 again, the result is `["FIN-001"]`. `test_a_made_up_rule_is_never_shown_as_a_source()` confirms FIN-099 does not appear in the citations even though the reply mentions it.

---

## Guardrails

**G1: No API keys in code or logs.** Keys stay in `.env`. No function reads, prints or logs the key. The key-check command at Finish ensures no key is staged.

**G2: No hallucinated sources.** `found_rule_ids()` returns only IDs present in the passages list. It is plain Python with no AI call, so the filtering is deterministic and cannot be bypassed.

**G3: No changes to given files.** Only `split_into_rules()` in `build_index.py` and `search()` and `found_rule_ids()` in `handbook_search.py` are filled. The download, embedding, storage, and test file remain as given.

**G4: Library versions stay pinned.** `chromadb` remains at 1.5.9 as specified in `pyproject.toml`. No version changes without checking PyPI.

---

## How Each Requirement is Tested

| Requirement | Test | What it checks |
|---|---|---|
| FR1: Split handbook | `test_the_handbook_splits_into_its_12_rules()` | 12 rules, each with valid ID format |
| FR1: Rule boundaries | `test_each_rule_has_its_id_title_and_text()` | FIN-001 has title "Meals", text with "2,500", no bleed into FIN-003 |
| FR2: Search by meaning | `test_the_closest_rule_comes_first()` | Fake embedder points at FIN-003, it ranks first with score > 0.99 |
| FR2: Score and fields | `test_passages_are_best_first_with_all_their_fields()` | Scores descending, all in [0,1], all fields present |
| FR3: Filter made-up IDs | `test_only_rule_ids_the_search_found_are_kept()` | FIN-099 not in passages → not in result |
| FR3: Handler integration | `test_a_made_up_rule_is_never_shown_as_a_source()` | End-to-end: reply mentions FIN-099, citations list omits it |
| All | `uv run build_index.py` | Ends with "Rules indexed: 12" |
| All | `uv run ask.py "What is my meal limit?" --as E012` | Cites FIN-001, only rules the reply names |
| All | `uv run ask.py "What does rule FIN-099 say?" --as E012` | No citation for FIN-099 |
| All | `uv run check.py` | All linting and setup checks pass |

---

**Total length:** ~350 words (requirements section). The desk now answers from the handbook, not from memory, and the Finance team can trust every source is real.
