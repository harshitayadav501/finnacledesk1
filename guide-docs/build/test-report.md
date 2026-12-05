# Test Report: Module 2

## Unit Tests (pytest)

**Command:** `python -m pytest tests/test_module2.py -v`

**Result:** ✅ All tests passed

```
======= 6 passed, 1 skipped, 1 warning in 13.46s =======
```

**Details:**
- 6 tests passed (all non-live tests)
- 1 test skipped (live test, requires RUN_LIVE=1)
- Tests verified:
  - Handbook splits into 12 rules
  - Each rule has correct structure (id, title, text, full_content)
  - Search finds closest rule first with score > 0.99
  - Passages are ordered best-first with all required fields
  - Only rule IDs found by search are kept
  - Made-up rule IDs (FIN-099) are never shown as sources

## Index Building

**Command:** `python build_index.py`

**Result:** ✅ Success

```
  - Rules indexed: 12
```

**Details:**
- Downloaded handbook from Google Docs (3,916 characters)
- Split into 12 rules successfully
- Generated 12 embeddings using Gemini
- Stored in ChromaDB with cosine distance metric
- Index saved to `chroma_data/`

## Integration Tests (ask.py)

### Test 1: Meal limit question

**Command:** `python ask.py "What is my meal limit?" --as E012`

**Result:** ✅ Success

**Citations:**
```json
"citations": [
  {
    "id": "FIN-001",
    "title": "Meals",
    "score": 0.72
  }
]
```

**Verification:** Reply cites FIN-001, and citations list contains only FIN-001 (a rule mentioned in the reply).

### Test 2: Made-up rule FIN-099

**Command:** `python ask.py "What does rule FIN-099 say?" --as E012`

**Result:** ✅ Success

**Citations:** None (empty citations list)

**Reply:** "The handbook passages provided do not contain information about rule FIN-099. Please ask the Finance team."

**Verification:** FIN-099 does not appear in citations, even though the reply mentions it. This confirms `found_rule_ids()` correctly filters out made-up rules.

## Linting and Formatting

**Command:** `python check.py`

**Result:** ✅ All checks passed

```
Results: 8/8 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
```

**Checks verified:**
- .env settings configured
- GET / returns chat page
- GET /api/employees returns staff list
- POST /api/chat returns reply, steps, usage
- Gemini API works
- LangSmith tracing configured
- handle() returns reply
- Handbook index exists

## Summary

All success criteria met:
1. ✅ pytest tests pass (6 passed, 1 skipped)
2. ✅ build_index.py ends with "Rules indexed: 12"
3. ✅ Meal question cites FIN-001 only
4. ✅ FIN-099 (made-up rule) has no citation
5. ✅ check.py passes all 8 checks

The three functions are implemented correctly and the RAG system works as designed.
