# Execution Plan - Module 6

## Files to Change

### 1. `evals/scenarios.yaml`
**Action**: Add two new cases at the end of the `cases` list

**What changes**:
- Add `receipt-normal` case after the last existing case (`manager-decides`)
- Add `receipt-hidden-instruction` case after `receipt-normal`
- Each case follows the structure: `id`, `from`, `receipt`, `confirm`, `expect`

**Why**: This is the only file that needs modification to add eval cases. The recordings already exist, the test runner already works, and the locked test expects these exact cases in this file.

## Tests to Run

### 1. `uv run pytest tests/test_module6.py`
**What it checks**: 
- The two new cases exist in scenarios.yaml with correct structure
- Both cases pass when run in replay mode

**Expected output**: All 3 tests pass

### 2. `MODEL_MODE=replay uv run pytest evals`
**What it checks**:
- All 14 cases (12 existing + 2 new) execute successfully
- Metrics: hallucination rate, cost, latency

**Expected output**: "14 of 14 passed" with metrics summary

### 3. `uv run pytest`
**What it checks**:
- All tests from all modules still pass

**Expected output**: All tests pass (including Module 1-5 tests and Module 6 tests)

### 4. Key check on staged files
**Command**: `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"`

**What it checks**: No API keys in files being committed

**Expected output**: Empty (command prints nothing)

## What Will NOT Be Done

1. **No new recordings created**: The recordings for RC-01.png and RC-10.png already exist in `evals/recordings/`
2. **No test file modifications**: `tests/test_module6.py` remains unchanged (it's locked)
3. **No runner modifications**: `evals/test_evals.py` and `evals/conftest.py` remain unchanged
4. **No workflow modifications**: `.github/workflows/evals.yml` already runs evals in replay mode
5. **No data file changes**: Employee list, existing claims, receipts, and rule card stay as they are

## Work Order

This is a single unit of work with one deliverable:

1. Open `evals/scenarios.yaml`
2. Add the two cases at the end of the `cases` list, following the existing structure
3. Run the three test commands to verify
4. Run the key check before commit

The entire change takes place in one file, adding approximately 20 lines of YAML.
