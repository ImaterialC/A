# Kyouka Implementation Plan (Rev 2 — Tempered Source-Verified Blueprint) — `M-01`: Read-Only Master DB Browser & Character Map (Native Tkinter)

- **Date:** 2026-12-28
- **From:** Lead Web AI (`ImaterialC/Kyouka-Asset-Explorer-Beta`)
- **To:** Smart Agent (Marathon Track 2/3 — Direct Coding, **NO `/plan` Mode**, Defer ALL Tests to End of Marathon) → Chores / Tester Agent (Consolidated Post-Marathon Verification & Release)
- **Marathon Sequence:** **Track 2 of 3** (runs on `D:\Kyouka-marathon` branch `feat/marathon-renamer-m01-m02` directly on top of Track 1 `Wishlist PR B` local checkpoint commit; Track 3 `M-02` follows next before any test authoring/execution)
- **Supersedes / Tempers:** Rev 1 (`e0a23992`) — resolves 7 concrete live-source, SQLite-authorizer, schema-drift, streaming-CSV, and High-DPI (`331px` shell viewport) gaps before coding begins.
- **Live Verified Baseline & References:**
  - Repo baseline: `ImaterialC/Kyouka-Asset-Explorer-Beta` `origin/main` @ `73a9214d` (`v1.0.152`) + Track 1 local checkpoint (`Wishlist PR B`)
  - Inspiration reference: `ImaterialC/Muimi-DB-Explorer` (`README.md` @ `4728c8cb`, adapted clean-room to native Tkinter + stdlib `sqlite3` — **zero PySide6**, **zero XUnity JP=EN writer**)
  - Audited Kyouka seams: `src/path_safety.py` (`build_sqlite_file_uri`, `f65994b7`), `src/translation_export.py` (`spreadsheet_safe_cell`, `08a668a9`), `src/bundle_renamer.py` (`is_redirect`, `checked_root`, `rename_no_clobber`, `73a9214d`), `src/master_db_translation.py` (`_SLOT` & `room_unit_comment` singular alias, `d5e510d9`), `src/ui/metadata_tab.py` (`71084b0f`), `src/ui/atlas_tab.py` & `src/gui.py` (`Section.TNotebook` + `_fit_offline_converter`, `f423619f`), `src/ui/log_tab.py` (90 ms `HoverTooltip`, `9c82cffc`)
- **Status:** **Rev 2 — Tempered Locked Blueprint Ready for Direct Marathon Track 2 Coding (after Track 1 completes)**

---

## 0. What Was Tempered From Rev 1 (`e0a23992` → Rev 2)

