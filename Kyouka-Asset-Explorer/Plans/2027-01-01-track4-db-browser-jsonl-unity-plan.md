# Implementation Plan — Marathon Track 4 of 6
## M-01/M-02 DB Browser & Unit JSONL Identity + Unity/Parser G-07, Story Bounds & Cache Correctness (`S02` + `S04`)

- **Target Repository:** `ImaterialC/Kyouka-Asset-Explorer`
- **Shared Marathon Worktree & Branch:** `D:\Kyouka-audit-marathon` · `fix/v1-1-7-audit-remediation-marathon` (continuing directly on top of Track 3 `checkpoint(3/6)`).
- **Audit Evidence Closed by Track 4:**
  - `S02`: `GPT S02-01`..`S02-08`, `Qwen H-01`, `M-01`..`M-04`, `L-01`, `L-02`, `L-05`, `L-06`.
  - `S04`: `GPT S04-01`..`S04-06`, `Qwen M-1`..`M-3`, `M-5`..`M-7`, `H-2` (balanced), `L-1`, `L-3`, `L-4`, `L-6`.
- **Explicitly Excluded / Deferred (Do NOT Change in Track 4):**
  - Do NOT break `src/translation_export.py`'s **pure-stdlib zero-internal-import contract** (enforced by AST in `tests/test_unit_jsonl_export.py`).
  - Do NOT break legacy `story_deserializer.deserialize_story()` return shape or golden-master contract (`tests/test_story_deserializer.py`).
  - Do NOT refactor `monobehaviour_extractors.py` (2,500L) or unify all 3 Unity readers into a brand-new architecture in this bugfix track (reserved for Wave 4 P3).
  - Do NOT author/run `unittest`/`pytest` suites, bump `1.1.7`, edit root docs, or push/PR (all deferred to Final Chores Session).

---

## 1. Live-Verified Defects, Compatibility Traps & Exact Design Specifications

### 1.1 True Atomic No-Clobber Promotion & Unified Destination Validation (`src/translation_export.py`, `src/db_browser.py` — `GPT S02-01`, `S02-02`, `Qwen L-01`, `L-02`, `L-05`)
**Live evidence (`da5552f6`, `src/translation_export.py:297-420`, `src/db_browser.py:203-220, 763-784`):**
1. Both `write_translation_entries_jsonl` and `db_browser._commit_staged_file` fall back on `os.link` error (`EPERM`/`EXDEV`/`EOPNOTSUPP`/`ENOSYS`) to `if os.path.lexists(dest): raise FileExistsError; os.replace(tmp, dest)` — a proven TOCTOU race that overwrites a concurrently created destination (`S02-01/02`).
2. `db_browser._validate_export_destination` allows `".."` components while `translation_export._validate_jsonl_destination` rejects `".."` (`Qwen L-02`).
3. `_SPREADSHEET_FORMULA_PREFIX_RE` in `translation_export.py` misses invisible Unicode Cf format chars (`\u200b`, `\u200c`, `\u200d`, `\u200e`, `\u200f`, `\u2060`, `\u2066-\u2069`) before `=` (`Qwen L-01`).
4. **PURE-STDLIB ARCHITECTURE CONSTRAINT:** `src/translation_export.py` must import **zero** internal `src.*` modules, whereas `src/db_browser.py` ALREADY imports `from .translation_export import spreadsheet_safe_cell`!

**Exact specification:**
1. **Shared Pure-Stdlib Export Safety & Atomic No-Clobber Primitive inside `src/translation_export.py` (reused by `src/db_browser.py`):**
   - Provide `validate_export_destination(destination: Path | str, *, overwrite: bool, label: str = "Output") -> Path`: rejects empty/NUL, raw `".."` in `Path(raw).expanduser().parts`, symlinks/reparse points on ancestors/target, game directories (`_GAME_DIRS` / `_GAME_MARKERS`), directories, and pre-existing files when `overwrite=False`. Returns the validated absolute `Path`.
   - Provide `commit_staged_export_file(tmp_path: Path, dest: Path, *, overwrite: bool) -> None`:
     - If `overwrite=True`: re-verify `dest` is not a symlink/reparse point or directory, then `os.replace(tmp_path, dest)`.
     - If `overwrite=False` and `os.name == "nt"`: `os.rename(tmp_path, dest)` (Win32 atomic no-replace).
     - If `overwrite=False` on POSIX: try `os.link(tmp_path, dest)` + `os.unlink(tmp_path)`. On `FileExistsError`, re-raise. On unsupported-hardlink `OSError` (`EPERM`, `EXDEV`, `EOPNOTSUPP`, `ENOSYS`, `ENOTSUP`), **NEVER call `lexists()` + `os.replace()`** — instead open `dest` with **`os.open(dest, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_BINARY", 0), 0o600)`** (kernel-enforced atomic exclusive creation!), stream-copy bytes from `tmp_path`, `flush` + `os.fsync`, close, and `unlink(tmp_path)` (unlinking `dest` if copy fails before completion).
   - Remove duplicated `_is_redirect`, `_is_game_dir`, `_validate_export_destination`, and `_commit_staged_file` from `src/db_browser.py` and call the shared helpers from `src.translation_export`!
