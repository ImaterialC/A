# Marathon Track 2 of 3 — `M-01` Master DB Browser & Character Map · 2026-12-28

Implements [M-01 Rev 3](../Plans/2026-12-28-m-01-master-db-browser-plan.md) (`3fcf5a81`) under [Marathon Coordination Plan Rev 2.2](../Plans/2026-12-28-marathon-pr-b-m01-m02-plan.md) (`5f69e578`).

## Worktree & Local Checkpoints (No Source Push)

- **Active worktree & branch:** `D:\Kyouka-marathon` on `feat/marathon-renamer-m01-m02` (confirmed with user because `feat/marathon-renamer-m01-m02` already existed and was checked out in `D:\Kyouka-marathon` at `7a94846a` per `ca63c23`; `D:\Kyouka-renamer-b` and `D:\Kyouka-Asset-Explorer-Beta` were left untouched).
- **Checkpoint 1/3 (Track 1 — Wishlist PR B):** `7a94846ae1b318f49e5b833c25590c956d5f9920` — `checkpoint(1/3): Wishlist PR B BundleRenamerDialog`
- **Checkpoint 2/3 (Track 2 — `M-01`):** `90cc31c2594d8cd09e97125f990034b8ced7c691` — `checkpoint(2/3): M-01 read-only Master DB browser and Character Map`
- **Track 2 files (strict 3-file scope):**
  - `[NEW]` `src/db_browser.py`
  - `[NEW]` `src/ui/db_browser_tab.py`
  - `[MODIFY]` `src/gui.py` (+404 / -4)

## Public Contracts

### `src/db_browser.py` (stdlib + `sqlite3` + `.path_safety.build_sqlite_file_uri`, `.config.staged_path`, `.translation_export.spreadsheet_safe_cell`)

- **Constants:** `PAGE_SIZE_CHOICES = (50, 100, 250, 500, 1000)`, `DEFAULT_PAGE_SIZE = 100`, `MAX_SQL_CONSOLE_ROWS = 5_000`, `MAX_SQL_HISTORY = 20`, `MAX_CSV_EXPORT_ROWS = 100_000`, `DEFAULT_PROGRESS_TICK_LIMIT = 5_000_000`, `MAX_CELL_PREVIEW_CHARS = 500`
- **Exceptions:** `DbBrowserCancelled(RuntimeError)`, `DbBrowserQueryError(ValueError)`
- **Frozen Models:** `TableSummary`, `DbOverview`, `TableColumnSchema`, `TableSchemaInfo`, `TablePageResult`, `ValueReferenceHit`, `GlobalSearchHit`, `SqlQueryResult`, `CharacterMapSection`, `CharacterMapResult`
- **Functions:**
  - `parse_column_filter_text(text, valid_columns=None) -> tuple[tuple[str, str], ...]`
  - `parse_column_filter_clause(column, expr, *, col_type="") -> tuple[str, tuple[Any, ...]]`
  - `inspect_database_overview(db_path, *, cancel_event=None) -> DbOverview`
  - `get_table_schema(db_path, table_name, *, cancel_event=None) -> TableSchemaInfo`
  - `query_table_page(db_path, table_name, *, page=0, page_size=100, search="", column_filters=None, sort_column=None, sort_desc=False, hide_empty_cols=False, cancel_event=None) -> TablePageResult`
  - `export_table_query_to_csv(db_path, table_name, destination, *, search="", column_filters=None, sort_column=None, sort_desc=False, columns=None, overwrite=False, max_rows=100_000, cancel_event=None) -> int`
  - `export_rows_to_csv(destination, columns, rows, *, overwrite=False) -> int`
  - `find_value_references(db_path, column_name, value, *, exclude_table=None, max_tables=64, cancel_event=None) -> tuple[ValueReferenceHit, ...]`
  - `global_search_tables(db_path, query, *, max_tables=64, cancel_event=None) -> tuple[GlobalSearchHit, ...]`
  - `execute_readonly_sql(db_path, sql, *, max_rows=5_000, max_ticks=5_000_000, cancel_event=None) -> SqlQueryResult`
  - `build_character_map(db_path, query, *, alias_catalog=None, cancel_event=None) -> CharacterMapResult`

### `src/ui/db_browser_tab.py` (strict G-09: `.palette` & `.tooltips` only)

- **Frozen Requests:** `DbTableQueryRequest`, `DbSqlRequest`, `DbCharacterMapRequest`, `DbTableExportRequest`, `DbSqlExportRequest`
- **Controller:**
  ```python
  DbBrowserTab(
      parent,
      *,
      on_refresh_overview,
      on_query_table,
      on_load_schema,
      on_find_references,
      on_global_search,
      on_run_sql,
      on_load_character,
      on_export_table_csv,
      on_export_sql_csv,
      on_export_unit_jsonl=None,  # Ready seam for Track 3 (M-02)
      pick_save_file=None,
      notify_info=None,
      notify_error=None,
      colors=COLORS,
  )
  ```