| # | Defect / Gap Found in Rev 1 (`e0a23992`) | How Rev 2 Fixes It |
|---|---|---|
| **1** | **High-DPI `331px` vertical clipping trap in `Metadata` (`Section.TNotebook`):** At `980x680` @ `tk scaling 2.0`, the outer main-notebook viewport is only `~331px` tall (`tests/test_atlas_tab.py` `f423619f`). Wrapping existing `MetadataTab` inside `self._metadata_notebook` steals `~26–30px` vertically (risking clipping `Metadata` → `Search` footer buttons), and stacking toolbar + 2-row filter + `data_tree` + fixed `row_detail_text` risks squashing `data_tree` to 0 rows. | Add `_fit_metadata_search_tab(self._metadata_tab_ui)` in `src/gui.py` (recovering inner notebook trim just like `_fit_offline_converter`!) AND place `data_tree` + compact `row_detail_text` (`height=3`) inside a vertical `ttk.Panedwindow` with tight padding (`(4, 3)` / `(6, 4)`) so BOTH `Search` and `DB Browser` stay unclipped inside `956x331` @ `tk scaling 2.0`. |
| **2** | **Page-only CSV export & hidden-column data loss:** Rev 1's `[Export CSV]` only had the current 100-row page in memory, and `hide_empty_cols=True` stripped hidden columns before `Row Details` could inspect them. | Add streaming `export_table_query_to_csv(...)` (respecting active search, column filters, sort, and optional visible columns across ALL matching rows up to `MAX_CSV_EXPORT_ROWS` via `fetchmany(1000)`!) AND keep `TablePageResult.full_rows` alongside `visible_indices` so `Row Details` and `Follow Value` always access every column of the selected row! |
| **3** | **Real Priconne schema drift across `master_cdb_derived.db` (380 tables) vs legacy `master.db`:** Rev 1 missed singular `room_unit_comment` fallback (tested in `test_master_db_translation.py`), `unit_skill_data_rf` (6★/RF evolutions), `unit_profile_display_override` (Wave 2 `d5e510d9`), `equip_id` vs `equipment_id` variations, and minimal DBs where `unit_data` lacks `unit_name`/`kana`. | Inspect `PRAGMA table_info(...)` dynamically on every Character Map table; support `("room_unit_comments", "room_unit_comment")`, `unit_skill_data_rf`, `unit_profile_display_override`, dynamic `equip_id`/`equipment_id` join detection, and `400`-ID `IN (...)` chunking. |
| **4** | **SQLite authorizer / `SQLITE_RECURSIVE` & `load_extension` edge cases:** `sqlite3.SQLITE_RECURSIVE` may be absent on some Python/SQLite builds, and `SQLITE_FUNCTION` should explicitly deny `load_extension` / `fts3_tokenizer` as defense-in-depth. | Use `getattr(sqlite3, "SQLITE_RECURSIVE", 33)` safely, explicitly deny dangerous SQL functions in `_readonly_authorizer`, and reset/budget progress ticks cleanly so 380-table `inspect_database_overview()` never false-triggers timeout while still aborting runaway SQL queries. |
| **5** | **Programmatic `table_tree` rebuild triggering redundant DB queries:** Filtering `table_tree` via `table_filter_var` deletes/re-inserts rows and can fire spurious `<<TreeviewSelect>>` events. | Guard programmatic `table_tree` rebuilds with `self._suppress_table_select = True` and ignore duplicate selection of the already-loaded table unless explicitly refreshed. |
| **6** | **Auxiliary popups (`Quick Find`, `Global Search`, `Follow Value`, `Schema`) colliding with `_set_busy()` or leaking on close:** Popups left open when dispatching a DB query could linger or leak references. | Track all auxiliary `tk.Toplevel`s in `self._aux_windows`, close the triggering popup BEFORE dispatching a background query, bind `<Escape>` on every popup, and destroy all in `dispose()`. |
| **7** | **Zero-cycle leaf boundary for `src/db_browser.py`:** Importing `checked_root` / `rename_no_clobber` from `src/bundle_renamer.py` pulls in `src/asset_inventory.py` unnecessarily. | Keep `src/db_browser.py` lean (only stdlib + `sqlite3` + `build_sqlite_file_uri` from `.path_safety`, `staged_path` from `.config`, `spreadsheet_safe_cell` from `.translation_export`, and a tiny local symlink/no-clobber helper — zero `asset_inventory` or `bundle_renamer` import!). |

---

## 1. Objective & Hard Boundaries

Maximize Kyouka's 380-table derived `master_cdb_derived.db` (and fallback `master.db`) by adding a fast, safe, strictly **read-only** Master DB Browser & Character Map inside the existing **`Metadata`** tab via `Section.TNotebook` (`Search` default + `DB Browser`), preserving Kyouka's 11-tab top-level shell.

### Files Strictly In Scope (Track 2 Coding Pass — 3 Files Only)
1. **`[NEW]` `src/db_browser.py`** — pure stdlib + `sqlite3` read-only query, schema, cross-table value reference, safe SQL console, Character Map aggregator, and streaming formula-hardened CSV export module.
2. **`[NEW]` `src/ui/db_browser_tab.py`** — decoupled G-09 Tkinter `DbBrowserTab` controller (table sidebar, `Ctrl+K` Quick Find popup, inner `Table` / `SQL Console` / `Character Map` workspace, row details, and complete A-17 disposal).
3. **`[MODIFY]` `src/gui.py`** — nest existing `MetadataTab` (`"Search"`, default, trimmed via `_fit_metadata_search_tab`) and new `DbBrowserTab` (`"DB Browser"`) inside `self._metadata_notebook` (`Section.TNotebook`) in `_build_tab_metadata()`, preserve `self.metadata_tab = metadata_host`, wire lazy background DB queries (`_DbBrowserOutcome`), `_refresh_master_db_status()`, `<Control-k>`, `_handle_ui_event("done", ...)`, and `_on_close()`.

