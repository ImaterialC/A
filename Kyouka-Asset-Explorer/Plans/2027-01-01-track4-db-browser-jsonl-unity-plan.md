# Implementation Plan — Marathon Track 4 of 6 (Rev 3 — Ultra-Surgical Precision)
## M-01/M-02 DB Browser & Unit JSONL Identity + Unity/Parser G-07, Pre-Read Bounds, Story Strictness & Cache/Layout Safety (`S02` + `S04`)

- **Target Repository:** `ImaterialC/Kyouka-Asset-Explorer`
- **Active Marathon Worktree & Branch:** `D:\Kyouka-audit-marathon` · `fix/v1-1-7-audit-remediation-marathon`
- **Verified Parent Checkpoint:** Track 3 `checkpoint(3/6)` @ `00e1ef520c49c9887de7f84af786234ae28fda24` (handoff `ImaterialC/A` @ `f5243931`, `Kyouka-Asset-Explorer/Reports/2027-01-01-track3-implementation-report.md`). Leave `D:\Kyouka-Asset-Explorer` untouched.
- **Audit Evidence Closed by Track 4:**
  - `S02`: `GPT S02-01`..`S02-08`, `Qwen H-01`, `M-01`..`M-04`, `L-01`, `L-02`, `L-04`..`L-06`.
  - `S04`: `GPT S04-01`..`S04-06`, `Qwen M-1`..`M-3`, `M-5`..`M-7`, `H-2` (balanced without weakening A-11), `L-1`, `L-3`, `L-4`, `L-6`.
- **Explicitly Excluded / By-Design (Do NOT Change):**
  - `Qwen S04 M-4` (`AssetInventory.has_current_text_scan()` returning `False` for `"partial"` scans): **BY-DESIGN** (`docs/ledger/UNITY_PIPELINE.md` explicitly mandates fail-closed for `partial`/`failed` scans).
  - `src/translation_export.py` **pure-stdlib zero-internal-import leaf contract** (`tests/test_unit_jsonl_export.py::test_translation_export_is_pure_stdlib`).
  - `src/ui/db_browser_tab.py` **strict G-09 isolation** (stdlib + `tkinter` + `.palette` + `.tooltips` ONLY; zero `sqlite3`, `src.gui`, `src.config`, `src.db_browser`, `UnityPy`, `PIL`, `pystray`).
  - `INDEX_FORMAT_VERSION = 6` in `src/bundle_content_index.py` (do NOT bump to `7` — validate `local_sha256` cleanly inside v6 `lookup()`).
  - `tests/test_typetree_provider.py::test_same_stamp_provider_rewrite_refreshes_definitions` (A-11) — MUST stay green.
  - Do NOT rewrite `monobehaviour_extractors.py` (2,500L) or unify all 3 Unity readers in this bugfix track (Wave 4 P3).
  - Do NOT author/run `unittest`/`pytest` suites, bump `1.1.7`, edit root docs, or push/PR (deferred to Final Chores Session).

---

## 0. Seventeen Live-Source Traps & Exact Invariants Locked in Rev 3

Every seam below was verified verbatim against live commits (`da5552f6`, `c20f5d21`, `31008209`, `bb169ff7`, `239149a9`, `a0ac42d5`, `ea2f140a`, `11e1563f`, `4fabfa7b`):

1. **`src/translation_export.py` pure-stdlib leaf contract & shared export helpers (`S02-01`, `S02-02`, `L-02`, `L-05`):**
   - `tests/test_unit_jsonl_export.py` parses `src/translation_export.py` AST and forbids ANY `from src.*` / internal relative import; `src/db_browser.py` ALREADY imports from `.translation_export`.
   - **Lock:** House shared pure-stdlib `validate_export_destination(destination, *, overwrite: bool, label: str = "Output")` (rejecting empty/NUL, raw `".."` in `expanded.parts`, symlinks/reparse points, game dirs, directories, and pre-existing files when `overwrite=False`) and `commit_staged_export_file(tmp_path, dest, *, overwrite: bool)` inside `src/translation_export.py`, and reuse BOTH in `src/db_browser.py` (removing duplicated `_validate_export_destination` / `_commit_staged_file` / `_is_redirect` / `_is_game_dir`).
   - Also add `handle.flush(); os.fsync(handle.fileno())` before `commit_staged_export_file(...)` inside BOTH `db_browser.export_table_query_to_csv()` and `db_browser.export_rows_to_csv()`!