2. **Formula Regex Hardening (`src/translation_export.py` — `Qwen L-01`):**
   - Extend the leading-character class in `_SPREADSHEET_FORMULA_PREFIX_RE` to include Unicode Cf format characters (`\u200b\u200c\u200d\u200e\u200f\u2060\u2066-\u2069`).

---

### 1.2 Unit JSONL Identity Completeness & M-01/M-02 Parity (`src/master_db_translation.py`, `src/db_browser.py` — `GPT S02-03`, `S02-04`, `S02-05`, `S02-06`, `Qwen H-01`, `L-06`)
**Live evidence (`da5552f6`, `master_db_translation.py:434-560, 848-858, 906-982`, `db_browser.py:1421-1486, 1752-1771`):**
1. **`chara_story_status` divergence (`GPT S02-06`, `Qwen H-01 High [SANDBOX-PROVEN]`):** `db_browser.py` checks `unit_id` first, else scans all `chara_id_N` columns sorted numerically with `chara_ids = [unit_id]` (+ `unit_id // 100` if `unit_id >= 100_000`). `master_db_translation.py:848-858` checks ONLY `chara_id_1` with `uid >= 100` (`1001 // 100 -> 10`).
2. **Ambiguous composite-PK `record_key` (`GPT S02-03 Med [SANDBOX-PROVEN]`):** `_build_record_key` formats `",".join(f"{col}={row_dict.get(col)}" for col in pk_cols)` without escaping `,` or `=`, so `(a="x,b=y", b="z")` and `(a="x", b="y,b=z")` collide to the same `entry_id` and silently drop one translation row!
3. **Excluded BLOB PK & missing `rowid` fallback (`GPT S02-04 Med [SANDBOX-PROVEN]`):** `_emit_table_rows` excludes BLOB columns from `SELECT`, turning BLOB PK components into `None` inside `_build_record_key`, and never selects `rowid` for PK-less tables.
4. **Relative `output_path` in report (`Qwen L-06 Low`):** `export_unit_translation_jsonl` returns `Path(destination).expanduser()` (potentially relative) instead of the validated committed absolute path.
5. **Character Map `skill_by_id` / `sa_by_id` overwrite (`GPT S02-05 Med`):** Single-dict assignment `skill_by_id[sid] = record` / `sa_by_id[aid] = rec` overwrites earlier variants if a drifted schema has multiple rows per `skill_id`/`action_id`.

**Exact specification:**
1. **Unify `chara_story_status` linking (`src/master_db_translation.py`):**
   - Match `db_browser.py` exactly: if `"unit_id"` in `css_names`, query `"unit_id" = ?` with `(uid,)`; else discover all columns matching `^chara_id_(\d+)$` (sorted numerically), compute `chara_ids = [uid]` + `([uid // 100] if uid >= 100_000 else [])`, and emit all rows matching `OR` across every `(chara_col, cid)` pair!