### Files Strictly Out of Scope (Track 2)
- `src/bundle_renamer.py`, `src/local_bundle_reuse.py`, `src/ui/bundle_renamer_dialog.py`, `src/ui/metadata_tab.py`, `src/ui/metadata_footer.py`, `src/dataminer*.py`, `src/cli.py`, `priconne_asset_extractor.py`, `src/translation_export.py`, `src/master_db_translation.py`, `src/mdb.py`, `src/cdb_*`.
- `tests/*` and version/doc files (`src/__init__.py`, `README.md`, `LEDGER.md`, `ROADMAP.md`, `docs/ledger/*`) — deferred to **Chores / Tester Agent** at the end of the marathon.

### Non-Negotiable Guardrails
- **Triple read-only SQLite isolation:** Every SQLite open MUST use `build_sqlite_file_uri(db_path, mode="ro")` (required by `tests/test_sqlite_uri.py` AST guard!), `PRAGMA query_only = ON`, `set_progress_handler` (cancel + tick ceiling), and on the SQL Console `set_authorizer` read-only allowlist. Never write to any `.db`/`.sqlite` file.
- **Zero PySide6 / zero heavy deps:** `src/db_browser.py` imports zero of `tkinter`, `UnityPy`, `PIL`, `pystray`, `requests`, or `PySide6`.
- **Strict G-09 isolation:** `src/ui/db_browser_tab.py` imports zero of `src.gui`, `gui`, `src.config`, `config`, `src.dataminer`, `dataminer`, `src.db_browser`, `db_browser`, `src.mdb`, `mdb`, `src.metadata_catalog`, `PIL`, `pystray`, or `UnityPy` (including under `TYPE_CHECKING`). Allowed internal imports: `.palette` and `.tooltips` only.
- **Zero raw Japanese characters** in all new/modified `.py` files.
- **Zero XUnity `JP=EN` translation patch writer** and **zero 12th top-level notebook tab**.

---

## 2. Detailed Backend Specification (`src/db_browser.py`)

### 2.1 Constants, Exceptions & Frozen Data Models
```python
PAGE_SIZE_CHOICES: tuple[int, ...] = (50, 100, 250, 500, 1000)
DEFAULT_PAGE_SIZE = 100
MAX_SQL_CONSOLE_ROWS = 5_000
MAX_SQL_HISTORY = 20
MAX_CSV_EXPORT_ROWS = 100_000
DEFAULT_PROGRESS_TICK_LIMIT = 5_000_000
MAX_CELL_PREVIEW_CHARS = 500
```
- `class DbBrowserCancelled(RuntimeError): ...`
- `class DbBrowserQueryError(ValueError): ...`
- Frozen dataclasses:
  - `TableSummary(name: str, row_count: int, column_count: int)`
  - `DbOverview(db_path: Path, size_bytes: int, table_count: int, total_rows: int, empty_tables: int, tables: tuple[TableSummary, ...])`
  - `TableColumnSchema(cid: int, name: str, col_type: str, notnull: bool, default_value: str | None, pk: int)`
  - `TableSchemaInfo(table_name: str, columns: tuple[TableColumnSchema, ...], indexes: tuple[str, ...], create_sql: str)`
  - `TablePageResult(table_name: str, columns: tuple[str, ...], visible_columns: tuple[str, ...], visible_indices: tuple[int, ...], rows: tuple[tuple[str, ...], ...], full_rows: tuple[tuple[str, ...], ...], page: int, page_size: int, total_rows: int, page_count: int, hidden_empty_columns: int)`
  - `ValueReferenceHit(table_name: str, column_name: str, match_count: int)`
  - `GlobalSearchHit(table_name: str, match_count: int)`
  - `SqlQueryResult(columns: tuple[str, ...], rows: tuple[tuple[str, ...], ...], row_count: int, truncated: bool, elapsed_ms: float)`
  - `CharacterMapSection(title: str, source_table: str, columns: tuple[str, ...], rows: tuple[tuple[str, ...], ...])`
  - `CharacterMapResult(unit_id: int, unit_name: str, unit_name_jp: str, sections: tuple[CharacterMapSection, ...], related_tables: tuple[ValueReferenceHit, ...], warnings: tuple[str, ...], prev_unit_id: int | None = None, next_unit_id: int | None = None)`

