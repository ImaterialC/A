# Implementation Plan — Marathon Track 2 of 6 (Rev 2 — Sharpened Against Live Source)
## CDB Single-Copy Resilience (`10072000`+), Reentrant Per-Path DB Locks, Adapter Isolation, `MDB` Read-Only, `path_safety` POSIX/UNC & Bounded Full-Extract Sort (`S01`)

- **Target Repository:** `ImaterialC/Kyouka-Asset-Explorer`
- **Shared Marathon Worktree & Branch:** `D:\Kyouka-audit-marathon` · `fix/v1-1-7-audit-remediation-marathon` (continuing directly on top of Track 1 `checkpoint(1/6)`).
- **Audit Evidence Closed by Track 2:** `S01` — `GPT F-01`..`F-09` (with explicit compatibility guard on `F-07`), `Qwen 1.1`, `1.3`..`1.14`, `O-03`, `O4`.
- **Explicitly Excluded / By-Design (Do NOT Change):**
  - `Qwen 1.15` (no pinned Cygames RSA SPKI key — intentional by-design policy; keep honest `skipped_by_config`/`partial` wording).
  - Do NOT alter existing 380-table SHA-256 value-anchor digests in `src/cdb_adapter_anchors.py`, `src/cdb_skill_anchors.py`, `src/cdb_wave1_data.py`, or `src/cdb_wave2_data.py`.
  - Do NOT author/run `unittest`/`pytest` suites, bump `1.1.7`, edit root docs, or push/PR (all deferred to Final Chores Session).

---

## 0. Eight Critical Live-Source Traps Caught & Locked in Rev 2

Every one of these 8 live-source seams was verified verbatim against commits `PR #213`, `31008209`, `f65994b7`, `d3edce99`, `f48422a5`, `5c185a7b`, `bb1c2aab`, and `168744fa`:

1. **Same-thread OS-lock deadlock + circular import trap (`src/db_updater.py` ↔ `src/cdb_master_adapter.py`):**
   - `DatabaseUpdater._install_official_cdb_from_local_with_outcome_locked()` ALREADY holds `_master_db_update_lock(self.db_path)` when calling `build_derived_master_db()`. Because `fcntl.flock` / `msvcrt.locking` are per-descriptor/handle, naively taking `_master_db_update_lock(target_db)` inside `build_derived_master_db()` would **self-deadlock every official CDB update**!
   - Furthermore, `src/cdb_master_adapter.py` already uses lazy local `from .db_updater import ...` inside functions to avoid circular module imports.
   - **Lock:** Upgrade `_master_db_update_lock` to a **per-canonical-path reentrant lock registry** (`depth == 0` acquires OS lock; `depth > 0` increments depth without re-opening/re-locking the OS handle), and import `_master_db_update_lock` lazily inside `build_derived_master_db()`.
2. **Live Tier 2 test asserts zero `.update.lock` on clean-dir `check_only=True` (`tests/test_cli_update_master_db.py:296`):**
   - `test_up_to_date_and_check_only_when_current` explicitly asserts `self.assertFalse(lock_path.exists())` after `ensure_latest_detailed(check_only=True)`. Creating the lock file unconditionally on `check_only=True` breaks this contract!
   - **Lock:** Canonicalize `canonical_db = Path(self.db_path).expanduser().resolve()` first, always take the **in-process per-path RLock** (zero disk write), take the OS lock if `canonical_lock.exists()`, and if absent run once without creating it followed by a post-check `if canonical_lock.exists():` re-run under the OS lock if a competing process created the lock mid-check.
3. **Live Tier 1 test locks `coneshell_v3._sqlite_uri(path)` default to `mode=ro&immutable=1` (`tests/test_sqlite_uri.py:217-225`):**
   - `test_uri_wrappers_never_emit_percent3f_when_resolve_returns_extended_path` calls `coneshell_v3._sqlite_uri(Path("/tmp/master.db"))` directly and asserts `"?mode=ro&immutable=1"`.
   - **Lock:** Keep `_sqlite_uri(path: Path, *, immutable: bool = True) -> str` defaulting to `immutable=True` (so `test_sqlite_uri.py` and app-owned staged temp files stay 100% unchanged), and explicitly pass `immutable=False` + `PRAGMA query_only = ON` for caller-supplied external SQLite inputs (`source_kind == "decoded_sqlite"`, standalone `resolve_cdb_anchor_map`, `cdb_full_extract`).
