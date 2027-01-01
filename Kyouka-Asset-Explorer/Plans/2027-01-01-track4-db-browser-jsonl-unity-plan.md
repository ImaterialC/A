# Implementation Plan — Marathon Track 4 of 6 (Rev 2 — Ultra-Surgical Precision)
## M-01/M-02 DB Browser & Unit JSONL Identity + Unity/Parser G-07, Pre-Read Bounds, Story Strictness & Cache/Layout Safety (`S02` + `S04`)

- **Target Repository:** `ImaterialC/Kyouka-Asset-Explorer`
- **Active Marathon Worktree & Branch:** `D:\Kyouka-audit-marathon` · `fix/v1-1-7-audit-remediation-marathon` (continuing directly on top of Track 3 `checkpoint(3/6)`). Leave `D:\Kyouka-Asset-Explorer` untouched.
- **Audit Evidence Closed by Track 4:**
  - `S02`: `GPT S02-01`..`S02-08`, `Qwen H-01`, `M-01`..`M-04`, `L-01`, `L-02`, `L-04`..`L-06`.
  - `S04`: `GPT S04-01`..`S04-06`, `Qwen M-1`..`M-3`, `M-5`..`M-7`, `H-2` (balanced without weakening A-11), `L-1`, `L-3`, `L-4`, `L-6`.
- **Explicitly Excluded / By-Design (Do NOT Change):**
  - `Qwen S04 M-4` (`AssetInventory.has_current_text_scan()` returning `False` for `"partial"` scans): **BY-DESIGN** (`docs/ledger/UNITY_PIPELINE.md` explicitly mandates fail-closed for `partial`/`failed` scans, locked by `tests/test_asset_inventory.py`).
  - `src/translation_export.py` **pure-stdlib zero-internal-import leaf contract** (enforced by AST in `tests/test_unit_jsonl_export.py`).
  - `src/ui/db_browser_tab.py` **strict G-09 isolation** (stdlib + `tkinter` + `.palette` + `.tooltips` ONLY; zero `sqlite3`, `src.gui`, `src.config`, `UnityPy`, `PIL`, `pystray`).
  - `INDEX_FORMAT_VERSION = 6` in `src/bundle_content_index.py` (do NOT bump to `7` — fix `S04-05` cleanly inside v6 `lookup()`).
  - Do NOT break `tests/test_typetree_provider.py::test_same_stamp_provider_rewrite_refreshes_definitions` (A-11).
  - Do NOT rewrite `monobehaviour_extractors.py` (2,500L) or unify all 3 Unity readers in this bugfix track (Wave 4 P3).
  - Do NOT author/run `unittest`/`pytest` suites, bump `1.1.7`, edit root docs, or push/PR (deferred to Final Chores Session).

---

## 0. Fourteen Live-Source Traps & Exact Invariants Locked in Rev 2

Every seam below was verified verbatim against live commits (`da5552f6`, `PR #208`, `31008209`, `bb169ff7`, `239149a9`, `c69d274c`, `693b09f7`, `11e1563f`, `4fabfa7b`):

1. **`src/translation_export.py` pure-stdlib leaf contract (`tests/test_unit_jsonl_export.py`):**
   - AST tests reject any internal (`from .` / `src.*`) import in `src/translation_export.py`, whereas `src/db_browser.py` ALREADY imports from `.translation_export`.
   - **Lock:** Place shared pure-stdlib `validate_export_destination()` (rejecting empty/NUL, raw `".."`, symlinks/reparse points, game dirs, directories, and pre-existing files when `overwrite=False`) and `commit_staged_export_file()` inside `src/translation_export.py`, and reuse BOTH in `src/db_browser.py` (deleting duplicated helpers, closing `S02-01`, `S02-02`, `L-02`, `L-05`).
