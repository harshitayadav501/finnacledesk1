# Code Generation Plan: Module 2

## Step 1: Implement `split_into_rules()` in `build_index.py`
- [x] Find all rule headings using `RULE_ID_PATTERN.finditer(text)`
- [x] For each match, extract rule_id (group 1) and title (group 2)
- [x] Calculate text boundaries: from end of current heading to start of next heading (or end of file)
- [x] Extract text using string slicing: `text[start_pos:end_pos].strip()`
- [x] Skip rules where `text.strip()` is empty
- [x] Build dict with rule_id, title, text, and full_content = f"{rule_id} {title}\n\n{text}"
- [x] Return list of rule dicts in handbook order

## Step 2: Implement `search()` in `handbook_search.py`
- [x] Call `embed_question(question)` to get the question vector
- [x] Call `open_collection()` to get the Chroma collection
- [x] Query collection with `collection.query(query_embeddings=[vector], n_results=TOP_K)`
- [x] Extract results from returned dict: `ids[0]`, `distances[0]`, `metadatas[0]`
- [x] For each result, calculate score = `max(0, min(1, 1 - distance))`
- [x] Build passage dict with metadata fields (rule_id, title, text, source) plus score
- [x] Return list of passage dicts (already ordered best-first by Chroma)

## Step 3: Implement `found_rule_ids()` in `handbook_search.py`
- [x] Build set of found rule IDs: `found = {p["rule_id"] for p in passages}`
- [x] Use `RULE_ID.findall(reply)` to extract all rule IDs from reply
- [x] Filter to keep only IDs in the found set
- [x] Deduplicate while preserving order: iterate through matches, add to result list only if not already present
- [x] Return list of filtered rule IDs

## Step 4: Run tests
- [x] Run `uv run pytest tests/test_module2.py` and verify all non-live tests pass
- [x] Check that test output shows "passed" for all 6 tests (1 live test skipped)

## Step 5: Build index
- [x] Run `uv run build_index.py` and verify it ends with "Rules indexed: 12"
- [x] Check that `chroma_data/` directory is created with the index

## Step 6: Test with ask.py
- [x] Run `uv run ask.py "What is my meal limit?" --as E012`
- [x] Verify response cites FIN-001
- [x] Check citations list contains only rules mentioned in the reply
- [x] Run `uv run ask.py "What does rule FIN-099 say?" --as E012`
- [x] Verify FIN-099 does not appear in citations

## Step 7: Run linter and formatter checks
- [x] Run `uv run check.py` and verify all checks pass
- [x] Fix any formatting or linting issues if needed
