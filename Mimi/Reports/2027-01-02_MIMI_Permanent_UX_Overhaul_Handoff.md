# Mimi launcher recovery handoff · 2027-01-02

[HANDOFF: READY FOR TESTING & CHORES]

Source changes are uncommitted in `D:\Leave-it-to-Mimi` on `fix/permanent-launcher-ux` at the requested `43ad0001c9ab430b19b67dab21d20286c52b397c`. Local and remote main had advanced to `8fa05370`. The branch incorporates that follow-up’s launcher and CLI recovery work in the two overlapping modules. Its tests remain on main. The [earlier incident report](2027-01-02_MIMI_Blocked_Apply_Recovery.md) records the live recovery. This task did not rerun it.

## Changes

All paths below are relative to `src/mimi/`.

- `ops/auto_flow.py`, `cli.py` — `_collect_apply_locked` marks a fully received, error-free job RECEIVED and releases its reservation even when destination preflight blocks delivery. Holds, incomplete receipts, cleanup and skill errors still gate release. `show_collect_result` preserves the receipt across delivery retries and checks for a new reservation. Option 2 and interactive `auto-collect-apply` share the menu. JSON and piped runs do not prompt.
- `xuat/exporter.py`, `xuat/indexer.py` — Preflight retains `blocked_paths` and adds per-path `blocked_destinations` with modified, missing, untracked or protected reasons. Blocked delivery writes no game files or Undo run. Discovered isolation cases remain available to Option 5. **S** imports eligible whole files as approved human edits. Warnings require explicit acknowledgement. Rejected files stay intact with line/key diagnostics. Unknown lines are never automatically moved. **Enter** keeps files, **M** reconciles missing-only cases and **F** explicitly backs up and replaces or removes the listed files, including extra lines. Protected destinations cannot be forced. Interactive overwrite consent is scoped to the displayed paths, operations and original hashes.
- `xuat/archiver.py`, `xuat/exporter.py` — Recheck original file hashes before mutation. Undo restores original bytes and the previous managed hash separately so restored manual edits still trigger preflight. Older manifests fall back to their existing hash field. Option 3 undoes file delivery. It cannot reverse a Sync import or draft approval.
- `ops/dashboard.py`, `ops/health.py`, `ops/wizard.py`, `ops/auto_flow.py` — Explain soft warnings, drafts and isolated work. **R** shows up to ten current drafts with validation results. **A** accepts eligible rows shown after a locked recheck. Enter refreshes the main menu. Option 5 offers **C** to collect an active job before retrying. Undo checks the latest run under lock.
- `repair/service.py`, `repair/review.py`, `repair/apply.py` — Option 6 guides audit, plan creation, resume, decisions and preview. Skill edits use clause prompts. Apply requires affirmative consent and a matching preview.

## Test Focus

The critical distinction is whether collection finished safely. A file conflict may defer delivery after verified receipt. It must never release unresolved work, change protected content or consume an Undo slot.

## Remaining Verification

- [ ] **First, smoke the real launcher on isolated copies.** Recreate 13/13 receipts, two valid edited files and an extra Gacha line. Check exact paths/reasons, S importing only valid files, the rejected line/key, Enter preserving bytes, job release, Option 5 availability and Option 2 retry without collecting twice. Exercise F then Option 3 and compare original bytes and managed hashes. Reapply must detect restored edits.
- [ ] Cover incomplete jobs, holds, invalid receipts, cleanup, skill failures, new reservations, warning drift, missing files, untracked files, orphan removal, protected history, unsafe paths and changes after consent. Check old manifests, interrupted runs, LIFO, archive hashes and tamper rejection.
- [ ] Verify interactive CLI, JSON, redirected input and exit codes. Exercise Enter, invalid choices, R/A pagination and stale review, Option 5 local retry, Option 6 resume, cancellation and stale preview rejection.

## Remaining Chores

- [ ] Reconcile `8fa05370` before delivery. Retain its regression coverage. Update the blocked-complete expectation in `tests/test_coverage_conflict_recovery.py` and menu fixtures to exercise structured diagnostics, receipt release and delivery-only retry. Keep incomplete-job assertions strict.
- [ ] Author focused tests, run Ruff and full pytest, update operator docs, then handle source commit and merge through Chores.

**Verification performed** — One `py -3.12 -m py_compile` invocation passed for all 11 changed files. Temporary bytecode was removed. Runtime behavior, tests and lint remain unverified. Schema version 2 and `ops/protocol.py` are unchanged. No live workspace DB, game translation tree, master DB or pre-existing untracked files were edited.
