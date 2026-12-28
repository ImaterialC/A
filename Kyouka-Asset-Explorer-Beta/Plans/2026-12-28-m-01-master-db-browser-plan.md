# Kyouka Implementation Plan (Rev 3 — Sharpened Post-Track-1 Blueprint) — `M-01`: Read-Only Master DB Browser & Character Map (Native Tkinter)

- **Date:** 2026-12-28
- **From:** Lead Web AI (`ImaterialC/Kyouka-Asset-Explorer-Beta`)
- **To:** Smart Agent (Marathon Track 2/3 — Direct Coding, **NO `/plan` Mode**, Defer ALL Tests to End of Marathon) → Chores / Tester Agent (Consolidated Post-Marathon Verification & Release)
- **Marathon Sequence & Worktree Continuity:** **Track 2 of 3**
  - Track 1 (`Wishlist PR B`) was implemented cleanly (`py_compile` PASS) and left **uncommitted** in `D:\Kyouka-renamer-b` on `feat/bundle-renamer-options-dialog` (`316bb1be`).
  - **Step 0 in `D:\Kyouka-renamer-b`:** Rename branch to `feat/marathon-renamer-m01-m02` (`git branch -m feat/marathon-renamer-m01-m02`) and create local Track 1 checkpoint commit (`git add src/ui/bundle_renamer_dialog.py src/gui.py && git commit -m "checkpoint(1/3): Wishlist PR B BundleRenamerDialog"`), then implement **Track 2 (`M-01`)** directly on top in the same worktree `D:\Kyouka-renamer-b` (leave `D:\Kyouka-Asset-Explorer-Beta` untouched).
- **Supersedes / Sharpens:** Rev 2 (`581e3e2f`) — incorporates live findings from Track 1 handoff (`316bb1be`) plus 5 sharper SQLite/index/Tk-lifecycle contracts.
- **Live Verified Baseline & References:**
  - Repo baseline: `ImaterialC/Kyouka-Asset-Explorer-Beta` `origin/main` @ `73a9214d` (`v1.0.152`) + Track 1 PR B (`316bb1be`)
  - Inspiration reference: `ImaterialC/Muimi-DB-Explorer` (`README.md` @ `4728c8cb`, adapted clean-room to native Tkinter + stdlib `sqlite3` — **zero PySide6**, **zero XUnity JP=EN writer**)
  - Audited Kyouka seams: `src/path_safety.py` (`build_sqlite_file_uri`, `f65994b7`), `src/translation_export.py` (`spreadsheet_safe_cell`, `08a668a9`), `src/master_db_translation.py` (`_SLOT` & `room_unit_comment` singular alias, `d5e510d9`), `src/ui/metadata_tab.py` (`71084b0f`), `src/ui/bundle_renamer_dialog.py` (Track 1 `316bb1be` — global `_set_busy()` walks Toplevels!), `src/ui/atlas_tab.py` & `src/gui.py` (`Section.TNotebook` + `_fit_offline_converter`, `f423619f`), `src/ui/log_tab.py` (90 ms `HoverTooltip`, `9c82cffc`)
- **Status:** **Rev 3 — Sharpened Final Blueprint Ready for Direct Marathon Track 2 Coding**

---

## 0. What Was Sharpened From Rev 2 (`581e3e2f` → Rev 3)

