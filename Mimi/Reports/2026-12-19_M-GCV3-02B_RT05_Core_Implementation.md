# M-GCV3-02B (RT-05) Core Implementation Handoff Report

Date: 2026-12-19
From: Antigravity (Execution)
To: Owner / Mimi Lead Project AI / Chores Agent
Topic: M-GCV3-02B (RT-05) Core Implementation — Snapshot-Bound Workpacks, Anti-Drift Import, Non-Partial Finish Gating & v3 Workpack/Env Wiring
Plan Reference: `Mimi/Plans/2026-12-19_M-GCV3-02B_RT05_Implementation_Plan.md` (`873ee25`) + Rev 2 Review Recommendations (`8787326`) & Anti-Over-Engineering Trims
Source Repo / Branch: `ImaterialC/Leave-it-to-Mimi` branch `feat/m-gcv3-02b-rt05-workpack-binding` branched from `origin/main@b019677323e2e5efa4d103ea4a2a92cf0f74c55f` (uncommitted pending Chores verification)

---

## Changes

Implemented the complete M-GCV3-02B (RT-05) plan plus all approved review recommendations and lean trims, keeping `SCHEMA_VERSION = "2"` untouched and leaving `schema.sql`, M-GCV3-01A..01D modules, RT-04 modules (`glossary_v3_matcher.py`, `v3_batching.py`), and `src/mimi/xuat/*` unmodified:

- **`src/mimi/extract/glossary_sync.py` & `src/mimi/extract/__init__.py`**:
  - Added immutable `WorkspaceSnapshotInfo`, `_parse_snapshot_row` (with duplicate-key JSON rejection and `.fullmatch()` 64-hex digest validation), strictly read-only pre-`WorkspaceStore` `inspect_workspace_snapshot_readonly()` / `require_workspace_snapshot_profile_readonly()`, and store-backed `inspect_latest_workspace_snapshot()` / `require_workspace_snapshot_profile()`.
  - Updated `require_v2_runtime_profile()` error message to reflect the RT-05 boundary (`validate-glossary`, `extract`, `split`, `env-init` enabled; remaining 11 commands held pending RT-06/RT-07).
- **`src/mimi/db/store.py` & `src/mimi/db/__init__.py`**:
  - Added `ProtectedTranslationError` and hardened `WorkspaceStore.upsert_translation(..., allow_overwrite_protected: bool = False)` to block non-human overwrites of `APPROVED` / `origin='human'` rows before touching `translation_history` or `translations`.
  - Preserved origin transitions in `translation_history`.
- **`src/mimi/workpack/binding.py` [NEW] & `src/mimi/workpack/__init__.py`**:
  - Added lean stdlib-only immutable binding contract (`WorkpackBindingRecord`, `LinkedTargetBinding`, `is_sha256_hex`, `parse_json_unique_object`, `compute_binding_sha256`, `compute_prior_en_sha256`, `compute_v2_glossary_sha256`, `format_workpack_id` preserving `cat` and `_{uid}`, `allocate_generation_id`, `save_workpack_binding`, `load_workpack_binding`, `save_latest_generation_meta`, `load_latest_generation_meta`, `is_protected_translation`).
  - Kept lean per review trim: stores `include_skill_action_regex: bool` directly instead of an unverified `policy_config_sha256` subsystem.
- **`src/mimi/workpack/splitter.py`**:
  - Added dual-profile (`GlossaryBundle | GlossarySnapshot`) support with additive `SplitResult` fields (`generation_id`, `glossary_profile`, `snapshot_id`, `glossary_sha256`, `skipped_reserved_name_entries`, `skipped_protected_entries`).
  - Enforced positive-int validation on `split_config` (`max_entries_per_batch`, `max_jp_chars_per_batch`, `max_terms_per_batch`) and `limit` unconditionally for BOTH `v2` and `v3`.
  - Selected `e.last_snapshot_id`, `t.origin`, and `t.source_sha256` (`P1 #10`); validated `last_snapshot_id == snap_info.snapshot_id` on all queried active rows for `v3` BEFORE reservation/filtering; excluded `APPROVED`/`human` rows before dedup; preserved `raw_row_by_entry_id` to compute raw-DB `context_sha256` and per-link baselines for frozen RT-04 `LinkedOccurrence` items.
  - Wired `v3` directly into RT-04 (`prepare_v3_workpack_items`, `plan_v3_workpack_batches`, `sanitize_v3_entry_context`, `serialize_v3_relevant_glossary`, `render_v3_glossary_prompt_block`, backtick-escaped dynamically fenced `_render_v3_prompt_md`).
  - Allocated fresh generation IDs (`g0001`, `g0002`, ...) with strict `INSERT` (no overwrite/delete), committed SQLite transaction BEFORE writing pack files, archived `workpacks/generations/MANIFEST_{generation_id}.json`, atomically replaced `workpacks/MANIFEST.json`, and pruned `clean_stale` `VALIDATED` files last. Handled 0-workpack splits cleanly.
