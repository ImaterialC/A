# Kyouka Implementation Plan (Source-Verified Blueprint) — `M-01`: Read-Only Master DB Browser & Character Map (Native Tkinter)

- **Date:** 2026-12-28
- **From:** Lead Web AI (`ImaterialC/Kyouka-Asset-Explorer-Beta`)
- **To:** Smart Agent (Marathon Track 2/3 — Direct Coding, **NO `/plan` Mode**, Defer ALL Tests to End of Marathon) → Chores / Tester Agent (Consolidated Post-Marathon Verification & Release)
- **Marathon Sequence:** **Track 2 of 3** (runs on `D:\Kyouka-marathon` branch `feat/marathon-renamer-m01-m02` directly on top of Track 1 `Wishlist PR B` local checkpoint commit; Track 3 `M-02` follows next before any test authoring/execution)
- **Live Verified Baseline & References:**
  - Repo baseline: `ImaterialC/Kyouka-Asset-Explorer-Beta` `origin/main` @ `73a9214d` (`v1.0.152`) + Track 1 local checkpoint (`Wishlist PR B`)
  - Inspiration reference: `ImaterialC/Muimi-DB-Explorer` (`README.md` @ `4728c8cb`, adapted clean-room to native Tkinter + stdlib `sqlite3` — **zero PySide6**, **zero XUnity JP=EN writer**)
  - Audited Kyouka seams: `src/path_safety.py` (`build_sqlite_file_uri`, `f65994b7`), `src/translation_export.py` (`spreadsheet_safe_cell`, `08a668a9`), `src/bundle_renamer.py` (`is_redirect`, `checked_root`, `rename_no_clobber`, `73a9214d`), `src/metadata_catalog.py` (`fdb3dc22`), `src/ui/metadata_tab.py` (`71084b0f`), `src/ui/atlas_tab.py` & `src/gui.py` (`Section.TNotebook` sub-tab pattern, `f423619f`), `src/ui/log_tab.py` (90 ms `HoverTooltip`, `9c82cffc`)
- **Status:** **Locked Mature Blueprint — Ready for Direct Marathon Track 2 Coding (after Track 1 completes)**

---

## 1. Objective & Hard Boundaries

Maximize Kyouka's 380-table derived `master_cdb_derived.db` (and fallback `master.db`) by adding a fast, safe, strictly **read-only** Master DB Browser & Character Map inside the existing **`Metadata`** tab via `Section.TNotebook` (`Search` default + `DB Browser`), preserving Kyouka's 11-tab top-level shell.

### Files Strictly In Scope (Track 2 Coding Pass — 3 Files Only)
1. **`[NEW]` `src/db_browser.py`** — pure stdlib + `sqlite3` read-only query, schema, cross-table value reference, safe SQL console, Character Map aggregator, and formula-hardened CSV export module.
2. **`[NEW]` `src/ui/db_browser_tab.py`** — decoupled G-09 Tkinter `DbBrowserTab` controller (table sidebar, `Ctrl+K` Quick Find popup, inner `Table` / `SQL Console` / `Character Map` workspace, row details, and complete A-17 disposal).
3. **`[MODIFY]` `src/gui.py`** — nest existing `MetadataTab` (`"Search"`, default) and new `DbBrowserTab` (`"DB Browser"`) inside `self._metadata_notebook` (`Section.TNotebook`) in `_build_tab_metadata()`, wire lazy background DB queries via `_run_in_background(..., show_log=False, pipeline_mode=False)`, preserve `self.metadata_tab = metadata_host` for `self.notebook.select(self.metadata_tab)`, hook `_refresh_master_db_status()`, `<Control-k>`, `_handle_ui_event("done", ...)`, and `_on_close()`.