| # | Live Insight / Edge Case Caught | How Rev 3 Locks It |
|---|---|---|
| **1** | **Confirmed live fact from Track 1 (`316bb1be`):** `src/gui.py::_set_busy()` **descends into child `tk.Toplevel`s**! Any open `DbBrowserTab` auxiliary popup (`Quick Find`, `Global Search`, `Follow Value`, `Schema`) could have its widgets saved into `_busy_widget_states`, then destroyed mid-job, or have stale state restored on `_set_busy(False)`. | `DbBrowserTab` tracks all auxiliary popups in `self._aux_windows`, exposes `close_aux_windows()`, closes the triggering popup BEFORE dispatching a background job, AND `src/gui.py::_set_busy(True)` closes any open `DbBrowserTab` auxiliary popups (or skips them cleanly) so zero dead `Toplevel` widget refs ever enter `_busy_widget_states`. |
| **2** | **Index-preserving `find_value_references` across 380 tables:** Using `WHERE CAST(col AS TEXT) = ?` disables SQLite PK/index lookups on 380 tables (causing slow scans on large tables). | Inspect each matching column's declared affinity from `PRAGMA table_info`: when `INT` affinity and `value` parses as `int`, query `WHERE "col" = ?` with `int(value)` (uses PK/index directly!); otherwise bind `str(value)`. |
| **3** | **Empty-table & 0-row pagination edge cases:** Dividing `0` rows by `page_size` or running `hide_empty_cols=True` on `0` fetched rows can yield `page_count=0` or accidentally hide all columns. | When `total_rows == 0`, return `page=0, page_count=0, rows=(), full_rows=(), visible_columns=columns, visible_indices=tuple(range(len(columns))), hidden_empty_columns=0` — never divide by zero and never drop columns on empty tables! |
| **4** | **Dynamic `action_N` discovery in Character Map Skills:** `skill_data` has varying `action_1..action_7` / `action_10` columns across DB versions. | Match `^action_\d+$` dynamically against `PRAGMA table_info("skill_data")` (sorted numerically by suffix) instead of hardcoding `action_1..action_7`. |
| **5** | **`Ctrl+K` non-interference + `Metadata` alias preservation:** Binding `<Control-k>` globally on `self.root` must not swallow `<Control-k>` outside `Metadata -> DB Browser`, and wrapping `MetadataTab` in `Section.TNotebook` must keep every existing `KyoukaAssetExplorerApp` attribute (`self.metadata_tab = metadata_host`, `self.metadata_tree`, `self.btn_export_menu`, `self.metadata_export_menu`, etc.) intact. | Return `"break"` from `<Control-k>` handler ONLY when `Metadata` → `DB Browser` is active and not busy (otherwise return `None`). Keep `self.metadata_tab = metadata_host`, `"Search"` at index `0` (default), `"DB Browser"` at index `1`, and preserve every existing `self.metadata_*` attribute alias. |
| **6** | **Worktree continuity from Track 1 (`316bb1be`):** Track 1 sits uncommitted in `D:\Kyouka-renamer-b`. | Checkpoint-commit Track 1 in `D:\Kyouka-renamer-b`, rename branch to `feat/marathon-renamer-m01-m02`, and build Track 2 directly on top — zero wasted re-copying. |

---

## 1. Objective & Hard Boundaries

Maximize Kyouka's 380-table derived `master_cdb_derived.db` (and fallback `master.db`) by adding a fast, safe, strictly **read-only** Master DB Browser & Character Map inside the existing **`Metadata`** tab via `Section.TNotebook` (`Search` default + `DB Browser`), preserving Kyouka's 11-tab top-level shell.

### Files Strictly In Scope (Track 2 Coding Pass — 3 Files Only)
1. **`[NEW]` `src/db_browser.py`** — pure stdlib + `sqlite3` read-only query, schema, cross-table value reference, safe SQL console, Character Map aggregator, and streaming formula-hardened CSV export module.
2. **`[NEW]` `src/ui/db_browser_tab.py`** — decoupled G-09 Tkinter `DbBrowserTab` controller (table sidebar, `Ctrl+K` Quick Find popup, inner `Table` / `SQL Console` / `Character Map` workspace, row details, and complete A-17 disposal).
3. **`[MODIFY]` `src/gui.py`** — nest existing `MetadataTab` (`"Search"`, default, trimmed via `_fit_metadata_search_tab`) and new `DbBrowserTab` (`"DB Browser"`) inside `self._metadata_notebook` (`Section.TNotebook`) in `_build_tab_metadata()`, preserve `self.metadata_tab = metadata_host`, wire lazy background DB queries (`_DbBrowserOutcome`), `_set_busy()` aux-popup safety, `_refresh_master_db_status()`, `<Control-k>`, `_handle_ui_event("done", ...)`, and `_on_close()`.

### Files Strictly Out of Scope (Track 2)
- `src/bundle_renamer.py`, `src/local_bundle_reuse.py`, `src/ui/bundle_renamer_dialog.py`, `src/ui/metadata_tab.py`, `src/ui/metadata_footer.py`, `src/dataminer*.py`, `src/cli.py`, `priconne_asset_extractor.py`, `src/translation_export.py`, `src/master_db_translation.py`, `src/mdb.py`, `src/cdb_*`.
- `tests/*` and version/doc files (`src/__init__.py`, `README.md`, `LEDGER.md`, `ROADMAP.md`, `docs/ledger/*`) — deferred to **Chores / Tester Agent** at the end of the marathon.