2. **Unambiguous Composite-PK, BLOB-PK & `rowid` Identity (`src/master_db_translation.py`):**
   - In `_emit_table_rows`:
     - Build `select_cols = list(col_names)` plus any `pk_col` in `pk_cols` not already in `select_cols` (i.e., BLOB PK columns are fetched for identity ONLY and excluded from Japanese text scanning and `context`!).
     - If `not pk_cols` and `"id"` not in `col_names`: probe whether the table supports `rowid` (or inspect `sqlite_master` `sql` for `WITHOUT ROWID`); when rowid is available, include `rowid` in the `SELECT` and pass it into `_build_record_key(..., rowid=rowid)`!
     - In `_build_record_key`: encode BLOB values deterministically as `f"blob:{len(val)}:{hashlib.sha256(bytes(val)).hexdigest()[:16]}"`. Encode each PK value unambiguously with percent-escaping of `%`, `,`, `=` (`%25`, `%2C`, `%3D`) and distinct null marker (e.g., `None` -> `\x00null` encoded or explicit null tag vs string `"None"`) so normal integer PKs stay cleanly readable (`unit_id=103601,id=1`) while strings containing `,`, `=`, `%`, or `None` NEVER collide!
   - In `export_unit_translation_jsonl`: validate `out_path = validate_export_destination(destination, overwrite=overwrite)` up front (or resolve against `Path.cwd()` identically to the writer) and return that exact validated absolute `Path` in `UnitJsonlExportReport.output_path`.
3. **Character Map Multi-Row Skill/Action Preservation (`src/db_browser.py:1421-1486`):**
   - Change `skill_by_id: dict[int, list[dict[str, Any]]]` and `sa_by_id: dict[int, list[dict[str, Any]]]` so all rows matching a `skill_id`/`action_id` are emitted instead of silently overwriting prior records.

---

### 1.3 Master DB Browser Usability & Safety Fixes (`src/db_browser.py`, `src/ui/db_browser_tab.py` — `GPT S02-07`, `S02-08`, `Qwen M-01`..`M-04`, `L-04`)
**Live evidence (`da5552f6`):**
1. **Negative numbers mangled in CSV (`Qwen M-01 Med [SANDBOX-PROVEN]`):** `db_browser.py:846, 876` runs `spreadsheet_safe_cell(_format_cell_full(cell))` on every cell, turning integer `-5` into `'-5'` and float `-0.5` into `'-0.5'`.
2. **`"Hide 0/empty"` drops non-empty columns from full CSV export (`Qwen M-02 Med [SANDBOX-PROVEN]`):** `db_browser_tab.py::_export_table_csv` passes per-page `self._visible_columns` to full-query `export_table_query_to_csv`, permanently dropping columns that happened to be 0/empty on page 1 even though page 2 has real data!
3. **`"Follow Value"` breaks on `;`, newlines, `"null"`, and padded spaces (`Qwen M-03 Med [SANDBOX-PROVEN]`):** `db_browser_tab.py::_jump` formats `column_filter=f"{target_col}={value}"` through the filter DSL parser.
4. **Unstable pagination without default `ORDER BY` (`Qwen M-04 Med`):** `query_table_page` emits no `ORDER BY` when `sort_column is None`.
5. **Impractical 5B-opcode progress timeout (`GPT S02-07 Low/Med`):** `DEFAULT_PROGRESS_TICK_LIMIT = 5_000_000` × 1,000 opcodes has no monotonic wall-clock deadline.
6. **Quick Find `query_var` trace cleanup (`GPT S02-08 Low`):** `open_quick_find()` attaches `query_var.trace_add` without explicit `trace_remove` in `_close_aux_window`.

**Exact specification:**
1. **CSV Numeric Preservation (`src/db_browser.py`):**
   - Add `_csv_safe_cell(value: Any) -> str`: if `isinstance(value, (int, float)) and not isinstance(value, bool)` (and finite), return `str(value)` directly without an apostrophe; for all strings/text/headers/other types, return `spreadsheet_safe_cell(_format_cell_full(value))`. Use `_csv_safe_cell` in `export_table_query_to_csv` and `export_rows_to_csv` (keeping headers routed through `spreadsheet_safe_cell`).
2. **Full-Column CSV Export Default (`src/ui/db_browser_tab.py`):**
   - In `_export_table_csv`: always pass `visible_columns=None` (export all table columns) so per-page `"Hide 0/empty"` display filtering NEVER silently drops columns from other pages!
