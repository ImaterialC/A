# Kyouka Implementation Plan (Rev 2 — Tempered Source-Verified Blueprint) — `M-02`: Streaming Per-`Unit ID` JSONL Corpus Export & Optional Mimi Handoff Bridge

- **Date:** 2026-12-28
- **From:** Lead Web AI (`ImaterialC/Kyouka-Asset-Explorer-Beta`)
- **To:** Smart Agent (Marathon Track 3/3 — Direct Coding, **NO `/plan` Mode**, Defer ALL Tests to Chores Agent Immediately After Track 3) → Chores / Tester Agent (Consolidated Post-Marathon Verification & Autonomous Green Release)
- **Marathon Sequence:** **Track 3 of 3** (runs on `D:\Kyouka-marathon` branch `feat/marathon-renamer-m01-m02` directly on top of Track 1 `Wishlist PR B` + Track 2 `M-01` local checkpoint commits; immediately followed by the consolidated Chores test & release pass)
- **Supersedes / Tempers:** Rev 1 (`2a6023ea`) — fixes a **CRITICAL circular-import hazard** in `src/translation_export.py`, aligns `room_unit_comment`/`unit_skill_data_rf`/`unit_profile_display_override` schemas, reuses `DatabaseUpdater._snapshot_local_db_state()`, and tightens CLI shared-flag & stdout-purity rules.
- **Live Verified Baseline & References:**
  - Repo baseline: `ImaterialC/Kyouka-Asset-Explorer-Beta` `origin/main` @ `73a9214d` (`v1.0.152`) + Track 1 & Track 2 local checkpoints
  - Already shipped M-02 prerequisite: `--update-master-db --json` (`v1.0.144`, PR `#199` `d3edce99`)
  - Audited live modules: `src/translation_export.py` (`fdb3dc22`, `08a668a9`, `168744fa`), `src/master_db_translation.py` (`d5e510d9`), `src/mdb.py` (`f65994b7`), `src/db_updater.py` (`_snapshot_local_db_state`, `d3edce99`), `src/cli.py` & `priconne_asset_extractor.py` (`73a9214d`), `src/ui/metadata_footer.py` (`80ea2de0`), `src/ui/metadata_tab.py` (`71084b0f`), `src/ui/db_browser_tab.py` (Track 2), `src/gui.py`
- **Status:** **Rev 2 — Tempered Locked Blueprint Ready for Direct Marathon Track 3 Coding (after Track 2 completes)**

---

## 0. What Was Tempered From Rev 1 (`2a6023ea` → Rev 2)