### Non-Negotiable Guardrails
- **Triple read-only SQLite isolation:** Every SQLite open MUST use `build_sqlite_file_uri(db_path, mode="ro")` (required by `tests/test_sqlite_uri.py` AST guard!), `PRAGMA query_only = ON`, `set_progress_handler` (cancel + tick ceiling), and on the SQL Console `set_authorizer` read-only allowlist. Never write to any `.db`/`.sqlite` file.
- **Zero PySide6 / zero heavy deps / zero circular imports:** `src/db_browser.py` imports ONLY stdlib + `sqlite3` + `.path_safety.build_sqlite_file_uri`, `.config.staged_path`, and `.translation_export.spreadsheet_safe_cell` (zero `tkinter`, `UnityPy`, `PIL`, `pystray`, `requests`, `PySide6`, `bundle_renamer`, `asset_inventory`).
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
   - Reject empty path, missing file, non-regular file, symlinks/reparse points (`lstat` + `FILE_ATTRIBUTE_REPARSE_POINT` check on path and existing parents).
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
   - `parse_column_filter_text("unit_id=103601; rarity>=3; comment!=null")` splits on `;` (ignoring blank segments), extracts `(column, expr)` per token (matching first operator `!=`, `>=`, `<=`, `=`, `>`, `<`, or `:` / space), and rejects unknown column names via `DbBrowserQueryError`.
   - Operators: `null` (`IS NULL`), `!null` (`IS NOT NULL`), `>=N`, `<=N`, `!=val`, `>N`, `<N`, `=val`, or plain substring (`CAST(col AS TEXT) LIKE ? ESCAPE '!'`). All values bound via `?` parameters — zero SQL string interpolation.

### 2.3 Public Query & Streaming Export Functions
1. **`inspect_database_overview(db_path, *, cancel_event=None) -> DbOverview`:** Lists ordinary user tables (`sqlite_master WHERE type = 'table' AND name NOT LIKE 'sqlite_%' ORDER BY name`), checks `cancel_event` per table, gathers `column_count` and exact `row_count`, computes `size_bytes`, `total_rows`, and `empty_tables`.
2. **`get_table_schema(db_path, table_name, *, cancel_event=None) -> TableSchemaInfo`:** Validates `table_name`, reads `PRAGMA table_info("...")`, `PRAGMA index_list("...")`, and `sqlite_master.sql`.
3. **`query_table_page(db_path, table_name, *, page=0, page_size=DEFAULT_PAGE_SIZE, search="", column_filters=None, sort_column=None, sort_desc=False, hide_empty_cols=False, cancel_event=None) -> TablePageResult`:**
   - Validates `table_name`, `sort_column` (non-BLOB only), and `column_filters` keys; clamps `page_size` to `1..1000`.
   - Builds parameterized `WHERE` (combining `search` across non-BLOB columns + `column_filters`), computes `total_rows`.
   - When `total_rows == 0`: returns `page=0, page_count=0, rows=(), full_rows=(), visible_columns=columns, visible_indices=tuple(range(len(columns))), hidden_empty_columns=0`.
   - Otherwise computes `page_count = (total_rows + page_size - 1) // page_size`, clamps `page` to `0..page_count - 1`, fetches `LIMIT ? OFFSET ?`, stores formatted `full_rows` + `visible_indices` / `visible_columns` / `rows` (`hide_empty_cols=True` omits columns where all fetched page rows are `""` or `"0"`, always keeping at least 1 column).
4. **`export_table_query_to_csv(db_path, table_name, destination, *, search="", column_filters=None, sort_column=None, sort_desc=False, columns=None, overwrite=False, max_rows=MAX_CSV_EXPORT_ROWS, cancel_event=None) -> int`:**
   - Streams ALL matching rows across all pages (up to `max_rows`, `fetchmany(1000)`) under the exact same parameterized `WHERE` + `ORDER BY` into `staged_path(dest)` as UTF-8 BOM CSV with `spreadsheet_safe_cell()` on every header/cell, rejecting symlinks/game dirs (`PrincessConnectReDive_Data`, `priconner_data`, `UnityPlayer.dll`, `GameAssembly.dll`) and enforcing no-clobber when `overwrite=False`.
5. **`export_rows_to_csv(destination, columns, rows, *, overwrite=False) -> int`:** Same atomic formula-hardened CSV writer for SQL Console results (already bounded to `MAX_SQL_CONSOLE_ROWS = 5_000`).
6. **`find_value_references(db_path, column_name, value, *, exclude_table=None, max_tables=64, cancel_event=None) -> tuple[ValueReferenceHit, ...]`:**
   - Scans ordinary tables having `column_name` (case-insensitive), checking column declared affinity (`"INT" in col_type.upper()`) so integer values bind as `int` directly on `WHERE "col" = ?` (preserving SQLite index speed across 380 tables!), excludes `exclude_table`, sorts by `(-match_count, table_name)`.