3. **Structured Exact Filter for `"Follow Value"` (`src/db_browser.py`, `src/ui/db_browser_tab.py`, `src/gui.py`):**
   - Add optional `exact_column_filter: tuple[str, str] | None = None` to `DbTableQueryRequest`, `DbTableExportRequest`, `query_table_page()`, and `export_table_query_to_csv()` (default `None`, 100% backward-compatible!).
   - When `exact_column_filter=(col, raw_val)` is set, bind `raw_val` directly as a SQL parameter (respecting int/real affinity for exact numbers, else `CAST(col AS TEXT) = ?`) WITHOUT passing through `parse_column_filter_text` — so `;`, newlines, literal `"null"`, and padded spaces work cleanly! Clear `exact_column_filter` whenever the user manually edits the column filter box.
   - In `_find_value_references_conn` (`Qwen L-04`): for no-affinity columns (`col_type == ""`) when `parsed_int is not None`, match `WHERE col = ? OR col = ?` with `(parsed_int, value_text)` so integer values in untyped columns are not missed.
4. **Deterministic Default `ORDER BY` (`src/db_browser.py`):**
   - In `_build_order_by`: when `sort_column is None`, default to declared PK columns (`pk > 0` sorted by `pk`, ASC); if no PK columns exist, check if `rowid` is available (not `WITHOUT ROWID`) and default to `ORDER BY rowid ASC` (fallback `""` only if `WITHOUT ROWID` without PK).
5. **Wall-Clock Deadline in `_open_readonly_db` (`src/db_browser.py`):**
   - Add `timeout_seconds: float | None = 30.0` (keep `max_ticks` as secondary guard so existing `max_ticks=1` tests keep passing!). Inside `_progress()`, check `time.monotonic() >= deadline` (throttled every e.g. 64 ticks to avoid syscall overhead) and raise `TimeoutError` cleanly.
6. **Quick Find Trace Cleanup (`src/ui/db_browser_tab.py`):**
   - Store `(query_var, trace_id)` on the `"quick_find"` aux-window cleanup record and call `query_var.trace_remove("write", trace_id)` inside `_close_aux_window` (wrapped in `suppress(tk.TclError)`).

---

### 1.4 Unity Pipeline G-07, Pre-Read Bounds, Story Strictness, Cache & Layout Fixes (`src/parser_lab.py`, `src/asset_bundle.py`, `src/files/bundle_file.py`, `src/story_deserializer.py`, `src/unity_text_export.py`, `src/asset_inventory.py`, `src/bundle_content_index.py`, `src/derivative_layout.py`, `src/typetree_provider.py` — `S04`)
**Live evidence (`PR #201` `31008209`, `c20f5d21`, `bb169ff7`, GPT & Qwen S04 reports):**
1. **G-07 bypass in `src/parser_lab.py` (`GPT S04-01`, `Qwen M-1` — Dual-Confirmed Med):** `_inspect_unity_bundle()` calls `unitypy.load(str(path))` without `_validate_unity_bundle_input(path)`.
   - **Fix:** Call `_validate_unity_bundle_input(path)` (imported from `.asset_bundle`) immediately before `unitypy.load(str(path))` in `_inspect_unity_bundle()`, returning a clean failed/rejected report without ever invoking `UnityPy.load()`.
2. **Pre-read `byte_size` gating for ALL `TextAsset`s (`GPT S04-02`, `Qwen M-2` — Dual-Confirmed Med):**
   - In `asset_bundle.inspect_bundle_details()`, `unity_text_export.export_unity_bundle_texts()`, and `parser_lab._inspect_unity_bundle()`: before calling `obj.read()` on any `TextAsset`, inspect `raw_byte_size = getattr(obj, "byte_size", None)`. If `isinstance(raw_byte_size, int)` and `raw_byte_size` exceeds the per-object or remaining bundle TextAsset byte budget, **skip `obj.read()`**, mark the object/bundle `partial` with truncation reason `"max_text_asset_bytes"`, and log/record the skipped size! (Preserves safe fallback when a mock/UnityPy object has no `byte_size` attribute.)