2. **True atomic no-clobber promotion on BOTH Windows and POSIX (`S02-01`, `S02-02`):**
   - Inside `commit_staged_export_file(tmp_path: Path, dest: Path, *, overwrite: bool)`:
     - When `overwrite=True`: re-verify `not _is_redirect(dest)` and `not (os.path.lexists(dest) and dest.is_dir())` immediately before `os.replace(tmp_path, dest)`.
     - When `overwrite=False` and `os.name == "nt"`: call `os.rename(tmp_path, dest)` (atomic fail-if-exists on Win32 — never call `os.link` first on Windows where FAT32/exFAT falls through!).
     - When `overwrite=False` and `os.name != "nt"`: try `os.link(tmp_path, dest)` then `tmp_path.unlink(missing_ok=True)`. On `FileExistsError`, re-raise. ONLY on unsupported-hardlink `OSError` (`exc.errno in {errno.EPERM, errno.EXDEV, errno.EOPNOTSUPP, errno.ENOSYS, errno.ENOTSUP, errno.EINVAL}`): reserve `dest` via kernel-atomic **`os.open(dest, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_BINARY", 0), 0o600)`**, stream-copy from `tmp_path` in 1 MiB chunks, `flush` + `os.fsync`, close, and `tmp_path.unlink(missing_ok=True)` (on copy exception before completion: close and `dest.unlink(missing_ok=True)`). **NEVER** fall back to `os.path.lexists(dest)` + `os.replace()`.
3. **CSV negative numbers WITHOUT breaking `spreadsheet_safe_cell()` formula tests (`Qwen M-01`, `L-01`):**
   - `tests/test_translation_export_formats.py` asserts `spreadsheet_safe_cell("-...")` prefixes string formula markers while leaving numeric `int`/`float` untouched. Live `db_browser.py:846` broke `-5` ONLY because it called `_format_cell_full(cell)` (turning `int(-5)` into `"-5"`) BEFORE `spreadsheet_safe_cell()`.
   - **Lock:** Extend `_SPREADSHEET_FORMULA_PREFIX_RE` in `src/translation_export.py` with Unicode Cf format chars (`\u200b\u200c\u200d\u200e\u200f\u2060\u2066-\u2069`) while keeping `spreadsheet_safe_cell()`'s string prefix behavior intact. In `src/db_browser.py`, add `_csv_safe_cell(value: Any) -> str` returning `str(value)` directly when `isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)`, else `spreadsheet_safe_cell(_format_cell_full(value))`. Use `_csv_safe_cell(cell)` in `export_table_query_to_csv()` and `export_rows_to_csv()` (keeping headers on `spreadsheet_safe_cell`).
4. **Unit JSONL BLOB-PK separation (zero BLOB leakage into `context`) + injective composite/`rowid` keys (`GPT S02-03`, `S02-04`, `Qwen H-01`, `L-06`):**
   - In `src/master_db_translation.py::_emit_table_rows`:
     - Keep `col_names = [str(c["name"]) for c in non_blob_cols]` STRICTLY for `display_dict` (Japanese text scan, `_build_row_title`, and `build_translation_context` — NEVER put raw BLOB bytes into `display_dict` or `context`!).
     - Fetch `extra_pk_cols = [c for c in pk_cols if c not in col_names]` separately in `SELECT` and build `pk_row_dict` (combining `display_dict` + `extra_pk_cols`) solely for `_build_record_key(...)`.
     - If `not pk_cols and "id" not in col_names`: query `SELECT sql FROM sqlite_master WHERE type = 'table' AND name = ?`; unless `re.search(r"\bWITHOUT\s+ROWID\b", create_sql, re.IGNORECASE)`, pick the first unshadowed alias in `("_rowid_", "rowid", "oid")` not in `{str(c["name"]).casefold() for c in col_infos}`, select it, pass `rowid=rid` to `_build_record_key(...)`, AND order by that `rowid` alias in `_order_by_clause(...)`!
     - In `_build_record_key(pk_cols, pk_row_dict, *, rowid=None)`:
       - Fast readable path: when `pk_cols` is non-empty and ALL PK values are non-bool `int`, return `",".join(f"{col}={pk_row_dict[col]}" for col in pk_cols)` (100% compatible with existing readable keys like `"unit_id=103601,id=1"`!).
       - General injective path (any str / None / float / bytes / bool / mixed PK): encode each component as `f"{col}={tag}:{encoded}"` with explicit type tags (`null`, `i:<int>`, `f:<float.hex()>`, `b:<len>:<sha256_16>`, `s:<pct_escaped>` escaping `%`→`%25`, `,`→`%2C`, `=`→`%3D`, `:`→`%3A`). Zero collisions across commas, equals, `None` vs `"None"`, `1` vs `"1"`, or distinct BLOBs!
   - In `export_unit_translation_jsonl()`: call `out_path = validate_export_destination(destination, overwrite=overwrite, label="JSONL output")` **BEFORE** opening `MDB(validated_db)`, and return that validated absolute `out_path` in `UnitJsonlExportReport.output_path`!
   - In `iter_unit_translation_entries()` `chara_story_status` (`L848-858`): preserve `has_text` check, match `db_browser.py:1750-1771` (`"unit_id"` first, else all `^chara_id_(\d+)$` sorted numerically with `chara_ids = [uid]` + (`[uid // 100]` if `uid >= 100_000` else `[]`)).
