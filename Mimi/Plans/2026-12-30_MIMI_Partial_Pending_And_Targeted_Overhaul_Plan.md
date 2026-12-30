# Partial Pending Scope & Targeted Overhaul (CLI + `mimi.bat`)

## Goal Description

Enable **Leave-it-to-Mimi** operators to:
1. **Translate a targeted subset of missing/pending entries** (`UNTRANSLATED` / `STALE` / `FLAGGED` / `SEEDED`) directly from the interactive `mimi.bat` launcher (in addition to existing CLI flags), filtering by category, unit ID, ordinary vs. skill, or pack count.
2. **Overhaul (re-translate) specific existing `0_MasterDB` translations**—especially character-persona dialogue such as **HomeScreen (`unit_comments.description`)** and **GuildHouse (`room_unit_comments.description`)**, or any chosen dialogue/category/table/unit subset—using the newly sharpened **Glossary v4** character voice profiles (`tone`, `calls_yuuki`, `tl_guidance`, `pronoun`, `self_ref_style`) from `docs/glossary/characters.json`.

### Key Architectural Findings & Design Principles

A deep audit of `Leave-it-to-Mimi` revealed four critical invariants that this design explicitly addresses:
- **Non-destructive overhaul (zero in-game regression):** Marking 14,104 `HomeScreen` + `GuildHouse` rows as `STALE` up front would temporarily wipe untranslated-yet-pending lines out of `0_MasterDB/` whenever `auto-collect-apply` runs mid-way. Instead, overhaul dispatches keep existing `REVIEWED` rows live in `mimi.db` and `0_MasterDB/` and replace each row atomically **only when its newly verified translation is collected**.
- **Authorized replacement across `importer.py` / `manifest.py` / `health.py`:** Normally `effective_key_rank(live) <= 4` blocks overwriting any `REVIEWED` row (`CONFLICT_UNRESOLVABLE`). Overhaul dispatches explicitly stamp `overhaul: true` in the frozen run manifest and `ops_receipts` context so `importer.py` permits replacing ranks `2` (`global_masterdb`) and `4` (`worker_*`) **only when the exact bound baseline (`prior_en_sha256`, `prior_status`, `prior_origin`) matches**, while keeping ranks `0` (`APPROVED`/`human`), `1` (`V4_AUTHORITATIVE_ORIGINS`), and `3` (`ALL_DETERMINISTIC_ORIGINS`) permanently protected.
- **Wave-resumable Glossary v4 tracking (`overhaul_glossary_sha256`):** Overhauled translations record `"overhaul": true` and `"overhaul_glossary_sha256": glossary.tree_sha256` inside `translations.validation_json`. Running overhaul in multiple waves (e.g. `--max-packs 20` or unit-by-unit) automatically skips rows already overhauled under the active Glossary v4 revision, and automatically re-opens them if `docs/glossary/` is updated again later.
- **Global MasterDB overwrite protection on future `auto-sync`:** Currently, `import_global_masterdb()` (`global_masterdb.py:1011-1017`) overwrites non-`APPROVED` `worker_*` rows whenever `auto_import_on_sync` re-runs after a MasterDB or Glossary update. Adding an `is_overhaul_protected(row)` guard to `global_masterdb.py` ensures overhauled rows (`status == 'REVIEWED'`, current `source_sha256`, `validation_json.overhaul == True`) are **never clobbered back to Global EN** on future `auto-sync` runs—even without manually editing `local_config.json`.
- **Zero anchoring bias on the worker wire:** Because overhaul rows bind `prior_status="REVIEWED"` (not `FLAGGED`/`STALE`), `manifest.py` omits `prior_english_hint` from worker packets; workers translate cleanly from JP using the sharpened Glossary v4 voice profile and `scene`/`time`/`card` context.

