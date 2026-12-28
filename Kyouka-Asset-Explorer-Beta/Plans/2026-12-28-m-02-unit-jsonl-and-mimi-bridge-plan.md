# Kyouka Implementation Plan (Rev 3 — Sharpened Post-Track-2 Blueprint) — `M-02`: Streaming Per-`Unit ID` JSONL Corpus Export & Optional Mimi Handoff Bridge

- **Date:** 2026-12-28
- **From:** Lead Web AI (`ImaterialC/Kyouka-Asset-Explorer-Beta`)
- **To:** Smart Agent (Marathon Track 3/3 — Direct Coding, **NO `/plan` Mode**, Defer ALL Tests to Chores Agent Immediately After Track 3) → Chores / Tester Agent (Consolidated Post-Marathon Verification & Autonomous Green Release)
- **Marathon Sequence & Live Worktree:** **Track 3 of 3 (Final Coding Track)**
  - **Active worktree & branch:** `D:\Kyouka-marathon` on `feat/marathon-renamer-m01-m02` (leave `D:\Kyouka-Asset-Explorer-Beta` and `D:\Kyouka-renamer-b` untouched)
  - **Existing local checkpoints:**
    - `checkpoint(1/3)` (`Wishlist PR B`): `7a94846ae1b318f49e5b833c25590c956d5f9920`
    - `checkpoint(2/3)` (`M-01`): `90cc31c2594d8cd09e97125f990034b8ced7c691` (Report: `16db07ed`)
- **Supersedes / Sharpens:** Rev 2 (`e103c963`) — incorporates live Track 2 contracts (`DbBrowserTab(..., on_export_unit_jsonl=...)`, `D:\Kyouka-marathon` continuity) plus 5 concrete CLI/filesystem/SQLite/GUI edge-case locks.
- **Live Verified Baseline & References:**
  - Repo baseline: `ImaterialC/Kyouka-Asset-Explorer-Beta` `origin/main` @ `73a9214d` (`v1.0.152`) + Track 1 (`7a94846a`) + Track 2 (`90cc31c2`)
  - Already shipped M-02 prerequisite: `--update-master-db --json` (`v1.0.144`, PR `#199` `d3edce99`)
  - Audited live modules: `src/translation_export.py` (`fdb3dc22`, `08a668a9`, `168744fa`), `src/master_db_translation.py` (`d5e510d9`), `src/mdb.py` (`f65994b7`), `src/db_updater.py` (`_snapshot_local_db_state`, `d3edce99`), `src/cli.py` & `priconne_asset_extractor.py` (`73a9214d`), `src/ui/metadata_footer.py` (`80ea2de0`), `src/ui/metadata_tab.py` (`71084b0f`), `src/ui/db_browser_tab.py` (`90cc31c2`), `src/gui.py`
- **Status:** **Rev 3 — Sharpened Final Blueprint Ready for Direct Marathon Track 3 Coding**

---

## 0. What Was Sharpened From Rev 2 (`e103c963` → Rev 3)