7. **`global_search_tables(db_path, query, *, max_tables=64, cancel_event=None) -> tuple[GlobalSearchHit, ...]`:** Rejects blank `query`; scans non-empty ordinary tables across non-BLOB columns for parameterized `LIKE ? ESCAPE '!'` (plus exact integer match on `*_id`/`id` if `query.isdigit()`), sorted by `(-match_count, table_name)`.
8. **`execute_readonly_sql(db_path, sql, *, max_rows=MAX_SQL_CONSOLE_ROWS, cancel_event=None) -> SqlQueryResult`:** Strips whitespace and one trailing `;`; rejects empty or multi-statement SQL (lexer ignoring `;` inside `'...'`, `"..."`, `--...\n`, `/*...*/`); runs under `strict_authorizer=True`; fetches `max_rows + 1` to compute `truncated` and `elapsed_ms`.
9. **`build_character_map(db_path, query, *, alias_catalog=None, cancel_event=None) -> CharacterMapResult`:**
   - Dynamically inspects `PRAGMA table_info("unit_data")`.
   - Resolves `query` via: (a) exact integer `unit_id`, (b) case-insensitive match on available name/kana columns (`unit_name`, `unit_name_jp`, `kana`), (c) optional `alias_catalog.resolve(query)` Romaji/EN alias lookup.
   - Computes `prev_unit_id` / `next_unit_id` from sorted `unit_data.unit_id`.
   - Builds sections dynamically from tables present in the active DB (`400`-ID chunking on `IN (...)`, dynamic `^action_\d+$` discovery on `skill_data`):
     - `Basic Info` (`unit_data`)
     - `Profile` (`unit_profile` + optional `unit_profile_display_override` if present)
     - `Skills` (`unit_skill_data` matching `_SLOT` skill columns + optional `unit_skill_data_rf` → `skill_data` → `skill_action`)
     - `Stories` (`story_detail` where `requirement_id = unit_id` if column exists, plus `chara_story_status` if present)
     - `Comments` (`unit_comments`)
     - `Room Comments` (`room_unit_comments` or singular fallback `room_unit_comment`)
     - `Unique Equipment` (`unit_unique_equip` / `unit_unique_equipment` → `unique_equipment_data` + optional `unique_equipment_enhance_rate`, inspecting `equip_id` vs `equipment_id` dynamically)
   - Attaches `related_tables = find_value_references(db_path, "unit_id", str(unit_id), exclude_table="unit_data", cancel_event=cancel_event)`.

---

## 3. Detailed View Specification (`src/ui/db_browser_tab.py`)

### 3.1 Frozen Requests & Layout (`980x680` @ `tk scaling 2.0`, `~956x331` Inner Viewport Safe)
- Frozen requests: `DbTableQueryRequest`, `DbSqlRequest`, `DbCharacterMapRequest`, `DbTableExportRequest`.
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
         - Top pane (`weight=3`): `data_tree` (`height=5`, vertical + horizontal scrollbars, heading click toggles sort, generation-guarded 200-row batched rendering).
         - Bottom pane (`weight=1`): compact read-only `row_detail_text` (`height=3`, `state="disabled"`) populated from `full_rows[row_idx]` (so hidden columns stay inspectable!).
    2. **`SQL Console`:**
       - `sql_text` (`height=4`, `<Control-Return>` runs query)
       - Compact toolbar: `btn_run_sql` (`"Run SQL"`, `style="Primary.TButton"`), `sql_history_combo` (`width=20`, last 20 queries), `btn_export_sql_csv` (`"CSV..."`), `sql_status_label` (`width=1`, expanding).
       - `sql_tree` (`height=5`, vertical + horizontal scrollbars, batched rendering).
    3. **`Character Map`:**
       - Top strip: `Unit:` `char_query_entry` (`width=16`, `<Return>`), `btn_load_char` (`"Load"`), `btn_prev_char` (`"‹"`), `btn_next_char` (`"›"`), optional `btn_export_unit_jsonl` (`"Export JSONL..."`, enabled when a unit is loaded AND `on_export_unit_jsonl` is provided).
       - Horizontal `ttk.Panedwindow`: left `char_detail_text` (`weight=3`, scrollable read-only sections), right `related_tables_tree` (`weight=1`, double-click jumps to `Table` filtered by `unit_id=<id>`).
