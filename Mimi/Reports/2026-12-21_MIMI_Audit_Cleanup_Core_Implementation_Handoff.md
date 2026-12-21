# Mimi Audit Hardening & Dead-Code Cleanup — Core Implementation Handoff

- **Date:** 2026-12-21 (WIB)
- **Target Repo:** `ImaterialC/Leave-it-to-Mimi` (baseline `main` @ `57cbaf0173da383c95fcb6145ca3f85e92ed127b`; edits left uncommitted in `D:\Leave-it-to-Mimi` for Chores Agent testing/verification)
- **Approved Plan:** [2026-12-21_MIMI_Whole_Repo_Audit_And_Misora_Adoption_Plan.md](https://github.com/ImaterialC/A/blob/main/Mimi/Plans/2026-12-21_MIMI_Whole_Repo_Audit_And_Misora_Adoption_Plan.md)
- **Diff Summary:** `17 files changed, 513 insertions(+), 986 deletions(-)` (net `-473` LOC)

## Changes

### PR 1: Bug Fixes, Worker Protocol v2 Hardening & Token/Friction Wins
- **`src/mimi/ops/manifest.py`**
  - `project_glossary()`: normalized `"enforce": "error"` (and `True`) to `"enforce": True` so worker-side `_check_glossary_avoid` actually executes for both v2 and v3 ordinary workpacks (fixes P1 dead self-audit).
  - `verify_generation()`: emitted `"unit_id": pack["unit_id"]` on ordinary pack `spec` when non-`None`.
- **`src/mimi/skill/workflow.py`**
  - `_match_skill_glossary()` (v2 branch): fixed `term.enforce == "hard"` -> `term.enforce == "error"` so v2 skill packs enforce hard glossary avoid terms inside `worker.py step`.
- **`src/mimi/ops/protocol.py`**
  - Raised `WINDOW_SKILL_MAX_ENTRIES` from `12` to `14` so `AGENT_SKILL_PACK_SIZE (12) + 2` tail-absorbed skill packs stay in a single turn window (still bounded by `WINDOW_MAX_WIRE_BYTES = 12000`).
  - `_check_glossary_avoid()`: accepted `term.get("enforce") in (True, "error")`.
  - `_merge_window_glossary()` + `_filter_sliced_packet_glossary()`: filtered sliced/resumed pack glossaries so terms occurring only in excluded entries of the same pack are omitted on the wire.
  - `_build_turn_window()`: added `"wire_bytes"` and `"oversized"` fields to `batch --json` output.
  - `_step_agent()` + `_read_raw_cache_doc()` / `_valid_batch_receipt()` / `_write_cache_doc()`: added `pending_batch` pre-write intent in `.worker.counts.json` before the checkpoint loop, enabling crash-idempotent replay across all mid-batch termination points while still failing closed on conflicting payloads.
  - `_render_batch_view()` + `_step_agent()`: passed precomputed `counts` into `_render_batch_view()` on completion, eliminating the redundant full-disk checkpoint scan and duplicate cache write on the final batch.
- **`src/mimi/ops/agent_job.py`**
  - `prompt()` & `format_handoff()`: honored `pack_types`, inlined concise translation rules (+ `skill_effects` formatting rules only when `"skill_effects"` is present), and removed the Turn-0 `Read: README_WORKER.md` instruction (retaining the path reference for backup/test parity).
- **`src/mimi/workpack/splitter.py`**
  - `split_workpacks()`: added `soft_entry_limit: int | None = None` (unit-boundary soft/hard selection when `unit_first=True`, clipping only if a single first unit exceeds `limit`) and `write_prompts: bool = True` (skips `.prompt.md` rendering/writes when `False` while preserving a valid 64-hex `prompt_sha256`).
- **`src/mimi/ops/auto_flow.py`**
  - `auto_start()`: passed `soft_entry_limit=AGENT_AUTO_SOFT_ENTRIES` and `write_prompts=False` to `split_workpacks()`, replaced N+1 `SELECT unit_id FROM workpacks` queries with `spec.get("unit_id")`, and skipped auto-opening the browser in Agent mode when `clipboard_copied is True`.
  - `auto_collect_apply()`: added `reconcile_missing: bool = False`, refused to close dispatch or run `export_translations()` when `col_res["errors"]` is non-empty, and guarded `_run_collect_ui()` when `applied is None`.
- **`src/mimi/xuat/exporter.py`**
  - `export_translations()`: split managed-tree drift tracking into `modified` vs `missing` with distinct, accurate error messages and added opt-in `reconcile_missing: bool = False` (strictly for missing files; never bypasses modified-file protection).
- **`src/mimi/cli.py`**
  - `auto-collect-apply`: added `--reconcile-missing` and returned exit code `5` when `collected` reports `exit_code != 0`, `errors`, or `skill_errors`.
  - `export`: added `--reconcile-missing` and wired `skill_state_path` (when `state.json` exists) so `mimi export --apply` preserves compiled skill effects identically to `auto-collect-apply`.
- **`src/mimi/config.py`**
  - `load_config()`: failed closed (`FileNotFoundError`) when an explicit `--config` path is missing or not a regular file; added integer bounds validation (`_require_int_setting`) for `split.*`, `validation.*`, and `runner.*`.
- **`mimi.bat` & `mimi.ps1`**
  - Harmonized UTF-8 (`PYTHONUTF8=1` and UTF-8 console output encoding in `mimi.ps1`) and passed `-P` (`py -3.12 -P -m mimi`) in both launchers to prevent hostile CWD shadowing.

### PR 2: `verify-pilot` Dead-Code Retirement
- **Deleted:** `src/mimi/skill/pilot.py` (`279` LOC), `src/mimi/skill/pilot_specs.py` (`330` LOC).
- **Cleaned:** `src/mimi/skill/cli.py` (removed `verify-pilot` subcommand), `src/mimi/skill/metadata.py` (removed `pilot_specs` import, `REVISION`, `SHARED`, `observe()`, `review()`), `src/mimi/skill/collisions.py` (removed `metadata`/`pilot_specs`/`shape` imports and pilot-only `index`/`common`/`resolve`/`shortlist`/`digest`), `src/mimi/skill/compiler.py` (removed pilot-only `render()`). Production `verify-refs`, `state.py`, `workflow.py`, `compiler.py`, `metadata.extract_skill_group_metadata`/`infer_verified_constant_value`, and `collisions.probes`/`NUM` remain intact.

## Verification Status
- **Run:** Single BOM-safe in-memory syntax check (`py -3.12 -B -W error::SyntaxWarning` `compile()` across all 13 modified `.py` files) -> **`COMPILE OK: 13 files`**.
- **Unverified (stopped per core-coding handoff rule):**
  - No tests authored or updated yet (including `tests/test_m_skill_01_slice1b.py`, which currently still imports deleted `mimi.skill.pilot`/`pilot_specs`).
  - `ruff check` and full `pytest` suite have not been run after edits.
  - 710-entry offline deterministic replay and launcher smoke tests have not been run.
  - `README.md` has not been updated yet.

## Test Focus
1. **P1 Glossary-Avoid Self-Audit (E2E):** `split_workpacks` (v2 & v3) -> `manifest.verify_generation` -> `protocol.step` rejecting `"error"`-enforced avoid terms (and allowing `"warning"`/`"advisory"`), plus v2 `skill/workflow._match_skill_glossary` setting `"enforce": True` on `"error"` terms.
2. **Skill Tail Absorption Parity:** `13`- and `14`-skill packs served in a single `batch`/`step` window (not re-sliced into `12 + 1..2`).
3. **Crash-Idempotent `step` Fault Injection:** Inject termination after checkpoint 1, middle checkpoint, and final checkpoint before `last_batch` write -> identical payload replay completes with exact `confirmed`/`already_saved`/`held` counts; conflicting payload fails closed.
4. **Sliced-Pack Glossary Filter & Final-Batch Counts:** Verify terms exclusive to excluded entries are stripped from sliced windows, `batch --json` exposes `wire_bytes`/`oversized`, and final `step` produces exact counts without error.
5. **Character-Boundary `auto_start` & `unit_id` Spec:** `Unit1(100) + Unit2(100) + Unit3(120)` with `soft=250, hard=300` packs only complete Units 1+2 with zero mid-unit truncation, zero orphan `OPEN` workpacks, zero `.prompt.md` writes, and `"unit_id"` present on `spec`.
6. **`auto-collect-apply` & `exporter.py` Guards:** Non-zero exit (`5`) and `applied=None` on hard parse errors; `mimi export --apply` preserving compiled skill rules; distinct `missing` vs `modified` managed-file errors; `--reconcile-missing` recreating absent files while still refusing modified files.
7. **Config & Launchers:** Missing/directory `--config` raises `FileNotFoundError`; non-positive/bool `split`/`validation`/`runner` ints raise `ValueError`; `mimi.bat` and `mimi.ps1` invoked from a temp directory containing a hostile `mimi.py` cleanly import repo `src/mimi` with UTF-8 active.
8. **PR 2 `verify-pilot` Cleanup:** Update `tests/test_m_skill_01_slice1b.py` to remove deleted `pilot`/`pilot_specs`/`metadata.observe`/`collisions.index` imports while retaining `compiler`/`dotnet`/`metadata.extract_skill_group_metadata` unit tests, and verify `mimi skill verify-refs` still passes.

## Remaining Chores
- Update `tests/test_m_skill_01_slice1b.py` (and any existing `PROMPT.txt` / `exporter` / `auto_start` assertions affected by self-contained `PROMPT.txt`, `missing` vs `modified` message, or `clipboard_copied` browser-open skip).
- Add targeted regression tests covering all 8 Test Focus areas above.
- Update `README.md` to document the canonical `mimi.bat` launcher (`auto-sync`, `auto-start`, `auto-collect-apply`, Worker Protocol v2, `skill verify-refs`) while noting legacy `run`/`finish` as secondary.
- Run `py -3.12 -m ruff check --no-cache src tests`, `PYTHONUTF8=1 py -3.12 -m pytest -q -ra`, and the 710-entry disposable offline replay smoke test.
- Commit/push verified changes in `ImaterialC/Leave-it-to-Mimi` (splitting PR 1 / PR 2 or single clean commit per owner preference) and publish verification report to `ImaterialC/A`.