| # | Defect / Gap Found in Rev 1 (`2a6023ea`) | How Rev 2 Fixes It |
|---|---|---|
| **1** | **CRITICAL circular import crash:** Rev 1 planned to import `checked_root`/`is_redirect`/`rename_no_clobber` from `src/bundle_renamer.py` inside `src/translation_export.py`. Live chain is `bundle_renamer` → `asset_inventory` → `translation_export` — importing `bundle_renamer` in `translation_export` would cause a circular `ImportError`! | Keep `src/translation_export.py` a **100% pure stdlib leaf module**! Implement self-contained ~25-line symlink/reparse/game-dir validation + `tempfile.mkstemp` atomic staging + `os.rename`/`os.link`+`os.unlink` no-clobber directly inside `src/translation_export.py` with zero new internal imports. |
| **2** | **Schema gaps in `iter_unit_translation_entries`:** Rev 1 omitted singular `room_unit_comment` fallback (proven in `test_master_db_translation.py`), `unit_profile_display_override` (Wave 2 `d5e510d9`), `unit_skill_data_rf` (6★/RF skill upgrades), dynamic `equip_id` vs `equipment_id` inspection, and `400`-ID `IN (...)` chunking. | Reuse `_SLOT` regex already at top of `src/master_db_translation.py`, support `("room_unit_comments", "room_unit_comment")`, `unit_profile_display_override`, `unit_skill_data_rf`, dynamic column lookup via `PRAGMA table_info`, and `400`-ID chunking; accept `db_or_catalog: MDB | MetadataCatalog`. |
| **3** | **CLI shared-flag collision (`--output`, `--json`) vs early dispatch:** `--output` and `--json` are shared with download and Atlas CLI commands; naively adding `--output` to the trigger set would hijack `--manifest ... --output ...`! | Separate **trigger flags** (`_UNIT_EXPORT_TRIGGER_FLAGS = {"--export-unit-jsonl", "--db", "--overwrite"}`) from **allowed flags when triggered** (`_UNIT_EXPORT_ALLOWED_FLAGS = _UNIT_EXPORT_TRIGGER_FLAGS | {"--output", "--json"}`), mirroring `_BUNDLE_NAME_FLAGS` while protecting download/Atlas flags! |
| **4** | **Stdout purity in `--json` mode:** If `RuntimeSettings.load()` or SQLite helpers print anything unexpected, `--json` stdout would break JSON parsers. | Wrap `_run_export_unit_jsonl` execution in `contextlib.redirect_stdout(sys.stderr)` when `--json` is set (matching `_run_update_master_db` `d3edce99`), guaranteeing strictly ONE UTF-8 JSON object on `stdout`! |
| **5** | **Duplicated Master DB sidecar parsing for Mimi Handoff:** Re-implementing `.meta.json` + `cdb_master_provenance.json` parsing in `src/gui.py` risks drifting from `v1.0.144`. | Reuse `DatabaseUpdater.for_settings(self.settings, db_path=active_db)._snapshot_local_db_state()` directly in the worker thread (`d3edce99`), streaming SHA-256 only if absent or verifying file bytes on disk! |
| **6** | **Smart Unit ID prefill vs direct Character Map export:** Users invoking `Export Unit Corpus (JSONL)...` from `Metadata` → `Search` shouldn't have to type the ID from scratch if a unit row or `Specific Unit (ID)` combo is already selected, while Character Map export should skip the ID prompt altogether. | Prefill `simpledialog.askstring` from selected metadata row's `unit_id` (or `Specific Unit (ID)` combo, or active Character Map unit), while Character Map's `[Export JSONL...]` calls `_export_unit_jsonl_for_id(unit_id)` directly into Save As `.jsonl`. |

---

## 1. Objective & Hard Boundaries