### Files Strictly Out of Scope (Track 2)
- `src/bundle_renamer.py`, `src/local_bundle_reuse.py`, `src/ui/bundle_renamer_dialog.py`, `src/ui/metadata_tab.py`, `src/ui/metadata_footer.py`, `src/dataminer*.py`, `src/cli.py`, `priconne_asset_extractor.py`, `src/translation_export.py`, `src/master_db_translation.py`, `src/mdb.py`, `src/cdb_*`.
- `tests/*` and version/doc files (`src/__init__.py`, `README.md`, `LEDGER.md`, `ROADMAP.md`, `docs/ledger/*`) — deferred to **Chores / Tester Agent** at the end of the marathon.

### Non-Negotiable Guardrails
- **Triple read-only SQLite isolation:** Every SQLite open MUST use `build_sqlite_file_uri(db_path, mode="ro")` (required by `tests/test_sqlite_uri.py` AST guard!), `PRAGMA query_only = ON`, `set_progress_handler` (cancel + tick ceiling), and on the SQL Console `set_authorizer` read-only allowlist. Never write to any `.db`/`.sqlite` file.
- **Zero PySide6 / zero heavy deps:** `src/db_browser.py` imports zero of `tkinter`, `UnityPy`, `PIL`, `pystray`, `requests`, or `PySide6`.
- **Strict G-09 isolation:** `src/ui/db_browser_tab.py` imports zero of `src.gui`, `gui`, `src.config`, `config`, `src.dataminer`, `dataminer`, `src.db_browser`, `db_browser`, `src.mdb`, `mdb`, `src.metadata_catalog`, `PIL`, `pystray`, or `UnityPy` (including under `TYPE_CHECKING`). Allowed internal imports: `.palette` and `.tooltips` only.
- **Zero raw Japanese characters** in all new/modified `.py` files.
- **Zero XUnity `JP=EN` translation patch writer** (out of Kyouka scope; Track 3 handles streaming JSONL corpus export instead).
- **Zero 12th top-level notebook tab** (keep exact 11 main tabs; `Metadata` hosts `Search` + `DB Browser`).

---

## 2. Detailed Backend Specification (`src/db_browser.py`)

### 2.1 Constants, Exceptions & Frozen Data Models
```python
PAGE_SIZE_CHOICES: tuple[int, ...] = (50, 100, 250, 500, 1000)
DEFAULT_PAGE_SIZE = 100
MAX_SQL_CONSOLE_ROWS = 5_000
MAX_SQL_HISTORY = 20
MAX_CSV_EXPORT_ROWS = 100_000
DEFAULT_PROGRESS_TICK_LIMIT = 2_000_000
MAX_CELL_PREVIEW_CHARS = 500
```
- `class DbBrowserCancelled(RuntimeError): ...`
- `class DbBrowserQueryError(ValueError): ...`
- Frozen dataclasses:
  - `TableSummary(name: str, row_count: int, column_count: int)`
  - `DbOverview(db_path: Path, size_bytes: int, table_count: int, total_rows: int, empty_tables: int, tables: tuple[TableSummary, ...])`
  - `TableColumnSchema(cid: int, name: str, col_type: str, notnull: bool, default_value: str | None, pk: int)`
  - `TableSchemaInfo(table_name: str, columns: tuple[TableColumnSchema, ...], indexes: tuple[str, ...], create_sql: str)`
  - `TablePageResult(table_name: str, columns: tuple[str, ...], visible_columns: tuple[str, ...], rows: tuple[tuple[str, ...], ...], page: int, page_size: int, total_rows: int, page_count: int, hidden_empty_columns: int)`
  - `ValueReferenceHit(table_name: str, column_name: str, match_count: int)`
  - `GlobalSearchHit(table_name: str, match_count: int)`
  - `SqlQueryResult(columns: tuple[str, ...], rows: tuple[tuple[str, ...], ...], row_count: int, truncated: bool, elapsed_ms: float)`
  - `CharacterMapSection(title: str, source_table: str, columns: tuple[str, ...], rows: tuple[tuple[str, ...], ...])`
  - `CharacterMapResult(unit_id: int, unit_name: str, unit_name_jp: str, sections: tuple[CharacterMapSection, ...], related_tables: tuple[ValueReferenceHit, ...], warnings: tuple[str, ...], prev_unit_id: int | None = None, next_unit_id: int | None = None)`