3. **Strict Story negative-length handling & payload-aware `BundleFile.is_storydata()` (`GPT S04-03`, `Qwen L-1`, `M-7`, `L-3`):**
   - **Legacy compatibility seam:** Preserve `deserialize_story()` / `deserialize_story_raw()` default signatures and JSON output shape for `tests/test_story_deserializer.py`! Add `strict_framing: bool = False`, `max_commands: int | None = None`, `max_arguments: int | None = None` to `deserialize_story_raw()` and `deserialize_story()` (when `strict_framing=True`, raise `ValueError("Negative Story argument length")` on `length < 0` and enforce caps — and evaluate in §3 whether `length < 0` should fail unconditionally if no existing test expects negative lengths to act as terminators!).
   - In `src/files/bundle_file.py`:
     - Update `is_storydata(self, payload: bytes | str | None = None)` and `_extract_text()` to pass the read `m_Script` payload into `classify_text_asset_name(name, payload=payload)` so JSON assets named `storydata_*` are extracted as JSON/text instead of failing in Story binary deserialization (`Qwen M-7`).
     - Call `deserialize_story(raw_bytes, strict_framing=True, max_commands=..., max_arguments=...)` inside `BundleFile._extract_text()` so malformed negative-length payloads fail cleanly into `.raw` preservation (`S04-03`).
     - In the `.raw` fallback branch (`Qwen L-3`): only say `"original bytes were preserved at {fallback_path.name}"` when `fallback_path` was written OR its existing bytes match `raw_bytes`; otherwise report that preservation was skipped because a different file occupied both names.
4. **`src/unity_text_export.py` directory scan cap & stage-cleanup ordering (`GPT S04-04`, `S04-06`):**
   - Add `max_scan_entries: int = 100_000` to `UnityExportLimits`. Check `scanned_entries >= limits.max_scan_entries` *before* recording skipped non-Unity files in `source_canonicals`/`source_dev_inos` inside `_discover_unity_bundles()` (recording truncation honestly when hit).
   - In `export_unity_bundle_texts()` (`L1659-1672`): append `coverage_stage` and `report_stage` to `staged_all` **immediately** after `_create_stage_file()` (before write/flush/fsync), and move the verification loop inside `_promote_staged_outputs()`'s `try:` block (`Qwen L-6`).
5. **`AssetInventory` local-basename collision (`Qwen M-3`) & `BundleContentIndex` SHA-256 validation (`GPT S04-05`):**
   - In `src/bundle_content_index.py`: inside `lookup()`, whenever the caller supplies a non-empty `local_sha256` AND the cached entry stores a non-empty `local_sha256`, verify they match EVEN WHEN `manifest_content_md5` is also present (return `None` cache miss on mismatch, closing `S04-05` cleanly without breaking v6 format compatibility!).
   - In `src/asset_inventory.py`: inside `has_current_text_scan()`, when checking local-only rows (`truth_version == 0 and manifest_name == ""`), compare normalized `local_path` (when supplied) or require `local_sha256` match so two different folders with `storydata_1.unity3d` never serve each other's stale scan (`Qwen M-3`).
6. **`DerivativeLayoutSession` lazy race & prefix boundary (`Qwen M-6`, `L-4`):**
   - In `src/derivative_layout.py::claimed_paths_for_source_prefix`: enforce token boundary (`owner == prefix or owner.startswith(prefix + "|")`).
   - In `DerivativeLayoutSession.resolve_and_claim()`: acquire the same per-registry transaction lock or check ownership conflict at `flush()` so a second session cannot silently write over a colliding claim owned by another session.
7. **`TypeTreeProvider` per-bundle re-hash mitigation & Unity version alignment (`GPT S04`, `Qwen H-2`, `M-5`):**
   - Keep `v1.0.146` A-11 `_digests_match()` on `load_typetree_provider()` (verifying same-stamp rewrites once when loading the provider), and avoid redundant second full-folder re-hashing inside `_create_generator_with_warnings()` on every bundle hit when the provider was already digest-verified on load (or cache per-run verified stamp)!
   - In `attach_to_environment()` / `resolve_typetree_fingerprint()`: document/propagate resolved `SerializedFile.unity_version` consistently when available so DummyDll fingerprints match the version passed into `TypeTreeGenerator(target_unity_ver)`.

---

## 2. Files Strictly in Scope (Track 4 of 6)

- **S02 (M-01 / M-02):** `src/translation_export.py`, `src/master_db_translation.py`, `src/db_browser.py`, `src/ui/db_browser_tab.py`, `src/gui.py` *(ONLY the 2–4 line forwarding of `exact_column_filter` in `_dispatch_db_browser_table_page` / `_dispatch_db_browser_export_table_csv` — do NOT touch unrelated GUI code!)*
- **S04 (Unity / Extractors / Caches):** `src/parser_lab.py`, `src/asset_bundle.py`, `src/files/bundle_file.py`, `src/story_deserializer.py`, `src/unity_text_export.py`, `src/asset_inventory.py`, `src/bundle_content_index.py`, `src/derivative_layout.py`, `src/typetree_provider.py`

