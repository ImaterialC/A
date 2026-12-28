# Kyouka Implementation Plan (Source-Verified Blueprint) — `M-02`: Streaming Per-`Unit ID` JSONL Corpus Export & Optional Mimi Handoff Bridge

- **Date:** 2026-12-28
- **From:** Lead Web AI (`ImaterialC/Kyouka-Asset-Explorer-Beta`)
- **To:** Smart Agent (Marathon Track 3/3 — Direct Coding, **NO `/plan` Mode**, Defer ALL Tests to Chores Agent Immediately After Track 3) → Chores / Tester Agent (Consolidated Post-Marathon Verification & Autonomous Green Release)
- **Marathon Sequence:** **Track 3 of 3** (runs on `D:\Kyouka-marathon` branch `feat/marathon-renamer-m01-m02` directly on top of Track 1 `Wishlist PR B` + Track 2 `M-01` local checkpoint commits; immediately followed by the consolidated Chores test & release pass)
- **Live Verified Baseline & References:**
  - Repo baseline: `ImaterialC/Kyouka-Asset-Explorer-Beta` `origin/main` @ `73a9214d` (`v1.0.152`) + Track 1 & Track 2 local checkpoints
  - Already shipped M-02 prerequisite: `--update-master-db --json` (`v1.0.144`, PR `#199`)
  - Audited live modules: `src/translation_export.py` (`fdb3dc22`, `08a668a9`, `168744fa`), `src/master_db_translation.py` (`d5e510d9`), `src/mdb.py` (`f65994b7`), `src/bundle_renamer.py` (`checked_root`, `is_redirect`, `rename_no_clobber`, `73a9214d`), `src/cli.py` & `priconne_asset_extractor.py` (`73a9214d`), `src/ui/metadata_footer.py` (`80ea2de0`), `src/ui/metadata_tab.py` (`71084b0f`), `src/ui/db_browser_tab.py` (Track 2), `src/gui.py`
- **Status:** **Locked Mature Blueprint — Ready for Direct Marathon Track 3 Coding (after Track 2 completes)**

---

## 1. Objective & Hard Boundaries