- **Popups (`Quick Find`, `Global Search`, `Follow Value`, `Schema`) & Busy Safety:**
  - Tracked in `self._aux_windows`, all transient with `<Escape>` close; `close_aux_windows()` destroys any open popups safely.
  - Every popup action closes its popup FIRST before invoking the query callback, and `src/gui.py::_set_busy(True)` calls `self._db_browser_tab_ui.close_aux_windows()` before walking widgets so zero ephemeral `Toplevel` widgets ever get captured in `_busy_widget_states`!
- **Direct 90 ms `HoverTooltip`s** on key buttons (zero leak into `app._explicit_widget_tooltips`).
- **Complete A-17 `dispose()` + `<Destroy>`:** cancels timers, detaches all `_trace_bindings`, calls `close_aux_windows()`, clears cached rows/tables.

---

## 4. Detailed Wiring in `src/gui.py`

1. **`_build_tab_metadata()` + `_fit_metadata_search_tab()`:**
   - Host `self._metadata_notebook = ttk.Notebook(metadata_host, style="Section.TNotebook")`.
   - Sub-tab `0` (`"Search"`, default): existing `self._metadata_tab_ui`, trimmed via `_fit_metadata_search_tab(self._metadata_tab_ui)` (padding `10 -> (6, 4)`, `body` `pady=(4, 0)`) so its footer stays 100% mapped & unclipped at `980x680` @ `tk scaling 2.0` (`956x331` shell viewport).
   - Sub-tab `1` (`"DB Browser"`): `self._db_browser_tab_ui`.
   - Keep `self.metadata_tab = metadata_host`, `self.notebook.add(metadata_host, text="Metadata")`, and preserve EVERY existing `self.metadata_*` attribute alias on `KyoukaAssetExplorerApp`.
   - Add `"Search"` and `"DB Browser"` tooltips in `_notebook_tooltip_text()`.
   - Lazy overview load on first tab switch to `"DB Browser"` when DB is available and not busy (zero startup scan).
2. **Worker Dispatch (`_DbBrowserOutcome`) & Busy/Close Hooks:**
   - Extend `_handle_ui_event("done", ...)` late-cancel guard to `(_AtlasOutcome, _BundleRenameOutcome, _DbBrowserOutcome)`.
   - In `_set_busy(True)`: call `self._db_browser_tab_ui.close_aux_windows()` BEFORE walking widget states.
   - Lazily import `src.db_browser` inside worker functions; resolve active DB via `get_master_db_path(self.settings)`.
   - Pass `alias_catalog=AliasCatalog()` lazily inside `build_character_map` worker.
   - Sync `set_db_available(available)` & clear `self._db_browser_loaded_path` in `_set_metadata_availability(available)`.
   - Bind `<Control-k>` / `<Control-K>` on `self.root` returning `"break"` ONLY when `Metadata` → `DB Browser` is active and not busy (else return `None`).
   - Dispose `self._db_browser_tab_ui` in `_on_close()`.

---

## 5. Marathon Checkpoint & Deferred Verification Notes

- **Smart Agent (Track 2 Coding Only — in `D:\Kyouka-renamer-b`):**
  1. First rename branch (`git branch -m feat/marathon-renamer-m01-m02`) and commit Track 1's existing uncommitted PR B files locally (`checkpoint(1/3): Wishlist PR B BundleRenamerDialog`).
  2. Implement Sections 2–4 cleanly (freely critiquing/fixing real live-source seams inline, NO `/plan` mode).
  3. Run ONLY `py -3.12 -m py_compile src/db_browser.py src/ui/db_browser_tab.py src/gui.py`.
  4. Create local checkpoint commit `checkpoint(2/3): M-01 read-only Master DB browser and Character Map` (do NOT push, do NOT write/run tests).
  5. Publish `D:\A\Kyouka-Asset-Explorer-Beta\Reports\2026-12-28-m-01-implementation-report.md` (on `main` of `D:\A`) ending with `[HANDOFF: READY FOR TRACK 3 (M-02) — TESTS DEFERRED]`.
- **Chores / Tester Agent (End of Marathon):** Authors `tests/test_db_browser.py` and `tests/test_db_browser_tab.py` (including `980x680` @ `tk scaling 2.0` full-shell `956x331` verification for BOTH `Search` and `DB Browser`, authorizer denial, multi-statement rejection, `room_unit_comment` fallback, `unit_skill_data_rf`, streaming multi-page CSV export, G-09 AST, zero-JP, and `build_sqlite_file_uri` AST check).