| # | Edge Case / Live Seam Found in Rev 2 (`e103c963`) | How Rev 3 Locks It |
|---|---|---|
| **1** | **Argparse flag-abbreviation bypass in `src/cli.py` & missing-`requests` JSON contract in `priconne_asset_extractor.py` (`73a9214d`):** Checking only `_UNIT_EXPORT_TRIGGER_FLAGS.intersection(flags)` before `parse_args()` allows abbreviated flags like `--export-unit-j` to slip through unless guarded post-parse (exact lesson from `_BUNDLE_NAME_FLAGS` in `73a9214d`). Also `priconne_asset_extractor.py::_ensure_requests()` needs an explicit Schema-v1 JSON error payload branch when `requests` is absent. | Add post-parse guard (`if args.export_unit_jsonl is not None or args.db is not None or args.overwrite: parser.error("Spell unit corpus export options in full")`), update `--json` error text in `src/cli.py`, and add exact 13-key Schema-v1 error payload under `elif _has_unit_export_option(args):` in `priconne_asset_extractor.py::_ensure_requests()`. |
| **2** | **POSIX non-hardlink filesystems & raw `".."` check in `write_translation_entries_jsonl` (lesson from Track 2 `16db07ed` #7):** `os.link(temp, dest)` fails with `EPERM`/`EXDEV`/`EOPNOTSUPP` on FAT32/exFAT/network mounts, and checking `".."` after `.resolve()` misses raw parent traversal! | Inspect raw `Path(destination).expanduser().parts` for `".."` BEFORE `.resolve()`, check `_is_redirect` + `_is_game_dir` on existing ancestors BEFORE `mkdir()`, and on POSIX `overwrite=False` fallback cleanly when `os.link` raises `EPERM`/`EXDEV`/`EOPNOTSUPP`/`ENOSYS` (`lexists` check + `os.replace`). |
| **3** | **Valid ASCII-only unit in `unit_data` vs truly missing `unit_id`:** A synthetic DB may have `unit_data(100101, 'Hiyori')` with 0 JP rows in `unit_data` (or 0 JP rows overall) — raising "Unit not found" when the unit DOES exist in `unit_data` is misleading. | Check `unit_data` existence explicitly: if `unit_id` exists in `unit_data` and yields `0` JP entries, write a valid empty `.jsonl` (`entry_count=0`, `tables_matched=()`, warning `"Unit found in unit_data, but no Japanese text entries were present."`); only raise `ValueError(f"Unit ID {unit_id} was not found in {path.name}.")` (with zero file written) when absent from `unit_data` AND `0` entries yielded! |
| **4** | **Composite PKs (`room_unit_comments`) & dynamic PK `record_key`:** `room_unit_comments` has composite PK `(voice_id, time, trigger, unit_id)` with no `id` column in real/test DBs. | Build deterministic `record_key` from `PRAGMA table_info(table)` `pk > 0` columns sorted by `pk` ordinal (`voice_id=1,time=1,trigger=1,unit_id=100101`), falling back to `id` / `rowid` / `row_sha256=<16-hex>` when PK-less! |
| **5** | **GUI late-cancel safety & `DbBrowserTab` seam (`16db07ed`):** Track 2 already built `DbBrowserTab(..., on_export_unit_jsonl=None)` cleanly! Also, cancelling a GUI unit JSONL export must never show an error popup or misreport late Cancel after file promotion. | Add `_UnitExportOutcome` to `src/gui.py::_handle_ui_event("done", ...)` late-cancel tuple `(_AtlasOutcome, _BundleRenameOutcome, _DbBrowserOutcome, _UnitExportOutcome)`. Wire `on_export_unit_jsonl=self._export_unit_jsonl_for_id` directly in `_build_tab_metadata()`, and expose a minimal read-only `active_unit_id` property on `DbBrowserTab` only if not already present (for smart prefill from `Metadata -> Export...`). |

---

## 1. Objective & Hard Boundaries

Complete the remaining `M-02` deliverables cleanly while keeping `Leave-it-to-Mimi` 100% decoupled and standalone (zero hard dependency on Mimi's local repo, paths, or runtime):
1. **Streaming Per-`Unit ID` JSONL Corpus Export (`src/translation_export.py`, `src/master_db_translation.py`):** Export every Japanese-bearing Master DB text cell linked to one exact `unit_id` (zero 250-row search cap!) into newline-delimited UTF-8 JSONL with full table/key/field provenance.
2. **Headless CLI & Launcher (`src/cli.py`, `priconne_asset_extractor.py`):** Expose `--export-unit-jsonl UNIT_ID --output PATH [--db PATH] [--overwrite] [--json]` with clean exit codes and zero GUI/`UnityPy`/`PIL` imports.
3. **Opt-In Metadata & Character Map UI Actions (`src/ui/metadata_footer.py`, `src/ui/metadata_tab.py`, `src/ui/db_browser_tab.py` if needed, `src/gui.py`):**
   - `Export Unit Corpus (JSONL)...` (available from both Metadata `Export... ▾` menu and `DB Browser` → `Character Map`)
   - `Copy Master DB Handoff for Mimi (JSON)` (read-only metadata + SHA-256 + CLI commands copied to clipboard — zero Mimi repo coupling)

### Files Strictly In Scope (Track 3 Coding Pass — Up to 8 Files)
1. **`[MODIFY]` `src/translation_export.py`** — add pure-stdlib `write_translation_entries_jsonl(...)` (ZERO internal imports!).
2. **`[MODIFY]` `src/master_db_translation.py`** — add `UnitExportCancelled`, `UnitJsonlExportReport`, `iter_unit_translation_entries(...)`, and `export_unit_translation_jsonl(...)`.
3. **`[MODIFY]` `src/cli.py`** — add standalone `--export-unit-jsonl` argument group, early dispatch, post-parse abbreviation guard, and updated `--json` error wording.
4. **`[MODIFY]` `priconne_asset_extractor.py`** — add `_has_unit_export_option(args)` to `has_headless_op` & `_ensure_requests()` 13-key Schema-v1 JSON error fallback.
5. **`[MODIFY]` `src/ui/metadata_footer.py`** — append indices `5` & `6` to `METADATA_EXPORT_LABELS`, `METADATA_EXPORT_DESCRIPTIONS`, and `_DB_DEPENDENT_MENU_INDICES = (0, 1, 2, 3, 5, 6)`, update `btn_export_menu` tooltip, with optional callbacks (`= None`).
6. **`[MODIFY]` `src/ui/metadata_tab.py`** — forward optional `on_export_unit_jsonl` and `on_copy_mimi_handoff` kwargs (`= None`) to `build_metadata_footer(...)`.
7. **`[MODIFY (only if needed)]` `src/ui/db_browser_tab.py`** — expose read-only `active_unit_id` property if not already exposed for smart prefill (the `on_export_unit_jsonl` callback seam is already built in `90cc31c2`!).
8. **`[MODIFY]` `src/gui.py`** — wire `on_export_unit_jsonl=self._export_unit_jsonl_for_id` on `DbBrowserTab`, `on_export_unit_jsonl=self._export_unit_jsonl` & `on_copy_mimi_handoff=self._copy_mimi_db_handoff` on `MetadataTab`, `_UnitExportOutcome` late-cancel guard, and background workers (`show_log=False, pipeline_mode=False`).

### Files Strictly Out of Scope (Track 3)
- `src/bundle_renamer.py`, `src/local_bundle_reuse.py`, `src/asset_inventory.py`, `src/dataminer*.py`, `src/db_updater.py`, `src/db_browser.py`, `src/cdb_*`, `src/ui/bundle_renamer_dialog.py`, `src/ui/atlas_tab.py`, `rename_plugin_bundles.bat`.
- `tests/*` and version/doc files (`src/__init__.py`, `README.md`, `LEDGER.md`, `ROADMAP.md`, `docs/ledger/*`) — owned by **Chores / Tester Agent** in the consolidated post-marathon verification pass.

### Non-Negotiable Guardrails
- **100% read-only on Master DB:** Uses `MDB` (`build_sqlite_file_uri(..., mode="ro")`) — never modifies any `.db`/`.sqlite`, never writes `kyouka_config.json`, never invokes `UnityPy`, `PIL`, or network calls.
- **Zero circular imports:** `src/translation_export.py` remains a **100% pure stdlib leaf module**!
- **No-clobber by default:** `write_translation_entries_jsonl(..., overwrite=False)` refuses existing targets, `".."` traversal, symlinks/junctions, and game directories (`PrincessConnectReDive_Data`, `priconner_data`, `UnityPlayer.dll`, `GameAssembly.dll`).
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
- **Pure stdlib only** (`errno`, `json`, `os`, `stat`, `tempfile`, `pathlib.Path` — ZERO imports from `bundle_renamer`, `config`, or `asset_inventory`!).
- Validation order:
  1. Reject empty/whitespace string, `".."` in raw `Path(destination).expanduser().parts`, or existing directory target.
  2. Walk existing ancestors of `dest.absolute()` checking `_is_redirect` (`S_ISLNK` or `FILE_ATTRIBUTE_REPARSE_POINT`) and `_is_game_dir` (`PrincessConnectReDive_Data`, `priconner_data`, `UnityPlayer.dll`, `GameAssembly.dll`) BEFORE creating any directory!
  3. If `not overwrite and os.path.lexists(dest)`: raise `FileExistsError(f"Output file already exists: {dest}")` BEFORE streaming!
- Ensure parent exists (`dest.parent.mkdir(parents=True, exist_ok=True)`), stage in `dest.parent` via `tempfile.mkstemp(prefix=f".{dest.name}.", suffix=".tmp", dir=dest.parent)`:
  - Stream UTF-8 `\n`-delimited lines (`json.dumps(dict(entry), ensure_ascii=False, separators=(",", ":"), default=str) + "\n"`), `flush()`, `os.fsync()`.
  - Atomic promotion:
    - `overwrite=True`: re-verify `not _is_redirect(dest)` and `not dest.is_dir()`, then `os.replace(temp, dest)`.
    - `overwrite=False`:
      - `os.name == "nt"`: `os.rename(temp, dest)` (raises `FileExistsError` atomically).
      - POSIX: try `os.link(temp, dest)` + `os.unlink(temp)`; if `os.link` raises `OSError` with `exc.errno in {errno.EPERM, errno.EXDEV, errno.EOPNOTSUPP, errno.ENOSYS}` (not `EEXIST`), fallback to `if os.path.lexists(dest): raise FileExistsError(dest)` + `os.replace(temp, dest)`.
  - Always unlink leftover `temp` on error in `finally:`.
- Export `"write_translation_entries_jsonl"` in `__all__`.

### 2.2 `src/master_db_translation.py` — Per-Unit Streaming & Export
1. **Types:**
   - `class UnitExportCancelled(RuntimeError): ...`
   - `@dataclass(frozen=True) class UnitJsonlExportReport(unit_id: int, unit_name: str, db_path: Path, output_path: Path, entry_count: int, tables_matched: tuple[str, ...], db_truth_version: str = "", db_source: str = "", warnings: tuple[str, ...] = ())`
2. **`iter_unit_translation_entries(db_or_catalog: MDB | MetadataCatalog, unit_id: int, *, db_truth_version: str = "", db_source: str = "", cancel_event: Event | None = None) -> Iterator[dict[str, Any]]`:**
   - Validate `isinstance(unit_id, int) and not isinstance(unit_id, bool) and unit_id > 0`.
   - Accept either `MDB` or `MetadataCatalog` cleanly.
   - Inspect available tables once; skip absent optional tables cleanly without crashing.
   - Build deterministic `record_key` from `PRAGMA table_info(table)` `pk > 0` columns sorted by `pk` ordinal (`col=val` joined by `,`), falling back to `id` / `rowid` / `row_sha256=<16-hex>` when PK-less (handles composite PKs like `room_unit_comments` cleanly!).
   - Deduplicate by `entry_id` (`seen_entry_ids: set[str]`) so shared skill/action rows emit once deterministically.
   - Stream non-BLOB JP text columns (`contains_japanese_text(val)`) in deterministic table/PK order across:
     1. **`unit_data`** (`WHERE unit_id = ?`) — captures `unit_name` (from `unit_name` or `unit_name_jp` if present) for downstream context.
     2. **`unit_profile`** (`WHERE unit_id = ?`) & **`unit_profile_display_override`** (`WHERE unit_id = ?` if present).
     3. **`unit_comments`** (`WHERE unit_id = ?`).
     4. **`room_unit_comments`** or singular fallback **`room_unit_comment`** (`WHERE unit_id = ?`).
     5. **Skill chain (`unit_skill_data` + `unit_skill_data_rf` → `skill_data` → `skill_action`):**
        - Collect non-zero integer skill IDs from `_SLOT`-matching columns in `unit_skill_data` (`WHERE unit_id = ?`); if `unit_skill_data_rf` exists, expand `rf_skill_id` for those skill IDs (`400`-ID chunks).
        - Query `skill_data` (`WHERE skill_id IN (...)`, `400`-ID chunks), emit JP cells with `source_table="skill_data"`, `record_key=f"skill_id={sid}"`, and collect non-zero `^action_\d+$` IDs dynamically.
        - Query `skill_action` (`WHERE action_id IN (...)`, `400`-ID chunks), emit JP cells with `source_table="skill_action"`, `record_key=f"action_id={aid}"`.
     6. **Character stories (`story_detail` & `chara_story_status`):**
        - `story_detail`: ONLY when `requirement_id` column exists (`WHERE requirement_id = ?`).
        - `chara_story_status`: when present and has `chara_id_1` (`WHERE chara_id_1 = ?` with `unit_id // 100`) and at least one non-BLOB text column.
     7. **Unique equipment (`unit_unique_equip` / `unit_unique_equipment` → `unique_equipment_data` + optional `unique_equipment_enhance_rate`):**
        - Dynamically inspect `equip_id` vs `equipment_id` column names via `PRAGMA table_info`, chunked at `400` IDs.
   - Check `cancel_event` cooperatively between tables and row batches (raising `UnitExportCancelled`).
   - Yield Schema-v1 entries built from `build_translation_entry(...)` augmented with `"schema_version": 1`, `"unit_id": unit_id`, and `context` enriched with `unit_id`, optional `unit_name`, `db_truth_version`, and `db_source`.
3. **`export_unit_translation_jsonl(db_path: Path | str, unit_id: int, destination: Path | str, *, overwrite: bool = False, db_truth_version: str = "", db_source: str = "", cancel_event: Event | None = None) -> UnitJsonlExportReport`:**
   - Validate `db_path` (regular non-symlink existing file) and `unit_id > 0`.
   - Open read-only `MDB(db_path)` in `try/finally: db.close()`.
   - Check whether `unit_data` exists and contains `unit_id` (also capturing `unit_name`):
     - If `unit_id` exists in `unit_data`: stream into `write_translation_entries_jsonl(...)` (if `entry_count == 0`, add warning `"Unit found in unit_data, but no Japanese text entries were present."`).
     - If `unit_id` is NOT in `unit_data` (or `unit_data` is absent): peek the first yielded entry BEFORE calling `write_translation_entries_jsonl(...)`; if empty, raise `ValueError(f"Unit ID {unit_id} was not found in {path.name}.")` without creating an empty file; otherwise stream `itertools.chain((first,), rest)` into `write_translation_entries_jsonl(...)`!
   - Track `tables_matched` in deterministic encounter order and return `UnitJsonlExportReport`.

---

## 3. Standalone CLI & Launcher (`src/cli.py`, `priconne_asset_extractor.py`)

- **Trigger vs Allowed flags (prevents hijacking `--manifest ... --output ... --json`!):**
  - `_UNIT_EXPORT_TRIGGER_FLAGS = {"--export-unit-jsonl", "--db", "--overwrite"}`
  - `_UNIT_EXPORT_ALLOWED_FLAGS = _UNIT_EXPORT_TRIGGER_FLAGS | {"--output", "--json"}`
  - Early dispatch in `src/cli.py::main(argv)` when `_UNIT_EXPORT_TRIGGER_FLAGS.intersection(flags)`:
    - Set `parser.allow_abbrev = False`.
    - Reject repeated flags or any flag outside `_UNIT_EXPORT_ALLOWED_FLAGS` (exit `2`).
    - Require `--export-unit-jsonl UNIT_ID` (`int > 0`) and non-empty `--output PATH`; reject blank `--db`.
    - In `--json` mode, wrap execution in `contextlib.redirect_stdout(sys.stderr)` and emit strictly ONE 13-key Schema-v1 UTF-8 JSON line on `stdout`:
      `schema_version`, `application_version`, `command="export_unit_jsonl"`, `status`, `unit_id`, `unit_name`, `db_path`, `truth_version`, `output_path`, `entry_count`, `tables_matched`, `warnings`, `error`.
    - Exit codes: `0` (`ok`), `1` (`error`), `2` (usage error), `130` (`cancelled`).
    - Zero `tkinter`, `UnityPy`, `PIL`, `pystray`, or network imports; zero `kyouka_config.json` writes.
    - If `--db` is omitted, resolve read-only via `RuntimeSettings.load()` + `get_master_db_path(settings)` + `DatabaseUpdater.for_settings(settings, db_path=db_path)._snapshot_local_db_state()` for `truth_version` / `provider`.
  - Post-parse abbreviation guard (after `args = parser.parse_args(argv)`):
    ```python
    if args.export_unit_jsonl is not None or args.db is not None or args.overwrite:
        parser.error("Spell unit corpus export options in full")
    ```
  - Update the `--json` standalone error message to include `--export-unit-jsonl`.
- **Launcher (`priconne_asset_extractor.py`):**
  - Add `_has_unit_export_option(args)` checking `_UNIT_EXPORT_TRIGGER_FLAGS` (`_has_flag` supports `--flag=value`) into `has_headless_op`.
  - Add matching `elif _has_unit_export_option(args):` branch in `_ensure_requests()` returning the exact 13-key Schema-v1 error JSON (`command="export_unit_jsonl"`, `status="error"`, `error=missing_msg`).

---

## 4. UI Integration (`metadata_footer.py`, `metadata_tab.py`, `db_browser_tab.py`, `src/gui.py`)

1. **`src/ui/metadata_footer.py`:**
   - Append indices `5` and `6` to `METADATA_EXPORT_LABELS` (preserving `0`–`4` unchanged):
     - `5`: `"Export Unit Corpus (JSONL)..."`
     - `6`: `"Copy Master DB Handoff for Mimi (JSON)"`
   - Add `METADATA_EXPORT_DESCRIPTIONS[5]` and `[6]`; update `btn_export_menu` tooltip to mention Unit JSONL export and Mimi handoff.
   - Set `_DB_DEPENDENT_MENU_INDICES = (0, 1, 2, 3, 5, 6)` (index `4` `"Export Indexed Unity Text"` stays active when DB is absent!).
   - Optional keyword parameters `on_export_unit_jsonl: Callable[[], None] | None = None`, `on_copy_mimi_handoff: Callable[[], None] | None = None` (default `lambda: None`).
2. **`src/ui/metadata_tab.py`:**
   - Forward optional `on_export_unit_jsonl` and `on_copy_mimi_handoff` (`= None`) to `build_metadata_footer(...)`.
3. **`src/ui/db_browser_tab.py` & `src/gui.py`:**
   - Wire `DbBrowserTab(..., on_export_unit_jsonl=self._export_unit_jsonl_for_id)` (and expose read-only `active_unit_id` property on `DbBrowserTab` if not already present).
   - Wire `MetadataTab(..., on_export_unit_jsonl=self._export_unit_jsonl, on_copy_mimi_handoff=self._copy_mimi_db_handoff)`.
   - `_export_unit_jsonl()`: guard `_require_master_db()`, smart-prefill Unit ID from selected metadata row / `Specific Unit (ID)` combo / active Character Map unit, confirm via `simpledialog.askstring`, validate positive integer, then call `_export_unit_jsonl_for_id(unit_id)`.
   - `_export_unit_jsonl_for_id(unit_id)`: guard `_require_master_db()`, open Save As `.jsonl` (`initialfile=f"unit_{unit_id}_corpus.jsonl"`, passing `overwrite=True` after native Save As confirmation), run `export_unit_translation_jsonl` lazily on `_run_in_background(..., show_log=False, pipeline_mode=False)` returning `_UnitExportOutcome` (registered in `_handle_ui_event("done", ...)` late-cancel tuple!).
   - `_copy_mimi_db_handoff()`: guard `_require_master_db()`, worker calls `DatabaseUpdater.for_settings(self.settings, db_path=active_db)._snapshot_local_db_state()` + `size_bytes` + streaming `sha256` fallback, builds clean read-only Schema-v1 JSON (`handoff_kind="kyouka_master_db_handoff"`, `cli_update_command`, `cli_unit_export_command_template`), copies to clipboard on Tk thread, logs `[INFO]`, and updates `stage_var`.

---

## 5. Marathon Checkpoint & Consolidated Post-Marathon Verification Notes

- **Smart Agent (Track 3 Coding Only — in `D:\Kyouka-marathon` on `feat/marathon-renamer-m01-m02`):**
  1. Verify `git status` is clean at `90cc31c2` (`checkpoint(2/3)`).
  2. Implement Sections 2–4 cleanly (freely critiquing/fixing any real live-source seams inline, NO `/plan` mode).
  3. Run ONLY `py -3.12 -m py_compile` on all Track 3 touched/new files (plus quick `py_compile` sanity across Track 1–2 files: `src/ui/bundle_renamer_dialog.py`, `src/db_browser.py`, `src/ui/db_browser_tab.py`).
  4. Create ONE clean local checkpoint commit in `D:\Kyouka-marathon` on `feat/marathon-renamer-m01-m02`: `checkpoint(3/3): M-02 streaming per-Unit JSONL export and Mimi handoff` (do NOT push, do NOT write/run tests).
  5. Publish `D:\A\Kyouka-Asset-Explorer-Beta\Reports\2026-12-28-m-02-implementation-report.md` (on `main` of `D:\A`) ending with `[HANDOFF: READY FOR CONSOLIDATED TESTING & CHORES]`, listing all 3 local checkpoint SHAs (`1/3`, `2/3`, `3/3`), exact public API / CLI / UI contracts for Track 3, and any flaws/gaps refined inline.
- **Chores / Tester Agent (End-of-Marathon Consolidated Pass on `D:\Kyouka-marathon`):**
  - Authors `tests/test_bundle_renamer_dialog.py`, `tests/test_db_browser.py`, `tests/test_db_browser_tab.py`, `tests/test_unit_jsonl_export.py`.
  - Updates existing guard/count tests (`test_preset_capabilities_and_ui.py` 7 export menu items / 6 DB-gated / `index("end") == 6` / G-09 module list, `test_metadata_tab.py`, `test_gui_settings_and_presets.py`, `test_completion_popup_and_tray.py` imports + lines 504–518).
  - Runs focused suites, native Windows Tk `980x680` @ `tk scaling 2.0` smoke (covering `BundleRenamerDialog`, `Metadata -> Search / DB Browser`, `Ctrl+K` Quick Find, `Character Map`, `SQL Console`), CLI `--export-unit-jsonl` smoke, Ruff (`0` added), G-09 AST (`0`), `build_sqlite_file_uri` AST (`0`), zero-JP (`0`), `compileall`, full discovery (`KYOUKA_STORY_SAMPLE_DIR=__nonexistent__`), syncs next patch version (`1.0.153` if live `main` is still `1.0.152`) + owning docs (`src/__init__.py`, `README.md`, `LEDGER.md`, `ROADMAP.md`, `docs/ledger/*`), pushes, opens PR, waits for Windows + Ubuntu + publish CI ALL GREEN, and squash-merges to `main`!