### 2.2 Read-Only Connection, Authorizer & SQL Safety
1. **`_open_readonly_db(db_path: Path | str, *, cancel_event: Event | None = None, max_ticks: int = DEFAULT_PROGRESS_TICK_LIMIT, strict_authorizer: bool = False) -> ContextManager[sqlite3.Connection]`:**
   - Reject empty path, missing file, non-regular file, symlinks/reparse points (`is_redirect` on path and parents).
   - Open strictly via `uri = build_sqlite_file_uri(path, mode="ro")` + `sqlite3.connect(uri, uri=True, timeout=2.0)` (satisfies `tests/test_sqlite_uri.py` AST check!).
   - Set tolerant UTF-8 decoding: `conn.text_factory = lambda b: b.decode("utf-8", errors="replace")`.
   - Execute `PRAGMA query_only = ON`.
   - Install `conn.set_progress_handler(_progress, 1_000)`:
     - If `cancel_event is not None and cancel_event.is_set()`: record `cancelled = True` and return `1`.
     - Increment `ticks`; if `ticks > max_ticks`: record `timed_out = True` and return `1`.
     - Wrap `sqlite3.OperationalError` on query exit: raise `DbBrowserCancelled` if `cancelled`, `TimeoutError("Query exceeded read-only execution budget.")` if `timed_out`.
   - When `strict_authorizer=True` (SQL Console), install `conn.set_authorizer(_readonly_authorizer)` permitting **only**:
     - `sqlite3.SQLITE_SELECT`, `sqlite3.SQLITE_READ`, `sqlite3.SQLITE_FUNCTION`, `sqlite3.SQLITE_RECURSIVE`
     - `sqlite3.SQLITE_PRAGMA` **only** when `arg1` (casefolded) is in `{"table_info", "table_xinfo", "table_list", "index_list", "index_info", "foreign_key_list"}`
     - All other actions (`INSERT`, `UPDATE`, `DELETE`, `CREATE_*`, `DROP_*`, `ALTER_*`, `ATTACH`, `DETACH`, `REINDEX`, `ANALYZE`, `SAVEPOINT`, `TRANSACTION`, unknown `PRAGMA`) return `sqlite3.SQLITE_DENY`!
   - Always clear `set_authorizer(None)`, `set_progress_handler(None, 0)`, and `close()` in `finally:`.
2. **Identifier allowlist & quoting:**
   - `_quote_ident(name)` doubles embedded `"` inside `"..."`.
   - Every table/column name passed to `get_table_schema`, `query_table_page`, `find_value_references`, etc. MUST be verified against live `sqlite_master` (`type = 'table' AND name NOT LIKE 'sqlite_%'`) and `PRAGMA table_info(...)` before interpolation! Never accept arbitrary unverified identifiers.
3. **Parameterized column filter parser (`parse_column_filter_clause(column: str, expr: str)`):**
   - Supports: `null` (`IS NULL`), `!null` (`IS NOT NULL`), `>=N`, `<=N`, `!=val`, `>N`, `<N`, `=val`, or plain substring (`CAST(col AS TEXT) LIKE ? ESCAPE '!'`).
   - Numeric operators (`>`, `>=`, `<`, `<=`) parse `int`/`float` strictly and bind as SQL parameters; non-numeric values fall back cleanly to `DbBrowserQueryError` or string comparison. Every value is bound via `?` parameters — zero SQL string interpolation!
   - Also supports a compact user-entered filter bar string (`col1=100101; col2>50` or `col=val`) parsed into `dict[str, str]` with unknown column names rejected via `DbBrowserQueryError`.

### 2.3 Public Query & Export Functions
1. **`inspect_database_overview(db_path, *, cancel_event=None) -> DbOverview`:**
   - Lists ordinary user tables from `sqlite_master` (`type = 'table' AND name NOT LIKE 'sqlite_%'`, sorted by name), collects `column_count` (`PRAGMA table_info`) and exact `row_count` (`SELECT COUNT(*)`) checking `cancel_event` per table, computes `size_bytes`, `total_rows`, and `empty_tables`.
