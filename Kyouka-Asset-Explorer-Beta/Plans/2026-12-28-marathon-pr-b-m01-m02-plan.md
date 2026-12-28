# Kyouka Master Marathon Blueprint — `Wishlist PR B` + `M-01` (Master DB Browser & Character Map) + `M-02` (Unit JSONL Export & Mimi Bridge)

- **Date:** 2026-12-28
- **From:** Lead Web AI (`ImaterialC/Kyouka-Asset-Explorer-Beta`)
- **To:** Smart Agent (Marathon Coding Mode — **NO `/plan` Mode**, Implement All 3 Tracks Continuously, Checkpoint via `py_compile` + Local Git Commit per Track, Defer ALL Testing to Chores Agent at the End) → Chores / Tester Agent (Single Consolidated Test Authoring, Native Windows Tk Smoke, Static Hygiene, Version/Doc Sync, Push, PR & Autonomous Squash-Merge when All Green)
- **Live Verified Baseline:** `ImaterialC/Kyouka-Asset-Explorer-Beta` `origin/main` @ `73a9214d5a6a23e2a17b13499da42e41299ae4f9` (**`v1.0.152`**, PR `#207` merged, `0` open PRs)
- **Marathon Worktree & Branch:** `D:\Kyouka-marathon` on branch `feat/marathon-renamer-m01-m02` (branched from `origin/main` @ `73a9214d`; leave `D:\Kyouka-Asset-Explorer-Beta` untouched)
- **Reference Blueprints & Specs:**
  - Track 1 (`Wishlist PR B`) Locked Blueprint Rev 3.1: `Kyouka-Asset-Explorer-Beta/Plans/2026-12-28-bundle-renamer-pr-b-gui-plan.md` (`883ee511`)
  - Track 2 (`M-01`) Inspiration Reference: `ImaterialC/Muimi-DB-Explorer` (`README.md` @ `4728c8cb`, adapted clean-room to native Tkinter + stdlib `sqlite3` — **zero PySide6**!)
  - Track 3 (`M-02`) Roadmap Reference: Issue `#170` & `src/master_db_translation.py`, `src/translation_export.py`, `src/db_updater.py` (`v1.0.144`)
- **Explicitly Excluded From Marathon (Parked / Evaluation-Only):** `M-03` (owner field-test evaluation), `M-05` (awaiting original Union Burst GIF), `M-06` (`0004.cdb`), `M-07` (OCR), Issue `#96`.
- **Status:** **Locked Marathon Blueprint — Ready for Direct Continuous Coding (Zero `/plan` Round, Zero Mid-Marathon Test Runs)**

---

## 0. Marathon Execution Protocol (Critical Safety Rules)

1. **NO `/plan` Mode:** Start coding immediately in `D:\Kyouka-marathon` (`feat/marathon-renamer-m01-m02` from `origin/main` @ `73a9214d`). You are still free to critique, fix real live-source gaps, or simplify seams inline without creating a separate planning turn.
2. **Defer ALL Tests Until Marathon Coding Completes:** Do **NOT** author `tests/*`, do **NOT** run `unittest` / `pytest`, do **NOT** run Ruff sweeps, do **NOT** edit version/doc files (`src/__init__.py`, `README.md`, `LEDGER.md`, `docs/ledger/*`), and do **NOT** push/PR/merge.
3. **3 Clean Local Checkpoints (Anti-Corruption Guard):**
   - Finish **Track 1** → run `py -3.12 -m py_compile` on Track 1 files → make 1 clean local checkpoint commit (`checkpoint(1/3): Wishlist PR B BundleRenamerDialog`).
   - Finish **Track 2** → run `py -3.12 -m py_compile` on Track 2 files → make 1 clean local checkpoint commit (`checkpoint(2/3): M-01 read-only Master DB browser and Character Map`).
   - Finish **Track 3** → run `py -3.12 -m py_compile` on Track 3 files → make 1 clean local checkpoint commit (`checkpoint(3/3): M-02 streaming per-Unit JSONL export and Mimi handoff`).
   - *(Note: local commits stay strictly unpushed in `D:\Kyouka-marathon`; Chores Agent will author all tests, verify everything, squash/finalize, push, open PR, wait for Windows + Ubuntu CI ALL GREEN, and squash-merge!)*