2. **True atomic no-clobber POSIX fallback (`S02-01`, `S02-02`):**
   - Never fall back from `os.link` error to `if os.path.lexists(dest): ... os.replace(tmp, dest)`.
   - On unsupported-hardlink POSIX `OSError` (`EPERM`, `EXDEV`, `EOPNOTSUPP`, `ENOSYS`, `ENOTSUP`, `EINVAL` — NEVER `FileExistsError`), open `dest` via kernel-atomic **`os.open(dest, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_BINARY", 0), 0o600)`**, stream-copy from `tmp_path` in 1 MiB chunks, `flush` + `os.fsync`, close, and unlink `tmp_path` (unlinking `dest` on copy failure before completion). Keep Windows `os.rename(tmp_path, dest)` for `overwrite=False`.
3. **CSV negative numbers vs `spreadsheet_safe_cell()` formula-injection tests (`Qwen M-01`, `L-01`):**
   - `tests/test_translation_export_formats.py` asserts that `spreadsheet_safe_cell()` prefixes string formula markers (including `"-..."`) while leaving Python numeric values (`int`/`float`) unprefixed! `db_browser.py` broke `-5` ONLY because it called `_format_cell_full(cell)` (turning `int(-5)` into `str("-5")`) *before* `spreadsheet_safe_cell()`.
   - **Lock:** Keep `spreadsheet_safe_cell()` string sanitization intact (plus extend `_SPREADSHEET_FORMULA_PREFIX_RE` with Unicode Cf format chars `\u200b\u200c\u200d\u200e\u200f\u2060\u2066-\u2069` for `L-01`). In `src/db_browser.py`, add `_csv_safe_cell(value: Any) -> str` returning `str(value)` directly when `isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)`, else `spreadsheet_safe_cell(_format_cell_full(value))`. Use `_csv_safe_cell(cell)` on raw SQLite cells in `export_table_query_to_csv()` and `export_rows_to_csv()` (headers stay routed through `spreadsheet_safe_cell`).
4. **Unit JSONL composite-PK, BLOB-PK & `rowid` identity WITHOUT breaking readable integer keys (`GPT S02-03`, `S02-04`, `Qwen H-01`, `L-06`):**
   - In `src/master_db_translation.py::_emit_table_rows`:
     - Separate `non_blob_cols` (used for Japanese scanning & `context`) from `pk_cols` (which may include BLOB PK columns!). Fetch `select_cols = list(col_names) + [c for c in pk_cols if c not in col_names]`.
     - If `not pk_cols` and `"id"` not in `col_names`: inspect `sqlite_master.sql` for `WITHOUT ROWID`; if not `WITHOUT ROWID`, pick the first unshadowed alias from `("_rowid_", "rowid", "oid")` not in `{c.casefold() for c in all_col_names}`, select it, and pass `rowid=rid` into `_build_record_key(...)`.
     - In `_build_record_key(pk_cols, row_dict, *, rowid=None)`:
       - Fast readable path: when `pk_cols` is non-empty and ALL PK values are non-bool `int`, keep `"unit_id=103601,id=1"` unchanged!
       - General injective path (any str / None / float / bytes / mixed PK): encode each component as `f"{col}={tag}:{encoded}"` with explicit type tags (`null`, `i`, `f:<ieee_hex>`, `b:<len>:<sha256_16>`, `s:<pct_escaped>`) escaping `%`→`%25`, `,`→`%2C`, `=`→`%3D`, `:`→`%3A` so commas, equals, `None` vs `"None"`, `1` vs `"1"`, and distinct BLOBs NEVER collide!
     - Unify `chara_story_status` with `db_browser.py`: check `"unit_id"` first, else scan all `^chara_id_(\d+)$` columns sorted numerically with `chara_ids = [uid]` + (`[uid // 100]` if `uid >= 100_000` else `[]`).
     - Validate `out_path = validate_export_destination(destination, overwrite=overwrite, label="JSONL output")` up front in `export_unit_translation_jsonl()` and return that absolute `Path` in `UnitJsonlExportReport.output_path`.
