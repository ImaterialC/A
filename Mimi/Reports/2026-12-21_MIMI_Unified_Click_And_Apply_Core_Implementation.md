# Leave-it-to-Mimi — Unified Click-and-Apply Core Implementation Handoff

- **Date:** 2026-12-21
- **Plan:** `Mimi/Plans/2026-12-21_MIMI_Unified_Click_And_Apply_Implementation_Plan.md` (`ImaterialC/A@2c313f9`)
- **Repo:** `ImaterialC/Leave-it-to-Mimi` (uncommitted working tree on `main` @ `769e0ff`)
- **Verification Run:** Single `py -3.12 -m py_compile` across all 24 new/modified Python modules — **PASS (`PY_COMPILE_OK`)**.
- **Unverified:** Full `pytest` suite, `ruff` lint, new unit/integration tests, and real-DB disposable dry-run have **not** been run (stopped after core coding for Chores/Testing handoff).

---

## Changes

### New Modules
- `src/mimi/progress.py` — Single-threaded stdlib `ProgressBar` and `ProgressReporter.stage()` (stderr-only, TTY-gated, ASCII fallback, silent on `--json`).
- `src/mimi/workpack/materialize.py` — `materialize_v3_reserved_names()` materializes clean `reserved_from_llm_workpack=True` & `not requires_manual_review` names as `REVIEWED` (`origin="glossary_v3_deterministic"`), deferring keys with unresolved manual-review siblings.
- `src/mimi/skill/state.py` — Durable `data/skill_effects/state.json` (`sync_skill_state()`, `recompute_skill_summary()`, union-find canonical lookup grouping) and `bootstrap_from_managed_tree()` (`0_MasterDB/`-only cold-reset restoration using `// mimi:sk=<group_id>:<sha16>` stamps).
- `src/mimi/skill/workflow.py` — `project_skill_item()`, `build_skill_workpacks()`, `compile_group_en_from_state_record()`, and `commit_skill_answers()` (local `.NET` batch verification + global non-numeric skeleton overlap check + partial recovery).
- `src/mimi/ops/auto_flow.py` — `auto_sync()`, `auto_start()`, `auto_collect_apply()`, and `run_launcher()` (3-action `mimi.bat` auto-flow with zero unmanaged file reads, zero `index-tl`/`seed`, auto-open HTML dashboard, and zero-drift partial Agent close).

### Modified Modules
- `src/mimi/extract/extractor.py`, `src/mimi/cli.py` — Removed interim F-01 extract guard (`assert_no_extended_skill_columns` / `guard_ordinary_extract_against_extended_skill_db`), registered `launcher`, `auto-sync`, `auto-start`, `auto-collect-apply`, `materialize-names`, wired progress callbacks.
- `src/mimi/config.py` — Added optional `OpsConfig.auto_batch_packs` (defaults unchanged in `config/default_config.json`).
- `src/mimi/db/store.py` — Added `compute_ordinary_mimi_delta()` counting ONLY Mimi-generated translations (`REVIEWED`/`APPROVED`, `origin NOT IN ('seed', '')`, matching `source_sha256`).
- `src/mimi/workpack/splitter.py`, `src/mimi/workpack/importer.py` — Added `exclude_mimi_done` + `progress` to `split_workpacks()`; added `allow_ops_promote` opt-in to `import_responses()` (preserving manual draft-only `mimi collect` default).
- `src/mimi/skill/inventory.py`, `src/mimi/skill/metadata.py`, `src/mimi/skill/compiler.py`, `src/mimi/skill/dotnet.py` — Added `skill_desc_jp` (without altering Slice 1B `content_sha256` pin), general `extract_skill_group_metadata()` with shared-group agreement intersection, flat `{1}`/`{2}` skill compiler (`build_skill_prompt_text`, `en_to_dotnet_replacement`, `dotnet_replacement_to_en`, `compile_skill_en_to_rules`), and `progress` stage in `dotnet.run_batch()`.
- `src/mimi/xuat/ownership.py`, `src/mimi/xuat/exporter.py` — Fixed `--category Character` filtering via `RoutedItem.source_categories`; added `defer_manual_review_names`, `skip_unmanaged_scan`, and `skill_state_path` merging verified skill regexes (`// mimi:sk=...` + `r:"^...$"=`) directly into `0_MasterDB/Units/<Unit>.txt` and `0_MasterDB/Z_Shared.txt`.
- `src/mimi/ops/{protocol,manifest,agent_job,github,collector,dashboard,wizard}.py` — Added homogeneous typed packs (`pack_type: "ordinary" | "skill_effects"`), strict `MODE: TRANSLATION ONLY` prompts & rules, `check_job_hygiene()` blocking stray `.py`/`.ps1`/`.bat`/etc. scripts in `<job_dir>`, built-in self-audit (`TL Note:`, `XU003`, glossary hard `avoid`, skill placeholder + Python/PowerShell `.NET` verification), partial Agent collection + skill collection in `collector.py`, `--promote-clean` in `wizard.py`, and prominent Copy Prompt + unified badges in `worker_dashboard.html`.
- `mimi.bat` — Replaced 12-option manual menu with `chcp 65001` + `PYTHONUTF8=1` + `py -3.12 -m mimi launcher` (preserving CLI arg passthrough).

