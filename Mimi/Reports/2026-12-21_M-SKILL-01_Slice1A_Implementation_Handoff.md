# M-SKILL-01 Slice 1A Implementation Handoff

- **Date:** 2026-12-21
- **Target Repo:** `ImaterialC/Leave-it-to-Mimi` (`D:\Leave-it-to-Mimi`, baseline `bfb2f7110eef8c5c7faec05551d867419d9bfd46`)
- **Governing Plan & Synthesis:**
  - Slice 1A Plan: `ImaterialC/A@5a4883384a4a8f3276645443f395a3a815d0a5c7`
  - Peer Review Synthesis & Verification Runbook: `ImaterialC/A@2880271b9f842957b0d03d90511ce36d87145538`
- **Status:** Core implementation + focused invariant tests complete and `py_compile`-verified; unverified by `pytest`, `ruff`, live CLI runs, and Git publish (handed off to Chores Agent per runbook).

---

## Changes

### Modified Files
- `src/mimi/extract/readonly.py` — Added `load_full_kyouka_provenance()` returning raw parsed `cdb_master_provenance.json` and optional `.meta.json` with explicit parse diagnostics (leaving `load_kyouka_provenance()` unchanged).
- `src/mimi/extract/extractor.py` — Wired `assert_no_extended_skill_columns()` right after opening `src_conn` so direct Python callers of `extract_derived_db()` also hit the interim F-01 guard.
- `src/mimi/cli.py` — Registered `mimi skill`, dispatched `cmd == "skill"` before `WorkspaceStore` opens (100% write-free on `data/mimi.db`, glossary-profile independent), added pre-`WorkspaceStore` `guard_ordinary_extract_against_extended_skill_db()` for `cmd in ("extract", "run")`, and added structured exit-`3` handlers for `ExtendedSkillDbExtractGuardError` and `SkillProvenanceError`.

### New Files
- `src/mimi/skill/__init__.py` — Public Slice 1A exports.
- `src/mimi/skill/provenance.py` — 20-slot/7-value schema & Kyouka provenance gate (`validate_skill_derived_db`), distinct error taxonomy (`STALE_FIVE_SLOT_DB`, `SPARSE_ANCHOR_UNAVAILABLE`, `MISSING_RF_TABLE_OR_COLUMNS`, `PROVENANCE_MISSING`/`CORRUPT`/`HASH_MISMATCH`/`TWIN_COUNT`, `UNMAPPED_UNIT_SKILL_DRIFT`, advisory `.meta.json` checks), interim F-01 guard (`assert_no_extended_skill_columns`, `guard_ordinary_extract_against_extended_skill_db`), protected output-directory validator (`resolve_safe_skill_output_dir`), and atomic JSON writer (`write_json_atomic`).
- `src/mimi/skill/assembly.py` — CR-preserving `decode_skill_action_text()`, verified `apply_skill_text_store_plate_rule()` wired directly into `assemble_skill_popup()`, dual-form lookup normalization (`initial` & `retry` forms + SHA-256s + retry-bail guards for `※`/`[`), character-by-character unsupported brace/placeholder scanner (`{1+}`, `{foo}`, unmatched `{`/`}` -> `HELD`), and per-occurrence non-aliased capture allocation.
- `src/mimi/skill/inventory.py` — Exact `PlayableEvidence.is_playable(..., has_comment=...)` gating, deterministic `CANONICAL_UNIT_SKILL_SLOTS` order, coalesced `rf_paths` + cycle-protected RF traversal, strict numeric `action_1..20` occurrence extraction (`depend_action_*` strictly metadata-only, `level_up_disp` separate), skill-level numeric metadata + metadata-inclusive `content_sha256`, dual-form global collision index (`initial` & `retry` with parameter/cast-time divergence signals), and folded playable + full-table corpus census.
- `src/mimi/skill/reconstruct.py` — Resilient prefix-anchored 12-ref empirical parity verifier (`CONFIRMED_12_REFERENCES`, explicitly labeled `python_re_reference_parity_only`), strictly private constant-folding helper (`_infer_verified_constant_value`), two unequal scaling sample sets (`1001..` / `2001..`), and all 4 Akari (Angel) `113701` invariants (`1137001`/`1137003`, `1137002`, `1137012`/`1137212`, `1137013`).
- `src/mimi/skill/cli.py` — `mimi skill inventory | preview | verify-refs`.
- `tests/test_m_skill_01_slice1a.py` — 9 high-signal parametrized invariant tests (offline synthetic DB fixtures, zero live DB/TL dependencies).

---

## Key Design Rationale

