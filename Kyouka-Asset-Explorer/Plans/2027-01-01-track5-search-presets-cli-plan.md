# Implementation Plan — Marathon Track 5 of 6
## Search Precision, Presets Preservation, Glossary Cleanup & CLI Contracts (`S06` + `S07`)

- **Target Repository:** `ImaterialC/Kyouka-Asset-Explorer`
- **Shared Marathon Worktree & Branch:** `D:\Kyouka-audit-marathon` · `fix/v1-1-7-audit-remediation-marathon` (continuing directly on top of Track 4 `checkpoint(4/6)`).
- **Audit Evidence Closed by Track 5:**
  - `S06`: `GPT S06-01`..`S06-04`, `Qwen S06-01`, `S06-03` (name collision), `S06-04`, `S06-06`, `S06-10`, `S06-11`, `S06-14`.
  - `S07`: `GPT F-01`..`F-07`, `Qwen M1`..`M4`, `M6`, `M7`, `L2`, `L4`, `L6`, `L7`.
- **Explicitly Excluded / Deferred (Do NOT Change in Track 5):**
  - Do NOT break existing JSON stdout schemas tested by `tests/test_cli_update_master_db.py` (17 keys), `tests/test_cli_bundle_json.py`, `tests/test_bundle_renamer.py`, and `tests/test_unit_jsonl_export.py` (13 keys).
  - Do NOT split `src/cli.py` into subcommands or rewrite all search modules into a unified `SearchPlan` in this bugfix track (Wave 4 P3).
  - Do NOT change `ParserLab` / CDB exit codes `2`/`3` if existing `tests/test_coneshell_v3.py` or `tests/test_cli_exit_codes.py` depend on them (flag for §3 critique).
  - Do NOT touch `src/gui.py` or `src/ui/*` (reserved for Track 6, including `S06-05` synchronous preset lock & `S06-02` GUI CDN dropdown union display).
  - Do NOT author/run `unittest`/`pytest` suites, bump `1.1.7`, edit root docs, or push/PR (deferred to Final Chores Session).

---

## 1. Live-Verified Defects, Compatibility Traps & Exact Design Specifications

### 1.1 Metadata Exact-ID Priority, G-07 Candidate Exclusion & Indexed CDN Cross-Ref (`src/metadata_catalog.py`, `src/metadata_asset_links.py`, `src/dataminer.py` — `GPT S06-01`, `S06-02`, `S06-04`)
**Live evidence (GPT S06 sandbox-proven):**
1. **Exact numeric ID starvation (`src/metadata_catalog.py:1223-1295`, `S06-01 Med`):** `_query_table_for_term()` combines identifier equality predicates and `CAST(col AS TEXT) LIKE` substring predicates in ONE unordered `OR` query with `LIMIT`. Forty early substring rows starve and hide the exact row (`unit_id=123`).
2. **Metadata G-07 candidate leak (`src/metadata_asset_links.py:758-824`, `S06-02 Low`):** `iter_manifest_asset_matches()` classifies every item in a `Manifest` as `kind="asset_bundle"` without filtering out `CdbFile` instances or `.cdb`/`.sig` suffixes (surfaced as AssetBundle candidates, then rejected when user clicks queue/download).
3. **`O(Q × N)` repeated filename scans (`src/dataminer.py:671-767`, `S06-04 Low`):** `find_cdn_asset_queries()` loops query-first × manifest-second calling `manifest.get_files(needle, literal=True)` repeatedly with no global query budget (20 IDs × 50k rows = 1M substring scans).

**Exact specification:**
1. **`src/metadata_catalog.py::_query_table_for_term()`:**
   - When the query parses as an ASCII integer and the table has searchable identifier columns:
     - **Pass 1 (Exact ID):** Run parameterized equality query across identifier columns (`WHERE id_col1 = ? OR id_col2 = ? ... LIMIT ?`, deterministic order by PK / first identifier column). Record seen `(table_name, record_key)` (or `rowid` / primary key tuple).
     - **Pass 2 (Substring fallback):** Only if `len(exact_rows) < limit`, run the `CAST(col AS TEXT) LIKE ? ESCAPE '!'` query for the remaining budget, skipping rows already returned in Pass 1!
   - Non-numeric queries keep existing behavior cleanly.
