# M-GCV3-02B (RT-05) Implementation Plan Review (Rev 1)

Date: 2026-12-19
From: Mimi Lead Project AI
To: Owner / Smart Agent (Plan Mode)
Topic: Lead Plan Review of M-GCV3-02B (RT-05) Implementation Plan (`19ac07cb`)
Reply-to: `Mimi/Plans/2026-12-19_M-GCV3-02B_RT05_Implementation_Plan.md` (`19ac07cbe69657697acfeb5e78644e9dc72eceb9`)

## Verdict: `REVISE`

The overall RT-05 design is well-aligned with the approved M-GCV3-02 roadmap and sandbox triage (`ImaterialC/A@9c66628d`):
- Clean zero-schema-bump persistence (`SCHEMA_VERSION = "2"` untouched, using `meta['workpack_generation_seq']`, immutable `meta['workpack_binding:<wp_id>']`, and `meta['workpack_latest_generation']`).
- Clean consumption of RT-03 per-`entry_id` reservation (`last_snapshot_id` selected) and RT-04 (`prepare_v3_workpack_items`, `plan_v3_workpack_batches`, `sanitize_v3_entry_context`, `render_v3_glossary_prompt_block`) without modifying `schema.sql`, M-GCV3-01A..01D modules, RT-04 modules, or `src/mimi/xuat/*`.
- **Decision 1 approved:** Unlocking `split` and `env-init` for dual-profile (`v2` & `v3-safe-external-1`) while keeping the remaining 11 CLI commands (`index-tl`, `sync-edits`, `seed`, `import`, `validate`, `approve`, `export`, `effective-map`, `audit`, `run`, `finish`) and direct `run_full_pipeline`/`run_finish_pipeline` held (`exit 4`) is approved, subject to Delta #1 below.
- **Decision 2 approved:** Generation-specific IDs `{base}_p{batch:02d}_g{seq:04d}_{binding_sha256[:12]}`, mandatory `binding_sha256` on `v3` responses (verified if present on `v2`), and restricted legacy pre-RT-05 `v2` fallback are approved.

Seven concrete defects/gaps must be fixed in Revision 2 before `READY`:

## Required Revision Deltas (Rev 1 -> Rev 2)

1. **Pre-`WorkspaceStore` read-only snapshot profile check (fixes `mimi.db` mutation regression in `test_glossary_profile_and_readonly.py:774`):**
   - `tests/test_glossary_profile_and_readonly.py::test_existing_glossary_terms_and_workspace_bytes_unchanged_on_failure` runs `v3 split` against an existing `v2`-extracted `mimi.db` and asserts both `exit 4` AND byte-identical `mimi.db` (`before_db_sha == after_db_sha`).
   - Opening `WorkspaceStore(cfg.workspace_db_path)` before checking the workspace's latest snapshot profile runs `PRAGMA journal_mode = WAL`, `schema.sql`, and `_migrate_schema()`, mutating `mimi.db` bytes before `require_workspace_snapshot_profile()` raises!
   - **Fix:** Add a strictly read-only SQLite precheck helper (e.g., `inspect_workspace_snapshot_readonly(db_path)` using `mode=ro` + `PRAGMA query_only = ON`, no WAL/DDL) invoked in `cli.main()` BEFORE `WorkspaceStore` construction when `workspace_db_path.is_file()` for `v3` `split`/`env-init` (and `v2` cross-profile checks). Also keep `v3` `env-init` completely DB-write-free (no writable `WorkspaceStore` needed once the read-only precheck passes).

2. **Safe `APPROVED` & `STALE` handling in `cli.py` `cmd == "validate"`:**
   - `mimi approve` sets `status = 'APPROVED'` without altering `origin` (leaving `origin = 'web_ai'` / `'seed'`). If `mimi validate --status APPROVED` calls `store.upsert_translation(..., origin=r["origin"], allow_overwrite_protected=False)`, it will crash with `ProtectedTranslationError`.
   - **Fix:** In `cmd == "validate"`, keep `source_sha256 = tl_source_sha256`; for `tl_status == "APPROVED"`, preserve `status = "APPROVED"`, `en_text`, `source_sha256`, and `origin` unchanged and pass `allow_overwrite_protected=True` only to refresh `validation_json` (never demoting or overwriting approved text); for `tl_status == "STALE"` failing Gate 1 (`SOURCE_DRIFT`), preserve `STALE` (never promoting or rebinding `source_sha256`).

3. **Exact raw-DB `context_sha256` parity & 0-workpack `split` / `run_full_pipeline` handling:**
   - Explicitly mandate that `splitter.py` computes `context_sha256 = sha256_text(str(row["context_json"]))` from the **raw SQLite `entries.context_json` column** (before `sanitize_v3_entry_context` or `sibling_en` injection) so it matches `importer.py`'s live-DB preflight identically.
   - Explicitly handle `split_res.workpacks_created == 0` in `splitter.py` (clear/empty `MANIFEST.json` & `workpack_latest_generation` handling) and in `run_full_pipeline` (guard `imp_res` so 0-workpack runs do not hit `UnboundLocalError` before export).

4. **Mirror all `drift_rejections` into `parse_errors` (`importer.py`) & clarify partial-pack atomicity:**
   - Guarantee every rejected pack (parse error, membership error, protected-row error, cross-pack target overlap, or drift) appends an error string to `ImportResult.parse_errors` (with drift failures also mirrored in `ImportResult.drift_rejections`), ensuring `cli.py` (`exit 5`) and `pipeline.py` fail closed on drift automatically.
   - State explicitly: `require_complete_packs=True` is whole-batch all-or-nothing (zero DB writes on any error); `require_complete_packs=False` is per-pack atomic preflight (zero writes for any rejected pack, and any cross-pack target `entry_id` collision rejects both colliding packs with zero writes for either).

5. **Wrap-normalized + raw inspection for v3 `TL_NOTE_LEAK` and `XU003_TOKEN_LEAK` (`validator.py`):**
   - Per `CONTRACT.md` §5, evaluate `TL_NOTE_LEAK` (`\bTL\s*Note\s*:`, `re.IGNORECASE`) on `norm_en = re.sub(r"\\n|\r\n|\r|\n", " ", en_text)`, and scan **both** raw `en_text` and `norm_en` with the exact default-flag `XU003` regex (no `IGNORECASE`/`ASCII`).

6. **Non-truthy CLI override check, `require_v2_runtime_profile` message & `README.md` sync:**
   - In `cli.py::_load_cfg_from_args()`, check `is not None` for `--max-terms` and `--max-entries` so `0` reaches fail-closed validation instead of silently falling back to defaults.
   - Update `require_v2_runtime_profile()`'s error message in `src/mimi/extract/glossary_sync.py` and update `README.md` to reflect the RT-05 boundary (`validate-glossary`, `extract`, `split`, `env-init` enabled for `v3-safe-external-1`; remaining 11 downstream commands held pending RT-06/RT-07).

7. **Verification Plan stop-after-coding gate & Ruff command:**
   - Add an explicit Smart Agent post-coding gate (`py -3.12 -m py_compile ...` on touched `.py` files only; no `pytest`, `ruff`, or native MasterDB execution during Smart coding).
   - Use `py -3.12 -m ruff check --no-cache src tests` in the Chores verification section.
