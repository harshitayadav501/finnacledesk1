# G.U.I.D.E. Audit Trail: Module 2

## Start, 2026-12-05T16:22:48Z
**Student said:**
```
<role>

Act as a careful Python engineer pairing with me. I am a student learning how retrieval-augmented generation (RAG) works, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. Module 1 works: every message reaches `handle(message, asker)` in `handler.py`, which asks Gemini and shows the reply with its token counts.

In this module the desk answers Finance questions from the company's handbook instead of from Gemini's memory. A finance team must be able to check every answer, so the desk finds the handbook rules closest to the question, gives them to Gemini, and shows as sources only the rules that the search really found. A rule ID that Gemini makes up, such as FIN-099, must never appear as a source.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `build_index.py`: downloads the handbook (falling back to the saved copy in `handbook/`), cleans it, embeds each rule with Gemini (one `types.Content` per text) and stores it in Chroma. Only `split_into_rules()` is yours; it uses the given `RULE_ID_PATTERN`.

- `handbook_search.py`: `open_collection()` opens the index, and `embed_question()` turns a question into a vector. `search()` and `found_rule_ids()` are yours.

- `handler.py`: searches the handbook, gives the passages to Gemini, and uses `found_rule_ids()` to decide which rules to show as sources.

- `tests/test_module2.py`: the tests your work must pass. They use the saved handbook, a fake embedder and a throwaway index, so they need no key. They are locked: don't change them. If you want an extra test, add it in a new file.

</given>

<task>

Fill three functions, as their docstrings describe:

1. `split_into_rules(text)` in `build_index.py`: one passage per rule, with rule_id, title, text and full_content.

2. `search(question)` in `handbook_search.py`: the TOP_K closest passages, best first, each with a score from 0 to 1.

3. `found_rule_ids(reply, passages)` in `handbook_search.py`: the rule IDs the reply names that the search found, in the order the reply first names them.

</task>

<rules>

- A rule's text runs from the end of its heading to the start of the next heading, so no rule swallows the next one.

- The score is 1 minus the cosine distance that Chroma returns, kept between 0 and 1.

- `found_rule_ids()` is plain Python: no AI call. An ID the search didn't find is never returned.

- Don't change the given helpers, the download or the embedding, and keep `chromadb` at 1.5.9 as pinned. If you think a version is wrong, check PyPI rather than your memory.

- Keys stay in `.env`; never print them.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module2.py` passes (the live test is skipped).

2. `uv run build_index.py` ends with "Rules indexed: 12".

3. `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001, and its citations list only FIN-001 or other rules the reply names.

4. `uv run ask.py "What does rule FIN-099 say?" --as E012` shows no citation for FIN-099.

5. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the three functions; suggest anything more at the end in one line instead of building it.

</how_we_work>
```
**Done:** Read existing code (Module 1 handler, test file, given functions) and handbook.
**Decision:** Starting Module 2: RAG over the handbook with three functions to fill.

## Requirements, 2026-12-05T16:32:24Z
**Student said:** "proceed wihth your recommenfdation\"
**Done:** Recorded answers (A, A, A, A, B) and wrote requirements.md with goal, 3 functional requirements, 4 guardrails and testing strategy.
**Decision:** Requirements ready for approval.

## Execution plan, 2026-12-05T16:38:23Z
**Student said:** "yeah proceed"
**Done:** Requirements approved.
**Decision:** Writing execution plan.

## Code generation plan, 2026-12-05T16:40:13Z
**Student said:** "yes proccedd"
**Done:** Execution plan approved. Wrote code generation plan with 7 steps (3 implementation steps, 4 verification steps).
**Decision:** Code generation plan ready for approval.

## Code and test run, 2026-12-05T16:41:40Z
**Student said:** "yes move ahead"
**Done:** Code generation plan approved. Starting implementation.
**Decision:** Writing the three functions.

## Finish, 2026-12-05T16:54:45Z
**Student said:** "approved and move forward"
**Done:** All code complete, all tests pass, all checks pass. Writing Finish entry and preparing commit.
**Decision:** Module 2 complete, ready to commit.

---

## Finish Entry

**Module:** 2 - RAG over the handbook

**Date:** 2026-12-05

**What was built:**

Three functions that enable retrieval-augmented generation (RAG) for FinnacleDesk:

1. **`split_into_rules()` in `build_index.py`**: Parses the cleaned handbook text and splits it into 12 passages, one per rule. Uses `RULE_ID_PATTERN` to find rule headings (e.g., "### FIN-001 Meals"), extracts rule_id and title from regex groups, and captures text from the end of each heading to the start of the next (or end of file). Returns a list of dicts with rule_id, title, text, and full_content for embedding.

2. **`search()` in `handbook_search.py`**: Finds the TOP_K (5) closest handbook passages to a question. Calls `embed_question()` to get the question's vector, opens the Chroma collection, queries for nearest neighbors, and returns passages ordered best-first. Each passage includes metadata (rule_id, title, text, source) plus a score from 0 to 1, calculated as `max(0, min(1, 1 - distance))`.

3. **`found_rule_ids()` in `handbook_search.py`**: Filters rule IDs from Gemini's reply to only those the search actually found. Uses `RULE_ID.findall()` to extract IDs from the reply, checks them against the passages set, and returns a deduplicated list in the order the reply first mentions them. This prevents made-up rule IDs (like FIN-099) from appearing as sources.

**How it was tested:**

- **Unit tests**: 6 pytest tests pass (1 live test skipped). Tests verify handbook splitting, search ordering and scoring, field presence, and rule ID filtering.
- **Index building**: `build_index.py` successfully processes 12 rules and stores them in ChromaDB with Gemini embeddings.
- **Integration tests**: 
  - Meal question cites FIN-001 (a real rule)
  - FIN-099 question shows no citation (made-up rule filtered out)
- **Linting**: `check.py` passes all 8 checks

**Key decisions:**

1. **Text boundaries**: Each rule's text runs from its heading's end to the next heading's start, so no rule swallows the next one's content.

2. **Score clamping**: Scores are clamped to [0, 1] using `max(0, min(1, 1 - distance))` for defensive programming, even though cosine distance should always be in [0, 2].

3. **Rule ID filtering**: `found_rule_ids()` uses plain Python (no AI call) to filter, ensuring only search-found IDs appear as citations. This is critical for auditability.

4. **Empty rules skipped**: Rules with no text are filtered out during splitting to avoid indexing empty passages.

**What changed:**

- `build_index.py`: Implemented `split_into_rules()` (40 lines)
- `handbook_search.py`: Implemented `search()` (28 lines) and `found_rule_ids()` (12 lines)
- Total implementation: ~80 lines of Python

**What didn't change:**

- Given helpers: `open_collection()`, `embed_question()`, download, embedding, Chroma storage
- `handler.py` (already uses our functions correctly)
- Locked test file `tests/test_module2.py`
- UI files, `main.py`, configuration

**Verification results:**

```
pytest: 6 passed, 1 skipped, 1 warning in 13.46s
build_index.py: Rules indexed: 12
ask.py meal question: cites FIN-001 only
ask.py FIN-099 question: no citation (confidence: unsure)
check.py: 8/8 checks passed
```

**What could be improved later** (not in scope for this module):

Reranking or hybrid search to improve retrieval accuracy beyond pure cosine similarity.

---