```mermaid
flowchart TD
    A["mimi.bat Menu"] --> B["Option 1: Start / Resume Translation"]
    A --> C["Option 6: Overhaul Translations (Glossary v4)"]
    B --> B1["Scope: Full Backlog (default) or Partial Pending"]
    B1 --> D["auto_start(..., overhaul=False)"]
    C --> C1["Preset: HomeScreen+GuildHouse / HomeScreen / GuildHouse / All Dialogue / Custom"]
    C1 --> C2["Source Filter: All non-protected / Global EN / Old Worker AI / Drafts"]
    C2 --> C3["Optional Unit IDs & Max Packs + Worker Mode"]
    C3 --> E["auto_start(..., overhaul=True, overhaul_origin=..., tables=...)"]
    D --> F["Worker Loop (worker.py) + Fresh Glossary v4 Voice Profiles"]
    E --> F
    F --> G["Option 2: auto-collect-apply"]
    G --> H{"overhaul_mode?"}
    H -- "No" --> H1["Standard rank<=4 protection"]
    H -- "Yes" --> H2["Replace rank 2/4 only on exact baseline match;\nstamp validation.overhaul + glossary_sha256;\nkeep rank 0/1/3 & failed rows intact"]
    H2 --> I["Export to 0_MasterDB/ (LIFO undoable)"]
    I --> J["Future auto-sync: global_masterdb skips overhaul-protected rows"]
```

---

## User Review Required

> [!IMPORTANT]
> **Behavior on soft-warning (`soft_flags`) during Overhaul:**
> On a hard validation failure (`not vres.ok`) or worker `@hold`, an overhaul entry **preserves its existing `REVIEWED` translation** intact in `mimi.db` and `0_MasterDB/` (and records an isolation case for retry) instead of degrading it to `FLAGGED`.
> For a **soft warning** (`vres.soft_flags`, which normally lands as `DRAFT`), this plan proposes **also preserving the existing `REVIEWED` row in `0_MasterDB/`** by routing soft-flagged overhaul candidates to an isolation/review entry instead of downgrading a live `REVIEWED` translation to `DRAFT` (which would temporarily revert that line to Japanese in-game). Confirm if you prefer this zero-regression behavior or prefer standard `DRAFT` downgrade.

> [!NOTE]
> **Safety Guard for CLI `--overhaul`:**
> To prevent accidental full-DB overhaul of 100k+ entries, `mimi auto-start --overhaul` will fail closed (exit code `2`) unless at least one explicit scope filter is provided (`--category`, `--table`, or `--unit`).

---

## Open Questions

1. **Overhaul preset list in `mimi.bat` Option 6:** Are these 5 presets right for your daily workflow?
   - `1. HomeScreen + GuildHouse Comments` (`unit_comments.description`, `room_unit_comments.description`)
   - `2. HomeScreen Comments only` (`unit_comments.description`)
   - `3. GuildHouse Comments only` (`room_unit_comments.description`)
   - `4. All Dialogue / Voice Tables` (all `context == "dialogue"` fields in `src/mimi/glossary/contexts.py`)
   - `5. Custom Category / Table` (pick any category or `table.field`)
2. **Soft-flag handling on overhaul rows:** Confirm zero-regression preservation (keep existing `REVIEWED` live and log isolation) vs. writing `DRAFT`.

---

## Proposed Changes

### 1. Splitter & Table/Overhaul Filtering

#### [MODIFY] `src/mimi/workpack/splitter.py`
- Add optional parameters to `plan_workpacks()` and `split_workpacks()`:
  - `tables: Sequence[str] | None = None` — accepts `source_table` (e.g. `unit_comments`) or exact `source_table.field_path` specs (e.g. `unit_comments.description`), validated against active DB/schema fields and applied in SQL `WHERE`.
  - `overhaul: bool = False`
  - `overhaul_origin: str = "all"` (`"all" | "global" | "worker" | "draft"`)
  - `include_current_glossary: bool = False`