5. **Follow Value exact binding + full-column CSV + deterministic pagination + wall-clock timeout (`src/db_browser.py`, `src/ui/db_browser_tab.py`, 4 lines in `src/gui.py` — `M-02`, `M-03`, `M-04`, `S02-05`, `S02-07`, `S02-08`, `L-04`):**
   - `DbTableQueryRequest` & `DbTableExportRequest` (in `db_browser_tab.py`) + `query_table_page()` & `export_table_query_to_csv()` (in `db_browser.py`): add optional `exact_column_filter: tuple[str, str] | None = None` (default `None` preserves all callers). When set, bind directly as a parameterized predicate bypassing `parse_column_filter_text` (handling `;`, newlines, `"null"`, padded spaces cleanly); clear it in `DbBrowserTab` on manual column-filter edit or manual table switch.
   - `DbBrowserTab._export_table_csv`: pass `visible_columns=None` so per-page `"Hide 0/empty"` never drops columns from multi-page CSV export (`M-02`).
   - `_build_order_by`: when `sort_column is None`, default to declared PK columns (`pk > 0` sorted by `pk`, ASC), else unshadowed rowid alias (`ORDER BY _rowid_ ASC`) on non-`WITHOUT ROWID` tables (`M-04`).
   - `_open_readonly_db`: add `timeout_seconds: float | None = 30.0` alongside existing `max_ticks` (`test_cancel_event_and_tick_timeout(max_ticks=1)` stays green!); check `time.monotonic() >= deadline` every 64 ticks (`S02-07`).
   - `build_character_map`: change `skill_by_id` and `sa_by_id` to `dict[int, list[dict[str, Any]]]` so composite-key duplicates are preserved (`S02-05`).
   - `_find_value_references_conn`: for empty/no-affinity `col_type`, match `WHERE col = ? OR col = ?` with `(parsed_int, value_text)` when `parsed_int is not None` (`L-04`).
   - `DbBrowserTab.open_quick_find`: store `(query_var, trace_id)` in an aux-trace map and detach via `query_var.trace_remove("write", trace_id)` inside `_close_aux_window` (`S02-08`).
6. **`src/parser_lab.py` G-07 pre-`UnityPy.load()` chokepoint (`GPT S04-01`, `Qwen M-1`):**
   - Call `_validate_unity_bundle_input(path)` (from `.asset_bundle`) inside `_inspect_unity_bundle()` BEFORE `unitypy.load(str(path))`. Catch `ValueError` and return a structured failed report (`status="failed"`, stage `format_dispatch` or `unitypy_load`, message containing `"non-Unity"`) so `UnityPy.load()` is NEVER called on SQLite/Coneshell/CDB files renamed to `.unity3d`/`.asset`!