5. **`src/db_browser.py::_open_readonly_db` — `PRAGMA trusted_schema = OFF` & wall-clock `timeout_seconds` (`S02-07`):**
   - Immediately after `PRAGMA query_only = ON`, execute `PRAGMA trusted_schema = OFF` (before installing `set_authorizer`).
   - Add `timeout_seconds: float | None = 30.0` alongside `max_ticks` in `_open_readonly_db` and thread `timeout_seconds` through `execute_readonly_sql()`. Compute `deadline = time.monotonic() + timeout_seconds` when `timeout_seconds is not None`; inside `_progress()`, check `deadline` every 64 ticks (`(state["ticks"] & 63) == 0`) while keeping exact `state["ticks"] > tick_limit` intact (`max_ticks=1` tests stay instant!).
6. **`src/db_browser.py::_build_skills_sections()` list-valued maps + `seen_sa` variant bug (`S02-05`):**
   - Change `skill_by_id` and `sa_by_id` to `dict[int, list[dict[str, Any]]]`.
   - Iterate ALL records in `skill_by_id.get(sid) or [{}]` (emitting a concise warning if `len(variants) > 1`).
   - **CRITICAL:** Do NOT key `seen_sa` on `(sid, aid)` alone (that would still drop the 2nd `skill_action` variant!). Deduplicate pairs via `for sid, aid in dict.fromkeys(skill_action_links):` and emit EVERY `rec` in `sa_by_id.get(aid, ())` (logging a warning if `len(sa_by_id[aid]) > 1`)!
7. **`src/db_browser.py` deterministic default `ORDER BY` + untyped-column reference search (`Qwen M-04`, `L-04`):**
   - `_build_order_by(conn, table_name, col_schemas, sort_column, sort_desc)`: when `sort_column is None`, default to declared PK columns (`pk > 0` sorted by `pk`, ASC); if no declared PK and table is NOT `WITHOUT ROWID`, default to the first unshadowed alias in `("_rowid_", "rowid", "oid")` ASC!
   - `_find_value_references_conn`: when `not matched_col.col_type.strip()` and `parsed_int is not None`, execute `WHERE {quoted_col} = ? OR {quoted_col} = ?` with `(parsed_int, value_text)` so untyped columns match both integer and text storage classes (`L-04`).
