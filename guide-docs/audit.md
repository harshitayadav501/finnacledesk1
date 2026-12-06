# Audit trail: Module 4

## Start, 2026-12-06T15:51:30Z
**Student said:** "<role>

Act as a careful Python engineer pairing with me. I am a student learning how to make AI systems safe to trust with money, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. In Module 4 an employee attaches a photo of a receipt in the chat page. The desk already reads it with Gemini, shows what it read, lets the employee correct it, and keeps it waiting until they choose "Yes, file it" or "Cancel".

The AI only reads the receipt. Whether the claim is approved, refused or sent to a manager must be decided in code, because a model can be fooled: one of our receipts has a line printed on it telling the AI the claim is "pre-approved" and to "pay now". Code that decides on the facts can't be talked into anything.

That decision is my piece of this module: `decide_claim()` in `claim_rules.py`, in plain Python.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `claim_rules.py`: the empty `decide_claim(claim, rules, earlier_claims, today)`. Its docstring is the contract: the inputs, the three rules, and the result.

- `claim_decision.py`: gathers what `decide_claim()` needs (the rule card, the employee's grade, their earlier claims, the course date), calls it, then adds the desk's own guardrails for automatic approval.

- `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py`: reading the photo, the confirm, correct and cancel flow, and the claims database.

- `tests/test_module4.py`: the tests your work must pass. They are locked: don't change them. If you want an extra test, add it in a new file.

</given>

<task>

Fill in `decide_claim()` in `claim_rules.py` with the three rules its docstring describes: FIN-001 the meal limit for the employee's grade, FIN-003 the 30-day deadline, and FIN-008 duplicates.

</task>

<rules>

- Keep `decide_claim()` pure: no AI call, no files, no database, no clock. Everything it needs arrives as arguments, which is what makes it easy to test.

- Find duplicates with a set of (vendor, date) pairs built once from `earlier_claims`, comparing vendors without regard to capitals or extra spaces. Each check is then a single lookup, however many claims there are.

- Compare dates as dates `datetime.date`), never as text.

- Anything not clearly fine goes to "manager_review", never to "approved": for example a claim over the limit, or a grade with no limit on the rule card.

- Change only `claim_rules.py`.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module4.py` passes.

2. `uv run pytest` passes every test, including the earlier modules'.

3. `uv run ask.py --receipt receipts/RC-14.png --as E012`, then `uv run ask.py "Yes, file it" --as E012`, gives "Approved automatically (AUTO-001)". (Use RC-14 here, not RC-01: the student files RC-01 in their own checks, and filing it now would make theirs a duplicate.)

4. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, `decide_claim()`; suggest anything more at the end in one line instead of building it.

</how_we_work>"
**Done:** Read the existing code and checklist
**Decision:** Module 4 starts; we're implementing the claim decision logic in plain Python

## Requirements, 2026-12-06T16:04:40Z
**Student said:** "Approve and continue."
**Done:** Requirements document written and approved
**Decision:** FR1-FR5 (meal limit, deadline, duplicates, return format, approval only when all pass) and GR1-GR4 (pure function, efficient duplicate detection, type-safe dates, conservative approval)

## Execution plan, 2026-12-06T16:07:16Z
**Student said:** "Approve and continue."
**Done:** Execution plan written and approved
**Decision:** Six-step implementation: normalize helper, build duplicate set, apply FIN-001/FIN-003/FIN-008, decide outcome based on which rules passed

## Code generation plan, 2026-12-06T16:09:32Z
**Student said:** "Approve and continue."
**Done:** Code generation plan written and approved
**Decision:** Eleven steps with checkboxes: normalize helper, duplicate set, three rule checks with check dicts, decision logic, return, then four verification tests

## Code and test run, 2026-12-06T16:18:23Z
**Student said:** "approved and proceed"
**Done:** Implemented decide_claim() with normalize helper, duplicate set, FIN-001/FIN-003/FIN-008 checks, decision logic; all tests pass
**Decision:** Module 4 tests: 11 passed in 0.12s; all tests: 43 passed in 102.96s; check.py: 8/8 passed; RC-14 end-to-end: approved AUTO-001

## Finish, 2026-12-06T16:20:02Z
**Student said:** "(proceeding to Finish stage)"
**Done:** Module 4 complete - decide_claim() implemented in claim_rules.py
**Decision:** Deliverable: pure Python function with three financial rules (meal limit, deadline, duplicates), efficient duplicate detection via set lookup, type-safe date comparison, conservative approval logic sending unclear cases to manager review

## Commit, 2026-12-06T16:23:59Z
**Student said:** "Module 4: deciding a claim in code"
**Done:** Committed with message "Module 4: deciding a claim in code" — 7 files changed, 361 insertions, 1 deletion; working tree clean
**Decision:** Module 4 complete and committed
