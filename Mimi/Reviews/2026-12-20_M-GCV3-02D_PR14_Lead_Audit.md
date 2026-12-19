# Lead Exact-Head Audit — M-GCV3-02D (RT-07) / PR #14

- **Date:** 2026-12-20
- **Auditor:** Mimi Lead Project AI
- **Target Branch / PR:** `ImaterialC/Leave-it-to-Mimi` (`feat/m-gcv3-02d-rt07-shared-keys-recovery-simulator` -> `main`, PR #14)
- **Base SHA:** `08f16899ad681ca18bef1316a548a7f4845e8ce1`
- **Audited Head SHA:** `ef8f5f6b1a28fa2e4eda6c14e768197707876da1` (Tree `97fd38f8405d1902568a18f6c75c9ca8affb8a56`)
- **Verification Evidence:**
  - Ruff `--no-cache` (exit 0), full pytest (`276 passed`, 0 failed, 0 skipped), native Windows read-only MasterDB (`5cbca361`) + pinned `03b6abce` glossary (`86e14702`) + disposable 18-file `PriconneRe-TL` copy smoke across all 7 newly unlocked `v3` commands (`index-tl`, `seed`, `sync-edits`, `export`, `effective-map --staged`, `run --backend prepare`, `finish`, plus `undo --list` / `undo --latest --force`): `ImaterialC/A@bc146ecb` (`Mimi/Reports/2026-12-20_M-GCV3-02D_RT07_Verification_And_Publish.md`)
- **Verdict:** **PASS — APPROVED FOR SQUASH-MERGE**

---

## 1. Exact-Head Diff & Boundary Verification

Inspected all 17 changed files (`16` modified, `1` added; `+2,429 / -373`) directly from `ImaterialC/Leave-it-to-Mimi@ef8f5f6b1a28fa2e4eda6c14e768197707876da1`:

- **Locked boundaries intact:** `src/mimi/db/schema.sql` (`SCHEMA_VERSION = "2"`), `src/mimi/db/store.py`, `src/mimi/extract/glossary_v3.py`, `glossary_v3_display.py`, `glossary_v3_coverage.py`, `glossary_v3_matcher.py`, `src/mimi/extract/__init__.py`, `src/mimi/workpack/__init__.py`, `v3_batching.py`, `splitter.py`, `binding.py`, `src/mimi/xuat/__init__.py` (free of eager `.exporter` imports), `codec.py`, `config/*`, and untracked local `Leave-it-to-Mimi.zip` are 100% untouched.
- **Zero external runtime dependencies:** Stdlib-only Python 3.12 across all modified and added modules.
- **CI honesty:** `ImaterialC/Leave-it-to-Mimi` has `0` configured CI check runs; approval relies strictly on verified local exact-head execution evidence (`bc146ecb`) + this direct exact-head source audit.

## 2. Invariant-by-Invariant Source Audit

| Invariant / Requirement | Audited Source | Result |
| --- | --- | --- |
| `P1 #10` Shared-key groups before filtering, `v3` naming constraints & `SOURCE_DRIFT` | `glossary_v3_candidates.py`, `ownership.py`, `exporter.py`, `seeder.py`, `indexer.py`, `warning_review.py`, `validator.py` | **PASS** — `parse_v3_name_entry_meta` + `summarize_v3_key_name_constraints` enforce strict `last_snapshot_id` & JSON typing; `ownership.py` builds full active key groups before pattern/status filtering, checks narrowed `protected_human_conflict`, hard-fails `v3_reserved_name_conflict` & `v3_manual_review_name_conflict` with actionable `resolution_hint`, never auto-emits untranslated reserved names, and surfaces all-drifted files via `OwnershipPlan.drifted_entries` -> `ExportValidationError("SOURCE_DRIFT")`. `seeder.py` enforces reserved/manual-review + memoized Gate 5 `error_findings`. `indexer.py` runs all guards before `if not managed_rows`, blocks empty RHS / unknown / duplicate keys, avoids manual-review edit deadlock and spurious untouched reserved-name promotion, and shares `materialize_warning_ack_from_validation` with `approve_translations`. |
| `P1 #6` Unified write-ahead manifest, retirement safety & deterministic 2-hash crash recovery | `archiver.py`, `exporter.py`, `cli.py` | **PASS** — `plan_duplicate_retirement` is purely in-memory; zero-mutation `--apply` and standalone `archive_duplicates` create no `run_dir`/`manifest.json`/`archive_runs` row; unified `--apply` writes backups + atomic `IN_PROGRESS` manifest -> managed writes -> orphan prunes -> pre-verified retirement -> single SQLite commit -> atomic `COMMITTED` flip; `scan_pending_apply_manifests` catches Window A, Window B, and `CORRUPT` / backup-only dirs across `export --apply`, `undo_run`, `sync_manual_edits`, and `undo --list`; `recover_interrupted_apply` is 100% glossary-independent, 2-hash verified, drift-refusing without `--force`, and idempotent on `UNDONE` retries; `undo_run` enforces `tl_text_dir`, strict UTF-8 on post-modified unmanaged append, and `was_managed=False` DB rollback while preserving non-`COMMITTED` refusal. |
| `P1 #9` Staged-delete & simulator parity | `exporter.py`, `simulator.py`, `cli.py` | **PASS** — Shared `compute_managed_orphans` aligns `--dry-run`, `--stage`, live `effective-map`, `effective-map --staged`, and `--apply`; `--stage` purges stale `staging_dir/0_MasterDB/` and atomically writes typed `stage_manifest.json`; `simulate_xuat_load` detects `.zip` files before `should_skip_text_file`, tracks `skipped_scoped_entries` and `overwritten_collapsed`; `diff_effective_maps` accurately reports `removed_keys`, `winner_moved_from_managed`, `still_shadowed_by_unmanaged`, `still_shadowed_conflicting` (last managed writer), and `unsupported_coverage`. |
| Final 7 `v3-safe-external-1` CLI unlocks & pre-`WorkspaceStore` read-only guards | `cli.py`, `pipeline.py`, `glossary_sync.py`, `env_builder.py`, `README.md` | **PASS** — All 17 commands support `v3-safe-external-1` (`v2` stays default; `v2` glossary-optional commands preserved; `undo` remains glossary-/profile-independent); pre-`WorkspaceStore` RO checks enforce profile-only on `v3 run` and exact `glossary.sha256` lock on all 12 snapshot-bound commands; `effective-map --staged` is DB-write-free for both profiles; zero `glossary_terms` writes under `v3`. |
| Regression suite & hygiene | `tests/test_glossary_profile_and_readonly.py`, `tests/test_phase6_regressions.py`, `tests/test_rt07_shared_keys_recovery_and_simulator.py` | **PASS** — 276 passed, 0 failed, 0 skipped; Ruff clean; zero `_legacy` literals; `test_phase6_regressions.py` retains all LIFO/run-ID assertions with a real reviewed row after zero-mutation applies stopped creating empty runs. |

## 3. Non-Blocking Observation

- `README.md` mentions `approve --ack-warnings` as the owner-only warning acknowledgement path and omits explicitly naming `sync-edits --ack-warnings` (which is documented in `cli.py --help` and `env_builder.py`). Non-blocking; can be touched up opportunistically in M-GCV3-03 if desired.