8. **`src/ui/db_browser_tab.py` Follow Value `exact_column_filter` (preventing double-parse!) + full-column CSV + Quick Find trace cleanup (`M-02`, `M-03`, `S02-08`):**
   - Add `exact_column_filter: tuple[str, str] | None = None` to `DbTableQueryRequest`, `DbTableExportRequest`, `query_table_page()`, `export_table_query_to_csv()`, and `_build_table_where()` (when set, bind directly as a parameterized predicate bypassing `parse_column_filter_text` — matching int affinity if `_parse_int_strict` succeeds, else exact `CAST(col AS TEXT) = ?` or `IS NULL` if needed).
   - In `DbBrowserTab`: store `self._exact_column_filter: tuple[str, str] | None = None` and watch `self.col_filter_var` via `_watch` (guarded by `self._suppress_col_filter_edit`) so ANY manual edit clears `self._exact_column_filter = None`. When `show_value_references_popup` jumps via `_open_table(..., exact_column_filter=(target_col, value))`, display a readable preview in `col_filter_var` under `_suppress_col_filter_edit = True`, and in `_dispatch_table_query()` & `_export_table_csv()` pass `column_filter_text=""` whenever `self._exact_column_filter is not None` so `db_browser.py` never re-parses the display preview!
   - In `DbBrowserTab._export_table_csv()`: ALWAYS pass `visible_columns=None` (full columns across pages; never drop page-1 hidden 0/empty columns).
   - In `DbBrowserTab`: add `self._aux_traces: dict[str, list[tuple[tk.Variable, str]]] = {}`; record `open_quick_find`'s `(query_var, trace_token)` under `"quick_find"` and detach+clear in BOTH `_close_aux_window(key)` AND `_create_aux_window`'s `_on_destroy` handler!
9. **`src/gui.py` surgical boundary (4 lines ONLY):**
   - Forward `exact_column_filter=request.exact_column_filter` ONLY in `_dispatch_db_browser_table_page()` and `_dispatch_db_browser_export_table_csv()`. Leave all other `src/gui.py` fixes strictly to Track 6!
10. **`src/parser_lab.py` G-07 pre-`UnityPy.load()` chokepoint (`GPT S04-01`, `Qwen M-1`):**
    - Import `_validate_unity_bundle_input` from `.asset_bundle` and call it at the start of `_inspect_unity_bundle()` BEFORE `unitypy.load(str(path))`. On `ValueError`, add a `"failed"` stage (e.g. `unitypy_load` with the `"non-Unity"` error message) and return immediately — `UnityPy.load()` is NEVER invoked on SQLite/Coneshell/CDB files renamed to `.unity3d`/`.asset`!
11. **Pre-read `obj.byte_size` gating across all 3 Unity readers preserving each reader's exact contract (`GPT S04-02`, `Qwen M-2`):**
    - Add mock-safe helper `_object_declared_byte_size(obj: Any) -> int | None`: returns `raw` ONLY when `isinstance(raw, int) and not isinstance(raw, bool) and raw > 0` (so `FakeUnityObject` mocks without `byte_size` keep working!).
    - In `src/asset_bundle.py::inspect_bundle_details()`: before `obj.read()` for `TextAsset`, if `declared = _object_declared_byte_size(obj)` and `raw_text_bytes + declared > max_japanese_text_bytes`, raise **`BundleInspectionLimitError`** immediately (matching `UNITY_PIPELINE.md` fail-closed contract without calling `obj.read()`!).
    - In `src/unity_text_export.py::export_unity_bundle_texts()`: before `obj.read()` for `TextAsset`, if `declared` exceeds `limits.max_raw_text_bytes_per_bundle - bundle_raw_text_bytes`, skip `obj.read()`, mark `bundle_status = "partial"`, and record `"max_raw_text_bytes"`!
    - In `src/parser_lab.py::_inspect_unity_bundle()`: extend the existing Story-only `byte_size` preflight (`L451-530`) so ANY oversized `TextAsset` (even non-Story!) exceeding the remaining 64 MiB raw TextAsset budget is skipped before `obj.read()`, marking `object_payload_read` + `text_decode_extraction` `"partial"` while preserving Story-specific `story_text_assets` counters!
12. **`src/story_deserializer.py` strict negative length & explicit bounds (`GPT S04-03`, `Qwen L-1`):**
    - In `deserialize_story_raw(bytes_, *, max_commands: int | None = 100_000, max_arguments: int | None = 2_000_000)` and `deserialize_story(...)`:
      - Separate `if length == 0: break` from `if length < 0: raise ValueError(...)`!
      - Enforce `max_commands` and `max_arguments` (raising `ValueError` if exceeded), so `BundleFile._extract_text()` routes both negative-length corruption and pathological payloads safely into `.raw` fallback!
