# CODEX PROMPT — PHASE 5A: P1 UTILITIES & HEADLESS CLI (`v1.4`)

**Facts You May Rely On:**
- Layer 3 search indexes only locally extracted story/subtitle/text outputs; it is not remote CDN content search.
- BepInEx guard is read-only, recursive, and exact case-insensitive basename matching only.
- CLI must run without importing PySide6.

**Allowed Files to Create/Modify:** src/kyouka/db/master_db.py (raw export only), extracted_fts.py, src/kyouka/context/bepinex_guard.py, src/kyouka/cli.py, main.py, tests/test_phase5a_*.py. Do not create UI or edit pipeline internals.

**Context:** Load only the v1.4 shared contracts, this prompt, and the previous G8 Public Interface Summary. Do not load the full master plan or Phase 0 baseline.
**Workspace:** `D:\Kyouka-Asset-Explorer` | **Runtime:** `py -3.12` (64-bit Windows)
**Prerequisite:** Phase 4 Exit Report PASS.
**Scope:** P1 read-only raw DB export (`export_raw_rows()`), P1 local extracted FTS5 (`extracted_fts.py`), P1 read-only recursive exact-basename BepInEx guard (`bepinex_guard.py`), and P1 headless CLI (`cli.py` + `main.py` dispatch with zero `PySide6` import).
**Hard Stop:** Do NOT install `PySide6` or implement `src/kyouka/ui/*` in Phase 5A (reserved for Phase 5B so each session stays compact and low-token).

---

## 1. Implementation Requirements

### 1.1 P1 Core Utilities
1. **`src/kyouka/db/master_db.py` — P1 Read-Only Raw DB Export (`export_raw_rows()`):**
   - Export arbitrary `master.db` table rows or query results to **UTF-8 BOM CSV**, **raw JSON**, or **raw `INSERT`-only SQL** (strictly NO `*_translation` columns, NO carry-over, NO `reinject-db`).
2. **`src/kyouka/db/extracted_fts.py` — P1 Local Extracted Text Search (Layer 3):**
   - Index locally decoded story/subtitle files into `fts_extracted_text` via `StateStore` single writer.
   - **Deduplication Rule:** Before inserting `(logical_path, md5_hash, source_kind, output_path, content)`, delete any pre-existing row in `fts_extracted_text` matching `(logical_path, md5_hash)` so re-running extraction/conversion never creates duplicate hits.
   - Provide `index_converted_file(...)`, `reindex_workspace(workspace_dir)` (scans `workspace/converted/` for `.txt` / `.subtitle.json`), and `search_extracted(query)` supporting FTS5 `trigram` (`>= 3` chars) + escaped `LIKE` fallback (`< 3` chars). Clearly label scope as local downloaded files only.
   - **Boundary Discipline (`03_` §4):** `pipeline/` MUST NOT import `extracted_fts.py`. Callers are `cli.py` (this phase) and `ui/` (Phase 5B).
3. **`src/kyouka/context/bepinex_guard.py` — P1 Read-Only Duplicate Badge (`C4`):**
   - Scan optional user-configured `config.paths.bepinex_redirect_dir` **recursively** (`os.walk` / `rglob`, read-only; no-op if unconfigured or missing) for `.unity3d` / `.asset` files.
   - Match ONLY via **exact case-insensitive basename** (e.g., `storydata_4010078.unity3d`). NO fuzzy suffix matching, NO `storydata_storydata_` aliasing, and NO renaming/redirection actions.

### 1.2 `src/kyouka/main.py` & `src/kyouka/cli.py` (CLI-First Dispatch Without `PySide6`)
1. **`src/kyouka/main.py`:**
   - Call `multiprocessing.freeze_support()` FIRST at entry.
   - If `len(sys.argv) > 1` (including `--help`, `-h`, `--version`, `sync`, `delta`, `fetch`), dispatch directly to `kyouka.cli:run_cli(sys.argv[1:])` **WITHOUT importing `PySide6`**.
   - When `len(sys.argv) == 1` (no CLI arguments), lazy-import `kyouka.ui.main_window:launch_gui` (if not yet implemented before Phase 5B, print a clear English message and exit non-zero cleanly without crashing on import).