### 2.2 Read-Only Connection, Authorizer & SQL Safety
1. **`_open_readonly_db(db_path: Path | str, *, cancel_event: Event | None = None, max_ticks: int = DEFAULT_PROGRESS_TICK_LIMIT, strict_authorizer: bool = False)`:**
   - Reject empty path, missing file, non-regular file, symlinks/reparse points (`lstat` + `FILE_ATTRIBUTE_REPARSE_POINT` check on path and parents).
   - Open strictly via `uri = build_sqlite_file_uri(path, mode="ro")` + `sqlite3.connect(uri, uri=True, timeout=2.0)`.
   - Set tolerant UTF-8 decoding: `conn.text_factory = lambda b: b.decode("utf-8", errors="replace")`.
   - Execute `PRAGMA query_only = ON`.
   - Install `conn.set_progress_handler(_progress, 1_000)` tracking `cancelled` / `timed_out`; convert interrupted `sqlite3.OperationalError` cleanly to `DbBrowserCancelled` or `TimeoutError("Query exceeded read-only execution budget.")`.
   - When `strict_authorizer=True` (SQL Console), install `_readonly_authorizer`:
     - Allow `sqlite3.SQLITE_SELECT`, `sqlite3.SQLITE_READ`, and `getattr(sqlite3, "SQLITE_RECURSIVE", 33)`.
     - Allow `sqlite3.SQLITE_FUNCTION` EXCEPT when `(arg2 or "").casefold() in {"load_extension", "fts3_tokenizer"}`.
     - Allow `sqlite3.SQLITE_PRAGMA` ONLY when `(arg1 or "").casefold() in {"table_info", "table_xinfo", "table_list", "index_list", "index_info", "foreign_key_list"}`.
     - Return `sqlite3.SQLITE_DENY` for everything else (`INSERT`, `UPDATE`, `DELETE`, `CREATE_*`, `DROP_*`, `ALTER_*`, `ATTACH`, `DETACH`, `VACUUM`, `REINDEX`, `ANALYZE`, `SAVEPOINT`, `TRANSACTION`, unknown `PRAGMA`).
   - Always clear `set_authorizer(None)`, `set_progress_handler(None, 0)`, and `close()` in `finally:`.
2. **Identifier allowlist & parameterized filters (`parse_column_filter_text` + `parse_column_filter_clause`):**
   - Every table/column name MUST be validated against live `sqlite_master` (`type = 'table' AND name NOT LIKE 'sqlite_%'`) and `PRAGMA table_info(...)` before `_quote_ident(...)`.
   - `parse_column_filter_text("unit_id=103601; rarity>=3; comment!=null")` splits on `;` (ignoring blank segments), extracts `(column, operator_and_value)` per token, rejects unknown column names via `DbBrowserQueryError`.
   - Operators: `null` (`IS NULL`), `!null` (`IS NOT NULL`), `>=N`, `<=N`, `!=val`, `>N`, `<N`, `=val`, or plain substring (`CAST(col AS TEXT) LIKE ? ESCAPE '!'`). All values bound via `?` parameters — zero SQL string interpolation.

