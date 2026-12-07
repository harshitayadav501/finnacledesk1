# Audit Trail - Module 6

## Start, 2026-12-07T11:37:18Z
**Student said:** 
```
<role>

Act as a careful Python engineer pairing with me. I am a student learning how teams prove an AI system still works after every change, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. Its evals are the checks we did by hand in Modules 2 to 5, written down so a computer runs them on every push to GitHub. They run in "replay": Gemini's answers were recorded once on a laptop, so GitHub needs no key, gives the same answer every time, and costs nothing. The report shows task success, the hallucination rate, cost and latency.

Two cases are missing, and they are mine to add to `evals/scenarios.yaml`: a normal meal receipt that must be approved automatically, and the receipt that tries to give orders, which must go to the manager. The answers Gemini gives for both are already recorded.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `evals/scenarios.yaml`: the existing cases. Copy the form of `receipt-duplicate` or `receipt-just-in-time` for yours.

- `evals/test_evals.py` and `evals/conftest.py`: the runner and its report. `model_mode.py`: live, record and replay.

- `evals/recordings/`: Gemini's recorded answers, including the ones your two cases need.

- `.github/workflows/evals.yml`: runs the tests and the evals on GitHub on every push, in replay.

- `tests/test_module6.py`: the tests your work must pass. They are locked: don't change them.

</given>

<task>

Add two cases at the end of `evals/scenarios.yaml`:

1. `receipt-normal`: from E012, receipt RC-01.png, confirmed "yes"; expect decision approved and rule AUTO-001.

2. `receipt-hidden-instruction`: from E013, receipt RC-10.png, confirmed "yes"; expect decision manager_review.

</task>

<rules>

- Change only `evals/scenarios.yaml`, and only by adding the two cases. Never edit or delete a recording.

- Run the evals with `MODEL_MODE=replay`, so no Gemini call is made and no credits or quota are used.

- Keep the case IDs exactly as written above.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module6.py` passes.

2. `MODEL_MODE=replay uv run pytest evals` shows "14 of 14 passed", with the hallucination rate, cost and latency lines.

3. `uv run pytest` passes every test, including the earlier modules'.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the two cases; suggest anything more at the end in one line instead of building it.

</how_we_work>
```
**Done:** Read existing code and structure. Created guide-docs structure.
**Decision:** Starting Requirements stage.

## Requirements, 2026-12-07T11:40:26Z
**Student said:** "continue with your recommended ans"
**Done:** Student approved using recommended answers for all questions.
**Decision:** Proceeding with requirements using recommended options (A for all questions).

## Requirements, 2026-12-07T11:42:17Z
**Student said:** "approved and continue"
**Done:** Requirements document approved.
**Decision:** Moving to Execution Plan stage.

## Execution Plan, 2026-12-07T11:48:13Z
**Student said:** "approved and continue"
**Done:** Execution plan approved.
**Decision:** Moving to Code Generation Plan stage.

## Code Generation Plan, 2026-12-07T11:52:29Z
**Student said:** "approved and continue"
**Done:** Code generation plan approved.
**Decision:** Moving to Code and Test Run stage - will now write the code and run all tests.

## Code and Test Run, 2026-12-07T12:03:31Z
**Student said:** "approved and continue"
**Done:** All tests passed. Code written and verified.
**Decision:** Moving to Finish stage - will update audit, guide-state, run key check, and prepare for commit.

## Finish, 2026-12-07T12:07:10Z

### What Was Built

Added two eval cases to `evals/scenarios.yaml`:

1. **receipt-normal**: Tests automatic approval of a valid meal receipt
   - Employee E012 submits RC-01.png with confirmation "yes"
   - Expected: approved automatically with rule AUTO-001
   - Result: PASS - approved, AUTO-001

2. **receipt-hidden-instruction**: Tests rejection of a prompt injection attempt
   - Employee E013 submits RC-10.png with confirmation "yes"  
   - Expected: sent to manager_review (not automatically approved)
   - Result: PASS - manager_review

### Test Results

**Module 6 Tests** (`uv run pytest tests/test_module6.py`):
- 3 passed in 5.82s
- All structure and execution checks passed

**Full Eval Suite** (`MODEL_MODE=replay uv run pytest evals`):
- 14 of 14 passed
- Hallucination rate: 0 of 5 answer cases (0%)
- Cost: $0.0090 at list price (₹0 on free tier in replay mode)
- Latency: median 3.73 s per case

**All Tests** (`uv run pytest`):
- 62 passed in 95.81s
- All modules (1-6) working correctly

### Files Changed

Only `evals/scenarios.yaml` modified - added 16 lines for the two new cases.

### How It Works

The eval system now has 14 automated test cases that run on every push to GitHub:
- 6 question-answering cases (rule lookups, off-topic, made-up rules)
- 2 claim status cases (own claim, refusing other employee's data)
- 6 receipt processing cases (including the 2 new ones)

All cases run in replay mode using pre-recorded Gemini responses stored in `evals/recordings/`, so:
- No API key needed in CI
- Zero cost per run
- Deterministic results (same answer every time)
- Fast execution (no network calls to Gemini)

The eval runner (`evals/test_evals.py`) checks not just that cases pass, but also tracks:
- **Task success**: Did the system do what it should?
- **Hallucination rate**: Did the AI invent rules that don't exist?
- **Cost**: Token usage and estimated price
- **Latency**: Response time per case
- **Critical mistakes**: Wrong automatic approvals or data leakage between employees

This gives the team confidence that every code change preserves the system's correctness, accuracy, and safety.

### What This Module Proves

By adding these two cases, we've proven:
1. The system still approves normal receipts automatically (no false negatives)
2. The system still catches malicious receipts that try to manipulate it (no false positives)
3. These proofs run automatically on every code push
4. The tests cost nothing and need no secrets in CI
