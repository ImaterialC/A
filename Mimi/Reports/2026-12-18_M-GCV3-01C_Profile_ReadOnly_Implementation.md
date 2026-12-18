# M-GCV3-01C (RT-02) Implementation Report: Explicit Profile Selection, Fail-Closed Dispatch, and Read-Only MasterDB Coverage

Date: 2026-12-18
From: Smart Agent
To: Owner / Mimi Lead Project AI / Chores Agent
Topic: M-GCV3-01C (RT-02) coding & synthetic test authoring complete (uncommitted on local feature branch)
Reply-to: [M-GCV3-01C Execution Brief](https://github.com/ImaterialC/A/blob/95df6bb08b91a9b66331fcbdfb3faaeaf11ac246/Mimi/Comms/2026-12-18_M-GCV3-01C_Profile_ReadOnly_Execution.md)

## Baseline, Branch, and Repository State

- Source repo: `D:\Leave-it-to-Mimi` (`origin`: `https://github.com/ImaterialC/Leave-it-to-Mimi.git`)
- Exact merged baseline verified: `cad1f207c2bd8f89d25e5b1fc11842c0feaa7e89` (`origin/main`)
- Dedicated local feature branch: `feat/m-gcv3-01c-profile-readonly` (branched directly from `cad1f207c2bd8f89d25e5b1fc11842c0feaa7e89`)
- Source git state: uncommitted local edits only (8 modified tracked files, 2 new untracked files; **no commit, push, PR, merge, or production activation**)
- Existing 01A (`src/mimi/extract/glossary_v3.py`) and 01B (`src/mimi/extract/glossary_v3_display.py`) files: **untouched**

## Exact Changed Paths and SHA-256

| Status | Path | SHA-256 |
|---|---|---|
| Modified | `README.md` | `2a14026bbbb0768405e48129264fdf87875ee40cc149c3708289d2f2dff6887f` |
| Modified | `config/default_config.json` | `3cedcf411bdba3c3f80abb299af2dfb49491351d5898a50699656a5569127723` |
| Modified | `src/mimi/cli.py` | `92d15fec4823162645749836c7c193cb504d9c8e348d61c454fc2d989746e770` |
| Modified | `src/mimi/config.py` | `bcf6d37fd9ca1df9823a85d60db43a651712beb23fc94da372670643ea1b13f6` |
| Modified | `src/mimi/extract/__init__.py` | `d898b1fdedd3e3ba542a6bd79edf3e94fdda82c267a3d084679238303a3df551` |
| Modified | `src/mimi/extract/glossary_sync.py` | `ddf7aafcabcf1f6376a5f447d24295ffb9d908efa5244fcee04fefdc04ab60a8` |
| Added | `src/mimi/extract/glossary_v3_coverage.py` | `2d821f2af213137d2a582e4942c596308a26aa06e01d7d0db742bf65267cafef` |
| Modified | `src/mimi/extract/relations.py` | `b852e5d351c20dd5ebbacbd118c02fe866f484380646205bf980168a8911f52e` |
| Modified | `src/mimi/runner/pipeline.py` | `aad6fdf6f929259c2f3c382f02c7d33aef0c3b0505b6d1cfe98a1681b73bc950` |
| Added | `tests/test_glossary_profile_and_readonly.py` | `b047348912df6c115eaa05acb7c3df0d240970e9563b4d603509c51defd394d6` |

## Concise Rationale & Design Boundaries

1. **Explicit Profile Selection (No Fallback / No Auto-Switch):**
   - Added `GLOSSARY_PROFILE_V2 = "v2"`, `GLOSSARY_PROFILE_V3 = "v3-safe-external-1"`, and `SUPPORTED_GLOSSARY_PROFILES` in `src/mimi/config.py`, plus explicit `"glossary_profile": "v2"` default in `config/default_config.json`.
   - `validate_glossary_profile` rejects unknown, empty, whitespace-padded, or non-string profiles (including `v3`, `v3-reference-1`, `misora-gloss01-1`) with `GlossaryProfileError`.
   - `load_glossary_bundle` fails closed on missing files (`FileNotFoundError`), non-regular files, invalid UTF-8/JSON, non-object JSON, malformed top-level sections, and schema mismatches (`GlossarySchemaError`, explicitly noting automatic schema switching is disabled when `schema_version == 3`).
   - No stale cache: both v2 and v3 loaders read directly from disk on every invocation.

2. **Fail-Closed Dispatch Before `WorkspaceStore` Construction & Mutation:**
   - Moved `validate-glossary`, profile validation, v3 downstream holds, and v2 glossary pre-loading ahead of `WorkspaceStore(cfg.workspace_db_path)` in `src/mimi/cli.py`.
   - `validate-glossary` never constructs `WorkspaceStore` and performs no workspace creation/migration/sync or workpack/report/TL writes under either profile.
   - `load_and_sync_glossary` enforces `require_v2_runtime_profile` and loads/validates the v2 bundle before opening a transaction or executing `DELETE FROM glossary_terms`.
   - Direct public pipeline entry points (`run_full_pipeline`, `run_finish_pipeline` in `src/mimi/runner/pipeline.py`) enforce `require_v2_runtime_profile` and pass `profile=cfg.glossary_profile` to `load_and_sync_glossary` before any write.

3. **Deliberate CLI Command Classification:**
   - **Read-only glossary validation (`validate-glossary`)**: supports `v2` and `v3-safe-external-1`; never opens `WorkspaceStore`.
   - **Glossary-loading workflow commands (`extract`, `sync-edits`, `split`, `env-init`, `import`, `validate`, `audit`, `run`, `finish`)**: reject unknown profiles and `v3-safe-external-1` before `WorkspaceStore`; under `v2`, pre-validate/load glossary before `WorkspaceStore`.
   - **V3-held downstream commands without v2 glossary-file prerequisite (`index-tl`, `seed`, `approve`, `export`, `effective-map`)**: reject unknown profiles and `v3-safe-external-1` before `WorkspaceStore`; preserve v2 operation without requiring a glossary file.
   - **Glossary-independent inspection (`status`)**: validates known profile (`v2`/`v3-safe-external-1`), no glossary file prerequisite or v3 hold.
   - **Recovery (`undo`)**: completely independent of current glossary file and profile so recovery is never blocked by glossary state.

4. **V3 Read-Only MasterDB Coverage (`src/mimi/extract/glossary_v3_coverage.py` + shared `relations.py`):**
   - Extracted `PlayableEvidence` and `collect_playable_evidence(conn)` in `src/mimi/extract/relations.py` and reused it inside `build_relation_graph` without changing existing graph routing or playability semantics.
   - `validate_glossary_v3_against_db` consumes `load_glossary_v3` (01A), `GlossaryV3DisplayComposer` (01B), `open_readonly_sqlite` (`mode=ro&immutable=1`, `PRAGMA query_only = ON`, `PRAGMA trusted_schema = OFF`, regular-file/header/sidecar checks), and `collect_playable_evidence`.
   - Uses graph evidence (`unit_profile`, `unit_comments`/`room_unit_comments`/`unit_background` including qualified suffixes `02`/`31`/`32`/`61`, and `unit_skill_data` + non-empty `unit_data.comment`), not legacy `uid < 200000`.
   - Separates `unresolved_playable_units` (fails coverage; `display_en=None`, `file_stem=Unit_<id>`, no guessed English) from `non_playable_units` / `unresolved_non_playable_units` (diagnostic only).
   - Preserves `unit_overrides > non_playable_units > lexical` precedence and provenance (`resolution_source`, `display_ref_entry_id`, `display_ref_variant_entry_id`, `matched_base_entry_ids`, `matched_variant_entry_ids`) with zero speaker/voice inference.
   - Reports explicit snapshot/DB provenance, counts, unit display+stem records, applicable playable variant coverage, active guild coverage (primary `jp` + `aliases_jp`, skipping `-`/`？？？`), and explicit `status` (`ok` / `coverage_incomplete` / `schema_incomplete`) with `scope: "read_only_masterdb_coverage_only"` to prevent fake full certification on missing/empty tables or columns.
   - Out of scope (preserved untouched): RT-03 profile/background override applicability & extraction candidates, M-GCV3-02 workpack/export integrity, SQLite schema changes, production activation.

## Supported CLI & Config Surface

- **Precedence** (lowest to highest):
  1. `config/default_config.json` (`"glossary_profile": "v2"`, `"glossary_path": ""`)
  2. `local_config.json` and `--config <path>`
  3. Environment variables: `MIMI_GLOSSARY_PROFILE`, `MIMI_GLOSSARY_PATH`
  4. Global CLI flags (before subcommand): `--glossary-profile <profile>`, `--glossary-path <path>`
- **Supported profiles**: `v2` (default), `v3-safe-external-1` (explicit opt-in; read-only `validate-glossary` only in RT-02)
- **CLI error codes**:
  - `GLOSSARY_PROFILE_ERROR` -> exit `4`
  - `GLOSSARY_V3_ERROR` (includes `code`, `location`) -> exit `4`
  - `GLOSSARY_SCHEMA_ERROR` -> exit `4`
  - `DATABASE_SAFETY_ERROR` / `NOT_FOUND` -> exit `3`
  - `validate-glossary` `ok: false` (`coverage_incomplete` / `schema_incomplete`) -> exit `5`
- **Safe read-only v3 validation invocation**:
  ```powershell
  py -3.12 -m mimi --json --glossary-profile v3-safe-external-1 --glossary-path <path-to-v3-glossary.json> --derived-db <path-to-master_cdb_derived.db> validate-glossary
  ```

## Observed vs. Unverified

- **Observed (verified in this session):**
  - Clean baseline checkout and branch creation from `cad1f207c2bd8f89d25e5b1fc11842c0feaa7e89`.
  - Quick syntax check passed (`py -3.12 -c` `py_compile` on all 8 changed/added Python files + `json.loads` on `config/default_config.json` -> `SYNTAX_OK 8`).
  - Exact SHA-256 digests recorded for all 10 changed/added files.
- **Unverified (deferred to Chores per coding-only stop rule):**
  - `pytest` (RT-02 targeted suite, v2/01A/01B regressions, and full test suite).
  - `ruff check src tests`.
  - Pinned upstream `03b6abce8c8ccef1a77d24e8d2c662d9525fcb7b` `docs/glossary/glossary.json` read-only probe.
  - Native local Windows read-only MasterDB (`D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db`) coverage probe with before/after SHA-256, sidecar check, and absent workspace verification.

## [HANDOFF: READY FOR TESTING & CHORES]

- **Changes:**
  - `config/default_config.json`, `src/mimi/config.py`: `GLOSSARY_PROFILE_V2`, `GLOSSARY_PROFILE_V3`, `SUPPORTED_GLOSSARY_PROFILES`, `MimiConfig.glossary_profile`, `MIMI_GLOSSARY_PROFILE` env support.
  - `src/mimi/extract/relations.py`: `PlayableEvidence`, `collect_playable_evidence` shared by `build_relation_graph` and v3 coverage.
  - `src/mimi/extract/glossary_sync.py`: `GlossaryProfileError`, `validate_glossary_profile`, `require_v2_runtime_profile`, fail-closed `load_glossary_bundle` and `load_and_sync_glossary`, profile-dispatched `validate_glossary_against_db`.
  - `src/mimi/extract/glossary_v3_coverage.py`: `validate_glossary_v3_against_db` read-only MasterDB coverage validator consuming 01A snapshot and 01B composer.
  - `src/mimi/extract/__init__.py`: re-exports for new profile/coverage helpers.
  - `src/mimi/runner/pipeline.py`: direct `require_v2_runtime_profile` + profile-scoped `load_and_sync_glossary` guards in `run_full_pipeline` and `run_finish_pipeline`.
  - `src/mimi/cli.py`: `--glossary-profile` / `--glossary-path` flags, 5-bucket pre-`WorkspaceStore` command guard & read-only `validate-glossary` dispatch, structured `GLOSSARY_PROFILE_ERROR` / `GLOSSARY_V3_ERROR` error handlers.
  - `tests/test_glossary_profile_and_readonly.py`: synthetic RT-02 suite covering all acceptance criteria.
  - `README.md`: documented selector precedence, safe read-only validation invocation, RT-02 v3 hold, and `undo` independence.

- **Test Focus:**
  - Default/explicit `v2` compatibility, config/env/CLI precedence, and `validate-glossary` read-only behavior (absent workspace not created).
  - Explicit `v3-safe-external-1` validation, graph-evidence playability parity with `relations.build_relation_graph` (collab `>= 200000` via skill+comment / `unit_background` suffix `31` / `room_unit_comments` suffix `02`; non-playable low-ID `< 200000` dummy with blank comment).
  - Fail-closed rejection (unknown profiles, schema v2/v3 cross-mismatch, missing/malformed files, no stale cache, no fallback to v2 or empty bundle).
  - Existing workspace DB bytes and `glossary_terms` rows unchanged across CLI and direct `load_and_sync_glossary` failures.
  - All 14 blocked v3 commands reject before `WorkspaceStore` creation; direct `run_full_pipeline`/`run_finish_pipeline` guards reject before mutation; `undo` remains independent of missing glossary and `v3-safe-external-1`.
  - V3 coverage failure classification (`coverage_incomplete` for unresolved playable units / missing variants / missing guilds; `schema_incomplete` for missing tables/columns or 0 playable units; `DATABASE_SAFETY_ERROR` for missing/corrupt/sidecar DB).

- **Remaining Chores (Remaining Tests for Chores Agent):**
  1. **Verify worktree baseline & artifact hashes** in `D:\Leave-it-to-Mimi` (`git rev-parse HEAD`, `git branch --show-current`, `git status --short --untracked-files=all`, SHA-256 match against table above).
  2. **RT-02 targeted + v2/01A/01B regression tests:**
     ```powershell
     py -3.12 -m pytest -q tests/test_glossary_profile_and_readonly.py tests/test_glossary_v2.py tests/test_glossary_v3_loader.py tests/test_glossary_v3_display.py tests/test_runner_pipeline.py tests/test_extract_and_delta.py
     ```
  3. **Full test suite:**
     ```powershell
     py -3.12 -m pytest -q
     ```
  4. **Ruff lint check:**
     ```powershell
     py -3.12 -m ruff check src tests
     ```
  5. **Pinned upstream v3 snapshot + local read-only MasterDB coverage probe (zero mutation):**
     - Extract pinned `03b6abce8c8ccef1a77d24e8d2c662d9525fcb7b:docs/glossary/glossary.json` from `C:\[Gacha]\PriconneRe-TL` to a temp file; confirm exact SHA-256 `86e147023c7412d66e8bf6c10dd4a262b02cb5b42c672079e816b090b3488756`.
     - Record before/after SHA-256 and sidecar status (`-wal`/`-shm`/`-journal`) of `D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db`.
     - Run `py -3.12 -m mimi --json --glossary-profile v3-safe-external-1 --glossary-path <temp_pinned_v3> --derived-db D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db --workspace-db <temp_nonexistent_dir>\mimi.db validate-glossary`.
     - Confirm exit code, `ok`/`status`/`scope`, `snapshot.sha256`, `source_db.db_sha256`, `counts` (playable vs non-playable, variants, guilds), before/after MasterDB SHA-256 equality, zero sidecars, and non-existence of `<temp_nonexistent_dir>\mimi.db`.
  6. **Verify no unintended repo changes** after tests (`git status --short --untracked-files=all` and artifact SHA-256 unchanged). Do not commit, push, PR, or merge without separate authorization.