### 2.3 Public Query & Streaming Export Functions
1. **`inspect_database_overview(db_path, *, cancel_event=None) -> DbOverview`:** Lists ordinary user tables (`sqlite_master WHERE type = 'table' AND name NOT LIKE 'sqlite_%' ORDER BY name`), checks `cancel_event` per table, gathers `column_count` and exact `row_count`, computes `size_bytes`, `total_rows`, and `empty_tables`.
2. **`get_table_schema(db_path, table_name, *, cancel_event=None) -> TableSchemaInfo`:** Validates `table_name`, reads `PRAGMA table_info`, `PRAGMA index_list`, and `sqlite_master.sql`.
3. **`query_table_page(db_path, table_name, *, page=0, page_size=DEFAULT_PAGE_SIZE, search="", column_filters=None, sort_column=None, sort_desc=False, hide_empty_cols=False, cancel_event=None) -> TablePageResult`:**
   - Validates `table_name`, `sort_column`, and `column_filters` keys; clamps `page_size` to `1..1000`.
   - Builds parameterized `WHERE` (combining `search` across non-BLOB columns + `column_filters`), computes `total_rows`, clamps `page`, fetches `LIMIT ? OFFSET ?`.
   - Stores `full_rows` (formatted cells for all columns of fetched rows) + `visible_indices` / `visible_columns` / `rows` (when `hide_empty_cols=True`, omits columns where all fetched page rows are `""` or `"0"`, keeping at least 1 column).
4. **`export_table_query_to_csv(db_path, table_name, destination, *, search="", column_filters=None, sort_column=None, sort_desc=False, columns=None, overwrite=False, max_rows=MAX_CSV_EXPORT_ROWS, cancel_event=None) -> int`:**
   - Streams ALL matching rows across all pages (up to `max_rows`, using `fetchmany(1000)`) under the exact same parameterized `WHERE` + `ORDER BY` into `staged_path(dest)` as UTF-8 BOM CSV with `spreadsheet_safe_cell()` on every header/cell, rejecting symlinks/game dirs and enforcing no-clobber when `overwrite=False`.
5. **`export_rows_to_csv(destination, columns, rows, *, overwrite=False) -> int`:** Same atomic formula-hardened CSV writer for SQL Console results (already bounded to `MAX_SQL_CONSOLE_ROWS = 5_000`).
6. **`find_value_references(db_path, column_name, value, *, exclude_table=None, max_tables=64, cancel_event=None) -> tuple[ValueReferenceHit, ...]`:** Scans ordinary tables having `column_name` (case-insensitive), counts parameterized matches, excludes `exclude_table`, sorts by `(-match_count, table_name)`.
7. **`global_search_tables(db_path, query, *, max_tables=64, cancel_event=None) -> tuple[GlobalSearchHit, ...]`:** Rejects blank `query`; scans non-empty ordinary tables across non-BLOB columns for parameterized `LIKE ? ESCAPE '!'` (plus exact integer match on `*_id`/`id` if `query.isdigit()`), sorted by `(-match_count, table_name)`.
8. **`execute_readonly_sql(db_path, sql, *, max_rows=MAX_SQL_CONSOLE_ROWS, cancel_event=None) -> SqlQueryResult`:** Strips whitespace and one trailing `;`; rejects empty or multi-statement SQL (scanner ignoring `;` inside `'...'`, `"..."`, `--...\n`, `/*...*/`); runs under `strict_authorizer=True`; fetches `max_rows + 1` to compute `truncated` and `elapsed_ms`.
9. **`build_character_map(db_path, query, *, alias_catalog=None, cancel_event=None) -> CharacterMapResult`:**
   - Dynamically inspects `PRAGMA table_info("unit_data")` (never assumes `unit_name` or `kana` exists!).
   - Resolves `query` via: (a) exact integer `unit_id`, (b) case-insensitive match on available name/kana columns (`unit_name`, `unit_name_jp`, `kana`), (c) optional `alias_catalog.resolve(query)` Romaji/EN alias lookup.
   - Computes `prev_unit_id` / `next_unit_id` from sorted `unit_data.unit_id`.
   - Builds sections dynamically from tables present in the active DB (400-ID chunking on `IN (...)`):
     - `Basic Info` (`unit_data`)
     - `Profile` (`unit_profile` + optional `unit_profile_display_override` if present!)
     - `Skills` (`unit_skill_data` matching `_SLOT` skill columns + optional `unit_skill_data_rf` → `skill_data` → `skill_action`)
     - `Stories` (`story_detail` where `requirement_id = unit_id` if column exists, plus `chara_story_status` if present)
     - `Comments` (`unit_comments`)
     - `Room Comments` (`room_unit_comments` or singular fallback `room_unit_comment`!)
     - `Unique Equipment` (`unit_unique_equip` / `unit_unique_equipment` → `unique_equipment_data` + optional `unique_equipment_enhance_rate`, inspecting `equip_id` vs `equipment_id` dynamically!)
   - Attaches `related_tables = find_value_references(db_path, "unit_id", str(unit_id), exclude_table="unit_data", cancel_event=cancel_event)`.

