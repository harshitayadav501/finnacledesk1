# Requirements: Module 2 - RAG over the handbook

## Goal

Enable FinnacleDesk to answer Finance questions from the company's handbook instead of from Gemini's general knowledge. The desk searches the handbook for the rules closest to the question, gives them to Gemini as context, and shows only the sources the search actually found—never made-up rule IDs.

## Functional Requirements

### FR1: Split handbook into searchable passages
The handbook must be split into one passage per rule (12 rules total). Each passage contains:
- **rule_id**: The rule identifier (e.g., FIN-001, AUTO-001)
- **title**: The rule's title (e.g., "Meals")
- **text**: The rule's content, from the end of its heading to the start of the next heading (or end of file for the last rule)
- **full_content**: The combined text `"{rule_id} {title}\n\n{text}"` that gets embedded

**Test:** `test_the_handbook_splits_into_its_12_rules()` and `test_each_rule_has_its_id_title_and_text()` pass. Each rule's text stops at the next rule's heading (FIN-001 doesn't include "FIN-003" in its text).

### FR2: Search by semantic similarity
Given a question, the system finds the TOP_K (5) closest handbook passages using cosine similarity on embeddings. Results are ordered best-first, each with a score from 0 to 1, where 1 is a perfect match.

The score is calculated as `max(0, min(1, 1 - distance))` where distance is the cosine distance from Chroma.

**Test:** `test_the_closest_rule_comes_first()` and `test_passages_are_best_first_with_all_their_fields()` pass. The question "How many days do I have to claim?" finds FIN-003 first with a score above 0.99.

### FR3: Filter citations to real sources only
The desk shows as sources only rule IDs that both (a) appear in Gemini's reply and (b) were actually found by the search. If Gemini invents a rule ID like FIN-099, it never appears in the citations list.

Rule IDs are returned in the order the reply first mentions them, with each ID appearing once.

**Test:** `test_only_rule_ids_the_search_found_are_kept()` and `test_a_made_up_rule_is_never_shown_as_a_source()` pass. A reply mentioning FIN-099 (not in passages) and FIN-001 (in passages) shows only FIN-001 as a citation.

## Guardrails

### G1: No API keys in code or commits
API keys stay in `.env` and are never printed to logs, console output, or committed to version control.

**Enforcement:** The key check `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` on staged files must find nothing.

### G2: Preserve given implementations
The given helpers (`open_collection()`, `embed_question()`, download, embedding, `handler.py`, `main.py`, UI files, locked tests) are not modified. Only `split_into_rules()`, `search()`, and `found_rule_ids()` are implemented.

**Enforcement:** Manual review of changed files. Only `build_index.py` and `handbook_search.py` have new function implementations.

### G3: No hallucinated sources
A rule ID that Gemini makes up must never appear in the citations list shown to users. This protects the Finance team's ability to audit answers.

**Enforcement:** `found_rule_ids()` uses plain Python (no AI call) to filter the reply's rule IDs against the search results. Test `test_a_made_up_rule_is_never_shown_as_a_source()` verifies this.

### G4: Empty rules are skipped
If a rule has no text (only whitespace), it's filtered out during splitting, preventing empty passages in the index.

**Enforcement:** `split_into_rules()` checks `rule["text"].strip()` and skips empty rules.

## Testing Strategy

**Unit tests** (`tests/test_module2.py`):
- Use the saved handbook copy, a fake embedder, and an in-memory Chroma collection
- No API key required for most tests
- The live test (marked `@pytest.mark.live`) runs only when `RUN_LIVE=1` and verifies the real index

**Integration tests** (success criteria):
1. `uv run build_index.py` ends with "Rules indexed: 12"
2. `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001
3. `uv run ask.py "What does rule FIN-099 say?" --as E012` shows no citation for FIN-099

**Linting and formatting:**
- `uv run check.py` passes all checks (ruff, isort, black compatibility)

## Out of Scope

- Conversation history (Module 3)
- Multi-turn refinement or follow-up questions
- Structured extraction from receipts
- Approval workflows or manager notifications