7. **Pre-read `obj.byte_size` gating across all 3 Unity readers WITHOUT breaking synthetic mocks (`GPT S04-02`, `Qwen M-2`):**
   - Helper `_object_declared_byte_size(obj: Any) -> int | None`: returns `raw` iff `isinstance(raw, int) and not isinstance(raw, bool) and raw > 0`, else `None` (so `FakeUnityObject` mocks without `byte_size` keep working seamlessly!).
   - Before calling `obj.read()` on any `TextAsset` in `asset_bundle.inspect_bundle_details()`, `unity_text_export.export_unity_bundle_texts()`, and `parser_lab._inspect_unity_bundle()`: if `declared = _object_declared_byte_size(obj)` exceeds the per-object or remaining bundle TextAsset byte budget, skip `obj.read()` completely (never materializing the huge payload!), mark object/bundle `partial` with truncation reason `"max_raw_text_bytes"` (or raise `BundleInspectionLimitError` where `asset_bundle.inspect_bundle_details()`'s existing hard-limit contract requires it — verify live `asset_bundle.py:415-445`!).
8. **Legacy Story negative-length strictness & payload-aware `BundleFile.is_storydata()` (`GPT S04-03`, `Qwen L-1`, `M-7`, `L-3`):**
   - Verify live `tests/test_story_deserializer.py`: existing tests only use zero-length `bytes(4)` terminators, NOT negative lengths (`length < 0`).
   - Add `strict_negative_length: bool = False`, `max_commands: int | None = None`, `max_arguments: int | None = None` to `deserialize_story_raw()` and `deserialize_story()` (or reject `length < 0` unconditionally if live `tests/test_story_deserializer.py` confirms zero negative-length-as-terminator tests — see §3 point 2!).
   - In `src/files/bundle_file.py`:
     - Update `is_storydata(self, payload: bytes | str | None = None)` and pass the read `m_Script` payload into `classify_text_asset_name(name, payload=payload)` inside `_extract_text()` so JSON TextAssets named `storydata_*` extract as JSON/text instead of failing Story binary parsing (`Qwen M-7`).
     - Call `deserialize_story(raw_bytes, strict_negative_length=True, max_commands=100_000, max_arguments=2_000_000)` inside `BundleFile._extract_text()` so negative-length framing corruption triggers `.raw` recovery (`S04-03`).
     - Fix `.raw` double-collision message (`Qwen L-3`): when `fallback_path.exists()` and `not overwrite`, compare existing bytes with `raw_bytes` (only say `"original bytes were preserved at ..."` when written or byte-identical; otherwise state clearly that preservation was skipped because a different file occupied `fallback_path`).
9. **`src/unity_text_export.py` scan-entry budget & stage-file cleanup ordering (`GPT S04-04`, `S04-06`, `Qwen L-6`):**
   - Add `max_scan_entries: int = 100_000` to `UnityExportLimits`. Count every visited filesystem entry BEFORE recording into `source_canonicals`/`source_dev_inos`; stop walking and record `discovery_truncated = True` + warning when `scanned_entries >= limits.max_scan_entries` (and avoid retaining canonical identities of skipped non-Unity files unless needed for output-alias collision).
   - In `export_unity_bundle_texts()` (`L1659-1672`): append `coverage_stage` and `report_stage` to `staged_all` **immediately** after `_create_stage_file()` (before write/flush/fsync), and move the pre-promotion verification loop inside `_promote_staged_outputs()`'s `try:` block.
10. **`src/bundle_content_index.py` v6-compatible `local_sha256` validation (`GPT S04-05`):**
    - Keep `INDEX_FORMAT_VERSION = 6` (zero breakage to v6 schema tests!).
    - In `lookup()`: whenever caller passes a non-empty valid 64-hex `local_sha256`, ALWAYS require `str(entry.get("local_sha256", "") or "").strip().casefold() == normalized_sha256` (returning `None` cache miss on mismatch or missing stored SHA-256), EVEN WHEN `manifest_content_md5` is also present!
11. **`src/asset_inventory.py` local-only basename collision guard (`Qwen M-3`):**
    - Keep `AssetBundle.from_local()` backward-compatible (`raw_path = p.name`), and add optional `local_path: Path | str | None = None` to `AssetInventory.contains_bundle()` and `has_current_text_scan()`: when `version == 0 and not manifest_name and local_path is not None`, also require normalized `local_path` equality (so `dir1/storydata_1.unity3d` and `dir2/storydata_1.unity3d` never collide on local-only rows when `local_sha256` is omitted!). Keep `has_current_text_scan()` fail-closed for `"partial"` scans (`M-4` is by-design).
12. **`src/derivative_layout.py` prefix delimiter & eliminating lazy session race (`Qwen M-6`, `L-4`):**
    - In `claimed_paths_for_source_prefix()`: match `owner == prefix or owner.startswith(prefix + "|")` (never bare `startswith`).
    - In `DerivativeLayoutSession.resolve_and_claim(..., persist_claim=True)`: when `source_identity not in self._preclaimed_paths`, delegate directly to `self.preclaim_batch([DerivativeClaimRequest(base_dir, rel_dir, filename, source_identity)])` so EVERY persistent claim acquires `_layout_transaction_lock` atomically before any file write (eliminating the two-session overwrite race while keeping preclaimed batches O(1) cache hits!).
13. **`src/typetree_provider.py` keeping A-11 green while removing duplicate hash on attach (`Qwen H-2`, `M-5`):**
    - **KEEP** `_digests_match(cached_provider._file_digests)` inside `load_typetree_provider()` so `tests/test_typetree_provider.py::test_same_stamp_provider_rewrite_refreshes_definitions` (A-11) stays 100% green!
    - Eliminate the redundant SECOND full-folder re-hash inside `_create_generator_with_warnings()` when called from a freshly verified `TypeTreeProvider` (`attach_to_environment(env, *, verify_digests: bool = False)` default `False` on freshly loaded/verified provider, or skip re-hash if `_digests_match` already verified the exact same `self._file_digests` on `load_typetree_provider` within the same `TypeTreeProvider` load!).
    - Ensure DummyDll effective Unity version resolved from `SerializedFile.unity_version` is exposed cleanly on attachment/reporting (`M-5`).
14. **`src/gui.py` surgical boundary (4 lines ONLY):**
    - Forward `exact_column_filter=request.exact_column_filter` in `_dispatch_db_browser_table_page()` and `_dispatch_db_browser_export_table_csv()` ONLY — leave all other `src/gui.py` fixes strictly to Track 6!

---

## 1. Exact File-by-File Scope (Track 4 of 6)

- **S02 (M-01 / M-02):**
  - `src/translation_export.py` (shared pure-stdlib `validate_export_destination` + `commit_staged_export_file` with `O_CREAT|O_EXCL` fallback + Unicode Cf formula regex)
  - `src/master_db_translation.py` (unified `chara_story_status` `chara_id_N` + `>= 100_000`, injective composite/BLOB/`rowid` PK identity, validated absolute `output_path`)
  - `src/db_browser.py` (reuse shared staging/validation, `_csv_safe_cell`, `exact_column_filter`, default `ORDER BY` PK/`rowid`, `timeout_seconds=30.0`, list-valued `skill_by_id`/`sa_by_id`, untyped-column ref search)
  - `src/ui/db_browser_tab.py` (G-09 isolated: `exact_column_filter` on Follow Value, `visible_columns=None` on table CSV export, Quick Find trace cleanup)
  - `src/gui.py` *(ONLY 4 lines forwarding `exact_column_filter` in `_dispatch_db_browser_table_page` & `_dispatch_db_browser_export_table_csv`)*
- **S04 (Unity / Extractors / Caches):**
  - `src/parser_lab.py` (G-07 `_validate_unity_bundle_input` preflight + pre-read `byte_size` gate)
  - `src/asset_bundle.py` (pre-read `byte_size` gate before `obj.read()`)
  - `src/files/bundle_file.py` (payload-aware `is_storydata(payload=...)`, strict bounded Story call, honest `.raw` double-collision message)
  - `src/story_deserializer.py` (strict negative-length rejection + command/argument caps on `deserialize_story_raw`/`deserialize_story`)
  - `src/unity_text_export.py` (pre-read `byte_size` gate, `max_scan_entries=100_000`, immediate `staged_all.append` + verify inside `try:`)
  - `src/asset_inventory.py` (local-only `local_path` disambiguation in `contains_bundle`/`has_current_text_scan`)
  - `src/bundle_content_index.py` (always validate supplied `local_sha256` on `lookup()` inside v6)
  - `src/derivative_layout.py` (`|` delimiter boundary in `claimed_paths_for_source_prefix` + locked `preclaim_batch` delegation in `resolve_and_claim`)
  - `src/typetree_provider.py` (avoid redundant second re-hash in `_create_generator_with_warnings` while keeping A-11 `_digests_match` on `load_typetree_provider`, plus DummyDll effective Unity version alignment)

**Strictly OUT OF SCOPE for Track 4:**
- `src/metadata_catalog.py`, `src/metadata_asset_links.py`, `src/preset_*`, `src/cli.py`, `src/cdn_explorer_tree.py`, `src/glossary.py`, `src/ui/*` (except `src/ui/db_browser_tab.py`), `tests/*`, version/doc bumps, `git push`, PR, or merge.

---

## 2. Open Critique & Alternative Solutions Space for Smart Agent (Senior AI Peer)

Smart Agent is explicitly encouraged to inspect live files in `D:\Kyouka-audit-marathon` and **challenge, simplify, or propose a cleaner solution** on any of these points:

1. **Unconditional vs opt-in negative-length rejection in `deserialize_story_raw()` (`Trap 8`):** Inspect live `tests/test_story_deserializer.py` — if zero tests pass negative lengths expecting a terminator, rejecting `length < 0` with `ValueError` unconditionally (with optional `max_commands`/`max_arguments`) is cleaner than adding a `strict_negative_length` flag!
2. **`export_rows_to_csv()` numeric strings (`Trap 3`):** In `db_browser.py::export_rows_to_csv()`, SQL Console rows arrive from `SqlQueryResult.rows` as strings (`tuple[tuple[str, ...], ...]`). Evaluate whether `SqlQueryResult` should stay string-formatted (or whether plain negative numeric strings like `"-5"` / `"-0.5"` in `export_rows_to_csv` should also bypass apostrophe while `"-SUM(1)"` stays prefixed — careful not to weaken formula safety!).
3. **`AssetBundle.inspect_bundle_details()` pre-read `byte_size` error vs partial (`Trap 7`):** Verify live `src/asset_bundle.py:415-445` and `tests/test_bundle_content_filter.py` (or `UNITY_PIPELINE.md`) to ensure pre-read `obj.byte_size` checking matches whether `inspect_bundle_details` raises `BundleInspectionLimitError` or marks `partial` on exceeding `max_japanese_text_bytes`.
4. **`BundleContentIndex.store(..., persist=True)` (`Qwen S04 H-1`):** Inspect all production call sites of `content_index.store(` in `src/dataminer.py` — confirm whether production batch runs already pass `persist=False` + `content_index.save()` in `finally:`. Only adjust if a real loop calls `persist=True`.
5. **`TypeTreeProvider` DummyDll cache re-hashing (`Trap 13`, `Qwen H-2`):** Verify whether `load_typetree_provider()` itself is called inside per-bundle workers in `dataminer_workers.py` / `asset_bundle.py` / `unity_text_export.py`; if so, evaluate whether preserving full A-11 `_digests_match` on `load_typetree_provider()` while skipping the duplicate re-hash in `_create_generator_with_warnings()` is the exact right balance, or if a per-process short stat+digest optimization is safe without failing `test_same_stamp_provider_rewrite_refreshes_definitions`.
6. **`CommandId._missing_` (`Qwen L-2`):** Check `src/story_deserializer.py` live — confirm whether `CommandId._missing_` needs a small fix or if leaving `CommandId["UNKNOWN_300"]` alone avoids unbounded `_member_map_` growth.

---

## 3. Track 4 Completion & Checkpoint Contract (Tests Deferred)

1. Verify syntax & isolation hygiene ONLY (do NOT run `unittest` or `pytest`):
   - `py -3.12 -m py_compile` on every modified `.py` file in Track 4.
   - Verify `src/translation_export.py` has ZERO internal (`from .` / `src.`) imports (AST check) and `src/ui/db_browser_tab.py` retains strict G-09 isolation (only stdlib + `tkinter` + `.palette` + `.tooltips`).
   - Run `git diff --check` and confirm zero raw Japanese characters in all added/modified lines.
2. Create ONE clean local checkpoint commit in `D:\Kyouka-audit-marathon` on `fix/v1-1-7-audit-remediation-marathon` directly on top of Track 3 `checkpoint(3/6)`:
   - `checkpoint(4/6): harden M-01/M-02 DB browser & JSONL identity, pure-stdlib atomic no-clobber, ParserLab G-07, and Unity extractor bounds`
   - Do **NOT** `git push`, open a PR, or merge.
3. Publish a concise handoff report to `D:\A\Kyouka-Asset-Explorer\Reports\2027-01-01-track4-implementation-report.md` (on `main` of `D:\A`) ending with `[HANDOFF: READY FOR TRACK 5 (S06+S07) — TESTS DEFERRED]`, recording local checkpoint SHA (`4/6`), changed files, decisions on §2 critique items, and the Remaining Verification checklist for the Final Chores Session.
