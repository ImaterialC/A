# Slice 2B worker, wire and retry handoff

[HANDOFF: READY FOR TESTING & CHORES]

Production edits are uncommitted on `feat/slice2b-worker-v2-wire-retry` from `origin/main` at `89b3b74e02f948d7ea5eb7a5097f4e6eb9c80d68`. Scope follows [Rev 3 §3](https://github.com/ImaterialC/A/blob/dea2bb704da39a7e5d8e9f3ccac5b3d120acd6c8/Mimi/Plans/2026-12-26_MIMI_Slice2_Defect_Containment_And_Worker_Wire_Plan.md). Workspace schema remains 2.

## Changes

Paths below are relative to `src/mimi/`.

- `ops/protocol.py` implements v2 `_evaluate_window`, `_step_v2`, `_v2_view` and `_finish`. One atomic results file per bound slot carries English (plus optional skill clauses), hold or isolation. Evidence includes code, reason, escaped excerpt, full attempt SHA-256, truncation flag and window token. Collapse uses frozen non-hold pairs across the window and per pack. Bad slots print #N diagnostics and advance with exit 0, including all-isolated windows. Holds block finish. `_verify_skill_dotnet_cases` separates unavailable/malformed verification (exit 5 before intent) from attributable rejection (DOTNET_REGEX_MISMATCH). Wire echo checks include clause replies. Explicit batch, recovery and type changes emit rules. Same-type continuations suppress them and sections use sec.
- `_store_v2`, `_read_cache_strict`, `guard_pending` and `atomic` are fault-injection points. Assignment/segment-bound intent precedes results. Identical input bytes replay recorded decisions without timed verification or collapse. Existing bytes must match before missing files are written. All digests must match before the receipt, counts and next window replace intent.
- `ops/manifest.py` pins local helper assignment hashes and finish metadata. `ops/agent_job.py` shortens instructions and guards observation. `ops/dashboard.py` and `ops/wizard.py` select versioned prompts. Finish releases the worker lock before invoking the host with an argument list. Legacy assignments and receipts retain v1 paths.
- `cli.py`, `ops/auto_flow.py` and new **untracked** `ops/retry_isolated.py` add retry-isolated and launcher Option 5. Under the operation lock, reconcile stale reservations, LEFT JOIN active entries including missing translations, check current skill groups, resolve clean or inactive targets, route protection conflicts and attempt unique sibling repair. Dry-run returns counts without dispatch. Existing packing filters by eligible IDs and groups. `_Selection.decorate` attaches untrusted repair context and refreshes packet hashes. `reservation` updates packed cases together around publication.
- `ops/isolation.py` preserves failure history by superseding the reserved case and carrying counters into a new OPEN case. `ops/collector.py` resolves successful skill retries. No automatic retry loop.

## Test Focus and edge cases

- Strict replay hashes original bytes, so whitespace changes conflict. The host retains the Slice 2A fallback for older tokenless isolation evidence without finish metadata. Worker intent records window collapse evidence locally. The host can still evaluate a whole pack across split windows, so compare those outcomes.
- Filesystem publication and SQLite cannot commit atomically together. Freeze creates the active PREPARED pointer before the reservation transaction. A publication failure can leave a prepared dispatch with rolled-back reservations. Exercise recovery before release.
- Missing skill state with pending skill cases fails closed. Stale reservations reconcile on the next retry with no active dispatch. Review cases stay out of automatic retry.

## Remaining Chores and verification

Only `py -3.12 -m py_compile` on all ten files and a Python 3.12 AST import walk of protocol.py ran. Both exited 0 with zero mimi imports. Runtime behavior remains unverified.

1. Run the real CLI and frozen standalone worker in disposable workspaces first. Exercise 29 valid + 1 defective, all defective, explicit holds, skill clauses, finish, partial collect/apply and undo. Check agent, hybrid segment and multi-worker routing, ZIP/GitHub compatibility and frozen v1 jobs.
2. On a disposable pre-rescue backup copy with the six-answer fixture, confirm 549 resolved targets are spared. Check absent translations, protected conflicts, stale/removed skills, linked deduplication, dry-run, empty selection, category and pack limits, launcher, repeated failure, close/reopen and publication interruption.
3. Inject missing PowerShell, timeout, malformed rows, wrong IDs and real mismatches. Test collapse 3/10 vs 3/6, wire echoes, rule transitions, stderr redaction and byte counts.
4. Interrupt after intent, k/N and N/N. Block other commands and observation, reject cache corruption and changed input/results, then replay with timed checks and collapse rigged to fail if called. Confirm exactly-once counts and receipts.
5. Author regressions, run full pytest and Ruff, update docs, review scope including the new module and leave unrelated workspace files untouched. Source commit, push, CI and merge remain with Chores.
