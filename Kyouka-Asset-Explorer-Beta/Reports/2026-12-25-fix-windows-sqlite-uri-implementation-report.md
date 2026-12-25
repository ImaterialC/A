# Kyouka Bugfix Implementation Report — Windows Extended-Path SQLite `file:` URI Normalization

- **Date:** 2026-12-25
- **Worktree:** `D:\Kyouka-Asset-Explorer-Beta-wt-sqlite-uri`
- **Branch:** `fix/windows-sqlite-uri-extended-path` (branched from `origin/main` @ `ef2ff663acd3c96d011829aa39386f44b18f6d2c`, `v1.0.142`)
- **Primary Local Checkout (`D:\Kyouka-Asset-Explorer-Beta`):** Untouched (`6fb02273`, clean)
- **Plan Reference:** `Kyouka-Asset-Explorer-Beta/Plans/2026-12-25-fix-windows-sqlite-uri-extended-path-plan.md` (Rev 2, `019a5c85`)

---

## 1. Plan Critique & Refinements Made Against Live `src/`

1. **Missed Vulnerable Call Site Caught by Live Grep (`src/cdb_master_adapter.py:351`):**
   - Rev 2 noted `src/cdb_master_adapter.py` only as a consumer of `coneshell_v3._sqlite_uri`, missing a second `sqlite3.connect(..., uri=True)` site in `_validate_derived_database(path)` that used Pattern A (`f"file:{quote(path.resolve().as_posix(), safe='/:')}?mode=ro"`).
   - Migrated `_validate_derived_database` to `build_sqlite_file_uri(path, mode="ro")`, widened its `except (OSError, sqlite3.Error)` to `except (OSError, sqlite3.Error, ValueError)` (matching `DatabaseUpdater.validate_database_file`), and removed the now-unused `quote` import.
2. **Direct Script Execution Compatibility for `src/coneshell_v3.py`:**
   - Because `src/coneshell_v3.py` carries a `#!/usr/bin/env python3` shebang and previously had zero relative imports, imported `build_sqlite_file_uri` with a `try: from .path_safety ... except ImportError: from path_safety ...` fallback so both package import and direct script invocation continue to work.
3. **Strict RFC 8089 URI Format & Fail-Closed Prefix Ordering (`src/path_safety.py`):**
   - Adopted `file:///C:/...` for Windows drives, `file://server/share/...` for UNC paths, and `file:///...` for POSIX paths, matching `Path.as_uri()` and SQLite's `sqlite3ParseUri` specification without emitting `//%3F/`.
   - Checked `//?/UNC/` (case-insensitive, backslash and forward-slash) before `//?/<Drive>:/`, rejected unsupported Win32 namespaces (`\\.\...`, `\\?\Volume{...}\...`, malformed UNC, empty/NUL, relative paths with `resolve=False`), and allowlisted SQLite `mode` (`ro`, `rw`, `rwc`, `memory`).
   - Kept `MDB._path = Path(path).expanduser().resolve()` unchanged to preserve existing `dm.mdb.path == derived_db.resolve()` assertions in `tests/test_cdb_master_adapter.py`, passing `resolve=False` to `build_sqlite_file_uri` to avoid redundant `.resolve()` calls.
4. **Zero-JP Guard Scope Accuracy:**
   - Live scan confirmed `src/alias_catalog.py` legitimately contains kana-to-romaji lookup tables (307 pre-existing JP characters; our diff only removed 4 lines and added 2 ASCII lines), while the other 7 touched `src/` files and `tests/test_sqlite_uri.py` have strictly `0` raw Japanese characters and are enforced in `SqliteUriSourceHygieneTests`.

---

## 2. Full Audit of All SQLite Call Sites in `src/`

| # | Module & Function | Status | Connection Semantics Preserved |
|---|---|---|---|
| 1 | `src/path_safety.py` (`_validate_unc_remainder`, `_strip_windows_extended_prefix`, `build_sqlite_file_uri`) | **Added (100% stdlib)** | RFC 8089 `file:` URI builder exported in `__all__` |
| 2 | `src/db_updater.py` (`DatabaseUpdater.validate_database_file`, L570) | **Migrated** | `?mode=ro`, `uri=True`, `(OSError, sqlite3.Error, ValueError)` handling |
| 3 | `src/mdb.py` (`MDB.__init__`, L20–24) | **Migrated** | `?mode=ro`, `uri=True`, `check_same_thread=False`, `self._path = resolved_path` |
| 4 | `src/delta_update.py` (`_readonly_connection`, L352) | **Migrated** | `?mode=ro`, `uri=True` |
| 5 | `src/coneshell_v3.py` (`_sqlite_uri`, L583) | **Migrated** | `?mode=ro&immutable=1`, `PRAGMA query_only = ON`, progress handler; seam preserved for `cdb_master_adapter.py:319`, `cdb_anchor_map.py:266`, `cdb_full_extract.py:308` |
| 6 | `src/cdb_master_adapter.py` (`_validate_derived_database`, L351) | **Migrated** | `?mode=ro`, `uri=True`; widened catch to include `ValueError` |
| 7 | `src/alias_catalog.py` (`_sqlite_ro_uri`, L488) | **Migrated** | `?mode=ro&immutable=1`, pre-open `lstat()`, `PRAGMA query_only = ON`, progress handler |
| 8 | `src/intent_resolver.py` (`_sqlite_ro_uri`, L398) | **Migrated** | `?mode=ro&immutable=1`, pre-open `lstat()`, `PRAGMA query_only = ON`, progress handler |
| 9 | `src/asset_inventory.py:152`, `src/cdb_master_adapter.py:607` | **Audited, untouched** | Standard writable `sqlite3.connect(path)` (non-URI) |