---

## 3. Detailed View Specification (`src/ui/db_browser_tab.py`)

### 3.1 Frozen Requests & Layout (`980x680` @ `tk scaling 2.0`, `~956x331` Inner Viewport Safe)
- Frozen requests: `DbTableQueryRequest`, `DbSqlRequest`, `DbCharacterMapRequest`, `DbTableExportRequest` (carries `table_name`, `search`, `column_filter_text`, `sort_column`, `sort_desc`, `visible_columns`, `destination`, `overwrite=True` from Save As dialog).
- **Strict G-09:** Imports only stdlib, `tkinter`/`ttk`, `filedialog`/`messagebox`, `.palette`, and `.tooltips`.
- **Top Toolbar (Row 0, compact single row, padding `(4, 2)`):**
  - `db_summary_label` (`db_summary_var`, `width=1`, expanding)
  - `btn_refresh_db` (`"Refresh"`), `btn_quick_find` (`"Quick Find"`), `global_search_entry` (`width=16`, `<Return>`), `btn_global_search` (`"Search All"`).
- **Main Horizontal `ttk.Panedwindow` (Row 1, `weight=1`):**
  - **Left Pane (`minsize=175`):** `table_filter_entry` (100 ms debounced pure-memory filter) + `table_tree` (`("table", "rows")`) with `self._suppress_table_select` guard during repopulation!
  - **Right Pane — Inner `ttk.Notebook(style="Section.TNotebook")` (3 sub-tabs):**
    1. **`Table`:**
       - Compact 2-row control strip:
         - Row 0: `Search:` `row_search_entry` (`width=12`) | `Col:` `col_filter_entry` (`width=16`) | `btn_apply_table_filter` (`"Filter"`) | `hide_empty_check` (`"Hide 0/empty"`)
         - Row 1: `page_size_combo` (`width=5`) | `btn_prev_page` (`"Prev"`), `page_info_label`, `btn_next_page` (`"Next"`) | `btn_schema` (`"Schema"`), `btn_follow_value` (`"Follow"`), `btn_export_table_csv` (`"CSV..."`)
       - **Vertical `ttk.Panedwindow`** (`weight=1`):
         - Top pane: `data_tree` (`height=5`, vertical + horizontal scrollbars, heading click toggles sort, generation-guarded 200-row batched rendering).
         - Bottom pane: compact read-only `row_detail_text` (`height=3`, `state="disabled"`) populated from `full_rows[row_idx]` (so even hidden columns are inspectable!).
    2. **`SQL Console`:**
       - `sql_text` (`height=4`, `<Control-Return>` runs query)
       - Compact toolbar: `btn_run_sql` (`"Run SQL"`, `style="Primary.TButton"`), `sql_history_combo` (`width=20`, last 20 queries), `btn_export_sql_csv` (`"CSV..."`), `sql_status_label` (`width=1`, expanding).
       - `sql_tree` (`height=5`, vertical + horizontal scrollbars, batched rendering).
    3. **`Character Map`:**
       - Top strip: `Unit:` `char_query_entry` (`width=16`, `<Return>`), `btn_load_char` (`"Load"`), `btn_prev_char` (`"‹"`), `btn_next_char` (`"›"`), optional `btn_export_unit_jsonl` (`"Export JSONL..."`, enabled when a unit is loaded AND `on_export_unit_jsonl` is provided).
       - Horizontal `ttk.Panedwindow`: left `char_detail_text` (`weight=3`, scrollable read-only sections), right `related_tables_tree` (`weight=1`, double-click jumps to `Table` filtered by `unit_id=<id>`).