2. **`get_table_schema(db_path, table_name, *, cancel_event=None) -> TableSchemaInfo`:**
   - Validates `table_name`, reads `PRAGMA table_info`, `PRAGMA index_list`, and `sqlite_master.sql`.
3. **`query_table_page(db_path, table_name, *, page=0, page_size=DEFAULT_PAGE_SIZE, search="", column_filters=None, sort_column=None, sort_desc=False, hide_empty_cols=False, cancel_event=None) -> TablePageResult`:**
   - Validates `table_name`, clamps `page_size` to `1..1000`, validates `sort_column` and `column_filters` keys against schema columns.
   - Global table `search`: matches `CAST(col AS TEXT) LIKE ? ESCAPE '!'` across all non-BLOB columns (plus exact numeric match if `search.isdigit()`).
   - Computes `total_rows` (`SELECT COUNT(*)`), clamps `page` to `0..max(0, page_count - 1)`, fetches `LIMIT ? OFFSET ?`.
   - Formats cells deterministically (`None -> ""`, `bytes -> f"<BLOB {len(v)} B>"`, scalars -> `str(v)`).
   - If `hide_empty_cols=True`: omits columns where every fetched row on the current page has `""` or `"0"` (always keeping at least 1 column if all would hide), recording `hidden_empty_columns`.
4. **`find_value_references(db_path, column_name, value, *, exclude_table=None, max_tables=64, cancel_event=None) -> tuple[ValueReferenceHit, ...]`:**
   - Scans ordinary user tables that contain a column matching `column_name` (case-insensitive), counts rows where `col = ?` (binding `int(value)` when integer-like and `str(value)` otherwise, or `CAST(col AS TEXT) = ?` safely), excludes `exclude_table`, and returns matches sorted by `(-match_count, table_name)` up to `max_tables`.
5. **`global_search_tables(db_path, query, *, max_tables=64, cancel_event=None) -> tuple[GlobalSearchHit, ...]`:**
   - Rejects blank `query`. Scans every non-empty ordinary table across non-BLOB columns for parameterized substring match (`LIKE ? ESCAPE '!'`) + exact integer match on `*_id`/`id` columns if `query.isdigit()`, returning `GlobalSearchHit(table_name, match_count)` sorted by `(-match_count, table_name)`.
6. **`execute_readonly_sql(db_path, sql, *, max_rows=MAX_SQL_CONSOLE_ROWS, cancel_event=None) -> SqlQueryResult`:**
   - Strips leading/trailing whitespace and a single trailing `;`. Rejects empty input or multi-statement scripts (any `;` outside single/double quotes or `--`/`/* */` comments raises `DbBrowserQueryError("Only a single read-only SQL statement is allowed.")`).
   - Runs under `strict_authorizer=True` and fetches `max_rows + 1` rows to set `truncated = len(fetched) > max_rows` accurately, recording `elapsed_ms`.
7. **`build_character_map(db_path, query, *, alias_catalog=None, cancel_event=None) -> CharacterMapResult`:**
   - Requires `unit_data` table (raises `DbBrowserQueryError` cleanly if absent).
   - Resolves `query` to one `unit_id`:
     1. Exact integer match on `unit_data.unit_id` (if `query.isdigit()`).
     2. Case-insensitive exact/substring match on `unit_data.unit_name` (or `kana` if present).
     3. Optional `alias_catalog.resolve(query)` Romaji/EN alias expansion when `alias_catalog` is passed!
     - If no unit matches, raises `DbBrowserQueryError(f"No unit matched {query!r}.")`.
   - Also queries ordered playable `unit_id` list from `unit_data` (e.g., `unit_id` sorted ascending) to populate `prev_unit_id` and `next_unit_id` for `‹ Prev` / `Next ›` stepping!
   - Builds sections **strictly from tables present in the active DB** (skipping missing optional tables cleanly and noting only unexpected errors in `warnings`):
     - `Basic Info` (`unit_data`, key/value pairs)
     - `Profile` (`unit_profile`, key/value pairs)
     - `Skills` (`unit_skill_data` → `skill_data` → `skill_action` joined for UB / Main Skill 1–2 / EX Skill and `+` evolutions, showing slot, skill ID, name, description, and action details)
     - `Stories` (`story_detail` where `requirement_id = unit_id`, plus `chara_story_status` bonuses if table exists)
     - `Comments` (`unit_comments` where `unit_id = ?`)
     - `Room Comments` (`room_unit_comments` where `unit_id = ?`)
     - `Unique Equipment` (`unit_unique_equip` / `unique_equipment_data` joined when present)
   - Populates `related_tables = find_value_references(db_path, "unit_id", str(unit_id), exclude_table="unit_data", cancel_event=cancel_event)`.