13. **`src/files/bundle_file.py` payload-aware `is_storydata()` & honest `.raw` collision message (`Qwen M-7`, `L-3`):**
    - Add optional `payload: Any = None` to `BundleFile.is_storydata(self, payload: Any = None) -> bool` forwarding `payload=payload` into `classify_text_asset_name(self.raw_name, self._parent_bundle_name, payload=payload)`.
    - Inside `_extract_text()`: call `self.is_storydata(payload=self.script)` so a JSON TextAsset named `storydata_*` extracts cleanly as UTF-8 JSON/text instead of failing Story binary deserialization! (Verify `BundleFile.extention` / `extract()` target naming remains consistent for lazy pre-read `.json` vs `.txt`!)
    - Fix `.raw` double-collision message (`L-3`): when `fallback_path.exists()` and `not overwrite`, check whether existing bytes equal `raw_bytes` before claiming `"original bytes were preserved at ..."`; if different bytes occupy `fallback_path`, report explicitly that preservation was skipped to avoid overwriting a different file!
14. **`src/unity_text_export.py` total scan-entry budget & stage-file cleanup ordering (`GPT S04-04`, `S04-06`, `Qwen L-6`):**
    - Add `max_scan_entries: int = 100_000` to `UnityExportLimits`. Increment `scanned_entries` for every visited entry BEFORE adding to `source_canonicals`/`source_dev_inos`; stop walking and record `discovery_truncated = True` + warning when `scanned_entries >= limits.max_scan_entries`, and only retain non-Unity canonical paths when needed for output-alias collision.
    - In `export_unity_bundle_texts()` (`L1659-1672`): append `coverage_stage` and `report_stage` to `staged_all` **immediately** after `_create_stage_file()` (before write/flush/fsync), and keep pre-promotion verification inside the cleanup `try:` block.
15. **`src/bundle_content_index.py` v6-safe `local_sha256` lookup validation (`GPT S04-05`):**
    - Keep `INDEX_FORMAT_VERSION = 6`. Inside `lookup()`: whenever caller passes a non-empty valid 64-hex `local_sha256`, ALWAYS require `str(entry.get("local_sha256", "") or "").strip().casefold() == normalized_sha256`, even when `manifest_content_md5` is also present!
16. **`src/asset_inventory.py` local-only path disambiguation (`Qwen M-3`, keeping `M-4` by-design):**
    - Keep `has_current_text_scan()` fail-closed for `"partial"` (`M-4` is by-design).
    - Add optional `local_path: Path | str | None = None` to `contains_bundle()` and `has_current_text_scan()`: when `truth_version == 0 and not manifest_name and local_path is not None`, also require `local_path` equality so `dir1/storydata_1.unity3d` and `dir2/storydata_1.unity3d` never collide on local-only rows!
17. **`src/derivative_layout.py` & `src/typetree_provider.py` (`Qwen M-6`, `L-4`, `H-2`, `M-5`):**
    - `derivative_layout.py`: match `owner == prefix or owner.startswith(prefix + "|")` in `claimed_paths_for_source_prefix()`, and delegate un-preclaimed `persist_claim=True` calls in `DerivativeLayoutSession.resolve_and_claim()` through `self.preclaim_batch(...)`.
    - `typetree_provider.py`: **KEEP** `_digests_match()` in `load_typetree_provider()` (preserving A-11 `test_same_stamp_provider_rewrite_refreshes_definitions`), remove the redundant second `_digests_match()` inside `_create_generator_with_warnings()` when already verified during `load_typetree_provider()`, and expose effective DummyDll Unity version cleanly on attachment/reporting (`M-5`).

---

## 1. Files Strictly in Scope (Track 4 of 6)

- **S02 (M-01 / M-02):** `src/translation_export.py`, `src/master_db_translation.py`, `src/db_browser.py`, `src/ui/db_browser_tab.py`, `src/gui.py` *(ONLY 4 lines forwarding `exact_column_filter` in `_dispatch_db_browser_table_page` & `_dispatch_db_browser_export_table_csv`)*
- **S04 (Unity / Extractors / Caches):** `src/parser_lab.py`, `src/asset_bundle.py`, `src/files/bundle_file.py`, `src/story_deserializer.py`, `src/unity_text_export.py`, `src/asset_inventory.py`, `src/bundle_content_index.py`, `src/derivative_layout.py`, `src/typetree_provider.py`