- **Popups (`Quick Find`, `Global Search`, `Follow Value`, `Schema`):**
  - Tracked in `self._aux_windows`, all transient with `<Escape>` close, and any selection action closes the popup FIRST before invoking the query callback!
- **Direct 90 ms `HoverTooltip`s** on key buttons (zero leak into `app._explicit_widget_tooltips`).
- **Complete A-17 `dispose()` + `<Destroy>`:** cancels timers, detaches all `_trace_bindings`, destroys all `_aux_windows`, clears cached rows/tables.

---

## 4. Detailed Wiring in `src/gui.py`

1. **`_build_tab_metadata()` + `_fit_metadata_search_tab()`:**
   - Host `self._metadata_notebook = ttk.Notebook(metadata_host, style="Section.TNotebook")`.
   - Sub-tab `0` (`"Search"`, default): existing `self._metadata_tab_ui`, trimmed via `_fit_metadata_search_tab(self._metadata_tab_ui)` (padding `10 -> (6, 4)`, `body` `pady=(4, 0)`) so its footer stays 100% visible at `980x680` @ `tk scaling 2.0`.
   - Sub-tab `1` (`"DB Browser"`): `self._db_browser_tab_ui`.
   - Keep `self.metadata_tab = metadata_host` and `self.notebook.add(metadata_host, text="Metadata")`.
   - Add `"Search"` and `"DB Browser"` tooltips in `_notebook_tooltip_text()`.
   - Lazy overview load on first tab switch to `"DB Browser"` when DB is available and not busy (zero startup scan).
2. **Worker Dispatch (`_DbBrowserOutcome`):**
   - Extend `_handle_ui_event("done", ...)` late-cancel guard to include `_DbBrowserOutcome`.
   - Lazily import `src.db_browser` inside worker functions; resolve active DB via `get_master_db_path(self.settings)`.
   - Pass `alias_catalog=AliasCatalog()` lazily inside `build_character_map` worker.
   - Sync `set_db_available(available)` & clear `self._db_browser_loaded_path` in `_set_metadata_availability(available)`.
   - Bind `<Control-k>` / `<Control-K>` on `self.root` only when `Metadata` → `DB Browser` is active and not busy.
   - Dispose `self._db_browser_tab_ui` in `_on_close()`.

---

## 5. Marathon Checkpoint & Deferred Verification Notes

- **Smart Agent (Track 2 Coding Only):** Implement Sections 2–4 in `D:\Kyouka-marathon` (`feat/marathon-renamer-m01-m02`), run ONLY `py -3.12 -m py_compile src/db_browser.py src/ui/db_browser_tab.py src/gui.py`, create local checkpoint commit `checkpoint(2/3): M-01 read-only Master DB browser and Character Map` (do NOT push, do NOT write/run tests), and publish `D:\A\Kyouka-Asset-Explorer-Beta\Reports\2026-12-28-m-01-implementation-report.md` ending with `[HANDOFF: READY FOR TRACK 3 (M-02) — TESTS DEFERRED]`.
- **Chores / Tester Agent (End of Marathon):** Authors `tests/test_db_browser.py` and `tests/test_db_browser_tab.py` (including `980x680` @ `tk scaling 2.0` full-shell `956x331` verification for BOTH `Search` and `DB Browser`, authorizer denial, multi-statement rejection, `room_unit_comment` fallback, `unit_skill_data_rf`, streaming multi-page CSV export, G-09 AST, zero-JP, and `build_sqlite_file_uri` AST check).