- **`src/mimi/workpack/env_builder.py`**:
  - Added DB-write-free `v3-safe-external-1` path: omits full `glossary.json` and `character_voices.json` (and removes stale copies), writes `glossary/SNAPSHOT_META.json`, copies ONLY `01-xunity-syntax.md` (pruning stale `02-*`, `03-*`, `*voice*.md`), and renders non-voice/non-full-glossary `AGENTS.md`, `GEMINI.md`, and `prompts/` accurately noting the RT-05 hold on downstream `v3` CLI commands.
  - Updated `v2` prompts/guides to document `binding_sha256`, `--latest-generation`, non-partial `finish` gating, and minting fresh `split --status FLAGGED` repair packs instead of in-place response re-import.
- **`src/mimi/workpack/validator.py`**:
  - Fixed Gate 1 (`expected_source_sha is not None and expected_source_sha != source_sha`) so blank hashes cannot bypass `SOURCE_DRIFT`.
  - Added dual-profile `GlossarySnapshot` support implementing the exact Contract §5 floor in Gate 5: wrap-normalized `TL_NOTE_LEAK` (`_WRAP_NORMALIZE_RE`) and raw + normalized `XU003_TOKEN_LEAK` (default Unicode semantics, no `IGNORECASE`/`ASCII`).
- **`src/mimi/workpack/importer.py`**:
  - Hardened `extract_json_payload` (16 MiB cap, strict UTF-8, duplicate-key rejection, line-anchored single fenced Markdown block, zero loose prose slicing) and `_normalize_response_items` (strict string typing, empty `"translations": []` rejection, duplicate `entry_id` rejection, mandatory `workpack_id` + 64-hex `binding_sha256` + object root for `v3`).
  - Rejected `--origin human` / empty `origin` spoofing.
  - Implemented full pre-write `BEGIN IMMEDIATE` preflight across all linked targets (unconditional including token-free replies): binding schema/profile/revision/matcher/digest/count checks, snapshot parity, exact membership, `ACTIVE` + `source_sha256`, `APPROVED`/`human` protection, `prior_en_sha256`/`prior_status`/`prior_origin` baselines, raw-DB `context_sha256`, `last_snapshot_id`, v3 reservation & `resolve_v3_entry_context`, duplicate workpack rejection, cross-pack target collision rejection, and per-pack `(ValueError, GlossaryV3Error)` catching.
  - Enforced mandatory error mirroring into `parse_errors` (and `drift_rejections` for drift) + explicit `require_complete_packs=True` whole-batch all-or-nothing vs `False` per-pack atomic preflight (`IMPORTED` on partial/flagged, never `VALIDATED`).
- **`src/mimi/runner/backends.py` & `src/mimi/runner/pipeline.py`**:
  - `AgentCLIBackend` reports missing manifest targets and exposes `{binding_sha256}`.
  - `run_full_pipeline` safely handles 0-workpack splits (`imp_res = None`), enforces `expected_packs` + `require_complete_packs=True`, passes `parent_workpack_ids` on repair rounds, fails fast inside repair rounds, and blocks export on any parse/partial/flagged/zero-import state.
  - `run_finish_pipeline` strictly validates `MANIFEST.json` against `load_latest_generation_meta(store.conn)` (requiring exact `generation_id` and `workpack_ids` match whenever DB latest generation exists — no fail-open bypass), requires complete packs, and blocks export before any write on errors/drift/flags.
- **`src/mimi/cli.py` & `README.md`**:
  - Unlocked `split` and `env-init` for dual-profile (`v2` & `v3-safe-external-1`) with strictly read-only pre-`WorkspaceStore` snapshot profile verification (zero DB creation on absent DB, zero DB byte mutation on mismatch; `v3 env-init` never constructs `WorkspaceStore`), keeping the 11 remaining downstream commands held (`exit 4`).
  - Added `--max-terms` to `split` (using `is not None` for both `--max-entries` and `--max-terms`) and `--require-complete` + `--latest-generation` to `import`.
  - Fixed `cmd == "validate"` (`P0 #3`): selects `t.source_sha256 AS tl_source_sha256`, passes `expected_source_sha=tl_source_sha256`, preserves `APPROVED` (`allow_overwrite_protected=True`, no demotion/crash) and `STALE` on drift, and never overwrites `translations.source_sha256`.
  - Synced `README.md` glossary profile section to the RT-05 boundary.
- **`tests/test_glossary_profile_and_readonly.py` & `tests/test_workpack_rt05_snapshot_binding_and_antidrift.py` [NEW]**:
  - Updated blocked-command parameterization to the 11 held commands, kept `test_existing_glossary_terms_and_workspace_bytes_unchanged_on_failure` untouched, added CLI zero-mutation tests for `v3 split`/`env-init`, and authored offline synthetic RT-05 regression + Contract §5/§6/§7 test suite.

---

## Verification Status (Stop-After-Coding Gate)