4. **Live Tier 1 test passes Windows path strings on Ubuntu CI (`tests/test_sqlite_uri.py:114-198`):**
   - `test_sqlite_uri.py` runs on `ubuntu-latest` with `resolve=False` and explicit Windows strings (`r"\\?\C:\..."`, `"//?/C:/..."`, `r"\\fileserver\share\..."`, `"//?badhost/share/a.db"`, `r"C:\work\master.db"`, `"//./pipe/sqlite"`).
   - **Lock:** In `src/path_safety.py`, preserve Windows backslash/UNC/extended-prefix handling for ALL explicit Windows-style input strings (cross-platform), while skipping `.replace("\\", "/")` on standard single-leading-slash POSIX paths (`/data/weird\name.db`) on non-Windows so `\` encodes cleanly as `%5C`!
5. **Single-copy auto-detection must NOT break small synthetic `missing_twin` tests (`src/cdb_anchor_map.py`):**
   - Real `10072000` (`0c03fd68`) has 1,012 `v1_*` tables where **all 380 pairs dropped to 1 copy** (22 blocking singletons before `PR #213`), while synthetic `missing_twin` unit tests have 1–10 tables and real twin DBs (`10071800`/`10071910`) with a damaged pair still have ~379 twin matches.
   - **Lock:** Split `resolve_cdb_anchor_map` into Pass 1 (match candidates) → Layout Classification (`copy_layout: Literal["auto", "twin", "single"] = "auto"`) → Pass 2 (copy-count, twin digest, collision arbitration). Auto-detect single-copy ONLY when `single_copy_inventory_sha256` matches OR (`twin_matched_count == 0` AND `singleton_matched_count >= SINGLE_COPY_AUTO_MIN_MATCHED_SPECS (16)` AND every matched mandatory spec is a singleton).
6. **`SAVEPOINT optional_projection` exception masking (`src/cdb_master_adapter.py:590-597`):**
   - Never put `RELEASE optional_projection` in an unconditional `finally:` over unhandled I/O/disk-full `sqlite3.OperationalError` (which would mask the real SQLite error). Catch `(_ProjectionMismatch, sqlite3.IntegrityError)` only, execute `ROLLBACK TO optional_projection` + `RELEASE optional_projection` + `_skip_projection(...)` on handled errors, and `RELEASE optional_projection` in `else:` on success.
7. **Collision guard must protect mandatory owners without breaking twin-mandatory collisions (`src/cdb_anchor_map.py:1210-1243`):**
   - If a physical `v1_*` table is claimed by 1 mandatory spec (`not spec.optional`) and ≥1 optional specs (`spec.optional`), preserve the single mandatory owner and mark ONLY the optional claimants as `physical_table_collision`. If ≥2 mandatory specs collide (or only optional specs collide), fail closed on all claimants.
8. **`cdb_full_extract.py` FD/memory bounds & generator handle leaks (`src/cdb_full_extract.py:826-897, 1300-1365`):**
   - `_iter_sorted_canonical_rows` currently opens all spilled runs simultaneously (`EMFILE`), skips `len(payload) == size` verification, and appends before checking the 16 MiB cap; `_iter_table_export_rows` buffers arbitrary duplicate nullable-PK groups in memory (`F-03`).
   - **Lock:** Multi-pass bounded merge (`MAX_EXTERNAL_MERGE_FAN_IN = 32`), strict pre-append size checks, truncated-run `CdbError`, explicit run-file cleanup on early generator close, and spillable duplicate-PK groups.

---

## 1. Exact File-by-File Implementation Specifications