4. **Universal Guardrails Across All 3 Tracks:**
   - **Strict read-only on game data & Master DB:** Never modify SQLite DBs, never write XUnity `JP=EN` translation patches, never repack `.unity3d`/`.cdb`/`.sig`, never mutate `kyouka_config.json` or `failed_tasks.json` from these tools.
   - **Strict G-09 isolation:** Every new module under `src/ui/` (`bundle_renamer_dialog.py`, `db_browser_tab.py`) must import **zero** of `src.gui`, `gui`, `src.config`, `config`, `src.dataminer`, `dataminer`, `src.bundle_renamer`, `bundle_renamer`, `src.db_browser`, `db_browser`, `PIL`, `pystray`, or `UnityPy` (including under `TYPE_CHECKING`).
   - **Strict Zero-JP:** Zero raw Japanese characters in all new/modified `.py` files (use `\uXXXX` escapes only if ever needed).
   - **High-DPI & A-17 hygiene:** All new views/dialogs fit `980x680` @ `tk scaling 2.0`, use `master=...` on every Tk variable, and detach all `StringVar` traces and `after` timers in idempotent `dispose()` + `<Destroy>`.

---

## 1. Track 1 — `Wishlist 2026-12-22` PR B: `Options` Menu `BundleRenamerDialog`

Follow **`D:\A\Kyouka-Asset-Explorer-Beta\Plans\2026-12-28-bundle-renamer-pr-b-gui-plan.md` (`883ee511`, Rev 3.1)** verbatim:
- **Files:** `[NEW] src/ui/bundle_renamer_dialog.py`, `[MODIFY] src/gui.py`.
- **Summary of locked requirements:**
  - Insert `"Normalize Existing Bundle Names..."` into `options_menu` at index `5` (after separator following `"Reload Aliases"`, preserving test-asserted indices `0`, `1`, `3`), add to `_busy_locked_options_entries` + `_options_menu_tooltip_text`, guard `_open_bundle_renamer_dialog()` when busy/closing, and lift existing dialog instead of duplicating.
  - Skip `self._bundle_renamer_dialog.win` in `_set_busy()` if `_set_busy()` walks child `tk.Toplevel`s; attach direct 90 ms `HoverTooltip`s locally inside the dialog (zero strong-ref leak into `app._explicit_widget_tooltips`).
  - Transient non-grabbing `Toplevel` with screen-clamped geometry (`920x580`), 3-row Controls Card, Summary/Diagnostics/Filter strip, bounded 5-column `Treeview` (200-row batched rendering, 100 ms debounced filter), and pinned 4-button Action Bar (`Cancel`, `Apply Renames`, `Revert Batch`, `Close`).
  - Pure string Preview-before-Apply invalidation (no disk `stat()`/`resolve()` on keystrokes), confirmation `askyesno` with actionable/skipped counts & `batch_id`, worker-thread `_resolve_bundle_inventory_root`, lazy `.bundle_renamer` imports, `_BundleRenameOutcome` handling both raised `BundleRenameCancelled` and returned `report.outcome == "cancelled"` plus `report.error`/`report.warnings`, and complete idempotent `dispose()`.

---

## 2. Track 2 — `M-01`: Read-Only Master DB Browser & Character Map (Native Tkinter)

Maximize Kyouka's 380-table `master_cdb_derived.db` (and any read-only `master.db`) by adapting the highest-value exploration workflows from `Muimi-DB-Explorer` cleanly into native Tkinter — **zero PySide6**, **zero 12th top-level tab** (hosted inside the existing **`Metadata`** tab via `Section.TNotebook`, mirroring `Converter`'s proven `Offline Files` + `Atlas` sub-tab pattern from `v1.0.150`!).