2. **`src/kyouka/cli.py` (Minimal P1 Headless CLI):**
   - `kyouka --version` / `kyouka --help`.
   - `kyouka sync [--db] [--force] [--truth-version N]`: Syncs CDN catalog (and optionally checks/updates `master.db` when `--db` is passed).
   - `kyouka delta report [--format md|csv|json] [--out <path>] [--acknowledge]`: Prints/exports unified delta report and optionally acknowledges baseline when `--acknowledge` is explicitly passed.
   - `kyouka fetch [--preset <name> | --filter <pattern>] [--stop-at download|extract|convert] [--handoff] [--dry-run] [--allow-bulk] [--yes]`:
     - Loads named presets strictly from `config/presets.json` via `get_resource_path()` (`delta-text`, `delta-textures`, `delta-handoff` — NO whole-catalog `story` preset per `T5`).
     - **T5 Bulk Guard:** If selected new/total download exceeds `500 MB`, abort with an English warning unless BOTH `--allow-bulk` AND `--yes` are explicitly provided (or `--dry-run` is passed).
     - **Layer 3 Hook (`C4`):** After `convert` stage succeeds on `story`/`subtitle` outputs, invoke `extracted_fts.index_converted_file(...)` directly from `cli.py`.

---

## 2. Mandatory Automated Tests (`tests/test_phase5a_*.py`)

1. `test_phase5a_p1_utils.py`:
   - `export_raw_rows()` outputs valid UTF-8 BOM CSV, raw JSON, and `INSERT`-only SQL (zero `*_translation` columns).
   - `extracted_fts.py` deduplicates `(logical_path, md5_hash)` on re-index and matches JP substrings + `<3`-char escaped `LIKE`.
   - `bepinex_guard.py` finds files inside nested subdirectories (recursive scan), matches exact case-insensitive basename ONLY, and rejects fuzzy suffix/partial matches.
2. `test_phase5a_cli.py`:
   - Subprocess check verifying `py -3.12 -m kyouka --help` and `--version` succeed WITHOUT importing `PySide6` (and assert `"PySide6" not in sys.modules` in an in-process dispatch test).
   - Verify `kyouka sync --db`, `kyouka sync --truth-version N`, `kyouka delta report --acknowledge`, and `kyouka fetch` T5 `>500 MB` bulk refusal without `--allow-bulk --yes` (and pass with `--dry-run`).
   - Verify `kyouka fetch --stop-at convert` indexes converted story output into `fts_extracted_text` via `cli.py` while `pipeline/` still has zero imports from `db/`.

---

## 3. Phase 5A Exit Gates & Report (`G8`)

Run in Windows PowerShell:
- `py -3.12 -m pytest -v` (all Phase 1–5A tests green).
- `py -3.12 -m kyouka --help` (clean English help; zero GUI window spawned).
- Confirm `03_` §4 boundaries (`cli.py` never imports `ui` or `PySide6`; `pipeline/` never imports `db/`).
- Output standardized `G8` Exit Report (including Section 6 Public Interface Summary) and STOP before Phase 5B.



## v1.4 CLI Locks (Override Any Conflicting Earlier Text)

- --filter is a case-sensitive glob over logical_path in the active snapshot only. It is not a regex and cannot select other snapshots. It must not bypass Movie/Sound opt-in or the T5 >500 MB bulk guard.
- delta report supports --acknowledge {all,cdn,db}; bare --acknowledge defaults to all. Acknowledge only target_snapshot_id and/or target_db_version_id shown in the generated report, never whichever row happens to be latest at execution time. Print exact IDs acknowledged.
- reindex_workspace joins scanned output directories to local_inventory.output_path to recover full pool/logical_path/md5 identity; never parse md5[:8] from folder names.
- fetch, AssetTable, and delta selection all use core/selection.py and JobSpec. No second implementation of selection/filter-to-job mapping.
- Add tests for glob semantics, opt-in guard, exact acknowledgement target IDs, and reindex identity.