### 1.1 Per-Path Reentrant Cross-Process Lock & Zero-Write `check_only` (`src/db_updater.py` — `F-06`, `O-03`, `Qwen 1.10`)
1. **Per-Path Reentrant Lock Registry (`_master_db_update_lock`):**
   - Replace the single global `_MASTER_DB_UPDATE_THREAD_LOCK = threading.RLock()` with:
     - `_LOCK_REGISTRY_GUARD = threading.Lock()`
     - `_PATH_LOCKS: dict[Path, _PathLockEntry] = {}` where `_PathLockEntry` holds `rlock: threading.RLock` and `os_depth: int = 0` (protected while `rlock` is held by the owning thread).
   - Inside `_master_db_update_lock(db_path, cancel_event=None, *, timeout=None)`:
     - Canonicalize `canonical_path = Path(db_path).expanduser().resolve()` and `lock_path = canonical_path.with_name(f".{canonical_path.name}.update.lock")`.
     - Look up/create `entry` under `_LOCK_REGISTRY_GUARD`.
     - Acquire `entry.rlock` using the existing bounded polling loop (`timeout`, `cancel_event`).
     - **Same-thread reentrancy:** if `entry.os_depth > 0`, increment `entry.os_depth += 1`, `yield`, and decrement in `finally` (never opening a second OS fd or self-deadlocking!).
     - **First entry (`entry.os_depth == 0`):**
       - Open `lock_path` safely against symlinks/reparse points:
         - Verify parent & existing `lock_path` are not symlinks/reparse points (`_is_reparse_or_symlink` / `lstat`).
         - POSIX: `os.open(lock_path, os.O_RDWR | os.O_CREAT | getattr(os, "O_NOFOLLOW", 0), 0o600)` (catch `ELOOP`/symlink `OSError` and raise `DatabaseUpdateError`).
         - Windows: open via `lock_path.open("a+b")` after `lstat` check and verify `os.path.samestat(before, os.fstat(fd))` if `lock_path` pre-existed (reject symlink/reparse swap with `DatabaseUpdateError`).
       - Acquire OS lock (`msvcrt.LK_NBLCK` / `fcntl.LOCK_EX | fcntl.LOCK_NB`) with existing bounded deadline & `cancel_event` polling.
       - Set `entry.os_depth = 1`, `yield`, and in `finally`: set `entry.os_depth = 0`, unlock OS lock, close fd (NEVER unlink the persistent `.update.lock` file!), and release `entry.rlock`.
   - Also expose a lightweight internal helper `_master_db_inprocess_lock(db_path, cancel_event=None, *, timeout=None)` acquiring ONLY `entry.rlock` (for zero-disk-write `check_only=True`).
2. **Race-Safe, Zero-Write `check_only=True` (`ensure_latest_detailed`):**
   - Compute `canonical_db = Path(self.db_path).expanduser().resolve()` and `canonical_lock = canonical_db.with_name(f".{canonical_db.name}.update.lock")`.
   - When `check_only=True`:
     - If `canonical_lock.exists()`: run under `_master_db_update_lock(canonical_db, cancel_event, timeout=validated_timeout)`.
     - Else: run under `_master_db_inprocess_lock(canonical_db, cancel_event, timeout=validated_timeout)` WITHOUT creating `canonical_lock`; immediately before returning, check `if canonical_lock.exists():` — if another process created the lock mid-check, re-run `_ensure_latest_detailed_locked(...)` once under `_master_db_update_lock(canonical_db, cancel_event, timeout=validated_timeout)` so a torn snapshot is never returned while clean-dir `check_only` creates zero lock files!

---