- **Public Methods / Properties:** `is_disposed`, `set_db_available(available)`, `set_overview(overview)`, `set_table_page(result)`, `show_schema_popup(schema)`, `show_value_references_popup(column_name, value, hits)`, `show_global_search_popup(query, hits)`, `set_sql_result(result, *, executed_sql="")`, `set_sql_error(message)`, `set_character_map(result)`, `set_status_error(message)`, `open_quick_find()`, `close_aux_windows()`, `dispose()`

### `src/gui.py` Integration

- `_build_tab_metadata()` hosts `MetadataTab` (`"Search"`, index `0`, trimmed by `_fit_metadata_search_tab`) and `DbBrowserTab` (`"DB Browser"`, index `1`) inside `self._metadata_notebook` (`Section.TNotebook`), keeping `self.metadata_tab = metadata_host` and preserving all existing `self.metadata_*` attribute aliases.
- `_DbBrowserOutcome` added to `_handle_ui_event("done", ...)` late-cancel tuple alongside `_AtlasOutcome` and `_BundleRenameOutcome`.
- `_set_busy(True)` calls `self._db_browser_tab_ui.close_aux_windows()` before walking widgets/Toplevels.
- Lazy `.db_browser` import inside background workers; lazy overview load on first visit to `Metadata -> DB Browser` (invalidated in `_set_metadata_availability` and tracked by `(path, mtime_ns, size)`).
- `<Control-k>` / `<Control-K>` bound on `self.root` returning `"break"` only when `Metadata -> DB Browser` is active and idle (else `None`).
- `_notebook_tooltip_text()` covers `"Search"`, `"DB Browser"`, `"Table"`, `"SQL Console"`, and `"Character Map"`.
- `_on_close()` disposes `self._db_browser_tab_ui`.

## Live Audit Refinements Made Inline

1. **Worktree continuity:** Reconciled live `D:\Kyouka-marathon` (`7a94846a`, `feat/marathon-renamer-m01-m02`) vs earlier uncommitted `D:\Kyouka-renamer-b` with user confirmation before editing.
2. **`ttk.Panedwindow` option safety:** Avoided invalid `minsize=` argument on `ttk.Panedwindow.add()` (which raises `TclError` on ttk); sized the left sidebar cleanly via frame width + column `minwidth`s.
3. **Arbitrary SQL Console headers:** Used synthetic Treeview column IDs (`c0..cN`, `s0..sN`) with real display headings so expressions like `COUNT(*)`, spaces, or duplicate aliases never break `ttk.Treeview`.
4. **Column filter expressiveness:** `parse_column_filter_text` returns `tuple[tuple[str, str], ...]` (allowing multi-clause range filters like `unit_id>=100101; unit_id<=100501`) and normalizes `=null` / `!=null` / `null` / `!null` to `IS NULL` / `IS NOT NULL`; `query_table_page` and `export_table_query_to_csv` accept `Mapping | Sequence[tuple] | str | None`.
5. **Character Map AliasCatalog resolution:** Worker lazily loads `AliasCatalog.from_sqlite(db_path)` (falling back to `AliasCatalog()`), enabling both Layer 1 live Kana->Romaji and Layer 2 curated aliases, and tolerates mock `resolve(query)` signatures without `prefer_character`.
6. **High-DPI `Metadata -> Search` footer preservation:** `_fit_metadata_search_tab()` trims container padding and sets `tab.tree` / `tab.detail_text` height to `4` so `MetadataTab`'s footer remains mapped/unclipped in `956x331` at `980x680` @ `tk scaling 2.0` without modifying `src/ui/metadata_tab.py`.
7. **Atomic no-clobber CSV commit:** Uses `staged_path()` + `os.link()` (with `lexists` fallback on filesystems without hardlink support) when `overwrite=False`, blocking symlinks/reparse points and game directories on all path segments.

## Verification Status (Deferred Until After Track 3)

- **PASS (exit 0):** `py -3.12 -m py_compile src/db_browser.py src/ui/db_browser_tab.py src/gui.py`
- **UNVERIFIED / DEFERRED:** Unit tests (`tests/test_db_browser.py`, `tests/test_db_browser_tab.py`), native Windows Tk `980x680` @ `tk scaling 2.0` smoke for `Metadata -> Search` and `Metadata -> DB Browser`, Ruff, G-09 / zero-JP / `build_sqlite_file_uri` AST guards, full discovery, version bump, and source docs.

[HANDOFF: READY FOR TRACK 3 (M-02) — TESTS DEFERRED]