---

## 3. Sanity Checks Run (Uncommitted Worktree)

- `python -m py_compile` on all 8 modified `src/` files + `tests/test_sqlite_uri.py`: **PASS (`PY_COMPILE_OK`)**
- Full `src/` grep (`uri=True`, `'file:`, `"file:`, `as_uri`, `sqlite3.connect`): **PASS** (zero remaining unnormalized URI builders; all `file:` URI construction centralized in `src/path_safety.py`)
- AST audit of every `sqlite3.connect(..., uri=True)` in `src/`: **PASS (`AST_URI_VIOLATIONS: []`)**
- Zero-JP scan on `src/path_safety.py`, `src/mdb.py`, `src/db_updater.py`, `src/delta_update.py`, `src/coneshell_v3.py`, `src/cdb_master_adapter.py`, `src/intent_resolver.py`, `tests/test_sqlite_uri.py`: **PASS (0 matches)**
- **Unverified (deferred to Chores Agent per execution split):** `unittest` suites, Ruff, `compileall`, version/doc sync (`1.0.143`), git commit, and push.

---

## 4. Handoff & Remaining Verification Checklist for Chores Agent

```text
[HANDOFF: READY FOR TESTING & CHORES]
- Changes:
  - src/path_safety.py: added _validate_unc_remainder, _strip_windows_extended_prefix, build_sqlite_file_uri (stdlib-only)
  - src/db_updater.py: migrated DatabaseUpdater.validate_database_file to build_sqlite_file_uri
  - src/mdb.py: migrated MDB.__init__ to build_sqlite_file_uri(..., resolve=False)
  - src/delta_update.py: migrated _readonly_connection to build_sqlite_file_uri
  - src/coneshell_v3.py: migrated _sqlite_uri to build_sqlite_file_uri(..., immutable=True) (covers cdb_master_adapter, cdb_anchor_map, cdb_full_extract)
  - src/cdb_master_adapter.py: migrated _validate_derived_database to build_sqlite_file_uri and widened exception catch to include ValueError
  - src/alias_catalog.py & src/intent_resolver.py: migrated _sqlite_ro_uri to build_sqlite_file_uri(..., immutable=True)
  - tests/test_sqlite_uri.py: added pure URI matrix, fail-closed rejections, cross-platform mocked Path.resolve() tests, real SQLite special-char + Windows \\?\ integration tests, and AST/regex + zero-JP hygiene guards
- Test Focus:
  - Real Windows \\?\ extended-path SQLite opens across all 7 callers (tests/test_sqlite_uri.py)
  - Multiprocess spawn race test (tests/test_db_updater.py::test_download_and_install_serializes_processes_and_keeps_db_metadata_paired)
  - Unicode/metacharacter CDB output path (tests/test_coneshell_v3.py::test_unicode_and_uri_metacharacter_output_path)
  - MDB.path identity checks (tests/test_cdb_master_adapter.py)
  - Extended UNC normalization (tests/test_pipelined_dataminer.py)
- Remaining Chores:
  1. Run focused unittest suites: test_sqlite_uri, test_path_safety, test_db_updater, test_coneshell_v3, test_cdb_master_adapter, test_cdb_anchor_map, test_cdb_full_extract, test_delta_update, test_alias_catalog, test_intent_resolver, test_metadata_catalog, test_pipelined_dataminer
  2. Run full unittest discovery (KYOUKA_STORY_SAMPLE_DIR=__nonexistent__), Ruff, compileall, and zero-JP scan
  3. Update owning ledger doc concisely (docs/ledger/ARCHITECTURE.md or docs/ledger/MASTER_DB.md)
  4. Recalculate patch version from live origin/main and bump 1.0.142 -> 1.0.143 in src/__init__.py, README.md, and LEDGER.md
  5. Commit and push fix/windows-sqlite-uri-extended-path from D:\Kyouka-Asset-Explorer-Beta-wt-sqlite-uri and publish verification report to ImaterialC/A
```

---

## 5. Repair Pass (Addressing Verification Report `658fd61f`)

- **Production fix ([src/path_safety.py](file:///D:/Kyouka-Asset-Explorer-Beta-wt-sqlite-uri/src/path_safety.py)):** Updated `_validate_unc_remainder` to validate `share = path_part.partition("/")[0]` is non-empty, rejecting empty-share UNC paths such as `\\?\UNC\server\\`, `//?/UNC/server/`, and `//?/UNC/server//`.
- **Test fix 1 ([tests/test_sqlite_uri.py](file:///D:/Kyouka-Asset-Explorer-Beta-wt-sqlite-uri/tests/test_sqlite_uri.py)):** Renamed `_recording_connect`'s first positional parameter from `uri` to `database` so it does not collide with `sqlite3.connect(..., uri=True)`.
- **Test fix 2 ([tests/test_sqlite_uri.py](file:///D:/Kyouka-Asset-Explorer-Beta-wt-sqlite-uri/tests/test_sqlite_uri.py)):** Guarded `match.group(0)` behind `if match is not None: self.fail(...)` in `test_zero_raw_japanese_characters_in_touched_zero_jp_files`, and expanded invalid UNC test inputs to cover single and double trailing slashes.
- **Targeted check:** `py -3.12 -m py_compile src/path_safety.py tests/test_sqlite_uri.py && py -3.12 -m unittest -v tests.test_sqlite_uri` -> **PASS (`Ran 10 tests in 3.207s — OK`)**. Remaining focused/full suites, Ruff, compileall, version/doc sync (`1.0.143`), commit, and push remain ready for Chores Agent.