8. **`export_rows_to_csv(destination: Path | str, columns: Sequence[str], rows: Sequence[Sequence[Any]], *, overwrite: bool = False) -> int`:**
   - Validates `destination` (non-empty, not a symlink/junction, not inside a game directory via `checked_root(dest.parent)`).
   - Writes UTF-8 with BOM (`utf-8-sig`, `lineterminator="\n"`) via `staged_path(dest)`, applying `spreadsheet_safe_cell()` to every header and cell value, capping at `MAX_CSV_EXPORT_ROWS`, `fsync`, then promoting via `os.replace` (`overwrite=True`) or `rename_no_clobber` (`overwrite=False`).

---

## 3. Detailed View Specification (`src/ui/db_browser_tab.py`)

### 3.1 Constants & Frozen Request Snapshots
```python
DB_PAGE_SIZE_CHOICES: tuple[int, ...] = (50, 100, 250, 500, 1000)

@dataclass(frozen=True)
class DbTableQueryRequest:
    table_name: str
    page: int = 0
    page_size: int = 100
    search: str = ""
    column_filter_text: str = ""
    sort_column: str | None = None
    sort_desc: bool = False
    hide_empty_cols: bool = False

@dataclass(frozen=True)
class DbSqlRequest:
    sql: str

@dataclass(frozen=True)
class DbCharacterMapRequest:
    query: str
```

### 3.2 Layout (`980x680` @ `tk scaling 2.0` Safe) & Widget Contracts
- **Strict G-09:** Imports only stdlib, `tkinter`/`ttk`, `filedialog`/`messagebox`, `.palette`, and `.tooltips`.
- **Top Toolbar (Row 0, compact single row with wrap-safe summary):**
  - `db_summary_label` (`db_summary_var`, default `"Master DB not loaded yet. Click Refresh DB to inspect tables."`, `width=1`, expanding)
  - `btn_refresh_db` (`"Refresh DB"`), `btn_quick_find` (`"Quick Find (Ctrl+K)"`), `global_search_entry` (`width=18`, `<Return>` triggers search), `btn_global_search` (`"Search All"`).