2. **`src/metadata_asset_links.py::iter_manifest_asset_matches()`:**
   - Exclude `CdbFile` instances (`isinstance(item, CdbFile)` or `type(item).__name__ == "CdbFile"`) and any item whose raw path, filename, or local path ends with `.cdb` or `.sig` (case-insensitive) BEFORE constructing a `MetadataAssetMatch`.
3. **`src/dataminer.py::find_cdn_asset_queries()`:**
   - Invert the scan to **manifest-first** (load/normalize each allowed manifest's entries once into `(item, normalized_name, normalized_raw_path)` tuples) and match all applicable queries for that manifest against the pre-normalized list, enforcing an explicit bounded query cap (e.g., `MAX_METADATA_CDN_QUERIES = 64`) and logging a concise truncation notice if capped.

---

### 1.2 Preset Preservation, Union CDN Roots, Built-In Name Reservation & Resolver Parity (`src/preset_store.py`, `src/preset_resolver.py` — `GPT S06-03`, `Qwen S06-01`, `S06-03`, `S06-04`, `S06-14`)
**Live evidence (`src/preset_store.py:28, 173-272, 301-359`, `src/preset_resolver.py:52-88`):**
1. **Silent deletion of overflow (>100) & union-CDN entries (`GPT S06-03 Low` + `Qwen S06-01 High`):** `_normalize_preset_list()` slices `raw[:100]` and silently drops entries whose `cdn_path_filter` is outside `_CDN_PATH_FILTERS = {"*", "a/", "v/", "b/", "s/", "v/|b/|s/", "m/"}` (even though `preset_resolver.manifest_cdn_path_filter` legitimately emits `"a/|v/|b/|s/"` and `"a/|m/"`). Then `save_user_preset()` and `delete_user_preset()` overwrite `user_presets.json` with the truncated/filtered list, permanently erasing valid user recipes!
2. **Built-in name collision (`Qwen S06-03 High`):** `save_user_preset()` only checks duplicate names among user presets; a user can save a recipe named `"Unit CG"`, producing two colliding `"Unit CG"` rows in the UI.
3. **Latent `cdn="custom"` & `literal` mismatch in `preset_resolver.py` (`Qwen S06-04`, `S06-14`):** Saved presets default `cdn="custom"` while storing real scope in `cdn_path_filter`; `resolve_preset_targets()` reads `preset.get("cdn", "*")` (turning `"custom"` into `"custom/"` → 0 hits!) and ignores `preset.get("literal", False)`.

**Exact specification:**
1. **Accept Valid CDN Root Unions (`src/preset_store.py`):**
   - Replace static `_CDN_PATH_FILTERS` membership check with `_normalize_cdn_path_filter(raw: str) -> str | None`: accept `"*"` OR any non-empty `|`-delimited deduplicated union of canonical roots `{"a/", "v/", "b/", "s/", "m/"}` (normalized in canonical order, e.g., `"a/|v/|b/|s/"` or `"a/|m/"`).
2. **Non-Destructive Overflow & Unrecognized Entry Preservation (`src/preset_store.py`):**
   - Add an internal raw-list loader that separates valid normalized presets from overflow (`raw[MAX_USER_PRESETS:]`) or unrecognized entries instead of silently erasing them on mutation:
     - In `delete_user_preset(preset_id)`: delete ONLY the matching preset ID from the raw file (preserving any valid entries beyond index 100!). Never drop entries 100..N during a delete!
     - In `save_user_preset(...)`: if raw valid entries already exceed `MAX_USER_PRESETS` (manually edited file) and this is a new preset (not updating an existing ID), raise `PresetStoreError` cleanly without mutating/truncating the file!
     - Add optional `reserved_names: Collection[str] = ()` (defaulting to built-in `PRESETS` labels when checked by callers, or checking against built-in preset labels directly without introducing circular imports) so saving a new recipe with a built-in name like `"Unit CG"` fails with a clear `PresetStoreError`.
3. **Fix `resolve_preset_targets()` (`src/preset_resolver.py`):**
   - Resolve CDN root filter via `cdn_path_filter` first (when present and non-empty), else `cdn` (treating `"custom"` or empty as `"*"`).
   - Pass `literal=bool(preset.get("literal", False))` into filter compilation so saved literal recipes resolve identically to how `preset_store` validated them.

---

### 1.3 Explorer `new_character` Movie Matching, Error Surfacing & Glossary Fixes (`src/cdn_explorer_tree.py`, `src/glossary.py` — `Qwen S06-06`, `S06-10`, `S06-11`)
**Live evidence (`b4dbefe5` `src/glossary.py:217, 295, 318-320`, `src/cdn_explorer_tree.py:1163-1172, 2452-2455, 2523-2536`):**
1. **`src/glossary.py:217`:** Literal Indonesian string `"emblem": "Badge / title profil pemain"` → fix to `"emblem": "Player profile badges and titles"`.
2. **`src/glossary.py:318-320`:** `explain_asset_name()` substring-matches 4+ char codenames inside unrelated words (`"still"` in `"distill"`, `"room"` in `"broom"`, `"dear"` in `"dearest"`). Require token/separator boundaries (start/end or `[_./ -]`) around matched codenames!
3. **`src/glossary.py:295`:** `explain_manifest_name()` claims `"Unity AssetBundle manifest (a/)"` for every unknown name — return `"Unknown CDN manifest"` (or detect sound/movie hints) when the name does not end with `_assetmanifest`.
4. **`src/cdn_explorer_tree.py:1163-1172`:** Who×What movie matching checks `"cutin"` and `"character"`, omitting `"new_character"`. Include `"new_character"` matching against `art_variant_ids` / `resolved_unit_ids` (matching the exact 6-digit unit ID token in `new_character_<id>` filenames).
5. **`src/cdn_explorer_tree.py:2523-2536`:** When `IntentResolver` raises inside `filter_tree()`, record a concise diagnostic note on the returned `TreeFilterResult` (or log via `logging.getLogger(__name__).warning(...)`) instead of swallowing silently with zero trace.

---

### 1.4 CLI Contracts, Launcher Preflight, CP932 Safety & Hermetic Config (`priconne_asset_extractor.py`, `kyouka_asset_explorer.py`, `src/cli.py`, `src/cli_json_reports.py` — `GPT F-01`..`F-07`, `Qwen M1`..`M4`, `M6`, `M7`, `L2`, `L4`, `L6`, `L7`)
**Live evidence (`PR #203`, `PR #205`, `PR #207`, `PR #209`, `da5552f6`):**
1. **Atlas cancellation exit `130` (`src/cli.py::_run_atlas` — `GPT F-03`, `Qwen M1` Dual-Confirmed Med):**
   - Change `return 0 if payload["outcome"] == "ok" else 1` to `return {"ok": 0, "cancelled": 130}.get(payload["outcome"], 1)`.
2. **Windows CP932 TTY crash (`kyouka_asset_explorer.py`, `priconne_asset_extractor.py`, `src/cli.py` — `GPT F-02`, `Qwen L4` Dual-Confirmed Med):**
   - Add a small helper `_ensure_safe_console_streams()` called on startup in `kyouka_asset_explorer.py`, `priconne_asset_extractor.py`, and `src/cli.py` (`run_interactive` / `_run_export_unit_jsonl`):
     - If a stream is NOT a TTY (piped/redirected, or JSON mode): `stream.reconfigure(encoding="utf-8", errors="replace")`.
     - If a stream IS a TTY (interactive Windows console): `stream.reconfigure(errors="replace")` so legacy CP932 consoles NEVER crash with `UnicodeEncodeError` on em-dash `—`, middle dot `·`, or non-CP932 JP characters while keeping the native console codepage readable! (In frozen mode, keep `not isatty() -> utf-8/replace` AND `isatty() -> errors="replace"`.)
   - Also keep `_run_bundle_names` JSON output consistent with `ensure_ascii=False` (or verify `test_bundle_renamer.py` compatibility).
3. **Launcher missing-`requests` preflight & headless routing (`priconne_asset_extractor.py` — `GPT F-01`, `F-06`, `F-07`, `Qwen M3`, `L2`, `L6`, `L7`):**
   - **CRITICAL COMPATIBILITY SEAM:** `tests/test_cli_update_master_db.py`, `tests/test_bundle_renamer.py`, and `tests/test_unit_jsonl_export.py` invoke `priconne_asset_extractor._ensure_requests(args)` directly with `find_spec` patched to `None`! Preserve `_ensure_requests(args)` and its exact JSON payload schemas (`17` keys for `update-master-db`, `13` keys for `export_unit_jsonl`, etc.)!
   - **Fix modifier-only false triggers (`GPT F-01`):**
     - `_has_bundle_name_option(args)` must require an actual operation flag (`--normalize-bundle-names` or `--revert-bundle-names`), NOT modifier-only flags (`--apply`, `--bundle-family`, `--batch-id`).
     - `_has_unit_export_option(args)` must require `--export-unit-jsonl`, NOT modifier-only flags (`--db`, `--overwrite`).
   - **Unblock `--app-version` & `--help` when `requests` is absent (`GPT F-06`):**
     - Handle standalone `--app-version` before `_ensure_requests(args)` (print `PriconneRe:TL — Kyouka Asset Explorer v<ver>` using `_read_application_version_fallback()` and exit `0`).
     - Handle standalone `--help` / `-h` cleanly when `requests` is absent (or note in §3 whether lazy-importing `Dataminer` inside `src/cli.py` lets `argparse --help` run directly without `requests`!).
   - **Fix hardcoded `provider="official_cdb"` in missing-`requests` fallback (`GPT F-07`):**
     - Read configured provider from `kyouka_config.json` (pure stdlib JSON read, no `requests` needed) or emit `"unknown"` when unreadable, instead of blindly asserting `"official_cdb"`.
   - **Fix `--gui` swallowing non-headless ops (`Qwen M3`) & GUI fallback nits (`Qwen L6`, `L7`):**
     - Expand `has_headless_op` to include ALL CLI operation flags (`--manifest`, `--retry-failed`, `--explain`, `--resolve-alias`, `--validate-sample`, `--inspect-cdb`, `--extract-cdb`, `--export-cdb-text`, `--export-unity-text`, `--atlas-*`, `--restore-canvas`, `--normalize-bundle-names`, `--revert-bundle-names`, `--export-unit-jsonl`, `--update-master-db`, `--list-bundles`) so `--gui --manifest X` or `--gui --retry-failed` is forwarded to `src/cli.py` and rejected with exit `2` instead of silently launching the GUI!
     - Initialize `tk = None` before `try: import tkinter as tk` in the GUI launch block (`L6`) and guard `isinstance(exc, tk.TclError)` with `tk is not None`.
     - Send `[INFO] GUI is unavailable...` fallback print to `file=sys.stderr` (`L7`).
4. **Global `allow_abbrev=False`, Hermetic `--no-config` / `--config PATH`, Sanitized Errors & Conflict Parity (`src/cli.py` — `GPT F-04`, `F-05`, `Qwen M2`, `M4`, `M6`, `M7`, `L7`):**
   - Set `allow_abbrev=False` on `argparse.ArgumentParser` in `_build_arg_parser()` (`GPT F-05`).
   - Add `--no-config` (`action="store_true"`, uses clean `RuntimeSettings()` defaults without reading disk/CWD) and `--config PATH` (loads explicit config file; mutually exclusive with `--no-config`; fail with exit `2` if combined or if `--config` path does not exist).
   - Wire `--no-config` / `--config` into ALL settings-loading CLI entry points (`--update-master-db`, `--list-bundles`, `--manifest`, `--retry-failed`, `--export-unit-jsonl` when `--db` is absent, interactive mode).
   - In `_run_sync_bundles_json`: add `"config_source"` (`"no_config"`, `"explicit"`, or `"default"`) and complete conversion toggles (`convert_text`, `convert_storydata`, `convert_spine`, `convert_audio`, `convert_video`) to `effective_settings` (backward-compatible additive keys).
   - In `_run_update_master_db`:
     - Route `err_text` through `sanitize_cli_error_message(err_text)` from `src.cli_json_reports` (`Qwen M2`).
     - Omit `Path.cwd() / "master.db"` from `legacy_candidates` in headless `--update-master-db` (`Qwen M7`, keeping `settings.resolve_output_dir() / "master.db"` and `bundled_database_candidates()` only).
   - In `src/cli.py::main`: reject `--gui` combined with any CLI operation, and reject conflicting human-mode ops (`--explain` + `--manifest`, `--retry-failed` + `--manifest`, `--resolve-alias` + `--manifest`) cleanly with `parser.error(...)` (exit `2`, `Qwen M3`/`M4`).
   - In `configure_settings_wizard`: catch `EOFError` cleanly (returning defaults / exiting cleanly without traceback, `Qwen L7`).

---

## 2. Files Strictly in Scope (Track 5 of 6)

- **S06 (Search, Metadata, Presets & Glossary):**
  - `src/metadata_catalog.py`
  - `src/metadata_asset_links.py`
  - `src/dataminer.py` *(ONLY `find_cdn_asset_queries()` — do NOT touch pipeline code edited in Track 3!)*
  - `src/preset_store.py`
  - `src/preset_resolver.py`
  - `src/cdn_explorer_tree.py`
  - `src/glossary.py`
- **S07 (CLI & Entrypoints):**
  - `src/cli.py`
  - `src/cli_json_reports.py` *(only if a small helper tweak is needed)*
  - `priconne_asset_extractor.py`
  - `kyouka_asset_explorer.py`

**Strictly OUT OF SCOPE for Track 5:**
- `src/gui.py`, `src/ui/*` (Track 6 owns GUI preset save lock, CDN dropdown union display, and GUI lifecycle).
- `tests/*`, version/doc bumps, `git push`, PR, or merge.

---

## 3. Open Critique & Alternative Solutions Space for Smart Agent (Senior AI Peer)

Smart Agent is explicitly invited to inspect live source and **push back or propose a cleaner solution** on any of these design points:

1. **Lazy `Dataminer` import in `src/cli.py` vs pre-import `_ensure_requests` (`GPT F-01`, `F-06`):** Check whether `src/cli.py` top-level imports `requests` transitively via `from .dataminer import ...` (line 28). If moving `Dataminer` imports inside `_run_noninteractive` / `run_interactive` is small and doesn't break monkeypatch seams in `tests/test_cli_bundle_json.py` / `test_cli_update_master_db.py` / `test_cli_exit_codes.py`, then `argparse` can parse `--help`, `--app-version`, and modifier-only usage errors *before* checking `requests`! Verify those 3 test files before deciding whether to keep the tightened launcher `_ensure_requests` or move parsing ahead of the dependency check.
2. **Reserved built-in preset names (`src/preset_store.py` vs `src/cli.py`):** Avoid circular imports (`src/cli.py` imports `preset_store` or `gui.py` imports both). Passing `reserved_names: Collection[str] = ()` to `save_user_preset()` (or defining a small constant tuple of built-in labels) keeps imports clean — check live import graph first.
3. **`--no-config` / `--config` with strict flag islands (`--normalize-bundle-names`, `--export-unit-jsonl`, `--atlas-*`):** Verify how `_BUNDLE_NAME_FLAGS`, `_UNIT_EXPORT_ALLOWED_FLAGS`, and `_run_atlas`'s `allowed` set handle flags: atlas and bundle-naming already never load `kyouka_config.json`, while `--export-unit-jsonl` loads it when `--db` is omitted. Decide cleanly whether `--export-unit-jsonl` should allow `--config` / `--no-config` in `_UNIT_EXPORT_ALLOWED_FLAGS`.
4. **CP932 TTY encoding policy (`GPT F-02`, `Qwen L4`):** Confirm on Windows Python 3.12 whether `stream.reconfigure(errors="replace")` (preserving console CP932 without mojibake) is strictly safer for interactive TTY than forcing `encoding="utf-8"` without changing the Win32 console codepage.
5. **Preset overflow behavior (`GPT S06-03` / `Qwen S06-01`):** Weigh keeping overflow entries untouched in raw JSON on `delete_user_preset` vs quarantining invalid entries in a sidecar/field without silently erasing user data.

---

## 4. Track 5 Completion & Checkpoint Contract (Tests Deferred)

1. Verify syntax ONLY (do NOT run `unittest` or `pytest`):
   - `py -3.12 -m py_compile` on every modified `.py` file in Track 5.
   - Confirm zero raw Japanese characters in all modified lines.
2. Create ONE clean local checkpoint commit in `D:\Kyouka-audit-marathon` on `fix/v1-1-7-audit-remediation-marathon`:
   - `checkpoint(5/6): harden Metadata exact-ID/G-07, preset preservation, glossary, and CLI contracts`
   - Do **NOT** `git push`, open a PR, or merge.
3. Publish a concise handoff report to `D:\A\Kyouka-Asset-Explorer\Reports\2027-01-01-track5-implementation-report.md` (on `main` of `D:\A`) ending with `[HANDOFF: READY FOR TRACK 6 (S08+S09+S10) — TESTS DEFERRED]`, listing local checkpoint SHA (`5/6`), changed files, design decisions on §3 critique items, and Remaining Verification checklist for Final Chores Session.