- **Verified:** `py -3.12 -m py_compile` passed cleanly (`PY_COMPILE_OK`) across all 15 created/modified `.py` files.
- **Unverified (handed off to Chores Agent):** `pytest`, `ruff check --no-cache src tests`, and native read-only MasterDB smoke check were intentionally NOT executed per the stop-after-coding rule.

---

## Test Focus

1. **Pre-`WorkspaceStore` zero-mutation & 11-command hold (`test_glossary_profile_and_readonly.py`):**
   - `test_existing_glossary_terms_and_workspace_bytes_unchanged_on_failure` (`v3 split` on existing `v2` DB -> exit `4` & byte-identical `mimi.db`).
   - `v3 split` & `v3 env-init` on absent DB (no DB created), `v2` DB, and digest-mismatched `v3` DB (exit `4`, zero byte mutation); matching `v3 env-init` succeeds with zero DB byte mutation.
2. **All RT-05 sandbox safety guards (`test_workpack_rt05_snapshot_binding_and_antidrift.py`):**
   - `APPROVED` & `origin='human'` protection (direct `ProtectedTranslationError`, mixed pack zero-write, `--origin human` rejection).
   - Strict parser & membership (duplicate keys, multi-fence, loose prose, inline backtick prose, non-string `42`, empty `translations: []`, duplicate `entry_id`, duplicate workpack files, cross-pack target collision rejecting both packs).
   - Partial import (`IMPORTED` never `VALIDATED`) vs `require_complete_packs=True` whole-batch zero-write; `mimi import --latest-generation`.
   - Fresh generation IDs (`g0001` -> `g0002`), `format_workpack_id` preserving `_{uid}`, 0-workpack `split` and `run_full_pipeline`.
   - `SOURCE_DRIFT`, `prior_en`/`prior_status` drift, and `mimi validate --status FLAGGED,STALE,APPROVED` preservation without `ProtectedTranslationError` or `source_sha256` rebinding.
   - `finish` fail-closed gating (empty dir, bad JSON, partial pack, stripped `generation_id` in `MANIFEST.json`); `--max-terms 0`, `--max-entries 0`, `--limit 0` failing closed on both `v2` and `v3`.
3. **v3 Lifecycle & Contract §5/§6/§7 conformance:**
   - RT-03 per-`entry_id` reservation before dedup + tampered `last_snapshot_id` `GlossaryV3Error("snapshot_mismatch")`.
   - RT-04 `max_terms_per_batch` re-batching with zero truncation; stripped `glossary_v3_name`/`voice_summary`/`speaker_profile`; raw-DB `context_sha256` parity with `sibling_en`.
   - Non-full-glossary / non-voice `v3 env-init` (only `01-xunity-syntax.md` copied, stale `02-*`/`03-*`/`*voice*` & `glossary.json` pruned).
   - Contract §7 `snapshot-drift` & `token-free-session-mismatch`; Contract §5 wrap-normalized `TL_NOTE_LEAK` and raw/normalized `XU003` (including fullwidth digits and Kelvin `G_K_9001` non-match).
4. **Existing v2 regression tests:** `test_workpack_split_import_validate.py`, `test_runner_pipeline.py`, `test_phase6_regressions.py`, `test_safety_hardening_pre.py`, `test_workpack_v3_batching.py`, `test_glossary_v3_extract_and_candidates.py`.

---

## Remaining Chores

Run in `D:\Leave-it-to-Mimi` (branch `feat/m-gcv3-02b-rt05-workpack-binding`; leave untracked `Leave-it-to-Mimi.zip` excluded):

1. Targeted tests:
   ```powershell
   py -3.12 -m pytest -q tests/test_workpack_rt05_snapshot_binding_and_antidrift.py tests/test_workpack_split_import_validate.py tests/test_runner_pipeline.py tests/test_workpack_v3_batching.py tests/test_glossary_profile_and_readonly.py tests/test_glossary_v3_extract_and_candidates.py tests/test_phase6_regressions.py tests/test_safety_hardening_pre.py
   ```
2. Full test suite:
   ```powershell
   py -3.12 -m pytest -q -ra
   ```
3. Lint check:
   ```powershell
   py -3.12 -m ruff check --no-cache src tests
   ```
4. Native read-only MasterDB smoke check (`D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db`, disposable temp workspace + isolated `MIMI_REPORTS_DIR`):
   - `mimi --glossary-profile v3-safe-external-1 extract` -> `env-init` -> `split --category Character --limit 20`
   - Verify MasterDB SHA-256 unchanged (`5cbca3615a9be857b37b37be6c427c3e1a19023ff98cb491c688d8e957c2536c`), zero sidecars, `env-init` leaves `mimi.db` byte-identical, `skipped_reserved_name_entries > 0`, zero reserved `entry_id`s in packs/`linked_entries_json`, `g0001` + 64-hex `binding_sha256` present, and all 11 held CLI commands still exit `4`.
5. Commit/PR only after verification passes and separate commit/PR authorization is given.
