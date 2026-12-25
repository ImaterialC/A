# Kyouka Bugfix Plan — Windows Extended-Path SQLite `file:` URI Normalization (`v1.0.143`)

Date: 2026-12-25
From: Lead Web AI
To: Smart Agent (Senior AI Peer) & Chores Agent
Status: **Ready for Smart Agent execution & peer critique** — Smart Agent is explicitly invited to audit every SQLite `uri=True` / `file:` call site across live `src/` and refine the helper signature/placement as warranted.
Target Version: `1.0.143` (recalculate from live `origin/main` at Chores promotion; do not bump during Smart Agent coding pass)

## 1. Baseline & Verified Failure Evidence

- **Target Repo & Baseline:** `ImaterialC/Kyouka-Asset-Explorer-Beta`, `origin/main` @ `ef2ff663acd3c96d011829aa39386f44b18f6d2c` (`v1.0.142`, M-09 complete, 0 open PRs).
- **Verified Windows CI Traceback (PR #195 run `51779457508`, job `160075252953`, recorded in `ImaterialC/A` `d0a60882`):**
  ```text
  test_download_and_install_serializes_processes_and_keeps_db_metadata_paired
  File "...\src\db_updater.py", line 1546, in _download_and_install_locked
  src.db_updater.DatabaseUpdateError: Downloaded master.db failed validation:
  SQLite validation failed: invalid uri authority: %3F
  ```
- **Exact Root Cause (Confirmed in `src/db_updater.py:569` & `src/mdb.py:19`):**
  ```python
  uri_path = quote(db_path.resolve().as_posix(), safe="/:")
  conn = sqlite3.connect(f"file:{uri_path}?mode=ro", uri=True)
  ```
  1. On Windows, `Path.resolve()` (or a caller-supplied extended-length path) can return a `\\?\C:\...` or `\\?\UNC\server\share\...` prefix.
  2. Calling `.as_posix()` on `\\?\C:\Users\...\master.db` produces `//?/C:/Users/.../master.db`.
  3. Calling `urllib.parse.quote(..., safe="/:")` encodes `?` to `%3F`, yielding `file://%3F/C:/Users/.../master.db?mode=ro`.
  4. SQLite parses `//%3F/` as a URI authority hostname and immediately fails with `sqlite3.OperationalError: invalid uri authority: %3F`.

## 2. Objective & Strict Scope Boundary

Eliminate the Windows extended-path `//%3F/` SQLite URI failure permanently across **every** SQLite `uri=True` / `file:` connection builder in `src/` by centralizing path normalization and SQLite `file:` URI construction into one clean, shared pure helper:

1. **Shared Pure Helper (Proposed in `src/path_safety.py` right beside `_normalize_resolved_path`):**
   - `build_sqlite_file_uri(path: str | Path, *, mode: str = "ro", immutable: bool = False) -> str` (or equivalent clean API; refine if any caller uses extra query parameters or needs separate `normalize_sqlite_path` / `sqlite_readonly_uri`).
   - Behavior:
     - Expands & resolves the path (or normalizes an already-resolved path — verify whether any caller intentionally passes a pre-resolved or non-symlink-checked path!).
     - Strips Windows extended-length prefixes cleanly before `.as_posix()` and `quote(...)`:
       - `\\?\UNC\server\share\...` (case-insensitive `UNC`) -> `\\server\share\...` -> `//server/share/...` (preserving valid Windows UNC URI authority `file://server/share/...`).
       - `\\?\C:\...` -> `C:\...` -> `C:/...`.
       - Also handle already-slash-normalized `//?/UNC/...` and `//?/...` defensively (ensuring cross-platform tests and POSIX-string inputs cannot slip through).
     - Percent-encodes path characters safely (`quote(..., safe="/:")`), preserving literal `#`, `?`, `%`, and spaces inside normal directory/file names (e.g., `dir#1/my?db%20.sqlite` must encode to `%23`, `%3F`, `%25`, `%20` without corrupting valid drive colons or separators).
     - Appends query parameters cleanly (`?mode=ro`, `?mode=ro&immutable=1`, etc.).
2. **Repo-Wide Call-Site Audit & Migration (`src/`):**
   - Audit EVERY `sqlite3.connect(..., uri=True)` and `file:` URI builder in `src/` (including `src/db_updater.py`, `src/mdb.py`, `src/coneshell_v3.py`, `src/cdb_master_adapter.py`, `src/cdb_anchor_map.py`, `src/cdb_full_extract.py`, `src/delta_update.py`, `src/alias_catalog.py`, `src/intent_resolver.py`, `src/asset_inventory.py`, `src/metadata_catalog.py`, and any others found via grep).
   - Migrate every vulnerable or duplicated `quote(...as_posix(), safe="/:")` SQLite URI site to the shared helper while preserving each caller's exact query flags (`mode=ro`, `immutable=1`, `timeout=...`, `check_same_thread=...`, `PRAGMA query_only = ON`, `set_progress_handler`, symlink checks).
   - Keep existing internal helper names (e.g. `_sqlite_uri` in `src/coneshell_v3.py`, if imported by `src/cdb_master_adapter.py` or tests) as thin wrappers or re-exports so zero external/test imports break.

**Strictly Out of Scope:**
- Any changes to `.github/workflows/riri-ai-slices.yml` (separate optional CI hygiene).
- Any changes to Master DB schema, adapter specs, GUI layout, or `src/dataminer.py` / `src/ui/*`.
- Any weakening of existing symlink/reparse-point checks (`_reject_link_components` in `coneshell_v3.py` / `cdb_master_adapter.py`) or read-only guarantees (`mode=ro`, `immutable=1`, `PRAGMA query_only = ON`).

## 3. Edge Cases & Verification Questions for Smart Agent (Senior AI)

Inspect live `src/` carefully and push back or refine as needed:

1. **Symlink-safety ordering:** In `src/coneshell_v3.py` and `src/cdb_master_adapter.py`, `_reject_link_components` runs BEFORE `.resolve()`. Ensure delegating `_sqlite_uri` to the shared helper preserves that exact check order and never weakens link rejection.
2. **Exact query flags per call site:** Some sites use `?mode=ro` (e.g., `src/db_updater.py`, `src/mdb.py`, `src/delta_update.py`), while decoded CDB readers use `?mode=ro&immutable=1` (`src/coneshell_v3.py`, `src/cdb_master_adapter.py`). Preserve each caller's exact read-only / immutable semantics!
3. **Extended-length paths on real Windows `sqlite3.connect(..., uri=True)`:** Verify both:
   - Pure URI unit tests: `\\?\C:\Users\runneradmin\AppData\Local\Temp\x\master.db`, `\\?\UNC\server\share\master.db`, `\\?\unc\server\share\master.db`, `//?/C:/dir/master.db`, normal POSIX `/tmp/a#b?c%/master.db`, and Windows paths containing `#`, `?`, `%`, spaces.
   - Real SQLite connection tests: passing a real `\\?\<temp_db>` path on Windows (and mocked `Path.resolve()` returning `\\?\...` cross-platform) to `DatabaseUpdater.validate_database_file(...)`, `MDB(...)`, and sibling readers succeeds with zero `invalid uri authority: %3F` error.
4. **Device paths (`\\.\...`):** Check whether `\\.\` should be left untouched or rejected; do not silently rewrite unrelated device paths into local drive paths.
5. **Zero-JP & zero-UI import hygiene:** `src/path_safety.py` is a low-level stdlib-only module — keep it 100% stdlib (`urllib.parse.quote`, `pathlib`, `os`) with zero new runtime dependencies and zero raw Japanese characters.

## 4. Mandatory Test Plan

1. **Direct helper & cross-platform regression tests** (in `tests/test_path_safety.py` or a focused `tests/test_sqlite_uri.py`, plus targeted regression in `tests/test_db_updater.py`):
   - Extended drive prefix (`\\?\C:\...`, `//?/C:/...`) strips cleanly and never emits `//%3F/`.
   - Extended UNC prefix (`\\?\UNC\server\share\...`, case-insensitive `\\?\unc\...`, `//?/UNC/...`) normalizes to `file://server/share/...`.
   - Special filename/folder characters (`#`, `?`, `%`, spaces) inside normal paths still percent-encode cleanly and open via `sqlite3.connect(..., uri=True)`.
   - `DatabaseUpdater.validate_database_file()` and `MDB()` succeed when `Path.resolve()` returns an extended-length `\\?\...` path (tested cross-platform via mock + real `\\?\` path on `os.name == "nt"`).
   - Repo-wide guard check (or audit confirmation) verifying no remaining unnormalized `quote(...as_posix()...)` SQLite URI builder in `src/`.
2. **Existing regression suites that MUST remain 100% green:**
   - `tests/test_db_updater.py` (including `test_download_and_install_serializes_processes_and_keeps_db_metadata_paired`)
   - `tests/test_cdb_master_adapter.py`, `tests/test_cdb_anchor_map.py`, `tests/test_cdb_full_extract.py`, `tests/test_coneshell_v3.py` (if present)
   - `tests/test_delta_update.py`, `tests/test_alias_catalog.py`, `tests/test_intent_resolver.py`, `tests/test_metadata_catalog.py`, `tests/test_asset_inventory.py`, `tests/test_pipelined_dataminer.py`

## 5. Execution Split (Quota-First Contract)

- **Phase 1 — Smart Agent (Tier 4, Core Engineering):**
  - Fetch `origin/main` and create clean worktree/branch `fix/windows-sqlite-uri-extended-path` from `ef2ff663acd3c96d011829aa39386f44b18f6d2c` (`v1.0.142`).
  - Audit EVERY SQLite `uri=True` / `file:` call site in `src/`, refine/implement the shared helper and call-site migrations, and add lean cross-platform + Windows extended-path regression tests.
  - Stop after coding and `py_compile` / AST / zero-JP / grep-audit sanity checks (do NOT run full test sweeps, Ruff loops, `1.0.143` version/doc sync, commit, or push).
  - Publish implementation report to `ImaterialC/A/Kyouka-Asset-Explorer-Beta/Reports/2026-12-25-fix-windows-sqlite-uri-implementation-report.md`.
- **Phase 2 — Chores Agent (Tier 3):**
  - Run all affected DB/CDB/Delta/Inventory suites (including `test_download_and_install_serializes_processes_and_keeps_db_metadata_paired` and real Windows `\\?\` SQLite tests), Ruff, zero-JP scan, `compileall`, and full discovery (`KYOUKA_STORY_SAMPLE_DIR=__nonexistent__`).
  - Update owning doc (`docs/ledger/MASTER_DB.md` / `docs/ledger/ARCHITECTURE.md` briefly if appropriate), bump `1.0.142 -> 1.0.143` (`src/__init__.py`, `README.md`, `LEDGER.md`), commit & push branch, and publish verification report to `ImaterialC/A`.
- **Phase 3 — Lead Web AI (Tier 1):**
  - Open PR, audit exact head + Windows/Ubuntu CI, squash-merge, close out the bugfix, and immediately advance to **`M-08` (All-in-One Atlas Utility)**!
