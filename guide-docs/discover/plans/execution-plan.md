# Execution Plan: Module 2 - RAG over the handbook

## Overview

This module adds retrieval-augmented generation (RAG) to FinnacleDesk by implementing three functions that enable handbook search. The work is straightforward: parse the handbook structure, query Chroma's vector index, and filter rule IDs.

## Files to Change

### 1. `build_index.py`
**Function:** `split_into_rules(text: str) -> list[dict]`

**What it does:** Parses the cleaned handbook text and splits it into one passage per rule.

**Implementation approach:**
- Use `RULE_ID_PATTERN.finditer(text)` to find all rule headings (e.g., "### FIN-001 Meals")
- Extract rule_id (group 1) and title (group 2) from each match
- For each rule, capture text from the end of its heading to the start of the next heading (or end of file)
- Build `full_content` as `f"{rule_id} {title}\n\n{text}"` for embedding
- Filter out rules with empty or whitespace-only text

**Input:** Cleaned handbook text (markdown with rule headings)
**Output:** List of dicts, each with keys: `rule_id`, `title`, `text`, `full_content`

---

### 2. `handbook_search.py`
**Function:** `search(question: str) -> List[dict]`

**What it does:** Finds the TOP_K (5) closest handbook passages to the question.

**Implementation approach:**
- Call `embed_question(question)` to get the question's vector
- Call `open_collection()` to get the Chroma collection
- Use `collection.query(query_embeddings=[vector], n_results=TOP_K)` to find nearest passages
- Chroma returns parallel lists: `ids`, `distances`, `metadatas`
- For each result, build a dict with metadata fields plus `score = max(0, min(1, 1 - distance))`
- Return the list of passage dicts, already ordered best-first by Chroma

**Input:** Question text
**Output:** List of up to 5 passage dicts, each with `rule_id`, `title`, `text`, `source`, `score`

---

### 3. `handbook_search.py`
**Function:** `found_rule_ids(reply: str, passages: List[dict]) -> List[str]`

**What it does:** Filters rule IDs to only those both mentioned in the reply and found by search.

**Implementation approach:**
- Build a set of rule IDs from passages: `{p["rule_id"] for p in passages}`
- Use `RULE_ID.findall(reply)` to extract all rule IDs mentioned in the reply
- Keep only IDs that are in the passages set
- Preserve order: each ID appears once, at its first mention in the reply

**Input:** Gemini's reply text, list of passage dicts from search
**Output:** List of rule IDs (strings) in the order the reply first mentions them

---

## Tests to Write

No new tests are needed. The locked test file `tests/test_module2.py` already covers all three functions:
- `test_the_handbook_splits_into_its_12_rules()` checks we get 12 rules with valid IDs
- `test_each_rule_has_its_id_title_and_text()` checks FIN-001 has the right structure
- `test_the_closest_rule_comes_first()` checks search ordering and scoring
- `test_passages_are_best_first_with_all_their_fields()` checks all passage fields exist
- `test_only_rule_ids_the_search_found_are_kept()` checks the filtering logic
- `test_a_made_up_rule_is_never_shown_as_a_source()` checks end-to-end with handler

## What We Will Not Do

**Not changing:**
- The handbook download or cleaning logic in `build_index.py`
- The embedding generation (`embed_passages()`)
- The Chroma storage logic (`build_index()` function)
- `open_collection()` or `embed_question()` in `handbook_search.py`
- `handler.py` (already uses our functions correctly)
- The locked test file `tests/test_module2.py`
- Any UI files or `main.py`

**Not adding:**
- Conversation history (Module 3)
- Reranking or hybrid search
- Caching of embeddings or search results
- Custom similarity metrics beyond cosine distance
- Logging or tracing within the three functions (handler already traces the search)

## Verification Steps

After implementing the three functions:

1. **Run unit tests:** `uv run pytest tests/test_module2.py` (live test skipped)
2. **Build the index:** `uv run build_index.py` should end with "Rules indexed: 12"
3. **Test meal question:** `uv run ask.py "What is my meal limit?" --as E012` should cite FIN-001
4. **Test made-up rule:** `uv run ask.py "What does rule FIN-099 say?" --as E012` should show no citation for FIN-099
5. **Run linter:** `uv run check.py` should pass all checks

## Effort Estimate

**Simple and focused:** Three pure functions, no external dependencies beyond what's given. Total implementation is about 40-50 lines of Python. The hardest part is getting the text boundaries right in `split_into_rules()`.