Complete the remaining `M-02` deliverables cleanly while keeping `Leave-it-to-Mimi` 100% decoupled and standalone (zero hard dependency on Mimi's local repo, paths, or runtime):
1. **Streaming Per-`Unit ID` JSONL Corpus Export (`src/translation_export.py`, `src/master_db_translation.py`):** Export every Japanese-bearing Master DB text cell linked to one exact `unit_id` (zero 250-row search cap!) into newline-delimited UTF-8 JSONL with full table/key/field provenance.
2. **Headless CLI & Launcher (`src/cli.py`, `priconne_asset_extractor.py`):** Expose `--export-unit-jsonl UNIT_ID --output PATH [--db PATH] [--overwrite] [--json]` with clean exit codes and zero GUI/`UnityPy`/`PIL` imports.
3. **Opt-In Metadata & Character Map UI Actions (`src/ui/metadata_footer.py`, `src/ui/metadata_tab.py`, `src/ui/db_browser_tab.py`, `src/gui.py`):**
   - `Export Unit Corpus (JSONL)...` (available from both Metadata `Export... ▾` menu and `DB Browser` → `Character Map`)
   - `Copy Master DB Handoff for Mimi (JSON)` (read-only metadata + SHA-256 + CLI commands copied to clipboard — zero Mimi repo coupling)

### Files Strictly In Scope (Track 3 Coding Pass — 8 Files Max)
1. **`[MODIFY]` `src/translation_export.py`** — add pure-stdlib `write_translation_entries_jsonl(...)` (ZERO internal imports!).
2. **`[MODIFY]` `src/master_db_translation.py`** — add `UnitExportCancelled`, `UnitJsonlExportReport`, `iter_unit_translation_entries(...)`, and `export_unit_translation_jsonl(...)`.
3. **`[MODIFY]` `src/cli.py`** — add standalone `--export-unit-jsonl` argument group & early dispatch.
4. **`[MODIFY]` `priconne_asset_extractor.py`** — add `_has_unit_export_option(args)` to `has_headless_op` & `_ensure_requests()` JSON error fallback.
5. **`[MODIFY]` `src/ui/metadata_footer.py`** — append indices `5` & `6` to `METADATA_EXPORT_LABELS`, `METADATA_EXPORT_DESCRIPTIONS`, and `_DB_DEPENDENT_MENU_INDICES = (0, 1, 2, 3, 5, 6)` with optional callbacks (default `None` → no-op).
6. **`[MODIFY]` `src/ui/metadata_tab.py`** — forward optional `on_export_unit_jsonl` and `on_copy_mimi_handoff` kwargs (`= None`) to `build_metadata_footer(...)`.
7. **`[MODIFY]` `src/ui/db_browser_tab.py`** — ensure `btn_export_unit_jsonl` in Character Map invokes `on_export_unit_jsonl(active_unit_id)`.
8. **`[MODIFY]` `src/gui.py`** — wire `_export_unit_jsonl()`, `_export_unit_jsonl_for_id(unit_id)`, and `_copy_mimi_db_handoff()` on background workers (`show_log=False, pipeline_mode=False`).

### Files Strictly Out of Scope (Track 3)
- `src/bundle_renamer.py`, `src/local_bundle_reuse.py`, `src/asset_inventory.py`, `src/dataminer*.py`, `src/db_updater.py`, `src/cdb_*`, `src/ui/bundle_renamer_dialog.py`, `src/ui/atlas_tab.py`, `rename_plugin_bundles.bat`.
- `tests/*` and version/doc files (`src/__init__.py`, `README.md`, `LEDGER.md`, `ROADMAP.md`, `docs/ledger/*`) — owned by **Chores / Tester Agent** in the consolidated post-marathon verification pass.

### Non-Negotiable Guardrails
- **100% read-only on Master DB:** Uses `MDB` (`build_sqlite_file_uri(..., mode="ro")`) — never modifies any `.db`/`.sqlite`, never writes `kyouka_config.json`, never invokes `UnityPy`, `PIL`, or network calls.
- **Zero circular imports:** `src/translation_export.py` remains a pure stdlib leaf module!
- **No-clobber by default:** `write_translation_entries_jsonl(..., overwrite=False)` refuses existing targets, symlinks/junctions, and game directories (`PrincessConnectReDive_Data`, `priconner_data`, `UnityPlayer.dll`, `GameAssembly.dll`).
- **Strict G-09 & zero-JP:** Zero forbidden imports in `src/ui/*`; zero raw Japanese characters across all touched lines.
- **Backward-compatible `MetadataTab` & `build_metadata_footer` signatures:** Keep new callbacks optional (`= None`).

---

## 2. Detailed Backend Specification

### 2.1 `src/translation_export.py` — Pure-Stdlib `write_translation_entries_jsonl`
```python
def write_translation_entries_jsonl(
    entries: Iterable[Mapping[str, Any]],
    destination: Path | str,
    *,
    overwrite: bool = False,
) -> int:
```
- **Pure stdlib only** (`json`, `os`, `stat`, `tempfile`, `pathlib.Path` — ZERO imports from `bundle_renamer`, `config`, or `asset_inventory`!).
- Validate `destination`:
  - Reject empty/whitespace string, `".."` traversal parts, directory target, or any symlink/reparse point (`lstat` + `FILE_ATTRIBUTE_REPARSE_POINT`) on destination or existing ancestors, and reject game directories (`PrincessConnectReDive_Data`, `priconner_data`, `UnityPlayer.dll`, `GameAssembly.dll`).
  - If `not overwrite and os.path.lexists(dest)`: raise `FileExistsError(f"Output file already exists: {dest}")` BEFORE streaming!
- Ensure parent directory exists (`dest.parent.mkdir(parents=True, exist_ok=True)`), then create a temp file in `dest.parent` via `tempfile.mkstemp(prefix=f".{dest.name}.", suffix=".tmp", dir=dest.parent)`:
  - Stream UTF-8 `\n`-delimited lines (`json.dumps(dict(entry), ensure_ascii=False, separators=(",", ":"), default=str) + "\n"`), `flush()`, `os.fsync()`.
  - Promote atomically:
    - `overwrite=True`: re-verify `not _is_redirect(dest)` and `not dest.is_dir()`, then `os.replace(temp, dest)`.
    - `overwrite=False`: `os.rename(temp, dest)` on `nt`, `os.link(temp, dest)` + `os.unlink(temp)` on POSIX (raising `FileExistsError` atomically on race without clobbering!).
  - Clean up `temp` on any exception in `finally:`.
- Export `"write_translation_entries_jsonl"` in `__all__`.

### 2.2 `src/master_db_translation.py` — Per-Unit Streaming & Export
1. **Types:**
   - `class UnitExportCancelled(RuntimeError): ...`
   - `@dataclass(frozen=True) class UnitJsonlExportReport(unit_id: int, unit_name: str, db_path: Path, output_path: Path, entry_count: int, tables_matched: tuple[str, ...], db_truth_version: str = "", db_source: str = "", warnings: tuple[str, ...] = ())`
2. **`iter_unit_translation_entries(db_or_catalog: MDB | MetadataCatalog, unit_id: int, *, db_truth_version: str = "", db_source: str = "", cancel_event: Event | None = None) -> Iterator[dict[str, Any]]`:**
   - Validate `isinstance(unit_id, int) and not isinstance(unit_id, bool) and unit_id > 0`.
   - Accept either `MDB` or `MetadataCatalog` cleanly (`catalog = db_or_catalog if isinstance(db_or_catalog, MetadataCatalog) else MetadataCatalog(db_or_catalog)`).
   - Inspect available tables once; skip absent optional tables cleanly without crashing.
   - Deduplicate by `entry_id` (`seen_entry_ids: set[str]`) so shared skill/action rows emit once deterministically.
   - Stream non-BLOB JP text columns (`contains_japanese_text(val)`) in deterministic table/PK order across:
     1. **`unit_data`** (`WHERE unit_id = ?`) — captures `unit_name` (from `unit_name` or `unit_name_jp` if present) for downstream context.
     2. **`unit_profile`** (`WHERE unit_id = ?`) & **`unit_profile_display_override`** (`WHERE unit_id = ?` if present).
     3. **`unit_comments`** (`WHERE unit_id = ?`).
     4. **`room_unit_comments`** or singular fallback **`room_unit_comment`** (`WHERE unit_id = ?`).
     5. **Skill chain (`unit_skill_data` + `unit_skill_data_rf` → `skill_data` → `skill_action`):**
        - Collect non-zero integer skill IDs from `_SLOT`-matching columns in `unit_skill_data` (`WHERE unit_id = ?`); if `unit_skill_data_rf` exists, expand `rf_skill_id` for those skill IDs (`400`-ID chunks).
        - Query `skill_data` (`WHERE skill_id IN (...)`, `400`-ID chunks), emit JP cells with `source_table="skill_data"`, `record_key=f"skill_id={sid}"`, and collect non-zero `action_*` IDs.
        - Query `skill_action` (`WHERE action_id IN (...)`, `400`-ID chunks), emit JP cells with `source_table="skill_action"`, `record_key=f"action_id={aid}"`.
     6. **Character stories (`story_detail` & `chara_story_status`):**
        - `story_detail`: ONLY when `requirement_id` column exists (`WHERE requirement_id = ?`).
        - `chara_story_status`: when present and has `chara_id_1` (`WHERE chara_id_1 = ?` with `unit_id // 100`) and at least one non-BLOB text column.
     7. **Unique equipment (`unit_unique_equip` / `unit_unique_equipment` → `unique_equipment_data` + optional `unique_equipment_enhance_rate`):**
        - Dynamically inspect `equip_id` vs `equipment_id` column names via `PRAGMA table_info`, chunked at `400` IDs.
   - Check `cancel_event` between tables and row batches (raising `UnitExportCancelled`).
   - Yield Schema-v1 entries built from `build_translation_entry(...)` + `"schema_version": 1`, `"unit_id": unit_id`, and `context` enriched with `unit_id`, optional `unit_name`, `db_truth_version`, and `db_source`.
3. **`export_unit_translation_jsonl(db_path: Path | str, unit_id: int, destination: Path | str, *, overwrite: bool = False, db_truth_version: str = "", db_source: str = "", cancel_event: Event | None = None) -> UnitJsonlExportReport`:**
   - Validate `db_path` (regular non-symlink existing file) and `unit_id > 0`.
   - Open read-only `MDB(db_path)` in `try/finally: db.close()`.
   - Verify `unit_id` exists in `unit_data` (when `unit_data` exists) OR check that the stream yields at least 1 entry BEFORE creating/promoting the file (peek first item if `unit_data` is absent; if absent from `unit_data` and 0 entries, raise `ValueError(f"Unit ID {unit_id} was not found in {path.name}.")` without writing an empty file!).
   - Stream entries through `write_translation_entries_jsonl(...)` tracking `tables_matched` in deterministic order and return `UnitJsonlExportReport`.

---

## 3. Standalone CLI & Launcher (`src/cli.py`, `priconne_asset_extractor.py`)

- **Trigger vs Allowed flags (prevents hijacking `--manifest ... --output ... --json`!):**
  - `_UNIT_EXPORT_TRIGGER_FLAGS = {"--export-unit-jsonl", "--db", "--overwrite"}`
  - `_UNIT_EXPORT_ALLOWED_FLAGS = _UNIT_EXPORT_TRIGGER_FLAGS | {"--output", "--json"}`
  - Early dispatch in `src/cli.py::main(argv)` when `_UNIT_EXPORT_TRIGGER_FLAGS.intersection(flags)`:
    - Set `parser.allow_abbrev = False`.
    - Reject repeated flags or any flag outside `_UNIT_EXPORT_ALLOWED_FLAGS` (exit `2`).
    - Require `--export-unit-jsonl UNIT_ID` (`int > 0`) and non-empty `--output PATH`; reject blank `--db`.
    - In `--json` mode, redirect stray stdout to `stderr` (`contextlib.redirect_stdout(sys.stderr)`) during execution and print strictly ONE Schema-v1 UTF-8 JSON line to `stdout` (`schema_version`, `application_version`, `command="export_unit_jsonl"`, `status`, `unit_id`, `unit_name`, `db_path`, `truth_version`, `output_path`, `entry_count`, `tables_matched`, `warnings`, `error`).
    - Exit codes: `0` (`ok`), `1` (`error`), `2` (usage error), `130` (`cancelled`).
    - Zero `tkinter`, `UnityPy`, `PIL`, `pystray`, or network imports; zero `kyouka_config.json` writes. If `--db` is omitted, resolve read-only via `RuntimeSettings.load()` + `get_master_db_path(settings)` + `DatabaseUpdater.for_settings(settings, db_path=db_path)._snapshot_local_db_state()` for `truth_version` / `provider`.
- **Launcher (`priconne_asset_extractor.py`):**
  - Add `_has_unit_export_option(args)` checking `_UNIT_EXPORT_TRIGGER_FLAGS` (`_has_flag` supports `--flag=value`) into `has_headless_op` and `_ensure_requests()` JSON error fallback.

---

## 4. UI Integration (`metadata_footer.py`, `metadata_tab.py`, `db_browser_tab.py`, `src/gui.py`)

1. **`src/ui/metadata_footer.py`:**
   - Append indices `5` and `6` to `METADATA_EXPORT_LABELS` (preserving `0`–`4` unchanged):
     - `5`: `"Export Unit Corpus (JSONL)..."`
     - `6`: `"Copy Master DB Handoff for Mimi (JSON)"`
   - Add `METADATA_EXPORT_DESCRIPTIONS[5]` and `[6]`.
   - Set `_DB_DEPENDENT_MENU_INDICES = (0, 1, 2, 3, 5, 6)` (index `4` `"Export Indexed Unity Text"` stays active when DB is absent!).
   - Optional keyword parameters `on_export_unit_jsonl: Callable[[], None] | None = None`, `on_copy_mimi_handoff: Callable[[], None] | None = None` (default `lambda: None`).
2. **`src/ui/metadata_tab.py`:**
   - Forward optional `on_export_unit_jsonl` and `on_copy_mimi_handoff` (`= None`) to `build_metadata_footer(...)`.
3. **`src/ui/db_browser_tab.py` & `src/gui.py`:**
   - Wire `DbBrowserTab(..., on_export_unit_jsonl=self._export_unit_jsonl_for_id)` — clicking `[Export JSONL...]` on a loaded Character Map goes straight to Save As `.jsonl` (`initialfile=f"unit_{unit_id}_corpus.jsonl"`).
   - Wire `Metadata` `Export... ▾` → `"Export Unit Corpus (JSONL)..."`: guard `_require_master_db()`, smart-prefill Unit ID from selected metadata row / `Specific Unit (ID)` combo / active Character Map unit, confirm via `simpledialog.askstring`, then call `_export_unit_jsonl_for_id(unit_id)` (`overwrite=True` after native Save As confirmation, worker via `_run_in_background(..., show_log=False, pipeline_mode=False)`).
   - Wire `Metadata` `Export... ▾` → `"Copy Master DB Handoff for Mimi (JSON)"`: guard `_require_master_db()`, worker calls `DatabaseUpdater.for_settings(self.settings, db_path=active_db)._snapshot_local_db_state()` + computes `size_bytes` and streaming `sha256`, copies Schema-v1 JSON (including `cli_update_command` and `cli_unit_export_command_template`) to clipboard on Tk thread, logs `[INFO]`, and updates `stage_var`.

---

## 5. Marathon Checkpoint & Consolidated Post-Marathon Verification Notes

- **Smart Agent (Track 3 Coding Only):** Implement Sections 2–4 in `D:\Kyouka-marathon` (`feat/marathon-renamer-m01-m02`), run ONLY `py -3.12 -m py_compile` on all Track 3 files (plus a final quick `py_compile` across all Tracks 1–3 files), create local checkpoint commit `checkpoint(3/3): M-02 streaming per-Unit JSONL export and Mimi handoff` (do NOT push, do NOT write/run tests), and publish `D:\A\Kyouka-Asset-Explorer-Beta\Reports\2026-12-28-m-02-implementation-report.md` ending with `[HANDOFF: READY FOR CONSOLIDATED TESTING & CHORES]`.
- **Chores / Tester Agent (End-of-Marathon Consolidated Pass):** Authors `tests/test_bundle_renamer_dialog.py`, `tests/test_db_browser.py`, `tests/test_db_browser_tab.py`, `tests/test_unit_jsonl_export.py`; updates guard/count tests in `tests/test_preset_capabilities_and_ui.py` (7 export menu items, 6 DB-gated, `index("end") == 6`, + G-09 module list), `tests/test_metadata_tab.py`, `tests/test_gui_settings_and_presets.py`, `tests/test_completion_popup_and_tray.py`; runs focused suites, native Windows Tk smoke (`980x680` @ `tk scaling 2.0`), CLI smoke, Ruff (`0` added), G-09 AST (`0`), zero-JP (`0`), `compileall`, full discovery, version/doc sync (`1.0.153`), and autonomous green push + PR + squash-merge!