### Files Strictly In Scope (Track 2)
1. **`[NEW]` `src/db_browser.py`** — pure stdlib + `sqlite3` read-only query, schema, cross-table reference, safe SQL console, Character Map, and formula-hardened CSV export backend (zero `tkinter`, `UnityPy`, `PIL`, `pystray`, `requests`).
2. **`[NEW]` `src/ui/db_browser_tab.py`** — decoupled G-09 Tkinter `DbBrowserTab` view (table sidebar + `Ctrl+K` Quick Find popup + inner `Table` / `SQL Console` / `Character Map` workspace + row details + disposal).
3. **`[MODIFY]` `src/gui.py`** — wrap existing `MetadataTab` (`Search`, default) and new `DbBrowserTab` (`DB Browser`) inside `self._metadata_notebook` (`Section.TNotebook`) in `_build_tab_metadata()`, wire lazy background DB queries + DB availability gating + `Ctrl+K` binding when `DB Browser` is active + `dispose()` on close.

### 2.1 Backend Specification (`src/db_browser.py`)
1. **Triple Read-Only SQLite Connection (`_open_readonly_db(db_path, *, cancel_event=None, max_ticks=2_000_000)`):**
   - Reject empty path, missing file, symlinks/junctions; open via `build_sqlite_file_uri(db_path, mode="ro")`.
   - Set `conn.text_factory = lambda b: b.decode("utf-8", errors="replace")` (tolerant decoding).
   - Execute `PRAGMA query_only = ON` and install `set_progress_handler` checking both `cancel_event.is_set()` (raises `DbBrowserCancelled(RuntimeError)`) and `max_ticks` budget (`2_000_000`, raises `TimeoutError("Query exceeded read-only execution budget.")`).
   - For the SQL Console, ALSO install `conn.set_authorizer(_readonly_authorizer)` permitting **only** `SQLITE_SELECT`, `SQLITE_READ`, `SQLITE_FUNCTION`, `SQLITE_RECURSIVE`, and read-only `SQLITE_PRAGMA` (`table_info`, `table_xinfo`, `table_list`, `index_list`, `index_info`, `foreign_key_list`) — denying all writes, `ATTACH`, `DETACH`, `VACUUM`, `CREATE`, `DROP`, `ALTER`, `INSERT`, `UPDATE`, `DELETE`, `REPLACE` with `SQLITE_DENY`!
2. **Frozen Data Models & Constants:**
   - `PAGE_SIZE_CHOICES = (50, 100, 250, 500, 1000)`
   - `MAX_SQL_CONSOLE_ROWS = 5_000`
   - `MAX_CSV_EXPORT_ROWS = 100_000`
   - `TableSummary(name: str, row_count: int, column_count: int)`
   - `DbOverview(db_path: Path, size_bytes: int, table_count: int, total_rows: int, empty_tables: int, tables: tuple[TableSummary, ...])`
   - `TableColumnSchema(cid: int, name: str, col_type: str, notnull: bool, default_value: str | None, pk: int)`
   - `TableSchemaInfo(table_name: str, columns: tuple[TableColumnSchema, ...], indexes: tuple[str, ...], create_sql: str)`
   - `TablePageResult(table_name: str, columns: tuple[str, ...], visible_columns: tuple[str, ...], rows: tuple[tuple[str, ...], ...], page: int, page_size: int, total_rows: int, page_count: int, hidden_empty_columns: int)`
   - `ValueReferenceHit(table_name: str, column_name: str, match_count: int)`
   - `GlobalSearchHit(table_name: str, match_count: int)`
   - `SqlQueryResult(columns: tuple[str, ...], rows: tuple[tuple[str, ...], ...], row_count: int, truncated: bool, elapsed_ms: float)`
   - `CharacterMapSection(title: str, source_table: str, columns: tuple[str, ...], rows: tuple[tuple[str, ...], ...])`
   - `CharacterMapResult(unit_id: int, unit_name: str, unit_name_jp: str, sections: tuple[CharacterMapSection, ...], related_tables: tuple[ValueReferenceHit, ...], warnings: tuple[str, ...])`