- When `overhaul=True`:
  - Include `REVIEWED` and `DRAFT` alongside standard pending statuses as required by `overhaul_origin`:
    - `"all"`: `REVIEWED` (non-protected, non-deterministic origins: `global_masterdb`, `worker_*`, `seed`, etc.) + `DRAFT` + pending (`UNTRANSLATED`/`STALE`/`FLAGGED`/`SEEDED`).
    - `"global"`: rows where `tl_origin == "global_masterdb"` and `tl_status != "APPROVED"`.
    - `"worker"`: rows where `tl_origin LIKE "worker_%"` (or non-global/non-deterministic/non-human `REVIEWED`/`DRAFT`).
    - `"draft"`: rows where `tl_status == "DRAFT"`.
  - Always exclude `is_protected_translation(...)` (`APPROVED`, `human`), `V4_AUTHORITATIVE_ORIGINS`, `ALL_DETERMINISTIC_ORIGINS`, and `reserved_from_llm_workpack` entries.
  - Unless `include_current_glossary=True`, parse `t.validation_json` and skip rows where `validation.get("overhaul_glossary_sha256") == glossary.tree_sha256` and `tl_status == "REVIEWED"` and `tl_source_sha256 == source_sha256` (enabling resumable multi-wave overhauls).
  - **Cross-scope shared-key safety:** Before packing, check each candidate's full `effective_ksha` group via `MaterializationContext`. If any sibling sharing the same `effective_ksha` is protected (`rank in (0, 1, 3)`) or outside the selected `--unit` / `--table` / `--category` filter while holding a live `REVIEWED` translation, skip that conflicting key with a warning (preventing `ExportConflictError` on partial unit overhauls).
  - Set `exclude_mimi_done=False` when `overhaul=True`.

---

### 2. Run Manifest, Health & Authorized Overhaul Import

#### [MODIFY] `src/mimi/ops/manifest.py`
- Add `overhaul: bool = False` parameter to `freeze(...)`, persisted into `manifest.json` (`"overhaul": True` only when enabled, keeping legacy manifests byte-compatible).
- Update `target_state(..., allow_overhaul: bool = False)`:
  - When `allow_overhaul=True`, treat `effective_key_rank(dict(live)) in (0, 1, 3)` as independently preserved; for `rank in (2, 4)` enforce exact baseline match (`live["status"] == expected_status`, `live["origin"] == expected_origin`, `compute_prior_en_sha256(live["en_text"]) == expected_en_sha`).

#### [MODIFY] `src/mimi/ops/health.py`
- Pass `allow_overhaul = bool(run.get("overhaul"))` into the read-only live target-drift check (`health.py:740-766`) so overhaul dispatches report accurate drift health without false positives/negatives.

#### [MODIFY] `src/mimi/ops/collector.py`
- Pass `allow_overhaul=bool(manifest.get("overhaul"))` into `verify_pending(...)` and include `"overhaul": True` inside `ops_receipts` / `ops_partial_receipts` contexts when `manifest.get("overhaul")` is true.

#### [MODIFY] `src/mimi/workpack/importer.py`
- Read `overhaul_mode = bool(ctx.get("overhaul"))` from the bound ops receipt context:
  - Baseline check (lines 732-775): when `overhaul_mode=True`, `preserved = effective_key_rank(live_row) in (0, 1, 3)` (so `rank 2` / `rank 4` MUST match their frozen `prior_en_sha256` / `prior_status` / `prior_origin`).
  - Target write guard (lines 1050-1240):
    - `hard_protected = rank in (0, 1, 3)` (NEVER overwritten).
    - `existing_live_reviewed = (overhaul_mode and rank in (2, 4))`.
    - When `overhaul_mode=True` and `not hard_protected`:
      - If `not vres.ok` (hard validation failure): isolate as `OPEN` (`VALIDATION_FAILED`) and **keep existing `REVIEWED` row intact** (do not overwrite with `FLAGGED`).
      - If `vres.soft_flags` and `existing_live_reviewed`: isolate as `OPEN` (`OVERHAUL_SOFT_FLAG`, recording the candidate excerpt) and **keep existing `REVIEWED` row intact** (zero in-game regression).
      - If clean (`vres.ok` and not `vres.soft_flags`): stamp `val_doc["overhaul"] = True` and `val_doc["overhaul_glossary_sha256"] = glossary.tree_sha256`, then upsert as `REVIEWED` (when `promote_clean=True`).

