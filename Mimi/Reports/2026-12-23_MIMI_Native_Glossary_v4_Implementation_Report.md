# Native Canonical Glossary v4 Integration — Core Implementation Report

- **Date:** 2026-12-23
- **Target Repo:** `ImaterialC/Leave-it-to-Mimi` (uncommitted working tree on top of `main@2c82602`)
- **Plan Reference:** [`Mimi/Plans/2026-12-23_MIMI_Native_Glossary_v4_Integration_Plan.md`](https://github.com/ImaterialC/A/blob/10737b55/Mimi/Plans/2026-12-23_MIMI_Native_Glossary_v4_Integration_Plan.md)
- **Upstream Glossary Baseline:** `ImaterialC/PriconneRe-TL@b3b12dedc33a9ba6d0c340cfe92c627c94198b7f` (v4 tree @ `52cec857`)
- **Local MasterDB Reference:** `D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db` (`5164c01fdeec1a51c524943aef17fb76d9bc6239ea418fd9446dc2791333c562`)
- **Status:** Core implementation complete (`py -3.12 -m compileall -q src/mimi` passed); **stopped before tests and chores** per user request and global coding rules.

---

## [HANDOFF: READY FOR TESTING & CHORES]

### Changes

#### 1. New Native 100% Stdlib Glossary v4 Package (`src/mimi/glossary/`) & Read-Only Snapshot Guard
- `src/mimi/glossary/__init__.py` — Public package exports.
- `src/mimi/glossary/contexts.py` — Explicit 87-field `EXPLICIT_FIELD_CONTEXTS` map, `LITERAL_NAME_FIELDS`, `resolve_entry_context()`, `is_literal_name_field()`.
- `src/mimi/glossary/catalog.py` — `GLOSSARY_PROFILE_V4 = "v4-safe-external-1"`, `CONTRACT_REVISION_V4 = 3`, `SCHEMA_VERSION_V4 = 4`, strict `read_json` (duplicate-key / NaN / symlink rejection), `read_manifest` (rejecting co-located `glossary.json` monolith), `compute_tree_sha256`, `domains`, `unit_links`, transient `rule_view`, `detect_git_revision`.
- `src/mimi/glossary/validator.py` — Pure-stdlib safe-external §6 validator (`validate_candidate_conflicts`, `validate_display_conflicts`, `validate_tree`, `require_valid_tree`), aligned with upstream `TL_NOTE_LEAK` and placeholder declarations.
- `src/mimi/glossary/units.py` — Read-only `resolve()` (`sqlite3` `mode=ro`), `_comment_sources`, `changes()`, `ResolvedUnitsSnapshot`, `load_or_build_resolved_snapshot()`, and drift report writer (`write_units_resolve_report`).
- `src/mimi/glossary/staged.py` — `ActiveGlossaryV4`, content-addressed `stage_and_activate_glossary()` with atomic `active.json` LKG pointer retention on failure, and `load_active_glossary()`.
- `src/mimi/glossary/placeholder.py` — Safe-external `GlossaryPlaceholderEngine` (`TOKEN_RE`, `LEAK_RE`, `TL_NOTE_LEAK_RE`, `PROTECTED_SPAN_RE`, `STRUCTURAL_PROTECTED_RE`, `substitute()`, `restore()`, `audit_unmasked_avoid()`, `absent self_ref_style -> soft_flag`).
- `src/mimi/glossary/assignment.py` — `Assignment`, `FinishResult`, `FixNameResult`, payload isolation (`payload_dict()`), `finish(..., newline_mode="exact"|"strip_rhs"|"adaptive")`, standalone literal `fix_name()`, and private local state serialization (`to_local_state()` / `from_local_state()`).
- `src/mimi/db/readonly_snapshot.py` — `GlossaryProfileError`, `WorkspaceSnapshotInfo`, `validate_glossary_profile()` (accepts only `v4-safe-external-1`), `open_workspace_readonly()`, `inspect_workspace_snapshot_readonly()`, `require_workspace_snapshot_profile_readonly()`, and `require_workspace_snapshot_profile()` (fails closed on legacy v2/v3 DBs with `mimi reset --scope db` guidance).

#### 2. Config, Extraction, Global MasterDB (Q1), Materialization & Storage
- `config/default_config.json`, `src/mimi/config.py` — Sole profile `v4-safe-external-1`, `glossary_dir` (`MIMI_GLOSSARY_DIR`), `GlossaryV4Config` (`cache_dir`, `pinned_revision`, `pinned_tree_sha256`, `fail_on_unresolved_units`), `resolved_glossary_dir`.
- `src/mimi/extract/relations.py` — `build_relation_graph()` resolves unit ownership/names via `ActiveGlossaryV4` + `ResolvedUnitsSnapshot` with `Unit_<uid>` fallback preserving `owner_entity_id`.
- `src/mimi/extract/extractor.py` — Records `provenance_json["glossary_v4"]` (`profile`, `tree_sha256`, `resolved_units_sha256`, `upstream_git_rev`, `file_sha256s`, `db_sha256`) and `context_json["glossary_v4_name"]`.
- `src/mimi/extract/global_masterdb.py` — Preserves 100% of approved Global `20230330` coverage (Q1 locked) with isolated, logged v4 avoid-list normalization strictly inside `global_masterdb.py`.
- `src/mimi/db/store.py` — Updated `compute_ordinary_mimi_delta()` for `glossary_v4_name`.
- `src/mimi/workpack/materialize.py` — `V4_DETERMINISTIC_ORIGIN`, `V4NameEntryMeta`, `parse_v4_name_entry_meta()`, `summarize_v4_key_name_constraints()`, `materialize_v4_unit_names()`.
- `src/mimi/ops/reset.py` — Protects `resolved_glossary_dir` and cleans cached `data/glossary_v4/resolved_units_*.json` under `--scope db`/`all`.

#### 3. Workpack Pipeline, Worker Protocol v2.1 (Q3 & Q4), Importer & XUAT/Audit/Skill Rewiring
- `src/mimi/workpack/binding.py` — `BINDING_SCHEMA_VERSION = 2`, `MATCHER_VERSION_V4 = "v4-assignment-1"`, `resolved_units_sha256` binding field.
- `src/mimi/workpack/splitter.py` — Rewired to `ActiveGlossaryV4`, speaker-safe dedup (`_multi_speaker_shared` guard), scene/time sorting (`use_type`, `trigger`, `time`), `schema_version = 4`.
- `src/mimi/workpack/env_builder.py` — Emits v4 workspace guides + `SNAPSHOT_META.json` with zero full glossary copy.
- `src/mimi/workpack/validator.py`, `src/mimi/workpack/warning_review.py` — Rewired to `ActiveGlossaryV4` + `GlossaryPlaceholderEngine` + `evaluate_v4_avoid_rules()`.
- `src/mimi/workpack/importer.py` — Loads private `assignments/<pid>.assignment.json`, executes local `Assignment.finish()` (`hold` keeps DB unchanged & logs review queue; `flag` routes to `DRAFT`; `pass` proceeds to 7-gate validation), and runs standalone literal `fix_name()` with `before` audit logging and singular `flag` routing.
- `src/mimi/ops/manifest.py` — Rewired `current()`, `target_state()`, `project_packet()`, `verify_generation()`, and `freeze()` to `Assignment` (isolated worker payloads with `speakers`, `tokens`, `terms`, `card`, `scene`, `time`, `spk`, `unc`, `ctx`; private `assignments/<pid>.assignment.json` outside `out/` & `jobs/`; `reports/glossary_v4/assignment_gaps_<run>.json`; optional `confirmed_mentions.json`).
- `src/mimi/ops/protocol.py` — Standalone stdlib Worker Protocol v2.1: fixed `XU003_RE` / `CANONICAL_TOKEN_RE` / `LEGACY_TOKEN_LEAK_RE`, window-local `[[1]]` compact wire aliases persisted in `.worker.counts.json["pending_batch"]["aliases"]` & hashed into batch token (Q3), full per-turn `["speakers", ...]` (Q4), multi-unit packing capped at `<= 4` speakers/window, hoisted `card`/`scene`/`time`/`ctx`/`spk`, deterministic non-protected mechanical auto-fixer (`_mechanical_normalize`: ellipsis, full-width punctuation/spaces, ordinary JP dashes excluding katakana `ー`, active alias whitespace trim, conservative dialogue-only trailing flair `♪`/`☆`/`♡`/digit-free `★`), and deterministic alias expansion to canonical `[[G_...]]` before checkpoint save.
- `src/mimi/ops/agent_job.py`, `src/mimi/ops/collector.py`, `src/mimi/ops/auto_flow.py`, `src/mimi/ops/wizard.py`, `src/mimi/runner/pipeline.py`, `src/mimi/cli.py` — Fully rewired to native v4 (`v4-safe-external-1`), passing `assignments_dir` & `reports_dir` into `import_responses()`, keeping `mimi undo` 100% glossary-independent.
- `src/mimi/skill/cli.py`, `src/mimi/skill/inventory.py`, `src/mimi/skill/state.py`, `src/mimi/skill/workflow.py`, `src/mimi/xuat/ownership.py`, `src/mimi/xuat/seeder.py`, `src/mimi/xuat/indexer.py`, `src/mimi/audit/auditor.py` — Rewired to native v4.

#### 4. Legacy v2/v3 Removal
- Deleted all 7 legacy modules: `src/mimi/extract/glossary_sync.py`, `glossary_v3.py`, `glossary_v3_candidates.py`, `glossary_v3_coverage.py`, `glossary_v3_display.py`, `glossary_v3_matcher.py`, `src/mimi/workpack/v3_batching.py`.

---

### Verification Performed & Unverified Scope
- **Verified:** Single syntax check `py -3.12 -m compileall -q src/mimi` passed cleanly (`COMPILE_OK`); `rg` scan confirmed zero stale imports of deleted v2/v3 modules inside `src/mimi/`.
- **Unverified (stopped per handoff rule):**
  - `pytest` unit/integration suite has **not** been updated or run yet (existing tests referencing deleted v2/v3 modules will need migration).
  - Differential parity tests against `PriconneRe-TL@b3b12ded` `tools/glossary/` (`conformance_vectors.json`, `test_v4.py`, `units.resolve()`) have **not** been authored or executed.
  - Live-AI bounded pilot (`103001` Ninon, `110601` Kyaru, `100801` Kokkoro) and `mimi undo` round-trip have **not** been executed.

---

### Test Focus
1. **Upstream Differential Parity (`tests/test_glossary_v4_parity.py`):**
   - Run all `conformance_vectors.json` vectors (substitute + restore + audit + fix_name) against `src/mimi/glossary/` and assert 100% parity with `PriconneRe-TL@b3b12ded/tools/glossary/`.
   - Verify `units.resolve()` against `D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db` produces exact `465` units, `470` `comment_sources`, `10` `comment_members`, `0` unresolved, and deterministic `snapshot_sha256`.
   - Verify staged LKG activation (`stage_and_activate_glossary`) retains prior `active.json` when a staged domain file is corrupted or missing, and rejects co-located `glossary.json` monoliths.
2. **Worker Protocol v2.1 & Crash Recovery:**
   - Verify `[[1]]` aliasing, `["tok", ...]`, `["speakers", ...]` on every turn (no `spk_ref`), multi-unit `<= 4` speaker cap, `[[1]]` collision fallback, and deterministic expansion back to `[[G_...]]` on `worker.py step`.
   - Verify crash recovery (`pending_batch` with `"aliases"`) resumes idempotently and rejects conflicting payloads.
   - Verify `_mechanical_normalize` handles `…`, `\u3000`, full-width punctuation, `──` -> `—` (never touching katakana `ー` or `skill_effects`), `[[ 1 ]]` -> `[[1]]` (only active aliases, never `[[G_...]]`), and dialogue-only trailing flair (`♪`, `☆`, `♡`, digit-free `★`, never outside closing tags).
3. **Assignment Lifecycle & Security Isolation:**
   - Confirm `out/` and `jobs/` never contain private ledgers, `gaps`, or raw unmasked JP keys; `assignments/<pid>.assignment.json` stays private under `dispatch/<run>/assignments/`.
   - Verify `Assignment.finish()` `hold` keeps existing DB row untouched and records review queue; `flag` routes to `DRAFT`; standalone literal `fix_name()` logs `before` and never mutates prose.
   - Verify legacy v2/v3 `mimi.db` fails closed with `mimi reset --scope db` instruction, while `mimi undo` remains 100% glossary-independent.
4. **Global MasterDB (Q1) & Bounded Live-AI Pilot:**
   - Confirm `import-global` preserves 100% of approved Global `20230330` categories with isolated logged avoid-list swap.
   - Run Phase 4 bounded pilot on clean `PriconneRe-TL@b3b12ded` worktree (`103001` Ninon, `110601` Kyaru, `100801` Kokkoro), verify `0` `[[1]]` literal-substitution leaks, apply, and verify `mimi undo --latest`.

### Remaining Chores
- Migrate existing `tests/` away from deleted v2/v3 modules (`glossary_sync`, `glossary_v3*`, `v3_batching`) and add new v4 parity/protocol/assignment tests.
- Run full `pytest` suite and fix any test/runtime edge cases discovered.
- Run Phase 4 bounded live-AI pilot on a clean `PriconneRe-TL@b3b12ded` worktree + `mimi undo` verification.
- Update source-project documentation (`docs/ledger/SYSTEM_LEDGER.md`, `docs/PIPEWORK.md`, `README.md`) after verification passes.
- Commit and push `ImaterialC/Leave-it-to-Mimi` changes once tests and pilot pass.