3. **Core Functions:**
   - `inspect_database_overview(db_path, *, cancel_event=None) -> DbOverview`
   - `get_table_schema(db_path, table_name, *, cancel_event=None) -> TableSchemaInfo` (validates `table_name` against `sqlite_master` allowlist!)
   - `query_table_page(db_path, table_name, *, page=0, page_size=100, search="", column_filters=None, sort_column=None, sort_desc=False, hide_empty_cols=False, cancel_event=None) -> TablePageResult`:
     - Parses simple column filter expressions safely into parameterized SQL (`=val`, `!=val`, `>=num`, `<=num`, `>num`, `<num`, `null`, `!null`, or escaped `LIKE` substring) — **never** interpolates user values into SQL!
   - `find_value_references(db_path, column_name, value, *, exclude_table=None, max_tables=64, cancel_event=None) -> tuple[ValueReferenceHit, ...]`
   - `global_search_tables(db_path, query, *, max_tables=64, cancel_event=None) -> tuple[GlobalSearchHit, ...]`
   - `execute_readonly_sql(db_path, sql, *, max_rows=MAX_SQL_CONSOLE_ROWS, cancel_event=None) -> SqlQueryResult` (single statement only; rejects empty or multi-statement scripts cleanly).
   - `build_character_map(db_path, query, *, alias_catalog=None, cancel_event=None) -> CharacterMapResult`:
     - Resolves unit ID (numeric 6-digit ID, exact/substring match on `unit_data.unit_name`, or `AliasCatalog` Romaji/EN alias when supplied).
     - Aggregates read-only sections present in the active DB: `Basic Info` (`unit_data`), `Profile` (`unit_profile`), `Skills` (decoded via existing `MetadataCatalog._search_unit_skills` / `unit_skill_data` + `skill_data` + `skill_action` if present), `Stories` (`story_detail` / `chara_story_status`), `Comments` (`unit_comments`), `Room Comments` (`room_unit_comments`), `Unique Equipment` (`unique_equipment_data` / `unit_unique_equip`), plus `related_tables` (`find_value_references(db_path, "unit_id", unit_id)`). Missing optional tables skip gracefully with zero crash.
   - `export_rows_to_csv(destination, columns, rows, *, overwrite=False) -> int`:
     - Atomic `staged_path` write (UTF-8 with BOM `utf-8-sig`), applies `spreadsheet_safe_cell()` from `src/translation_export.py` to every cell, rejects symlinks and game directories, enforces no-clobber when `overwrite=False`.