### 1.2 Patch-Resilient Single-Copy Classification, Contract Revision & Collision Arbitration (`src/cdb_anchor_map.py`, `src/cdb_master_adapter.py` — `F-01`, `F-08`, `F-09`, `Qwen 1.1`, `1.4`, `1.6`, `1.7`)
1. **Two-Pass Layout Classification (`src/cdb_anchor_map.py`):**
   - Add constant `SINGLE_COPY_AUTO_MIN_MATCHED_SPECS = 16`.
   - Update `resolve_cdb_anchor_map(...)` signature to add backward-compatible keyword args:
     - `copy_layout: Literal["auto", "twin", "single"] = "auto"`
     - `immutable: bool | None = None` (defaults to `False` for standalone external SQLite callers so `-wal` sidecars are honored; `build_derived_master_db` passes `immutable=(source_kind == "cdb_v3")`!).
     - Keep `single_copy_inventory_sha256: str | None = None` intact!
   - Validate `copy_layout in {"auto", "twin", "single"}` (else raise `CdbError("anchor_resolution", ...)`).
   - **Pass 1:** For every spec in `scoped_specs`, run `_match_table_candidate` over `index.candidates(spec)` and record `(spec, matched_entries, ambiguity_errors, secondary_miss_errors)`. (Reset the per-connection SQLite progress-tick counter at the start of each spec so 380 tables never hit a single cumulative counter, while each table remains bounded by `limits.max_sqlite_progress_ticks` — `Qwen 1.6`!)
   - **Layout Classification:**
     - Compute `v1_inventory_sha256 = hashlib.sha256("\n".join(sorted(index.by_name)).encode("utf-8")).hexdigest()`.
     - Count `twin_matched_count = sum(1 for item in pass1 if len(item.matched_entries) == 2)` and `singleton_matched_count = sum(1 for item in pass1 if len(item.matched_entries) == 1)`.
     - Check `all_matched_mandatory_singletons = all(len(item.matched_entries) == 1 for item in pass1 if (not item.spec.optional) and item.matched_entries)`.
     - Determine `(single_copy_layout, layout_detection_reason)`:
       - `copy_layout == "single"` → `(True, "explicit_single")`
       - `copy_layout == "twin"` → `(False, "explicit_twin")`
       - `copy_layout == "auto"`:
         - If `single_copy_inventory_sha256` matches `v1_inventory_sha256` → `(True, "pinned_inventory_sha256")`
         - Else if `twin_matched_count == 0` and `singleton_matched_count >= SINGLE_COPY_AUTO_MIN_MATCHED_SPECS` and `all_matched_mandatory_singletons` → `(True, "structural_singleton_quorum")`
         - Else → `(False, "twin_default")`
     - If `single_copy_layout`: append a clear warning noting single-copy mode and `layout_detection_reason` (no twin comparison available).
   - **Pass 2:** Enforce ambiguity/secondary-miss/copy-count (`1` if `single_copy_layout` else `2`), twin row-count & content-digest equality (when `len > 1`), and mandatory-preserving physical-table collision arbitration (Trap 7!).
   - Include `"copy_layout_mode": "single" if single_copy_layout else "twin"`, `"layout_detection_reason": layout_detection_reason`, and `"v1_inventory_sha256": v1_inventory_sha256` in the returned `anchor_report`.
   - Catch `sqlite3.Error` (including `OperationalError("interrupted")`) across `resolve_cdb_anchor_map` and raise staged `CdbError("anchor_resolution", ...)` (`Qwen 1.6`).
2. **Adapter Contract, Locked Promotion, Optional Isolation & Error Wrapping (`src/cdb_master_adapter.py`):**
   - Add `RESOLVER_ALGORITHM_REVISION = 2` and include `"resolver_algorithm_revision": RESOLVER_ALGORITHM_REVISION` and `"single_copy_auto_min_matched_specs": SINGLE_COPY_AUTO_MIN_MATCHED_SPECS` in `compute_adapter_contract_sha256(...)` (`F-08`).
   - Add `"unexpected_copy_count"` and `"mapping_review_required"` to `_LOCAL_MAPPING_FAILURES` (`F-09` / `1.4.1`).
   - In `_copy_resolved_tables_to_derived`:
     - Pass `immutable` through `_open_readonly_source` (`True` ONLY for app-owned temp SQLite decoded from `cdb_v3`; `False` for caller-supplied `decoded_sqlite` — `1.7`).
     - Reset SQLite progress ticks per copied table (`1.6`) and wrap `sqlite3.Error` (other than handled optional `sqlite3.IntegrityError`) into `CdbMasterAdapterError(..., stage="schema_build")`.
     - Inside optional `SAVEPOINT optional_projection` (Trap 6): catch `(_ProjectionMismatch, sqlite3.IntegrityError)`, roll back to savepoint, release savepoint, and call `_skip_projection(...)`; on clean copy release savepoint in `else:`.
   - In `build_derived_master_db()`:
     - Always pass `copy_layout="auto"` and `single_copy_inventory_sha256=_SINGLE_COPY_INVENTORY_SHA256` to `resolve_cdb_anchor_map` (even when custom `anchor_specs` are provided — `Qwen 1.1`!).
     - Record `"copy_layout_mode"`, `"layout_detection_reason"`, `"v1_inventory_sha256"`, and `"resolver_algorithm_revision"` in `cdb_master_provenance.json`.
     - Lazily import `_master_db_update_lock` and `DatabaseUpdateError` from `.db_updater` and wrap the reuse-check → build → atomic promotion sequence in `_master_db_update_lock(target_db)` (translating `DatabaseUpdateError` to `CdbMasterAdapterError(..., stage="atomic_output_write")` — Trap 1 & `Qwen 1.3`!).
     - Wrap ALL promotion `os.replace` / backup / rollback `OSError`s into `CdbMasterAdapterError(..., stage="atomic_output_write")`; if rollback restore fails after provenance promotion error, chain both errors clearly into the raised `CdbMasterAdapterError` without leaking raw `OSError` (`Qwen 1.3`).
     - Preserve diagnostic warnings cleanly: replace lossy `"Non-ASCII diagnostic omitted."` with ASCII-safe escaping (`w if w.isascii() else w.encode("ascii", "backslashreplace").decode("ascii")`) — check in §3 whether any existing test specifically expects the old placeholder string!