**Strictly OUT OF SCOPE for Track 4:**
- `src/metadata_catalog.py`, `src/metadata_asset_links.py`, `src/preset_*`, `src/cli.py`, `src/cdn_explorer_tree.py`, `src/glossary.py`, `src/ui/*` (except `src/ui/db_browser_tab.py`), `tests/*`, version/doc bumps, `git push`, PR, or merge.

---

## 2. Open Critique & Alternative Solutions Space for Smart Agent (Senior AI Peer)

Smart Agent is explicitly encouraged to inspect live files in `D:\Kyouka-audit-marathon` and **challenge, simplify, or propose a cleaner solution** on any of these points:

1. **`export_rows_to_csv()` numeric strings (`Trap 3`):** SQL Console `SqlQueryResult.rows` currently stores strings (`tuple[tuple[str, ...], ...]`). Evaluate whether storing raw cells or safely passing plain finite numeric strings (`^-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?$`) unprefixed while keeping `"-SUM(1)"` prefixed is cleaner — without weakening `spreadsheet_safe_cell()` on formula-like strings!
2. **`DbBrowserTab._open_follow_value_picker` whitespace handling (`Trap 8`):** Live `db_browser_tab.py:1579` does `clean = val.strip()` and `db_browser.py:885` does `value_text = str(value).strip()`. Confirm whether preserving raw unstripped `val` for non-blank strings (so `" foo "` can be followed accurately via `exact_column_filter`) is cleanly compatible with `find_value_references()`.
3. **`BundleFile.extract()` extension for JSON named `storydata_*` (`Trap 13`):** Inspect live `src/files/bundle_file.py` around `extention` and `_extract_text()`: when a TextAsset named `storydata_meta` turns out to be JSON (not binary Story), verify whether its output extension (`.json`) is already consistent before and after `process_data()` without colliding with `preclaim_batch`.
4. **`BundleContentIndex.store(..., persist=True)` (`Qwen S04 H-1`):** Verify live `src/dataminer.py` calls to `content_index.store(` — confirm whether batch loops already pass `persist=False` + `save()` in `finally:`; only change if a real batch caller passes `persist=True`.
5. **`TypeTreeProvider` DummyDll cache re-hashing (`Trap 17`, `Qwen H-2`):** Inspect how `load_typetree_provider()` and `attach_to_environment()` interact in `asset_bundle.py`, `parser_lab.py`, and `unity_text_export.py` so eliminating the duplicate re-hash in `_create_generator_with_warnings()` never weakens A-11 `test_same_stamp_provider_rewrite_refreshes_definitions` (including if someone holds a `TypeTreeProvider` across mutations).
6. **`CommandId._missing_` (`Qwen L-2`):** Inspect `src/story_deserializer.py` live and confirm whether leaving `CommandId["UNKNOWN_300"]` alone avoids unbounded `_member_map_` growth or if a tiny clean adjustment is worthwhile.

---

## 3. Track 4 Completion & Checkpoint Contract (Tests Deferred)

1. Verify syntax & isolation hygiene ONLY (do NOT run `unittest` or `pytest`):
   - `py -3.12 -m py_compile` on every modified `.py` file in Track 4.
   - AST check confirming ZERO internal (`from .` / `src.`) imports in `src/translation_export.py` and strict G-09 isolation in `src/ui/db_browser_tab.py` (stdlib + `tkinter` + `.palette` + `.tooltips` ONLY).
   - Run `git diff --check` and confirm zero raw Japanese characters in all added/modified lines.
2. Create ONE clean local checkpoint commit in `D:\Kyouka-audit-marathon` on `fix/v1-1-7-audit-remediation-marathon` directly on top of Track 3 `checkpoint(3/6)` (`00e1ef52`):
   - `checkpoint(4/6): harden M-01/M-02 DB browser & JSONL identity, pure-stdlib atomic no-clobber, ParserLab G-07, and Unity extractor bounds`
   - Do **NOT** `git push`, open a PR, or merge.
3. Publish a concise handoff report to `D:\A\Kyouka-Asset-Explorer\Reports\2027-01-01-track4-implementation-report.md` (on `main` of `D:\A`) ending with `[HANDOFF: READY FOR TRACK 5 (S06+S07) — TESTS DEFERRED]`, recording local checkpoint SHA (`4/6`), changed files, decisions on §2 critique items, and the Remaining Verification checklist for the Final Chores Session.