### 2.2 View Specification (`src/ui/db_browser_tab.py`)
- Strict G-09 (`palette`, `tooltips`, stdlib, `tkinter`/`ttk` only).
- **Layout (`980x680` @ `tk scaling 2.0` safe):**
  - Top compact toolbar: DB overview summary label (`"380 tables · 1,245,000 rows"` or `"No Master DB installed"`), `[Refresh DB]`, `[Quick Find (Ctrl+K)]`, Global Search entry + `[Search All Tables]`.
  - Main `tk.PanedWindow(orient="horizontal")`:
    - **Left pane (Sidebar, `minsize=180`):** `Filter tables:` entry + `ttk.Treeview` (`Table`, `Rows`) — selecting a table invokes `on_open_table(DbTableQueryRequest(...))`.
    - **Right pane (Inner `Section.TNotebook` with 3 sub-tabs):**
      1. **`Table`:** Filter bar (`Search:`, `Col filter (col=val):`, `Page Size` combobox, `Hide empty/0 cols` check, `Prev`/`Next` page buttons, `[Schema]`, `[Follow Value]`, `[Export CSV]`), bounded `ttk.Treeview` with vertical + horizontal scrollbars, and compact read-only Row Detail `tk.Text` (`height=4`) showing full cell values of the selected row on click.
      2. **`SQL Console`:** Bounded read-only `tk.Text` editor (`height=5`, `Ctrl+Enter` runs query), `[Run Query (Ctrl+Enter)]`, History combobox (last 20 queries in memory), `[Export CSV]`, status label (`"120 rows · 4.2 ms"`), and result `ttk.Treeview`.
      3. **`Character Map`:** `Unit ID / Name:` entry + `[Load]` + `[‹ Prev]` `[Next ›]` unit step buttons + `[Export Unit JSONL...]` (wired cleanly to Track 3 M-02!) + scrollable read-only `tk.Text` / section `Treeview` + clickable `Related Tables` list (double-clicking a related table jumps directly to the `Table` sub-tab filtered by `unit_id=<id>`!).
  - **`Quick Find (Ctrl+K)`:** Lightweight local transient `Toplevel` filtering cached table names in memory (zero DB I/O!) — Enter jumps to the selected table, Escape closes cleanly.
  - **Disposal & Gating:** `set_db_available(available: bool)` disables query actions when Master DB is absent; `dispose()` + `<Destroy>` idempotently cancels pending `after` timers, closes Quick Find if open, and removes all `_trace_bindings`.

### 2.3 Wiring in `src/gui.py` (`_build_tab_metadata`)
- Keep `Metadata` in its exact existing main-notebook slot!
- Wrap existing `self._metadata_tab_ui` (`"Search"`, default selected!) and new `self._db_browser_tab_ui` (`"DB Browser"`) inside `self._metadata_notebook = ttk.Notebook(metadata_host, style="Section.TNotebook")`.
- Lazy initial load: do **not** scan 380 tables at app startup! Load `inspect_database_overview()` lazily the first time the user switches to the `DB Browser` sub-tab (or clicks `Refresh DB`), using `_run_in_background(..., show_log=False, pipeline_mode=False)` + `RunCancellation`.
- Refresh `self._db_browser_tab_ui.set_db_available(...)` inside `_refresh_master_db_status()`, and dispose it in `_on_close()`.
- Bind `<Control-k>` / `<Control-K>` on `self.root` to open Quick Find ONLY when `Metadata` → `DB Browser` is the currently active tab and not busy.

---

## 3. Track 3 — `M-02`: Streaming Per-`Unit ID` JSONL Corpus Export & Optional Mimi Handoff Bridge

`v1.0.144` (`--update-master-db --json`) already delivered headless Master DB updates for `Leave-it-to-Mimi`. Track 3 closes the remaining `M-02` deliverables cleanly while keeping Mimi 100% standalone:

### Files Strictly In Scope (Track 3)
1. **`[MODIFY]` `src/translation_export.py`** — add `write_translation_entries_jsonl(entries, destination, *, overwrite=False) -> int` (streaming UTF-8 JSONL via `staged_path`, no-clobber when `overwrite=False`, rejecting symlinks/game dirs).
2. **`[MODIFY]` `src/master_db_translation.py`** — add `iter_unit_translation_entries(db: MDB, unit_id: int, *, db_truth_version: str = "", db_source: str = "") -> Iterator[dict[str, Any]]` streaming all JP text entries for one exact `unit_id` across `unit_data`, `unit_profile`, `unit_comments`, `room_unit_comments`, `unit_skill_data`→`skill_data`→`skill_action`, `story_detail`/`chara_story_status`, and `unique_equipment_data` (no 250-row cap!) with full provenance (`schema_version: 1`, `entry_id`, `unit_id`, `source_table`, `record_key`, `field_path`, `source_text`, `translation: ""`, `context`, `db_truth_version`, `db_source`).
3. **`[MODIFY]` `src/cli.py` & `priconne_asset_extractor.py`** — add headless `--export-unit-jsonl UNIT_ID --output PATH [--db PATH] [--overwrite] [--json]`:
   - Dispatched cleanly without GUI/UnityPy/PIL imports, read-only on Master DB (defaults to active `get_master_db_path(settings)` if `--db` omitted; zero network, zero config writes).
   - `--json` emits one Schema-v1 UTF-8 JSON line on `stdout`: `{"schema_version": 1, "application_version": ..., "command": "export_unit_jsonl", "status": "ok"|"error", "unit_id": int, "db_path": str, "truth_version": str|null, "output_path": str, "entry_count": int, "tables_matched": [...], "error": str|null}`.
   - Exit codes: `0` (`ok`), `1` (`error`), `2` (usage error).
   - Add `--export-unit-jsonl` to `priconne_asset_extractor.py` `has_headless_op` and missing-`requests` JSON error fallback.