---

### 1.3 `src/coneshell_v3.py` exFAT Fallback, Typed Error Codes & Immutable Parameter (`1.7`, `1.13`, `1.14`)
- Update `_sqlite_uri(path: Path, *, immutable: bool = True) -> str` to forward `immutable=immutable` to `build_sqlite_file_uri(path, mode="ro", immutable=immutable)` (default `True` preserves `tests/test_sqlite_uri.py`!).
- In `_atomic_promote(..., overwrite=False)`: keep `os.link(staged_path, dest_path, follow_symlinks=False)` primary; ONLY on unsupported-hardlink `OSError` (`EXDEV`, `ENOTSUP`, `EOPNOTSUPP`, `EPERM`, `EINVAL`, Windows `winerror in (1, 50)` — never `FileExistsError`), fall back to kernel-atomic `os.open(dest_path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_BINARY", 0), 0o600)`, stream-copy + `fsync` + close + unlink `staged_path` (cleaning up `dest_path` on copy error).
- Replace `"requires a certificate" in str(exc)` / `"cryptography" in str(exc)` string matching in `inspect_cdb_v3()` (`L990-1010`) with typed `exc.code` checks (`1.14`).

---

### 1.4 Enforce Read-Only & Thread Safety in `src/mdb.py` (`F-02`, `Qwen 1.9`)
- At the top of `MDB.__init__`, initialize `self._mdb = None`, `self._c = None`, `self._closed = True`, `self._lock = threading.Lock()`, `self._path = None` before any `Path` / `sqlite3.connect` call so `__del__ -> close()` is always safe on partial init.
- Immediately after `sqlite3.connect(...)`, execute `self._mdb.execute("PRAGMA query_only = ON")` (closing `self._mdb` on error before re-raising), then set `self._closed = False`.
- Verify all callers of `.c` on `MDB` across `src/` (`rg "\.c\b" src/`):
  - Migrate any remaining internal caller in `src/` to `mdb.fetchall(...)` / `mdb.fetchone(...)` / `mdb.iter_batches(...)`.
  - Remove the raw unlocked `.c` property (or if an external compatibility caller needs it, return a minimal lock-acquiring read-only proxy that rejects non-read statements via `query_only=ON`).

---

### 1.5 Bounded Multi-Pass External Merge & Spillable Duplicate-PK Grouping (`src/cdb_full_extract.py` — `F-03`, `F-04`, `1.12`)
- Add constants `MAX_EXTERNAL_MERGE_FAN_IN = 32` and `MAX_SINGLE_ENCODED_ROW_BYTES = MAX_IN_MEMORY_SORT_BYTES`.
- In `_open_readonly_sqlite`: pass `immutable=False` to `_sqlite_uri(sqlite_path, immutable=False)` so external caller-supplied SQLite databases with `-wal` sidecars read accurately (keeping `PRAGMA query_only = ON`).
- Add `_read_sorted_run(path: Path)`: read 4-byte `!I` length header (`len(hdr) != 4` → `CdbError("sort_run_corrupt", ...)`), validate `size <= MAX_SINGLE_ENCODED_ROW_BYTES`, read `payload = fh.read(size)` (`len(payload) != size` → `CdbError("sort_run_corrupt", ...)`), yield `payload` inside `with path.open("rb") as fh:`.
- Add `_merge_sorted_runs_bounded(run_paths: list[Path], temp_dir: Path, *, fan_in: int = MAX_EXTERNAL_MERGE_FAN_IN)`:
  - Iteratively merge slices of at most `fan_in` runs into new temp runs (unlinking consumed source runs immediately after each slice merges) until `len(current_runs) <= fan_in`.
  - Stream final `heapq.merge(*(_read_sorted_run(p) for p in current_runs))`, explicitly closing all run generators (`gen.close()`) and unlinking all remaining temp runs in `finally:`.
