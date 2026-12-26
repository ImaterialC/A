# Mimi Slice 2A host isolation handoff

[HANDOFF: READY FOR TESTING & CHORES]

Branch `feat/slice2a-host-isolation-export` from verified `origin/main` at `df3d27d08c2ab8c49d22fa0f7f270428d941af09` after checkout and fast-forward pull. Source remains uncommitted locally. [Blueprint §2](https://github.com/ImaterialC/A/blob/dea2bb704da39a7e5d8e9f3ccac5b3d120acd6c8/Mimi/Plans/2026-12-26_MIMI_Slice2_Defect_Containment_And_Worker_Wire_Plan.md)

## Changes

All paths below are relative to `src/mimi/`.

- `db/store.py`, `db/readonly_snapshot.py`, new `ops/isolation.py`, `workpack/splitter.py` implement additive ledger installation under schema 2 with marker `isolation_ledger_schema_version=1`. Read-only legacy absence is allowed. Test `ledger_available`, caller-transaction `record_isolation_case`, replay conflicts, source-aware exclusion and `include_isolated`.
- `workpack/validator.py`, `workpack/importer.py`, `ops/rescue.py` add `detect_wire_echo_leak` with private alias, shared `effective_key_rank`, representative binding checks and per-target live recheck in `import_responses`. Preserve current protected and validated reviewed rows. Record independent resolutions, protected conflicts and mutable defects alongside pack status and receipts. Legacy non-echo validation failures can still write FLAGGED.
- `ops/protocol.py`, `ops/agent_job.py`, `ops/collector.py`, `ops/manifest.py`, `ops/health.py`, `ops/dashboard.py`, `ops/reset.py` cover host-only v2 reads, canonical digests, versioned receipt keys, isolated counts, review and reset. Protocol stays stdlib-only with worker default v1. Use `host=True` for v2 job loading and scans. Checkpoint evidence under `isolated` contains code, reason, prior_attempt, prior_attempt_sha256 and boolean truncated. Agent replies use protocol_version 2 and flat isolated records with entry_id or skill id. Require disjoint exhaustive coverage. Optional ordinary window_collapse is a list of entry_ids and collapsed_ids objects, recomputed from complete attempts. Truncated attempts with window evidence fail closed.
- `skill/workflow.py` and collector stage verified skills in memory via `commit_skill_answers(state_path=None)`. SQLite meta `ops_skill_journal:v2` stores exact staged bytes as JSON text, before/after hashes and receipt hashes. `reconcile_skill_journal` rolls forward before success. All-isolated skill packs skip state replacement. Failed v2 verification rejects the skill batch.
- `ops/auto_flow.py`, `cli.py` hold one operation lock through pending recovery checks, collect, materialization, apply and conditional release. Holds prevent closure. Auto enables isolation, standalone export opts in with `--isolate-defects`.
- `xuat/ownership.py`, `xuat/exporter.py`, `xuat/archiver.py` partition defective candidates before winner selection and check expanded literals. `ExportResult.to_dict()` exposes outcome, counts, issues and blocked paths. All-isolated returns before orphan planning. Protected retirement blocks apply. Backups use `_durable_write_bytes` before IN_PROGRESS. Undo recognizes absent orphans and restores previous timestamps.

## Test Focus

Runtime behavior is unverified. Systemic failures still raise exceptions instead of always returning a fatal result. Host v2 fixtures precede any live v2 producer. Worker v2, wire cleanup and retry-isolated remain Slice 2B. Verify compatibility of the fixture shape before implementing the producer.

## Remaining Chores

1. Run the actual CLI first in a disposable workspace with copied DB, glossary, skill state and scratch TL, archive and job roots. Check legacy open, migration twice, read-only health and a v1 collect/apply/undo. Keep live inputs untouched.
2. Exercise v2 ordinary and skill fixtures with 99 good plus 1 isolated, zero good, explicit holds, hybrid segments, replay, malformed identity, assignment drift, duplicate or missing IDs and collapse windows. Compare health, dashboard, review and receipts. Inject journal crashes and external state drift.
3. Test mixed linked human, approved, reviewed and draft siblings, equal-rank conflicts, source drift, wire arrays with wrappers and NGUI, valid literal exemptions and rollback. Check concurrent collectors, interrupted apply and pointer retention on blocked export.
4. Spy on orphan planning for all-isolated and fsync ordering before IN_PROGRESS. Test one-of-two omission, valid siblings, pattern and skill failures, stricter status, manual edits, reconcile-missing and reappearance. Compare undo bytes and managed rows including prev_updated_at.
5. Author regressions, run full pytest and Ruff, update docs, review the source diff and include the new isolation module. Leave unrelated workspace changes out of delivery.

Only `py -3.12 -m py_compile` ran once on all 20 changed Python files, exit 0. Tests, lint, runtime checks and source publication remain with Chores.