Complete the remaining `M-02` deliverables cleanly while keeping `Leave-it-to-Mimi` 100% decoupled and standalone (zero hard dependency on Mimi's local repo, paths, or runtime):
1. **Streaming Per-`Unit ID` JSONL Corpus Export (`src/translation_export.py`, `src/master_db_translation.py`):** Export every Japanese-bearing Master DB text cell linked to one exact `unit_id` (zero 250-row search cap!) into newline-delimited UTF-8 JSONL with full table/key/field provenance.
2. **Headless CLI & Launcher (`src/cli.py`, `priconne_asset_extractor.py`):** Expose `--export-unit-jsonl UNIT_ID --output PATH [--db PATH] [--overwrite] [--json]` with clean exit codes and zero GUI/`UnityPy`/`PIL` imports.
3. **Opt-In Metadata & Character Map UI Actions (`src/ui/metadata_footer.py`, `src/ui/metadata_tab.py`, `src/ui/db_browser_tab.py`, `src/gui.py`):**
   - `Export Unit Corpus (JSONL)...` (available from both Metadata `Export... ▾` menu and `DB Browser` → `Character Map`)
   - `Copy Master DB Handoff for Mimi (JSON)` (read-only metadata + SHA-256 + CLI update command copied to clipboard — zero Mimi repo coupling)

### Files Strictly In Scope (Track 3 Coding Pass — 8 Files Max)
1. **`[MODIFY]` `src/translation_export.py`** — add `write_translation_entries_jsonl(...)`.
2. **`[MODIFY]` `src/master_db_translation.py`** — add `UnitJsonlExportReport`, `iter_unit_translation_entries(...)`, and `export_unit_translation_jsonl(...)`.
3. **`[MODIFY]` `src/cli.py`** — add standalone `--export-unit-jsonl` argument group & early dispatch.
4. **`[MODIFY]` `priconne_asset_extractor.py`** — add `--export-unit-jsonl` / `--db` / `--overwrite` headless routing & missing-`requests` JSON error fallback.
5. **`[MODIFY]` `src/ui/metadata_footer.py`** — append indices `5` & `6` to `METADATA_EXPORT_LABELS`, `METADATA_EXPORT_DESCRIPTIONS`, and `_DB_DEPENDENT_MENU_INDICES = (0, 1, 2, 3, 5, 6)` with optional callbacks (defaulting to no-op so existing callers stay backward-compatible!).
6. **`[MODIFY]` `src/ui/metadata_tab.py`** — pass optional `on_export_unit_jsonl` and `on_copy_mimi_handoff` callbacks through to `build_metadata_footer(...)` (optional keyword args with default `None` so existing standalone `MetadataTab(...)` callers remain backward-compatible!).
7. **`[MODIFY]` `src/ui/db_browser_tab.py`** — wire `btn_export_unit_jsonl` in Character Map (if not already wired in Track 2) to invoke `on_export_unit_jsonl(unit_id)`.
8. **`[MODIFY]` `src/gui.py`** — wire `_export_unit_jsonl()`, `_export_unit_jsonl_for_id(unit_id)`, and `_copy_mimi_db_handoff()` on background workers (`show_log=False, pipeline_mode=False`).

### Files Strictly Out of Scope (Track 3)
- `src/bundle_renamer.py`, `src/local_bundle_reuse.py`, `src/asset_inventory.py`, `src/dataminer*.py`, `src/db_updater.py`, `src/cdb_*`, `src/ui/bundle_renamer_dialog.py`, `src/ui/atlas_tab.py`, `rename_plugin_bundles.bat`.
- `tests/*` and version/doc files (`src/__init__.py`, `README.md`, `LEDGER.md`, `ROADMAP.md`, `docs/ledger/*`) — owned by **Chores / Tester Agent** in the consolidated post-marathon verification pass.

### Non-Negotiable Guardrails
- **100% read-only on Master DB:** Uses `MDB` (`build_sqlite_file_uri(..., mode="ro")`) — never modifies any `.db`/`.sqlite`, never writes `kyouka_config.json`, never invokes `UnityPy`, `PIL`, or network calls.
- **No-clobber by default:** `write_translation_entries_jsonl(..., overwrite=False)` refuses existing targets, symlinks/junctions, and game directories (`checked_root` + `staged_path` + `rename_no_clobber` / `os.replace`).
- **Strict G-09 & zero-JP:** Zero forbidden imports in `src/ui/metadata_footer.py`, `src/ui/metadata_tab.py`, `src/ui/db_browser_tab.py`; zero raw Japanese characters across all touched lines.
- **Backward-compatible `MetadataTab` & `build_metadata_footer` signatures:** Make `on_export_unit_jsonl` and `on_copy_mimi_handoff` optional (`Callable[[], None] | None = None`) so existing test constructors do not raise `TypeError` before Chores updates them!

---

## 2. Detailed Backend Specification

### 2.1 `src/translation_export.py` — `write_translation_entries_jsonl`
```python
def write_translation_entries_jsonl(
    entries: Iterable[Mapping[str, Any]],
    destination: Path | str,
    *,
    overwrite: bool = False,
) -> int:
```
- Validate `destination`: reject empty path, directory path, symlinks/junctions on destination or parent components (`is_redirect`), and game installation directories (`checked_root(dest.parent)` after ensuring parent exists only when safe, or validating existing ancestors before `mkdir(parents=True, exist_ok=True)`).
- If `not overwrite and os.path.lexists(dest)`: raise `FileExistsError(f"Output file already exists: {dest}")` immediately before streaming!
- Stream into `staged_path(dest)` (UTF-8, `\n` line endings):
  - For each `entry` in `entries`: write `json.dumps(dict(entry), ensure_ascii=False, separators=(",", ":"), default=str) + "\n"` and increment `count`.
  - `flush()` + `os.fsync(stream.fileno())`.
- Promote atomically:
  - `overwrite=True` → `os.replace(temp, dest)` (after verifying `dest` is not a symlink/dir).
  - `overwrite=False` → `rename_no_clobber(temp, dest)` (raises `FileExistsError` atomically on concurrent creation without overwriting!).
- Return `count`.

### 2.2 `src/master_db_translation.py` — Per-Unit Streaming & Export
1. **Frozen report dataclass:**
   ```python
   @dataclass(frozen=True)
   class UnitJsonlExportReport:
       unit_id: int
       unit_name: str
       db_path: Path
       output_path: Path
       entry_count: int
       tables_matched: tuple[str, ...]
       db_truth_version: str = ""
       db_source: str = ""
       warnings: tuple[str, ...] = ()
   ```
2. **`iter_unit_translation_entries(db: MDB, unit_id: int, *, db_truth_version: str = "", db_source: str = "", cancel_event: Event | None = None) -> Iterator[dict[str, Any]]`:**
   - Validate `unit_id` is a positive integer (`isinstance(unit_id, int) and not isinstance(unit_id, bool) and unit_id > 0`).
   - Query available table names once (`sqlite_master WHERE type = 'table'`), skipping any optional table absent in the active DB without crashing.
   - Track `seen_entry_ids: set[str]` so shared skill/action rows referenced by multiple slots are emitted once cleanly.
   - Stream non-BLOB text columns containing Japanese (`contains_japanese_text(val)`) in deterministic table/PK order across:
     1. **`unit_data`** (`WHERE unit_id = ?`) — records `unit_name` for downstream context.
     2. **`unit_profile`** (`WHERE unit_id = ?`)
     3. **`unit_comments`** (`WHERE unit_id = ?`)
     4. **`room_unit_comments`** (`WHERE unit_id = ?`)
     5. **Skill chain (`unit_skill_data` → `skill_data` → `skill_action`):**
        - Read `unit_skill_data` (`WHERE unit_id = ?`), collect non-zero integer skill IDs across all `*skill*` / `union_burst*` / `sp_*` columns (sorted deterministically) + `unit_skill_data_rf` if present.
        - Query matching `skill_data` rows (`WHERE skill_id IN (...)`), emit JP cells with `source_table="skill_data"`, `record_key=f"skill_id={sid}"`, and collect non-zero `action_1..action_N` IDs.
        - Query matching `skill_action` rows (`WHERE action_id IN (...)`), emit JP cells with `source_table="skill_action"`, `record_key=f"action_id={aid}"`.
     6. **Character stories (`story_detail` & `chara_story_status`):**
        - If `story_detail` has `requirement_id`: query `WHERE requirement_id = ?`.
        - If `chara_story_status` has `chara_id_1` (or `unit_id` base ID `unit_id // 100`): query matching rows if JP columns exist.
     7. **Unique equipment (`unit_unique_equip` / `unit_unique_equipment` → `unique_equipment_data`):**
        - Join via `equip_id` when both tables exist in the active DB.
   - Check `cancel_event` cooperatively between tables and row batches (raising `RuntimeError("Unit JSONL export cancelled.")` or dedicated `UnitExportCancelled(RuntimeError)`).
   - Every yielded entry uses `build_translation_entry(...)` augmented with:
     ```python
     {
         "schema_version": 1,
         "unit_id": unit_id,
         "entry_id": ...,
         "source_language": "ja",
         "target_language": "",
         "source_table": table_name,
         "record_key": record_key,
         "record_title": title,
         "field_path": field_path,
         "source_text": source_text,
         "translation": "",
         "context": {
             **base_context,
             "unit_id": unit_id,
             **({"unit_name": unit_name} if unit_name else {}),
             **({"db_truth_version": db_truth_version} if db_truth_version else {}),
             **({"db_source": db_source} if db_source else {}),
         },
     }
     ```
3. **`export_unit_translation_jsonl(db_path: Path | str, unit_id: int, destination: Path | str, *, overwrite: bool = False, db_truth_version: str = "", db_source: str = "", cancel_event: Event | None = None) -> UnitJsonlExportReport`:**
   - Reject missing/symlinked `db_path`.
   - Open read-only `MDB(db_path)` in `try/finally: db.close()`.
   - Verify `unit_id` exists in `unit_data` (when `unit_data` table exists) OR produces `> 0` entries; if `unit_id` is absent from `unit_data` AND emits `0` entries, raise `ValueError(f"Unit ID {unit_id} was not found in {db_path.name}.")` BEFORE creating an empty output file!
   - Stream through `write_translation_entries_jsonl(...)` while tracking `tables_matched` in deterministic order, and return `UnitJsonlExportReport`.

---

## 3. Standalone CLI & Launcher (`src/cli.py`, `priconne_asset_extractor.py`)

Follow the exact early-dispatch hygiene pattern of `_run_bundle_names` (`73a9214d`):
- **New argument group (`"Unit corpus export"`):**
  - `--export-unit-jsonl UNIT_ID` (`type=int`, metavar=`UNIT_ID`, help=`"Export all Master DB Japanese text linked to one Unit ID as UTF-8 JSONL"`)
  - `--db PATH` (`metavar="PATH"`, help=`"Optional Master DB SQLite path for --export-unit-jsonl (defaults to active Master DB)"`)
  - `--overwrite` (`action="store_true"`, help=`"Allow replacing an existing output file for --export-unit-jsonl"`)
  - Reuses existing `--output PATH` (required!) and `--json` (update `--json` help text cleanly).
- **Strict validation (exit `2` on `stderr`):**
  - Reject `--db` or `--overwrite` without `--export-unit-jsonl`.
  - Reject `--export-unit-jsonl` without `--output` (or blank `--output` / `--db`), non-positive `UNIT_ID <= 0`, repeated flags, or mixing with `--normalize-bundle-names`, `--revert-bundle-names`, `--atlas-*`, `--update-master-db`, `--list-bundles`, `--manifest`, `--gui`, `--cli`, `--app-version`, downloader switches, etc.
  - Dispatch BEFORE interactive prompt or config writes (zero network, zero `kyouka_config.json` writes, zero `tkinter`/`UnityPy`/`PIL`/`pystray` imports!). If `--db` is omitted, resolve active DB path read-only via `get_master_db_path(RuntimeSettings.load())` and read optional provenance (`truth_version`, `provider`) without mutating state.
- **JSON output contract (`--json`, single UTF-8 line on `stdout`):**
  ```json
  {
    "schema_version": 1,
    "application_version": "1.0.153",
    "command": "export_unit_jsonl",
    "status": "ok",
    "unit_id": 103601,
    "unit_name": "...",
    "db_path": "...",
    "truth_version": "10071920",
    "output_path": "...",
    "entry_count": 42,
    "tables_matched": ["unit_data", "unit_profile", "unit_comments", "room_unit_comments", "skill_data", "skill_action"],
    "warnings": [],
    "error": null
  }
  ```
- **Exit codes:** `0` (`ok`), `1` (`error`), `2` (usage error), `130` (`cancelled`).
- **Launcher (`priconne_asset_extractor.py`):**
  - Add `_has_unit_export_option(args)` covering `--export-unit-jsonl`, `--db`, `--overwrite` (supporting `--flag=value`) into `has_headless_op` and `_ensure_requests()` JSON error fallback.

---

## 4. UI Integration (`metadata_footer.py`, `metadata_tab.py`, `db_browser_tab.py`, `src/gui.py`)

1. **`src/ui/metadata_footer.py`:**
   - Append two labels to `METADATA_EXPORT_LABELS` (exact indices `5` and `6`, leaving `0`–`4` unchanged):
     - `5`: `"Export Unit Corpus (JSONL)..."`
     - `6`: `"Copy Master DB Handoff for Mimi (JSON)"`
   - Add matching descriptions to `METADATA_EXPORT_DESCRIPTIONS[5]` and `[6]`.
   - Update `_DB_DEPENDENT_MENU_INDICES = (0, 1, 2, 3, 5, 6)` so index `4` (`"Export Indexed Unity Text"`) remains active when DB is missing while `5` and `6` disable cleanly when DB is missing!
   - Add optional keyword params `on_export_unit_jsonl: Callable[[], None] | None = None` and `on_copy_mimi_handoff: Callable[[], None] | None = None` to `build_metadata_footer(...)` (defaulting to `lambda: None` if `None` for backward compatibility).
2. **`src/ui/metadata_tab.py`:**
   - Accept optional `on_export_unit_jsonl: Callable[[], None] | None = None` and `on_copy_mimi_handoff: Callable[[], None] | None = None` in `MetadataTab.__init__` and forward to `build_metadata_footer(...)`.
3. **`src/ui/db_browser_tab.py` & `src/gui.py`:**
   - Wire `DbBrowserTab(..., on_export_unit_jsonl=self._export_unit_jsonl_for_id)` so clicking `[Export Unit JSONL...]` on a loaded Character Map immediately opens a Save As `.jsonl` dialog (`initialfile=f"unit_{unit_id}_corpus.jsonl"`) without re-prompting for the Unit ID!
   - In `Metadata` `Export... ▾` → `"Export Unit Corpus (JSONL)..."`: prefill Unit ID from currently selected metadata row (if `unit_id` present) or active `Specific Unit (ID)` combo, or ask via `simpledialog.askstring("Export Unit Corpus (JSONL)", "Enter 6-digit Unit ID:", parent=self.root)`, then prompt Save As `.jsonl` (`asksaveasfilename` confirms overwrite natively → pass `overwrite=True`), and stream on `_run_in_background(..., show_log=False, pipeline_mode=False)`.
   - In `Metadata` `Export... ▾` → `"Copy Master DB Handoff for Mimi (JSON)"`: compute read-only DB path, active `truth_version`, `provider`, file `size_bytes`, and streaming `sha256` on a background worker (`show_log=False, pipeline_mode=False`), then copy clean JSON payload (including `cli_update_command: "python kyouka_asset_explorer.py --update-master-db --json"`) to clipboard on the Tk thread and show a brief status + log confirmation.

---

## 5. Marathon Checkpoint & Consolidated Post-Marathon Verification Notes

- **Smart Agent (Track 3 Coding Only):** Implement Sections 2–4 in `D:\Kyouka-marathon` (`feat/marathon-renamer-m01-m02`), run ONLY `py -3.12 -m py_compile` on all touched/new files across Track 3 (and a final quick `py_compile` sanity check across all Track 1–3 files), create local checkpoint commit `checkpoint(3/3): M-02 streaming per-Unit JSONL export and Mimi handoff` (do NOT push, do NOT write/run tests), and publish `D:\A\Kyouka-Asset-Explorer-Beta\Reports\2026-12-28-m-02-implementation-report.md` ending with `[HANDOFF: READY FOR CONSOLIDATED TESTING & CHORES]`.
- **Chores / Tester Agent (End-of-Marathon Consolidated Pass):**
  - Authors `tests/test_bundle_renamer_dialog.py`, `tests/test_db_browser.py`, `tests/test_db_browser_tab.py`, `tests/test_unit_jsonl_export.py`.
  - Updates existing guard/count tests:
    - `tests/test_preset_capabilities_and_ui.py`: update `len(footer.menu_item_labels) == 7`, `entryconfigure.call_count == 6`, `export_menu.index("end") == 6`, plus add `bundle_renamer_dialog.py` & `db_browser_tab.py` to `test_tooltip_modules_stay_light_and_localized`.
    - `tests/test_metadata_tab.py`: verify indices `0, 1, 2, 3, 5, 6` disabled and index `4` normal when DB is missing.
    - `tests/test_gui_settings_and_presets.py`: add `"Normalize Existing Bundle Names..."` to `options_menu` mock dict + busy assertion.
    - `tests/test_completion_popup_and_tray.py`: add `import src.ui.bundle_renamer_dialog` and `import src.ui.db_browser_tab`.
  - Runs all focused suites, native Windows Tk smoke (`980x680` @ `tk scaling 2.0`), CLI `--export-unit-jsonl` smoke, Ruff (`0` added), G-09 AST (`0`), zero-JP (`0`), `compileall`, full discovery (`KYOUKA_STORY_SAMPLE_DIR=__nonexistent__`), syncs version `1.0.153` + owning docs (`src/__init__.py`, `README.md`, `LEDGER.md`, `ROADMAP.md`, `docs/ledger/*`), pushes, opens PR, waits for Windows + Ubuntu + publish CI ALL GREEN, and squash-merges to `main`.