4. **`[MODIFY]` `src/ui/metadata_tab.py` & `src/gui.py`** — add 2 lightweight read-only entries to Metadata's `Export... ▾` menu (preserving existing indices `0`–`4`! Append at indices `5` and `6` so DB-missing gating on indices `0`–`3` and `test_metadata_tab.py` remain compatible, gating new DB-backed indices `5`–`6` when DB is absent!):
   - `"Export Unit Corpus (JSONL)..."` (prompts/uses selected Unit ID or active Character Map unit, streams JSONL via background worker with provenance).
   - `"Copy Master DB Handoff for Mimi (JSON)"` (copies clean read-only JSON `{db_path, truth_version, provider, sha256, cli_update_command}` to clipboard and logs confirmation — zero coupling to Mimi's repo/paths!).

---

## 4. Handoff & Final Deferred Verification (Chores / Tester Agent After All 3 Tracks Complete)

1. **Smart Agent Marathon Handoff:**
   - After completing all 3 tracks and all 3 local `py_compile` + checkpoint commits in `D:\Kyouka-marathon`, publish ONE consolidated implementation handoff report to `D:\A\Kyouka-Asset-Explorer-Beta\Reports\2026-12-28-marathon-implementation-report.md` (on `main` of `D:\A`) ending with `[HANDOFF: READY FOR TESTING & CHORES]`.
   - Include: all 3 local checkpoint commit SHAs, complete file list, exact public API / widget / CLI contracts for Tracks 1–3, any live-source gaps/critiques resolved inline, and a Remaining Verification checklist for Chores Agent.
2. **Chores / Tester Agent (Single Consolidated Pass — FULL GREEN AUTONOMY):**
   - Authors focused zero-network, zero-JP test suites (`tests/test_bundle_renamer_dialog.py`, `tests/test_db_browser.py`, `tests/test_db_browser_tab.py`, `tests/test_unit_jsonl_export.py`), updates existing guard/lookup tests (`test_metadata_tab.py` if needed for `Section.TNotebook`, `test_gui_settings_and_presets.py` for `options_menu`, `test_completion_popup_and_tray.py` & `test_preset_capabilities_and_ui.py` for new `src/ui/` modules).
   - Runs all focused suites, real native Windows Tk full-shell smoke (`980x680` @ `tk scaling 2.0` covering `BundleRenamerDialog`, `Metadata -> Search / DB Browser`, `Ctrl+K` Quick Find, `Character Map`, and `SQL Console`), CLI `--export-unit-jsonl` smoke, Ruff (`0` added findings), G-09 AST (`0` violations), zero-JP (`0`), `compileall`, full discovery (`KYOUKA_STORY_SAMPLE_DIR=__nonexistent__`), syncs version `1.0.153` + owning docs (`src/__init__.py`, `README.md`, `LEDGER.md`, `ROADMAP.md`, `docs/ledger/*`), then **autonomously pushes, opens PR, waits for Windows + Ubuntu + publish CI ALL GREEN, and squash-merges to `main`** (fallback to Lead only if local `gh` is unauthenticated).