**Strictly OUT OF SCOPE for Track 4:**
- `src/metadata_catalog.py`, `src/metadata_asset_links.py`, `src/preset_*`, `src/cli.py`, `src/cdn_explorer_tree.py`, `src/ui/*` (other than `src/ui/db_browser_tab.py`), `tests/*`, version/doc bumps, `git push`, PR, or merge.

---

## 3. Open Critique & Alternative Solutions Space for Smart Agent (Senior AI Peer)

Smart Agent is explicitly invited to inspect live source and **push back or propose a cleaner solution** on any of these design points:

1. **Composite-PK `record_key` encoding (`GPT S02-03`):** Compare percent-escaping (`%` / `,` / `=` + distinct null marker, keeping `unit_id=103601,id=1` unchanged for ordinary integer keys) vs canonical compact JSON (`[["a","x,b=y"],["b","z"]]`). Verify whether any consumer or `Mimi` bridge depends on the readable `col=val` format; choose the cleanest injective encoding and document it clearly in the handoff report!
2. **`deserialize_story_raw` negative length (`GPT S04-03` / `Qwen L-1`):** Check `tests/test_story_deserializer.py` live — if no existing test relies on negative lengths acting as terminators in `deserialize_story_raw()`, rejecting `length < 0` with `ValueError` unconditionally (rather than adding a `strict_framing` flag) is simpler and closes the bug for ALL callers! Otherwise keep the default frozen and pass `strict_framing=True` from `BundleFile._extract_text()`.
3. **`AssetBundle.from_local()` vs `AssetInventory` local identity (`Qwen M-3`):** Check how `AssetInventory.index_bundle()` stores `raw_path` and `local_path` for `from_local()` bundles — is including `local_path` in the conflict check (or changing `from_local` `raw_path` to resolved posix path) cleaner without breaking existing `test_asset_inventory.py` assertions?
4. **`BundleContentIndex.store(..., persist=True)` (`Qwen H-1`):** Inspect all production callers of `content_index.store(...)` in `src/dataminer.py` — check whether production batch runs ALREADY pass `persist=False` and flush once in `finally` (`content_index.save()`). If production callers already batch, `H-1` is already mitigated in production and needs no risky redesign; if any caller loops with `persist=True`, switch that caller to batched `persist=False` + `save()`!
5. **`TypeTreeProvider` `_digests_match` (`Qwen H-2`):** Verify `tests/test_typetree_provider.py::test_same_stamp_provider_rewrite_refreshes_definitions` (from `PR #201`) so any per-run optimization NEVER breaks the same-stamp rewrite detection test!
6. **`DerivativeLayoutSession` lazy vs `preclaim_batch` (`Qwen M-6`):** Check every caller of `DerivativeLayoutSession.resolve_and_claim()` in `src/` — if only 1–2 places still use the lazy session instead of `preclaim_batch()`, migrating them or locking `resolve_and_claim()` directly is much cleaner than maintaining two claim protocols.

---

## 4. Track 4 Completion & Checkpoint Contract (Tests Deferred)

1. Verify syntax & pure-stdlib / G-09 hygiene ONLY (do NOT run `unittest` or `pytest`):
   - `py -3.12 -m py_compile` on every modified `.py` file in Track 4.
   - Verify `src/translation_export.py` has ZERO internal (`from .` / `src.`) imports and `src/ui/db_browser_tab.py` retains strict G-09 isolation.
   - Confirm zero raw Japanese characters in all modified lines.
2. Create ONE clean local checkpoint commit in `D:\Kyouka-audit-marathon` on `fix/v1-1-7-audit-remediation-marathon`:
   - `checkpoint(4/6): harden M-01/M-02 DB browser & JSONL identity, atomic no-clobber, ParserLab G-07, and Unity extractor bounds`
   - Do **NOT** `git push`, open a PR, or merge.
3. Publish a concise handoff report to `D:\A\Kyouka-Asset-Explorer\Reports\2027-01-01-track4-implementation-report.md` (on `main` of `D:\A`) ending with `[HANDOFF: READY FOR TRACK 5 (S06+S07) — TESTS DEFERRED]`, recording local checkpoint SHA (`4/6`), changed files, decisions on §3 critique items, and Remaining Verification checklist for Final Chores Session.