---

## Test Focus

1. **Existing Regression Compatibility:**
   - Update `tests/test_m_skill_01_slice1a.py` F-01 guard assertion (line ~385): ordinary `extract` now succeeds on 20-slot/7-value derived DBs while `include_skill_action_regex` stays `False` by default.
   - Verify all Slice 1A/1B tests (`verify-pilot`, `OWNERS` content pins), RT-05/06/07 tests, and `test_m_ops_01_dispatch_collect.py` (including `default_config.json` invariants, CSP/no-`localStorage` dashboard assertions, and draft-only default `mimi collect`) pass.
   - Check if `tests/test_m_ops_01_dispatch_collect.py` asserts exact wording in `agent_job.prompt()` or `RULES`/`AGENT_RULES` that needs minor expectation alignment with the new `MODE: TRANSLATION ONLY` fence.
2. **New Offline Test Suite (`tests/test_unified_click_and_apply.py`):**
   - Auto-sync ignores unmanaged files & treats `SEEDED` / `origin='seed'` rows as unprocessed delta.
   - Cold-reset bootstrap restores ordinary literals + matching `// mimi:sk` skill rules strictly from `0_MasterDB/` only (ignoring unmanaged folders) and marks mismatched/unstamped skill rules `STALE` with `prior_en`.
   - Unified dispatch with homogeneous `ordinary` + `skill_effects` packs: `next-pack` strips `compile_meta`, `save-pack`/`check_bundle.py` reject stray scripts in `<job_dir>`, reject missing `{2}` / raw `$1` / JP leaks / dummy text / glossary `avoid`, and verify valid skill rules with `.NET`.
   - Zero-drift partial Agent recovery: 2/3 translated + 1 held -> `auto_collect_apply()` applies valid items, closes dispatch, and subsequent `auto_start()` + collect hits zero `linked target drift`.
   - Combined export writes single-unit literals + skill regexes to `0_MasterDB/Units/<Unit>.txt` (including skill-only units), shared items to `0_MasterDB/Z_Shared.txt`, fixes `--category Character`, defers v3 manual-review names without blocking, skips unmanaged file scans, and reverts cleanly via `mimi undo --latest`.
   - Single-threaded `ProgressBar` / `stage()` writes zero bytes to `stdout` (`--json`-safe) and falls back cleanly on non-UTF-8 encodings.
3. **Disposable Real-Data Smoke Run:**
   - Copy `C:\[Gacha]\PriconneRe-TL` to a Python `tempfile.TemporaryDirectory()`, run `auto-sync`, `auto-start`, mock/real worker round-trip, `auto-collect-apply`, and `undo --latest` against real `D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db` (`19d7c6d4`).

---

## Remaining Chores

- Run `ruff check --no-cache src tests` and fix any lint/import/formatting issues (e.g., unused imports such as `parse_xuat_line` in `skill/workflow.py` or `compile_skill_en_to_rules` in `skill/state.py` if flagged).
- Update `tests/test_m_skill_01_slice1a.py` (F-01 guard removal) and align any exact-string prompt/rule tests in `tests/test_m_ops_01_dispatch_collect.py`.
- Author and run `tests/test_unified_click_and_apply.py` + full `PYTHONUTF8=1 py -3.12 -m pytest -q`.
- Run disposable real-MasterDB smoke test + `undo --latest` verification.
- Update `docs/USAGE_GUIDE.md` for the streamlined 3-action `mimi.bat` workflow.
- Commit on a feature branch in `ImaterialC/Leave-it-to-Mimi` (keeping untracked local files untouched) and open PR when ready.