- **Main Horizontal `ttk.Panedwindow(orient="horizontal")` (Row 1, `weight=1`):**
  - **Left Pane — Table Sidebar (`minsize=185`):**
    - `table_filter_entry` (`table_filter_var`, 100 ms debounced pure-memory filter over cached `tables`)
    - `table_tree` (`ttk.Treeview`, columns `("table", "rows")`, vertical scrollbar) — selecting a table dispatches `on_query_table(DbTableQueryRequest(table_name=..., page=0, page_size=...))`.
  - **Right Pane — Inner `ttk.Notebook(style="Section.TNotebook")` with 3 Sub-Tabs:**
    1. **`Table` sub-tab:**
       - Compact 2-row filter/paging strip:
         - Row 0: `Search:` `row_search_entry` + `Col filter:` `col_filter_entry` (tooltip: `"Examples: unit_id=103601; rarity>=3; comment!=null"`) + `btn_apply_table_filter` (`"Filter"`) + `hide_empty_check` (`"Hide empty/0"`)
         - Row 1: `Rows:` `page_size_combo` (`DB_PAGE_SIZE_CHOICES`) | `btn_prev_page` (`"Prev"`), `page_info_label`, `btn_next_page` (`"Next"`) | `btn_schema` (`"Schema"`), `btn_follow_value` (`"Follow Value"`), `btn_export_table_csv` (`"Export CSV"`)
       - `data_tree` (`ttk.Treeview`, dynamic columns, vertical + horizontal scrollbars; clicking column heading toggles sort ASC/DESC and re-queries page 0; generation-guarded 200-row batched insertion).
       - Compact read-only `row_detail_text` (`tk.Text`, `height=4`, `state="disabled"`) populated on `<<TreeviewSelect>>` with full `column: value` lines (plus Copy button or right-click/double-click cell copy).
    2. **`SQL Console` sub-tab:**
       - `sql_text` (`tk.Text`, `height=5`, `<Control-Return>` runs query)
       - Compact toolbar: `btn_run_sql` (`"Run Read-Only SQL (Ctrl+Enter)"`, `style="Primary.TButton"`), `sql_history_combo` (`readonly`, last 20 queries), `btn_export_sql_csv` (`"Export CSV"`), `sql_status_label` (`sql_status_var`).
       - `sql_tree` (`ttk.Treeview`, dynamic columns, vertical + horizontal scrollbars, batched rendering).
    3. **`Character Map` sub-tab:**
       - Top strip: `Unit ID / Name:` `char_query_entry` (`<Return>` loads), `btn_load_char` (`"Load"`), `btn_prev_char` (`"‹ Prev"`), `btn_next_char` (`"Next ›"`), and optional `btn_export_unit_jsonl` (`"Export Unit JSONL..."` — shown/enabled when `on_export_unit_jsonl` callback is provided in Track 3!).
       - Split body (`ttk.Panedwindow(orient="horizontal")`):
         - Left (`weight=3`): scrollable read-only `char_detail_text` (`tk.Text`) rendering clean formatted Character Map sections (`Basic Info`, `Profile`, `Skills`, `Stories`, `Comments`, `Room Comments`, `Unique Equipment`).
         - Right (`weight=1`): `related_tables_tree` (`ttk.Treeview`, columns `("table", "matches")`) — double-clicking a table jumps straight to the `Table` sub-tab with `table_name` and `col_filter_var = f"unit_id={active_unit_id}"`!
- **`Quick Find (Ctrl+K)` Popup (`open_quick_find()`):**
  - Lightweight transient `tk.Toplevel` filtering `self._all_tables` purely in memory (zero DB I/O!), `<Return>` selects table and closes, `<Escape>` closes cleanly without dispatch. Tracked on `self._quick_find_win` and destroyed cleanly in `dispose()`.
- **Global Search & Follow Value & Schema Presentation:**
  - Lightweight read-only popup dialogs inside `DbBrowserTab` (transient `Toplevel`, `<Escape>` closes):
    - Global Search results list: double-clicking a table jumps to `Table` sub-tab with `row_search_var` pre-filled and queries page 0!
    - Follow Value results list (select a column from current row -> shows matching tables + counts): double-clicking jumps to that table filtered by `col=val`!
    - Schema viewer: displays columns table + indexes + full `CREATE TABLE` DDL + `"Open in SQL Console"` button (inserts `SELECT * FROM "<table>" LIMIT 100;` into `sql_text` and switches to `SQL Console`!).
- **Availability Gating & A-17 Disposal:**
  - `set_db_available(available: bool)`: disables/enables query buttons cleanly when Master DB is absent without throwing `TclError`.
  - Direct 90 ms `HoverTooltip`s on key buttons (zero strong-ref leak).
  - Idempotent `dispose()` + `<Destroy>` cancels `_table_filter_after_id` and `_render_after_id`, removes every `(var, token)` in `_trace_bindings`, destroys any open Quick Find / auxiliary popup, and clears cached rows.