- In `_iter_sorted_canonical_rows`:
  - Check `len(encoded) > MAX_SINGLE_ENCODED_ROW_BYTES` → raise `CdbError("resource_limit", ...)`.
  - If `chunk_rows` is non-empty and (`len(chunk_rows) >= MAX_IN_MEMORY_SORT_ROWS` or `chunk_bytes + len(encoded) > MAX_IN_MEMORY_SORT_BYTES`), call `_spill_chunk()` **before** appending `encoded`!
  - Delegate spilled runs to `_merge_sorted_runs_bounded(run_paths, temp_dir)`.
- In `_iter_table_export_rows` (`F-03`):
  - Track `pending_group_bytes` alongside `len(pending_group)`.
  - For normal unique/small PK groups (`len <= MAX_IN_MEMORY_SORT_ROWS` and `bytes <= MAX_IN_MEMORY_SORT_BYTES`), sort in memory unchanged.
  - When a duplicate-PK group exceeds either limit, spill encoded `(sort_key, record_key, jp_vals)` tuples to a `TemporaryDirectory` and stream back through `_merge_sorted_runs_bounded()` before assigning `#occ1`, `#occ2`, ...!

---

### 1.6 Cross-Platform POSIX Backslash & UNC Host Tightening (`src/path_safety.py` — `Qwen 1.8`)
- Tighten `_validate_unc_remainder` to reject `@`, `:`, `[`, `]`, `;`, `/`, `\`, and ASCII control characters (`ord(ch) < 0x20`) in `host`, in addition to `?#% \t\r\n`.
- In `_strip_windows_extended_prefix(raw_path: str)`:
  - Detect Windows-style / UNC strings explicitly:
    `is_windows_or_unc = (os.name == "nt") or raw_path.startswith(("\\\\", "//")) or (len(raw_path) >= 2 and raw_path[0].isascii() and raw_path[0].isalpha() and raw_path[1] == ":")`
  - When `is_windows_or_unc` is `True`: keep the exact existing backslash-to-slash + extended-prefix/UNC normalization (100% compatible with `tests/test_sqlite_uri.py` on Ubuntu & Windows!).
  - When `is_windows_or_unc` is `False` and `raw_path.startswith("/")` (plain single-slash POSIX path on Linux/macOS): do **NOT** replace `\` with `/`; return `raw_path` directly so `build_sqlite_file_uri` percent-encodes `\` as `%5C` cleanly!

---

## 2. Files Strictly in Scope (Track 2 of 6)

- `src/db_updater.py`
- `src/cdb_master_adapter.py`
- `src/cdb_anchor_map.py`
- `src/cdb_full_extract.py`
- `src/coneshell_v3.py`
- `src/mdb.py`
- `src/path_safety.py`
- *(Optional: `src/cdb_adapter_anchors.py` ONLY if Smart Agent confirms `_OPTIONAL_CONTENT_TABLES` should set `isolate_optional=True` per §3 point 2, and any `src/*.py` caller only if `rg "\.c\b" src/` finds a live `MDB.c` usage.)*

**Strictly OUT OF SCOPE for Track 2:**
- `src/cdb_wave1_data.py`, `src/cdb_wave2_data.py`, `src/cdb_skill_anchors.py` (never alter 380-table anchor digests!).
- `src/db_browser.py`, `src/dataminer.py`, `src/delta_update.py`, `src/gui.py`, `src/ui/*`, `src/cli.py`.
- Any `tests/*` edits/runs, version/doc bumps, `git push`, PR, or merge.

---

## 3. Open Critique & Alternative Solutions Space for Smart Agent (Senior AI Peer)

Smart Agent is explicitly encouraged to inspect the live files and **challenge, simplify, or propose a cleaner solution** on any of these design points:

1. **Single-copy quorum threshold (`SINGLE_COPY_AUTO_MIN_MATCHED_SPECS = 16`):** Inspect `src/cdb_anchor_map.py` and `src/cdb_adapter_anchors.py` live — confirm whether `16` (the 16 mandatory core tables) + `twin_matched_count == 0` + `all_matched_mandatory_singletons` is the cleanest heuristic, or whether checking `"all mandatory specs in scoped_specs matched as singletons (with >= 16 total singletons)"` is even sharper when a future patch drops 1 optional table.
2. **`isolate_optional=True` on `_OPTIONAL_CONTENT_TABLES` (`src/cdb_adapter_anchors.py:130-134`, `GPT F-09`):** Check live `src/cdb_adapter_anchors.py` (11 non-core optional content tables: `enemy_comment_override`, `item_data`, `equipment_data`, `unique_equipment_data`, `room_item`, `room_item_detail`, `emblem_data`, `tips`, `quest_data`, `quest_area_data`, `daily_mission_data`) — if setting `isolate_optional=True` on them makes them survive unexpected schema drift identically to Wave 1/Wave 2 optional tables without breaking `bb1c2aab`'s strict `optional and require_twins` checks, adopt it; otherwise explain why keeping them strict is better.
3. **ASCII warning escaping (`cdb_master_adapter.py:863`, `Qwen O4`):** Verify whether `w.encode("ascii", "backslashreplace").decode("ascii")` is strictly better than `"Non-ASCII diagnostic omitted."` (zero raw JP bytes, preserves diagnostic context).
4. **Value-anchor scalar normalization (`GPT F-07`) & PK `NOT NULL` (`Qwen 1.5`):** Deliberately NOT forced in §1 because changing `_normalize_anchor_scalar` risks invalidating existing SHA-256 value anchors and adding `NOT NULL` to derived PKs risks breaking a retail table with nullable composite keys. Flag if you see any safe zero-risk subset, otherwise confirm deferral cleanly.
5. **Pathname TOCTOU (`GPT F-05`) & `O_NOFOLLOW` on Windows:** Weigh whether keeping `build_derived_master_db` / `validate_obfuscated_sqlite` fast without copying 500 MB DBs is the right trade-off vs any cheap hardening worth adding on `validate_obfuscated_sqlite` or `resolve_output_path`.
6. **External `decoded_sqlite` `immutable=False` inside `coneshell_v3.validate_obfuscated_sqlite()`:** Check whether `validate_obfuscated_sqlite(path, limits)` is called directly by `export_cdb_nonstory_texts()` or `build_derived_master_db()` on external `decoded_sqlite` inputs — if so, adding `*, immutable: bool = True` to `validate_obfuscated_sqlite()` and passing `immutable=False` for external caller-supplied SQLite inputs closes `1.7` end-to-end!

---

## 4. Track 2 Completion & Checkpoint Contract (Tests Deferred)

1. Verify syntax ONLY (do NOT run `unittest` or `pytest`):
   - `py -3.12 -m py_compile src/db_updater.py src/cdb_master_adapter.py src/cdb_anchor_map.py src/cdb_full_extract.py src/coneshell_v3.py src/mdb.py src/path_safety.py` (plus any other touched `src/*.py`).
   - Run `git diff --check` and confirm zero raw Japanese characters in all modified lines.
2. Create ONE clean local checkpoint commit in `D:\Kyouka-audit-marathon` on `fix/v1-1-7-audit-remediation-marathon`:
   - `checkpoint(2/6): harden CDB single-copy resilience, reentrant DB locks, MDB read-only, URI safety, and bounded full-extract sort`
   - Do **NOT** `git push`, open a PR, or merge.
3. Publish a concise handoff report to `D:\A\Kyouka-Asset-Explorer\Reports\2027-01-01-track2-implementation-report.md` (on `main` of `D:\A`) ending with `[HANDOFF: READY FOR TRACK 3 (S03+S05) — TESTS DEFERRED]`, recording local checkpoint SHA (`2/6`), changed files, decisions on §3 critique items, and the Remaining Verification checklist for the Final Chores Session.