---

### 3. Global MasterDB Overhaul Protection

#### [MODIFY] `src/mimi/workpack/materialize.py`
- Include `t.validation_json AS tl_validation_json` in `MaterializationContext`'s active-row `SELECT` query (`materialize.py:315-324`).
- Add helper `is_overhaul_protected(row: Mapping[str, Any]) -> bool`:
  - Returns `True` iff `tl_status == "REVIEWED"`, `tl_source_sha256 == source_sha256`, `en_text.strip()` is non-empty, and `tl_validation_json` parses as a dict with `overhaul is True`.

#### [MODIFY] `src/mimi/extract/global_masterdb.py`
- Update the target skip / sibling divergence protection checks (`global_masterdb.py:926-955` and `996-1018`) to treat `is_overhaul_protected(row)` as protected from Global EN override (counted in `result.skipped_protected`).
- Result: once any row is overhauled under Glossary v4, future `auto-sync` runs will **never** clobber it back to Crunchyroll/Global EN, even when `auto_import_on_sync: true` and `exclude_fields` is left default.

---

### 4. Auto-Flow Orchestration, CLI Flags & `mimi.bat` Menu

#### [MODIFY] `src/mimi/ops/auto_flow.py`
- Extend `auto_start(...)` with:
  - `tables: list[str] | None = None`
  - `overhaul: bool = False`
  - `overhaul_origin: str = "all"`
  - `include_current_glossary: bool = False`
- Enforce fail-closed validation:
  - `overhaul=True` requires at least one of `categories`, `tables`, or `unit_ids`.
  - `overhaul=True` defaults to `only="ordinary"` (rejects `only="skill"` since Skill Effects already have `mimi skill audit --reset-bad`).
  - `overhaul_origin` validated in `("all", "global", "worker", "draft")`.
- Pass `tables`, `overhaul`, `overhaul_origin`, `include_current_glossary` into `split_workpacks(...)` and `overhaul=overhaul` into `manifest.freeze(...)`.
- Add lightweight read-only helper `_summarize_scope_counts(cfg, glossary)` to show live pending-by-category and overhaul-candidate breakdowns (Global EN vs. Old Worker AI vs. Already Current under active Glossary v4 vs. Protected).
- Update `_print_banner(...)`:
  - Show `[OVERHAUL]` badge on `Active Job` when `active.get("overhaul")` is true.
  - Add menu item:
    ```text
      1. Start / Resume Translation   (full backlog or partial pending filter)
      2. Collect & Apply to Game      (validate + write to 0_MasterDB/)
      3. Undo Last Apply              (safe LIFO rollback)
      4. Hard Delete / Reset          (reset DB, jobs, 0_MasterDB, or all)
      5. Retry Isolated Entries
      6. Overhaul Translations        (re-translate comments/categories with Glossary v4)
      0. Exit
    ```
- Update `run_launcher(...)`:
  - **Option 1 (when no active job):** After choosing worker mode (`1-4`), prompt for Scope (`1. Full Pending Backlog [Enter]` vs. `2. Partial Pending (Filter by Category / Unit / Ordinary-Skill / Max Packs)`). Pressing Enter keeps the exact current 1-click flow.
  - **Option 6 (`_run_overhaul_ui`):** Interactive wizard with:
    1. Preset target (`1. HomeScreen + GuildHouse Comments`, `2. HomeScreen only`, `3. GuildHouse only`, `4. All Dialogue / Voice Tables`, `5. Custom Category / Table`) showing live counts.
    2. Source filter (`1. All non-protected [Enter]`, `2. Global MasterDB EN only`, `3. Old Worker AI only`, `4. Drafts only`).
    3. Optional Unit IDs (`Enter` = all) and Max packs (`Enter` = all; notes wave resumability).
    4. Worker mode (`1. Agent`, `2. GitHub`, `3. ZIP`, `4. Hybrid`) -> prints preview counts -> calls `auto_start(..., overhaul=True, ...)`.
  - Accept `Select [0-6]:` in the main loop.