1. **Provenance Error Taxonomy & Zero False-Fail Scoping:** Checked `resolved_tables[tbl].unavailable_columns` **before** SQLite missing-column checks so sparse-anchor degradation (`SPARSE_ANCHOR_UNAVAILABLE`) is never mislabeled as `STALE_FIVE_SLOT_DB`. Scoped `unmapped_column_census[*].other == []` strictly to `unit_skill_data` (where Kyouka enforces the 13 all-zero contract), kept `skill_data`/`skill_action` `other` counts observational, did not require twins/census on optional `unit_skill_data_rf`, and treated `.meta.json` as optional/advisory (validating only keys present).
2. **Coalesced `rf_paths` Identity:** Keyed `popup_id` on `u{unit_id}:{slot_name}:s{resolved_skill_id}:{display_variant}` and stored all matching RF chains/intervals in `rf_paths`. This avoids duplicate popups if multiple level intervals target the same `rf_skill_id` and keeps `popup_id` stable if `min_lv` shifts, while preserving every `(rf_row_id, min_lv, max_lv)`.
3. **Consolidated Stamped Manifests (Lean Footprint):** Folded census into `inventory.py` and wrote a single atomic `data/skill_effects/skill_inventory.json` (plus `ref_reconstruction.json` on `verify-refs`), each stamped with `derived_db_sha256`, `truth_version`, and `adapter_contract_sha256` so crashes cannot mix generations. Dropped redundant `reports/skill_census.md` and `storage.py`.
4. **F-01 Pre-`WorkspaceStore` Placement:** Placed `guard_ordinary_extract_against_extended_skill_db()` right after `assert_workspace_not_aliasing_sources()` (after glossary validation so existing glossary exit-`4` CLI tests remain intact, and strictly before `ops_lock`/`WorkspaceStore` so rejected `extract`/`run` leaves `data/mimi.db` untouched with zero `-wal`/`-shm` creation).
5. **Dual-Form Lookup Preservation:** Retained separate `initial_lookup_*` and `retry_lookup_*` hashes and separate `collision_groups_by_form["initial"]` / `["retry"]` indices pending the Pre-1B live Harmony re-entry trace, marking `predicted_lookup_*` explicitly as provisional.

---

## Test Focus

- Provenance acceptance of direct adapter builds without `.meta.json`, `decryption_outcome="partial"`, non-empty `skill_data`/`skill_action` `other` census, and 1-twin `unit_skill_data_rf`, plus all 8 error taxonomy branches.
- Pre-`WorkspaceStore` F-01 refusal on both `extract` and `run` (exit `3`, zero `mimi.db`/`-wal`/`-shm` creation) without regressing existing 5-slot `pytest` tests.
- Exact `PlayableEvidence.is_playable` comment gating, `ref_master_db_path` exclusion, physically reordered `action_10`/`action_2` numeric ordering, duplicate/gap/depend-only/external-depend handling, RF coalescing & cycle breaking, plate rule + CR preservation + retry-bail + unsupported-brace `HELD` states, dual-form collisions, resilient shifted-line reference reconstruction, and `--out-dir` boundary protection.

---

## Remaining Chores & Verification Delta (For Chores Agent)

**Unverified in this turn:** `ruff`, `pytest`, live CLI execution against `D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db` + `C:\[Gacha]\PriconneRe-TL`, and feature-branch commit/push in `D:\Leave-it-to-Mimi` (only `py_compile` and zero-`_legacy` check ran).

**Runbook Delta vs. `ImaterialC/A@2880271b` Section 3:**
- All CLI commands and exit codes match Section 3 verbatim:
  - `py -3.12 -m mimi --json skill inventory` -> writes `data/skill_effects/skill_inventory.json` (single consolidated manifest; no separate `provenance.json`/`census.json`/`reports/skill_census.md`).
  - `py -3.12 -m mimi --json skill preview --unit 113701` -> strictly read-only (zero files written).
  - `py -3.12 -m mimi --json skill verify-refs` -> writes `data/skill_effects/ref_reconstruction.json` (exit `0` on `12/12` + `akari_ok: true`).
  - Negative stale-DB check returns exit `3` (`error: "SKILL_PROVENANCE_ERROR"`, `reason_code: "STALE_FIVE_SLOT_DB"`).
  - Negative F-01 check returns exit `3` (`error: "EXTENDED_SKILL_DB_EXTRACT_GUARD"`).
  - Negative `--out-dir` check under `C:\[Gacha]\PriconneRe-TL` or `D:\Kyouka-Asset-Explorer-Beta` returns exit `3` (`error: "DATABASE_SAFETY_ERROR"`).
- **Exact files to stage on `feat/m-skill-01-slice1a` (leave pre-existing dirty/untracked files untouched):**
  - `src/mimi/extract/readonly.py`
  - `src/mimi/extract/extractor.py`
  - `src/mimi/cli.py`
  - `src/mimi/skill/` (`__init__.py`, `provenance.py`, `assembly.py`, `inventory.py`, `reconstruct.py`, `cli.py`)
  - `tests/test_m_skill_01_slice1a.py`