---

## 4. Detailed Wiring in `src/gui.py`

1. **Preserve Main-Notebook Contract (`_build_tab_metadata`):**
   - Wrap `MetadataTab` and `DbBrowserTab` inside `metadata_host = ttk.Frame(self.notebook, padding=(4, 4))` containing `self._metadata_notebook = ttk.Notebook(metadata_host, style="Section.TNotebook")`.
   - Sub-tab `0` (`"Search"`, default selected): existing `self._metadata_tab_ui` (`MetadataTab`).
   - Sub-tab `1` (`"DB Browser"`): new `self._db_browser_tab_ui` (`DbBrowserTab`).
   - Register `self.notebook.add(metadata_host, text="Metadata")` and set `self.metadata_tab = metadata_host` so every existing `self.notebook.select(self.metadata_tab)` call stays 100% intact!
   - Add `"Search"` and `"DB Browser"` entries to `_notebook_tooltip_text()`.
   - Bind `<<NotebookTabChanged>>` on `self._metadata_notebook` (and main `self.notebook`) so the **first** switch to `"DB Browser"` while DB is available and not busy triggers a single lazy `inspect_database_overview()` (zero startup overhead!).
2. **Worker Dispatch (`_DbBrowserOutcome`):**
   - Mirror `_AtlasOutcome` / `_BundleRenameOutcome`: extend `_handle_ui_event("done", ...)` late-cancel guard to include `_DbBrowserOutcome`.
   - Lazily import `src.db_browser` inside worker functions in `src/gui.py`.
   - Resolve active DB path via `get_master_db_path(self.settings)` (rejecting missing DB cleanly before starting a worker).
   - For `build_character_map`, pass `alias_catalog=AliasCatalog()` lazily inside the worker so Romaji/EN names like `"kyouka"` or `"summer karyl"` resolve seamlessly!
   - Never trigger `DownloadCompleteDialog`, never write `kyouka_config.json`, never touch `failed_tasks.json`.
3. **Status Sync, Shortcut & Close:**
   - In `_refresh_master_db_status()` / `_set_metadata_availability(available)`: also call `self._db_browser_tab_ui.set_db_available(available)` and clear `self._db_browser_loaded_path` when DB changes so next visit reloads fresh table counts!
   - Bind `<Control-k>` / `<Control-K>` on `self.root`: open Quick Find ONLY when `Metadata` → `DB Browser` is currently selected and `not self._busy`.
   - In `_on_close()`: call `self._db_browser_tab_ui.dispose()` alongside `self._atlas_tab` and `self._bundle_renamer_dialog`.

---

## 5. Marathon Checkpoint & Deferred Verification Notes

- **Smart Agent (Track 2 Coding Only):** Implement Section 2–4 in `D:\Kyouka-marathon` (`feat/marathon-renamer-m01-m02`), run ONLY `py -3.12 -m py_compile src/db_browser.py src/ui/db_browser_tab.py src/gui.py`, create local checkpoint commit `checkpoint(2/3): M-01 read-only Master DB browser and Character Map` (do NOT push, do NOT write/run tests), and publish `D:\A\Kyouka-Asset-Explorer-Beta\Reports\2026-12-28-m-01-implementation-report.md` ending with `[HANDOFF: READY FOR TRACK 3 (M-02) — TESTS DEFERRED]`.
- **Chores / Tester Agent (End of Marathon):** Will author `tests/test_db_browser.py` (authorizer write-denial, multi-statement rejection, progress tick timeout/cancel, `build_sqlite_file_uri` AST check, paging/filter/sort/hide-empty, follow-value, global search, Character Map on partial & full schemas, formula-hardened CSV no-clobber) and `tests/test_db_browser_tab.py` (standalone view, Quick Find `Ctrl+K`, batched rendering, disposal, G-09 AST, zero-JP, native Windows Tk `980x680` @ `tk scaling 2.0`), plus update `test_completion_popup_and_tray.py` and `test_preset_capabilities_and_ui.py`.