#### [MODIFY] `src/mimi/cli.py`
- Add flags to `auto-start` parser:
  - `--table` (comma-separated `table` or `table.field` specs)
  - `--overhaul` (`action="store_true"`)
  - `--overhaul-origin` (`choices=["all", "global", "worker", "draft"]`, default `"all"`)
  - `--include-current-glossary` (`action="store_true"`)
- Wire these arguments to `auto_start(...)`.

#### [MODIFY] `docs/USAGE_GUIDE.md`
- Document `--table`, `--overhaul`, `--overhaul-origin`, `--include-current-glossary`, Partial Pending in Option 1, and Overhaul Translations in Option 6.

---

## Verification Plan

### Automated Tests
Add a dedicated unit & end-to-end test suite `tests/test_partial_and_overhaul.py` covering:
1. **Partial pending filtering:** `auto_start` with `--category`, `--table` (`table` and `table.field`), `--unit`, and `--max-packs` packs only matching pending rows and preserves all unrelated `0_MasterDB/` exports on `auto-collect-apply`.
2. **Non-destructive overhaul lifecycle:**
   - Dispatching `auto_start(..., overhaul=True, tables=["unit_comments.description", "room_unit_comments.description"])` leaves existing `REVIEWED` rows live before collect.
   - Collecting a clean worker response replaces rank 2 (`global_masterdb`) and rank 4 (`worker_agent`) rows with the new `REVIEWED` translation and stamps `validation.overhaul=True` and `validation.overhaul_glossary_sha256 == glossary.tree_sha256`.
   - `APPROVED` (`rank 0`), `human` (`rank 0`), `V4_AUTHORITATIVE_ORIGINS` (`rank 1`), and `ALL_DETERMINISTIC_ORIGINS` (`rank 3`) are never selected and never overwritten even if modified concurrently.
   - Failed validation or soft-flagged overhaul candidate preserves the existing live `REVIEWED` row instead of downgrading it to `FLAGGED`/`DRAFT`.
3. **Wave resumability:** Running a second `--overhaul` dispatch under the same Glossary v4 `tree_sha256` skips already-overhauled rows; changing `glossary.tree_sha256` (or passing `--include-current-glossary`) makes them eligible again.
4. **Global MasterDB overwrite guard:** Running `import_global_masterdb()` after an overhaul skips overhaul-protected rows (`skipped_protected`) and does not revert them back to Global EN.
5. **Cross-scope shared-key safety:** Overhauling `--unit A` skips any `ksha` shared with an unselected `REVIEWED` unit `B` so export never triggers `ExportConflictError`.
6. **Launcher UI tests:** Simulated `input()` tests for Option 1 (Full vs. Partial Pending) and Option 6 (HomeScreen + GuildHouse preset, source filter, cancel path, active-job guard).

Exact verification commands:
```powershell
$env:PYTHONUTF8 = "1"
$env:PYTHONDONTWRITEBYTECODE = "1"
$env:PYTEST_ADDOPTS = "-p no:cacheprovider"

py -3.12 -m pytest -q --tb=short tests/test_partial_and_overhaul.py tests/test_pr9_full_backlog_dispatch.py tests/test_slice2a_host_isolation.py tests/test_pr7b_live_health.py
py -3.12 -m pytest -q --tb=short
py -3.12 -m ruff check --no-cache tests src/mimi/cli.py src/mimi/ops src/mimi/workpack src/mimi/extract
```

### Manual Verification
1. Run `.\mimi.bat` (auto-sync picks up updated `docs/glossary/` commit `238980e`).
2. Verify banner shows Option `1` (Full / Partial Pending) and Option `6` (Overhaul Translations).
3. Test Option `6` -> Preset `1` (`HomeScreen + GuildHouse`) -> `--unit` single character (e.g. Kyaru `106001`) -> verify live counts, worker packet contains fresh Glossary v4 `tone`/`tl_guidance` without old `prior_en`, collect & apply updates only that character's `0_MasterDB/Units/*.txt` comments, and re-running `.\mimi.bat auto-sync` does NOT overwrite them back with Global EN.
