# Kyouka Bugfix Implementation Plan (Rev 2) — Windows Extended-Path SQLite `file:` URI Normalization (`v1.0.143`)

Date: 2026-12-25
From: Lead Web AI
To: Smart Agent (Senior AI Peer) & Chores Agent
Status: **Ready for Smart Agent critique, refinement, and execution** — Smart Agent is explicitly invited to audit live `src/` & `tests/`, challenge any assumption below, simplify or strengthen the helper contract, and push back where live code reveals a cleaner or safer design.
Target Version: `1.0.143` (recalculate from live `origin/main` at Chores promotion; do not bump during Smart Agent coding pass)

---

## 1. Baseline & Verified Production Incident

- **Target Repo & Baseline:** `ImaterialC/Kyouka-Asset-Explorer-Beta`, `origin/main` @ `ef2ff663acd3c96d011829aa39386f44b18f6d2c` (`v1.0.142`, M-09 complete, 0 open PRs).
- **Exact Windows CI Failure Evidence (`ImaterialC/A` @ `d0a60882`, PR #195 run `51779457508`, job `160075252953`):**
  ```text
  FAIL: test_download_and_install_serializes_processes_and_keeps_db_metadata_paired
        (test_db_updater.DatabaseUpdaterTests)
  Process SpawnProcess-7:
    File "...\src\db_updater.py", line 1475, in download_and_install
      return self._download_and_install_locked(...)
    File "...\src\db_updater.py", line 1546, in _download_and_install_locked
      raise DatabaseUpdateError(...)
  src.db_updater.DatabaseUpdateError: Downloaded master.db failed validation:
  SQLite validation failed: invalid uri authority: %3F
  ```
- **Verified Failure Mechanism:**
  1. On Windows, `Path.resolve()` delegates to `os.path.realpath()` / Win32 `GetFinalPathNameByHandleW()`, which intermittently retains the Win32 extended-length prefix (`\\?\C:\...` or `\\?\UNC\server\share\...`) under spawned worker processes, temp directories, junctions, or long paths.
  2. Two distinct vulnerable patterns exist across `src/`:
     - **Pattern A (`quote(resolved.as_posix(), safe="/:")`):** Calling `.as_posix()` on `\\?\C:\Users\...\master.db` turns backslashes into `//?/C:/Users/.../master.db`. Passing that to `urllib.parse.quote(..., safe="/:")` encodes `?` into `%3F`, producing `file://%3F/C:/Users/.../master.db?mode=ro`.
     - **Pattern B (`path.resolve().as_uri() + "?mode=ro&immutable=1"`):** On Windows Python 3.12, `PureWindowsPath(r"\\?\C:\foo\bar.sqlite").as_uri()` sees a non-2-char drive (`\\?\C:`), treats `\\?\` as a UNC authority, and encodes `?` to `%3F`, likewise producing `file://%3F/C:/foo/bar.sqlite?mode=ro&immutable=1`.
  3. SQLite's URI parser (`sqlite3ParseUri`) interprets the leading `//%3F/` as a non-empty URI host authority (`%3F`) and fails closed with `sqlite3.OperationalError: invalid uri authority: %3F`.
  4. Notably, SQLite's Windows VFS (`winFullPathname`) cannot accept `\\?\` or `//?/` inside a `file:` URI at all; it expects standard RFC 8089 `file:///C:/...` (or `file://server/share/...` for UNC) and handles Win32 wide/extended paths internally when opening files.

---

## 2. Source-Verified Audit of All SQLite URI Call Sites in `src/`

Every site below was verified directly from repository source commits; Smart Agent MUST still run a full grep across live `src/` (`uri=True`, `file:`, `as_uri`, `sqlite3.connect`) to catch any additional or refactored call sites.

| # | Module & Location | Current Pattern (Verified) | Query Flags & Connection Options | Vulnerability & Preservation Notes |
|---|---|---|---|---|
| 1 | `src/db_updater.py` (`DatabaseUpdater.validate_database_file`, ~L569) | `quote(db_path.resolve().as_posix(), safe="/:")` -> `f"file:{uri_path}?mode=ro"` | `?mode=ro`, `uri=True` | **Confirmed CI failure site.** Check if `db_updater.py` has any second `sqlite3.connect` site. Keep `DatabaseValidationResult` error handling intact. |
| 2 | `src/mdb.py` (`MDB.__init__`, ~L18–24) | `resolved_path = Path(path).expanduser().resolve()` -> `quote(resolved_path.as_posix(), safe="/:")` -> `f"file:{uri_path}?mode=ro"` | `?mode=ro`, `uri=True`, `check_same_thread=False` | **Vulnerable (Pattern A).** Note: keep `self._path = resolved_path` semantics aligned with `tests/test_cdb_master_adapter.py` (`dm.mdb.path == derived_db.resolve()`), or verify whether normalizing `self._path` affects any equality assertions. |
| 3 | `src/delta_update.py` (`_readonly_connection`, ~L341–343) | `f"file:{quote(path.resolve().as_posix(), safe='/:')}?mode=ro"` | `?mode=ro`, `uri=True` | **Vulnerable (Pattern A).** Used by `build_master_record_snapshot()` and `export_changed_master_translation_entries()`. |
| 4 | `src/alias_catalog.py` (`_sqlite_ro_uri`, ~L480–483) | `resolved = path.expanduser().resolve()` -> `quote(resolved.as_posix(), safe="/:")` -> `f"file:{quoted}?mode=ro&immutable=1"` | `?mode=ro&immutable=1`, `uri=True`, `PRAGMA query_only = ON`, `set_progress_handler` | **Vulnerable (Pattern A).** Used by `load_units_from_sqlite()` after `lstat()` symlink/regular-file check. Keep `_sqlite_ro_uri` wrapper name if anything imports/tests it. |
| 5 | `src/intent_resolver.py` (`_sqlite_ro_uri`, ~L345–348) | Exact copy of `alias_catalog._sqlite_ro_uri` | `?mode=ro&immutable=1`, `uri=True`, `PRAGMA query_only = ON`, `set_progress_handler` | **Vulnerable (Pattern A).** Used by `_LazyMasterDbCache._load_from_sqlite()` after `lstat()` symlink/regular-file check. |
| 6 | `src/coneshell_v3.py` (`_sqlite_uri`, ~L381–383) | `path.resolve().as_uri() + "?mode=ro&immutable=1"` | `?mode=ro&immutable=1`, `uri=True`, `PRAGMA query_only = ON`, `set_progress_handler` | **Vulnerable (Pattern B).** Also imported & reused by **`src/cdb_master_adapter.py`**, **`src/cdb_anchor_map.py`**, and **`src/cdb_full_extract.py`**! Updating `_sqlite_uri` to delegate to the shared helper fixes all 4 CDB modules in one stroke while preserving the `_sqlite_uri` import seam. |
| 7 | **Live grep check required:** `src/asset_inventory.py`, `src/metadata_catalog.py`, `src/cdb_anchor_map.py`, `src/cdb_master_adapter.py`, `src/cdb_full_extract.py`, `src/translation_export.py`, `src/master_db_translation.py`, `src/cli.py`, `src/gui.py` | Confirm whether any other `sqlite3.connect` uses `uri=True` or `file:` (note: writable SQLite opens like `AssetInventory` / derived DB creation use regular `sqlite3.connect(path)`, not `uri=True`, and should not be needlessly changed unless they build a URI). | — | Verify 0 unnormalized SQLite `file:` URI builders remain anywhere in `src/`. |

---

## 3. Proposed Design — Shared Pure Helper in `src/path_safety.py`

### 3.1 Placement & Module Hygiene
- Place the shared helper in **`src/path_safety.py`** alongside `_normalize_resolved_path()`.
- `src/path_safety.py` is already imported across the codebase, has **zero** third-party/UI/UnityPy dependencies (100% Python stdlib: `os`, `re`, `pathlib`, `urllib.parse`), and causes zero import cycles.
- Strict zero-JP compliance: zero raw Japanese characters in `src/path_safety.py`, any modified `src/` file, or any new/modified test file (use `\uXXXX` escapes if testing non-ASCII filenames).

### 3.2 Recommended API Surface (Open to Smart Agent Refinement)

Splitting path-string normalization from `Path.resolve()` makes the logic both cleaner and trivially testable cross-platform (including testing Windows `\\?\` / `\\?\UNC\` strings on `ubuntu-latest` CI):

1. **`_strip_windows_extended_prefix(raw_path: str) -> str`** (pure string helper, OS-independent):
   - Reject empty strings or NUL (`\x00`) bytes with `ValueError`.
   - Normalize prefix checks strictly in this order (**UNC before drive!**):
     1. Extended UNC prefix — `\\?\UNC\...` or `//?/UNC/...` (case-insensitive on `UNC`, matching both backslashes and forward slashes):
        - Strip the 8-character prefix and return `"//" + remainder_with_forward_slashes` (require non-empty `<host>/<share>` or non-empty remainder; reject malformed empty UNC host).
     2. Extended drive prefix — `\\?\<Drive>:\...` or `//?/<Drive>:/...` where `<Drive>` is ASCII `[A-Za-z]`:
        - Strip the 4-character prefix and return `<Drive>:/...` (with backslashes converted to `/`).
     3. Reject unsupported Win32 device/volume namespaces rather than mangling them:
        - Any remaining `\\?\...` or `//?/...` (e.g., `\\?\Volume{guid}\...`) -> `raise ValueError(...)`.
        - Any Win32 device namespace `\\.\...` or `//./...` (e.g., `\\.\PhysicalDrive0`, `\\.\pipe\...`) -> `raise ValueError(...)`.
     4. Standard Windows UNC (`\\server\share\...` or `//server/share/...` where host is not empty): preserve `//server/share/...`.
     5. Standard Windows drive (`C:\...` or `C:/...`): preserve `C:/...`.
     6. Standard POSIX absolute (`/tmp/...`): preserve `/tmp/...`.

2. **`build_sqlite_file_uri(path: Path | str, *, mode: str = "ro", immutable: bool = False, resolve: bool = True) -> str`**:
   - Validates `mode` against SQLite's documented allowlist `{"ro", "rw", "rwc", "memory"}` (raising `ValueError` on unexpected values so query strings can never be injected).
   - Resolves path when `resolve=True`:
     - Wait — watch the cross-platform subtlety! When `resolve=True`, call `target = Path(path).expanduser().resolve()` and convert via `os.fspath(target)`.
     - Notice: if a unit test on **Linux** mocks `Path.resolve` to return a `PureWindowsPath(r"\\?\C:\foo\master.db")` or a string-like mock, `os.fspath(target)` gives `r"\\?\C:\foo\master.db"`, which `_strip_windows_extended_prefix` normalizes identically on both Linux and Windows!
     - When `resolve=False` (useful for pure string/URI unit tests or callers that already resolved), skip `expanduser().resolve()` and pass `os.fspath(path)` directly into normalization.
   - Builds an RFC 8089 / SQLite-compliant `file:` URI:
     - **Windows drive path** (`C:/dir/my #?% db.sqlite`):
       - Preserve `C:` verbatim; percent-encode the rest of the path with `quote(rest, safe="/")` (encoding spaces, `#`, `?`, `%`, non-ASCII UTF-8 bytes, and any stray `:`).
       - Emit **`file:///C:/dir/my%20%23%3F%25%20db.sqlite`** (3 slashes = explicit empty authority; matches `Path.as_uri()` and SQLite's URI specification).
     - **Windows UNC path** (`//server/share/dir/db.sqlite`):
       - Split into `host` and `/share/dir/db.sqlite`. Validate `host` is non-empty and does not contain `?`, `#`, or `%` tricks (reject malformed authority like `%3F` or `?`).
       - Percent-encode path segments with `quote(path_part, safe="/")`.
       - Emit **`file://{host}{encoded_path}`** (2 slashes = UNC authority `server`, matching `Path(r"\\server\share\db.sqlite").as_uri()`).
     - **POSIX absolute path** (`/tmp/dir #?% /db.sqlite`):
       - Collapse accidental leading `//` ONLY if not a Windows UNC path? Wait — be careful! On POSIX, `Path("/tmp/a.db").resolve()` always starts with a single `/` (never `//`, unless an implementation-defined POSIX `//` root exists). Rejecting or handling `//` explicitly: on POSIX (`os.name != "nt"`), if someone calls `build_sqlite_file_uri("//server/share/db.sqlite", resolve=False)` in a cross-platform unit test, it should format as a UNC URI `file://server/share/db.sqlite`! For standard single-slash `/tmp/...`, `quote(normalized, safe="/")` starts with `/`, so `f"file://{encoded}"` yields **`file:///tmp/dir%20%23%3F%25%20/db.sqlite`** (3 slashes = explicit empty authority, identical to `Path("/tmp/...").as_uri()`!).
     - **Relative paths (when `resolve=False`):** Either reject with `ValueError` (matching `Path.as_uri()` which requires an absolute path!) or resolve first. Failing closed on relative paths when `resolve=False` prevents ambiguous relative SQLite URIs.
   - Appends query parameters cleanly:
     - `query = f"mode={mode}&immutable=1" if immutable else f"mode={mode}"`
     - Returns `f"{base_uri}?{query}"`.

### 3.3 Check Interaction With Existing `_normalize_resolved_path()` in `src/path_safety.py`
- Inspect live `src/path_safety.py::_normalize_resolved_path(path: Path) -> Path`.
- Currently it strips `\\?\UNC\` (case-insensitive) and `\\?\` when `os.name == "nt"`.
- Consider whether `_normalize_resolved_path()` should stay focused on `Path` normalization (preserving all existing tests in `tests/test_pipelined_dataminer.py::test_windows_extended_unc_path_normalization_is_case_insensitive` and `tests/test_path_safety.py`) while sharing prefix constants or helpers cleanly with `build_sqlite_file_uri()`.

---

## 4. Call-Site Migration Details & Invariants to Preserve

1. **`src/db_updater.py::DatabaseUpdater.validate_database_file`:**
   - Replace `uri_path = quote(db_path.resolve().as_posix(), safe="/:")` + `sqlite3.connect(f"file:{uri_path}?mode=ro", uri=True)` with `sqlite3.connect(build_sqlite_file_uri(db_path, mode="ro"), uri=True)`.
   - Verify whether `validate_database_file` catches `ValueError` in addition to `sqlite3.Error` / `OSError` (or only `sqlite3.Error`) so invalid/device paths produce a clean `DatabaseValidationResult(valid=False, ...)` instead of an unhandled crash.
   - Remove unused `quote` import if no longer used in `src/db_updater.py`.
2. **`src/mdb.py::MDB.__init__`:**
   - Keep `resolved_path = Path(path).expanduser().resolve()` and `self._path = resolved_path` (verify `dm.mdb.path == derived_db.resolve()` in `tests/test_cdb_master_adapter.py`).
   - Build URI via `build_sqlite_file_uri(resolved_path, mode="ro", resolve=False)` (avoids double `.resolve()` syscall and respects mocked `Path.resolve()` in tests!).
   - Keep `uri=True, check_same_thread=False`.
   - Remove unused `quote` import in `src/mdb.py`.
3. **`src/delta_update.py::_readonly_connection`:**
   - Replace `uri = f"file:{quote(path.resolve().as_posix(), safe='/:')}?mode=ro"` with `uri = build_sqlite_file_uri(path, mode="ro")`.
   - Keep `sqlite3.connect(uri, uri=True)`. Check if `quote` is still used elsewhere in `src/delta_update.py` before removing it.
4. **`src/coneshell_v3.py::_sqlite_uri`:**
   - Keep `_sqlite_uri(path: Path) -> str` exported (imported by `src/cdb_master_adapter.py`, `src/cdb_anchor_map.py`, and `src/cdb_full_extract.py`).
   - Implement it as a thin 1-line delegate: `return build_sqlite_file_uri(path, mode="ro", immutable=True)`.
   - Verify **symlink/reparse safety ordering** in all 4 CDB callers: `_reject_link_components(...)` and `lstat()` still execute BEFORE `_sqlite_uri(path)` is called.
   - Verify `tests/test_coneshell_v3.py::test_unicode_and_uri_metacharacter_output_path` (`"Unicode 空白 # output.sqlite"` / `"Unicode 空白 #? output.sqlite"`) still passes on both Windows and POSIX!
5. **`src/alias_catalog.py::_sqlite_ro_uri` & `src/intent_resolver.py::_sqlite_ro_uri`:**
   - Replace both duplicated `quote(resolved.as_posix(), safe="/:")` implementations with thin delegates to `build_sqlite_file_uri(path, mode="ro", immutable=True)`.
   - Preserve `lstat()` non-symlink regular-file checks, `PRAGMA query_only = ON`, and `set_progress_handler` in both callers.
   - Remove unused `quote` imports if no longer used in either module.

---

## 5. Open Design Questions & Critique Space for Smart Agent (Senior AI)

Smart Agent is explicitly encouraged to evaluate live `src/` and push back on or refine any of the following:

1. **Exact URI format (`file:///C:/...` vs `file:C:/...`) & existing test assertions:**
   - Grep `tests/` for `"file:` / `_sqlite_uri` / `_sqlite_ro_uri` / `_readonly_connection` to confirm whether any test asserts a specific URI string format.
   - Verify on real Windows Python 3.12 `sqlite3` that `file:///C:/...` works identically for `?mode=ro` and `?mode=ro&immutable=1`, including paths with spaces, `#`, `%`, and non-ASCII characters.
2. **Case of `Path.resolve()` returning a path with existing `%` characters (e.g., `C:\Users\100%user\master.db`):**
   - Because `quote(..., safe="/")` encodes `%` -> `%25`, SQLite will decode `%25` back to literal `%` instead of trying to hex-decode `%us`! Add a regression test with `%20` / `100%` in a real temp directory name to prove zero double-encoding or premature decoding bugs.
3. **Should `MDB.path` stay raw `Path(path).expanduser().resolve()` or use `_normalize_resolved_path(...)`?**
   - Check all callers/tests referencing `.mdb.path` (especially `tests/test_cdb_master_adapter.py`). Keeping `MDB._path` as `Path(path).expanduser().resolve()` while normalizing only the URI string is the lowest-risk, zero-churn choice unless a caller specifically fails on `\\?\` in `MDB.path`.
4. **Symlink handling when caller passes `\\?\` path to `validate_obfuscated_sqlite` / `load_units_from_sqlite`:**
   - Confirm `_reject_link_components` in `src/coneshell_v3.py` and `lstat()` in `alias_catalog.py` / `intent_resolver.py` behave sensibly and never crash or weaken link rejection when given an extended path.
5. **Single `build_sqlite_file_uri` vs adding a `connect_sqlite_readonly` helper:**
   - Because callers differ in `check_same_thread`, `immutable`, `PRAGMA query_only = ON`, and `set_progress_handler` tick budgets, a focused pure URI builder (`build_sqlite_file_uri`) is likely cleaner than a bloated connection factory. Push back if you see a cleaner seam in live `src/`.

---

## 6. Comprehensive Test & Verification Plan

### A. New Direct Unit & Integration Regression Tests (Lean, Zero-JP)
Add focused tests in `tests/test_path_safety.py` (or a new `tests/test_sqlite_uri.py`) plus a targeted regression in `tests/test_db_updater.py`:
1. **Pure URI edge-case matrix (cross-platform — runs on both Windows and Ubuntu):**
   - `\\?\C:\Users\runneradmin\AppData\Local\Temp\t\master.db` -> `file:///C:/Users/runneradmin/AppData/Local/Temp/t/master.db?mode=ro` (assert `"//%3F/" not in uri`).
   - `//?/C:/Users/runneradmin/master.db` -> `file:///C:/Users/runneradmin/master.db?mode=ro`.
   - `\\?\UNC\fileserver\share\dir\master.db`, `\\?\unc\fileserver\share\dir\master.db`, `//?/UNC/fileserver/share/dir/master.db` -> `file://fileserver/share/dir/master.db?mode=ro`.
   - `immutable=True` -> appends `&immutable=1`.
   - Special characters (`spaces`, `#`, `?`, `%20`, `100%`, Unicode via `\u7a7a\u767d`) encode safely (`%20`, `%23`, `%3F`, `%2520`, `%25`, UTF-8 percent-escapes).
   - Fail-closed rejections: empty path, NUL byte, relative path with `resolve=False`, invalid `mode`, unsupported Win32 device/volume paths (`\\.\PhysicalDrive0`, `//./pipe/x`, `\\?\Volume{1234}\master.db`), malformed UNC (`\\?\UNC\`).
2. **Cross-platform mocked `Path.resolve()` regression (runs on BOTH Windows and Ubuntu):**
   - Patch `Path.resolve` (or pass a stub path object whose `.resolve()` returns `PureWindowsPath(r"\\?\C:\...")` / extended path string) and verify `build_sqlite_file_uri`, `coneshell_v3._sqlite_uri`, `alias_catalog._sqlite_ro_uri`, `intent_resolver._sqlite_ro_uri`, `DatabaseUpdater.validate_database_file`, `MDB`, and `delta_update._readonly_connection` NEVER pass `//%3F/` to `sqlite3.connect`.
3. **Real SQLite end-to-end tests:**
   - **Cross-platform:** Create a real SQLite DB in a temp directory containing spaces, `#`, and `%` (e.g., `dir #1 100%`), open it via `DatabaseUpdater.validate_database_file()`, `MDB()`, `delta_update.build_master_record_snapshot()`, `alias_catalog.load_units_from_sqlite()`, `intent_resolver.IntentResolver`, and `coneshell_v3.validate_obfuscated_sqlite()`.
   - **Windows-native (`@unittest.skipUnless(os.name == "nt", ...)`):** Pass an actual `Path(r"\\?\\" + str(db_path.resolve()))` extended-length path directly into `DatabaseUpdater.validate_database_file()`, `MDB()`, `delta_update.build_master_record_snapshot()`, `alias_catalog.load_units_from_sqlite()`, and `coneshell_v3.validate_obfuscated_sqlite()` — verifying real Windows `sqlite3.connect(..., uri=True)` opens and validates cleanly with zero `invalid uri authority: %3F`!
4. **Source hygiene guard:**
   - Add a small AST/regex guard test verifying zero remaining `quote(...as_posix()...)` SQLite URI patterns and zero raw `as_uri() + "?mode=` patterns exist in `src/`.
   - Confirm zero raw Japanese characters in all touched/new source and test files (and consider adding `src/path_safety.py` to zero-JP coverage if not already covered).

### B. Existing Suites That Must Pass 100%
- `tests/test_path_safety.py`
- `tests/test_db_updater.py` (including `test_download_and_install_serializes_processes_and_keeps_db_metadata_paired`)
- `tests/test_coneshell_v3.py` (including `test_unicode_and_uri_metacharacter_output_path`)
- `tests/test_cdb_master_adapter.py`
- `tests/test_cdb_anchor_map.py`
- `tests/test_cdb_full_extract.py`
- `tests/test_delta_update.py`
- `tests/test_alias_catalog.py`
- `tests/test_intent_resolver.py`
- `tests/test_metadata_catalog.py`
- `tests/test_pipelined_dataminer.py`
- Full discovery (`KYOUKA_STORY_SAMPLE_DIR=__nonexistent__`)

---

## 7. Strictly Out of Scope

- `.github/workflows/riri-ai-slices.yml` (separate optional CI hygiene).
- `src/gui.py`, `src/ui/*`, `src/dataminer*.py`, Master DB schemas, or CDB anchor specs.
- Weakening `_reject_link_components`, `lstat()` symlink rejection, `PRAGMA query_only = ON`, or `set_progress_handler` bounds.

---

## 8. Execution Split (Quota-First Contract)

- **Phase 1 — Smart Agent (Tier 4, Core Engineering):**
  - Fetch `origin/main` and create clean worktree/branch `fix/windows-sqlite-uri-extended-path` from `ef2ff663acd3c96d011829aa39386f44b18f6d2c` (`v1.0.142`; leave `D:\Kyouka-Asset-Explorer-Beta` untouched).
  - Critically audit live `src/` & `tests/` against Sections 2–6, refine or push back on any design detail where warranted, implement the shared helper + all call-site migrations + lean tests.
  - Stop after coding and `py_compile` / AST / grep-audit / zero-JP sanity checks (no full unittest sweep, Ruff loop, `1.0.143` version/doc sync, commit, or push).
  - Publish implementation handoff report to `ImaterialC/A/Kyouka-Asset-Explorer-Beta/Reports/2026-12-25-fix-windows-sqlite-uri-implementation-report.md`.
- **Phase 2 — Chores Agent (Tier 3):**
  - Run all focused suites (including `test_db_updater.py` spawn concurrency test & real Windows `\\?\` SQLite tests), Ruff, zero-JP scan, `compileall`, UnityPy/GUI/assets import checks, and full discovery (`KYOUKA_STORY_SAMPLE_DIR=__nonexistent__`).
  - Update owning doc (`docs/ledger/ARCHITECTURE.md` / `docs/ledger/MASTER_DB.md` concisely), bump `1.0.142 -> 1.0.143` (`src/__init__.py`, `README.md`, `LEDGER.md`), commit & push branch, and publish verification report to `ImaterialC/A`.
- **Phase 3 — Lead Web AI (Tier 1):**
  - Open PR, audit exact head + Windows/Ubuntu CI, squash-merge, close out the bugfix, and immediately advance to **`M-08` (All-in-One Atlas Utility)**.
