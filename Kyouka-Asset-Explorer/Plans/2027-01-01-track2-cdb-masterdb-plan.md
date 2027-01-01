# Implementation Plan — Marathon Track 2 of 6 (Rev 3 — Deep Surgical Precision)
## CDB Single-Copy Resilience (`10072000`+), Reentrant Per-Path DB Locks, Adapter Isolation & Transactions, `MDB` Read-Only, `path_safety` POSIX/UNC & Bounded Full-Extract Sort (`S01`)

- **Target Repository:** `ImaterialC/Kyouka-Asset-Explorer`
- **Active Marathon Worktree & Branch:** `D:\Kyouka-audit-marathon` · `fix/v1-1-7-audit-remediation-marathon`
- **Verified Parent Checkpoint:** Track 1 `checkpoint(1/6)` @ `07978947095c9a6552699a2997354c10f7727da6` (handoff report `ImaterialC/A` @ `550b9bef`, `Kyouka-Asset-Explorer/Reports/2027-01-01-track1-implementation-report.md`). Leave `D:\Kyouka-Asset-Explorer` untouched.
- **Audit Evidence Closed by Track 2:** `S01` — `GPT F-01`..`F-09` (with explicit compatibility guard on `F-07`), `Qwen 1.1`, `1.3`..`1.14`, `O-03`, `O4`.
- **Explicitly Excluded / By-Design (Do NOT Change):**
  - `Qwen 1.15` (no pinned Cygames RSA SPKI key — intentional by-design policy; keep honest `skipped_by_config`/`partial` wording).
  - Do NOT alter existing 380-table SHA-256 value-anchor digests in `src/cdb_adapter_anchors.py`, `src/cdb_skill_anchors.py`, `src/cdb_wave1_data.py`, or `src/cdb_wave2_data.py`.
  - Do NOT author/run `unittest`/`pytest` suites, bump `1.1.7`, edit root docs, or push/PR (all deferred to Final Chores Session).

---

## 0. Twelve Live-Source Traps & Invariants Locked in Rev 3

Every seam below was verified verbatim against live commits (`PR #213`, `31008209`, `f65994b7`, `d3edce99`, `f48422a5`, `5c185a7b`, `bb1c2aab`, `168744fa`, `0c03fd68`) and the Track 1 checkpoint (`550b9bef`):

1. **Same-thread OS-lock deadlock + circular import + registry leak (`src/db_updater.py` ↔ `src/cdb_master_adapter.py`):**
   - `DatabaseUpdater._install_official_cdb_from_local_with_outcome_locked()` ALREADY holds `_master_db_update_lock(self.db_path)` when calling `build_derived_master_db()`. Naively acquiring a non-reentrant OS file lock inside `build_derived_master_db()` will **self-deadlock every official CDB update**!
   - `src/cdb_master_adapter.py` must import `_master_db_update_lock` **lazily** inside `build_derived_master_db()` (preserving existing circular-import avoidance with `src/db_updater.py`).
   - `_PATH_LOCKS` must reference-count active holders/waiters (`waiters` counter under `_LOCK_REGISTRY_GUARD`) and evict idle entries (`waiters == 0 and os_depth == 0`) so temporary test paths never leak memory.
2. **Reuse check MUST run inside the lock (`src/cdb_master_adapter.py`):**
   - Inside `build_derived_master_db()`, `_can_reuse_existing()` must execute **inside** `_master_db_update_lock(target_db)` so a second process waiting on an in-flight rebuild immediately observes and reuses the freshly promoted DB + provenance instead of redundantly rebuilding for 15 seconds.
3. **Zero `.update.lock` creation on clean-dir `check_only=True` (`tests/test_cli_update_master_db.py:296`):**
   - `test_up_to_date_and_check_only_when_current` explicitly asserts `self.assertFalse(lock_path.exists())` after `ensure_latest_detailed(check_only=True)`.
   - Canonicalize `canonical_db = Path(self.db_path).expanduser().resolve()` first; when `canonical_lock` does not exist, run under `_master_db_inprocess_lock(canonical_db, ...)` (zero disk/directory creation), then post-check `if canonical_lock.exists():` and re-run once under `_master_db_update_lock(...)` if another process created the lock mid-check.
4. **Category-scoped `--export-cdb-text` on `10072000`+ single-copy DBs (`src/cdb_anchor_map.py`):**
   - `export_cdb_nonstory_texts()` calls `resolve_cdb_anchor_map()` with `categories=selected_categories` (which can shrink `scoped_specs` to 1–2 specs, e.g. `homescreen`!).
   - A naive `singleton_matched_count >= 16` check over `scoped_specs` alone works for 380-spec `build_derived_master_db()`, but **fails** narrow category-scoped `--export-cdb-text` on a real single-copy `10072000`+ DB!
   - **Lock:** Keep `SINGLE_COPY_AUTO_MIN_MATCHED_SPECS = 16` for full-spec runs (`len(scoped_specs) >= 16`), AND for narrow category runs (`len(scoped_specs) < 16` when `copy_layout == "auto"`), pass `_SINGLE_COPY_INVENTORY_SHA256` as diagnostic hint OR probe the full `active_specs` (39 standalone specs) quorum when `len(index.by_name) >= 200` and `twin_matched_count == 0`! Synthetic 1–10 table `missing_twin` tests have `len(index.by_name) < 200` and stay 100% strict twin mode.
5. **Deliberate baseline optional strictness (`src/cdb_adapter_anchors.py:130-157`, `bb1c2aab`, `GPT F-09`):**
   - `_OPTIONAL_CONTENT_TABLES` (11 non-core baseline tables) intentionally have `optional=True, require_twins=True, isolate_optional=False` — documented in `MASTER_DB.md` as tolerating **complete absence** (`optional_missing`) while keeping **ambiguous mappings and divergent twins fail-closed**.
   - Do **NOT** blindly flip `isolate_optional=True` on `_OPTIONAL_CONTENT_TABLES` without checking whether restored `test_cdb_anchor_map.py` / `test_cdb_master_adapter.py` enforce strict divergent-twin rejection on them!
   - DO add `"unexpected_copy_count"` and `"mapping_review_required"` to `_LOCAL_MAPPING_FAILURES` for specs that explicitly opt into `optional=True and isolate_optional=True` (329 Wave 1/Wave 2 specs), and document the explicit 3-tier policy table (`mandatory`, `optional_absence_only`, `optional_isolated`) clearly in code comments.
6. **`isolation_level=None` + `SAVEPOINT optional_projection` exception hygiene (`src/cdb_master_adapter.py:570-600`):**
   - Open `dest_conn = sqlite3.connect(str(staged_dest), isolation_level=None)` so explicit `BEGIN` / `SAVEPOINT optional_projection` / `ROLLBACK TO optional_projection` / `RELEASE optional_projection` / `COMMIT` never collide with Python's legacy implicit-DML transaction state.
   - Catch ONLY `(_ProjectionMismatch, sqlite3.IntegrityError)` inside the optional savepoint (`ROLLBACK TO optional_projection` → `RELEASE optional_projection` → `_skip_projection(...)`); execute `RELEASE optional_projection` in `else:` on success. Never put `RELEASE` in an unconditional `finally:` that masks disk-full / I/O `sqlite3.OperationalError`. Ensure outer `except:` rolls back uncommitted transactions before closing `dest_conn`.
7. **All 3 error-leak paths in `build_derived_master_db()` promotion & rollback (`src/cdb_master_adapter.py:880-915`, `Qwen 1.3`):**
   - Wrap ALL staging/backup/promotion/rollback filesystem writes (`staged_prov.write_text`, backup creation via `_write_atomic_backup`-style temp+fsync+replace, `os.replace(staged_db, target_db)`, `os.replace(staged_prov, prov_path)`, and rollback `os.replace(restore_path, target_db)`) so raw `OSError` NEVER escapes `CdbMasterAdapterError(..., stage="atomic_output_write")`.
   - If provenance promotion fails AND rollback restore also raises `OSError`, preserve the backup file on disk and include BOTH errors + the backup filename in the raised `CdbMasterAdapterError`.
8. **Mandatory-preserving physical-table collision arbitration (`src/cdb_anchor_map.py:1210-1243`, `Qwen 1.4.3`):**
   - When multiple specs claim the same physical `v1_*` table: if **exactly one** claimant is mandatory (`not spec.optional`) and all other claimants are `optional=True`, preserve the sole mandatory owner and evict ONLY the optional claimants into `unresolved_tables` with `reason="physical_table_collision"`. If ≥2 mandatory specs collide (or only optional specs collide), evict all colliding claimants as before.
9. **Live Tier 1 `coneshell_v3._sqlite_uri(path)` default `immutable=True` (`tests/test_sqlite_uri.py:217-225`):**
   - Keep `_sqlite_uri(path: Path, *, immutable: bool = True) -> str` and `validate_obfuscated_sqlite(path: Path, limits: ReadLimits, *, immutable: bool = True)` defaulting to `immutable=True` (100% compatible with `tests/test_sqlite_uri.py` and app-owned temp SQLite files), execute `PRAGMA query_only = ON` inside `validate_obfuscated_sqlite`, and pass `immutable=False` for caller-supplied external SQLite inputs (`source_kind == "decoded_sqlite"`, standalone `resolve_cdb_anchor_map`, `cdb_full_extract._open_readonly_sqlite`) so `-wal` sidecars are honored honestly.
10. **Windows `PermissionError` (`WinError 32`) on early generator exit in `cdb_full_extract._sorted_tables_equal()` (`src/cdb_full_extract.py:900-916`):**
    - On row-1 mismatch, `_sorted_tables_equal()` returns `False` without closing `iter_a` / `iter_b` before `TemporaryDirectory.__exit__` runs — on Windows, unclosed `.bin` run file handles crash `TemporaryDirectory` cleanup with `PermissionError`!
    - Always wrap `iter_a`/`iter_b` in `try: ... finally: iter_a.close(); iter_b.close()` inside `_sorted_tables_equal()` AND close every active run-reader generator in `_merge_sorted_runs_bounded()`'s `finally:` before unlinking temp runs!
11. **Live Tier 1 Windows URI strings tested on Ubuntu CI (`tests/test_sqlite_uri.py:114-198`):**
    - Preserve exact cross-platform Windows/UNC/extended-prefix parsing for explicit Windows/UNC strings (`\\...`, `//...`, `<Drive>:...`) in `src/path_safety.py`, while skipping `.replace("\\", "/")` on standard single-slash POSIX paths (`/data/weird\name.db`) on non-Windows so `\` encodes cleanly as `%5C`. Tighten `_validate_unc_remainder` host charset (`@`, `:`, `[`, `]`, `;`, `/`, `\`, ASCII controls `< 0x20`).
12. **`MDB` read-only + `trusted_schema = OFF` + `.c` caller verification (`src/mdb.py`, `GPT F-02`, `Qwen 1.9`):**
    - Pre-initialize all `__slots__` before `sqlite3.connect(...)` (safe `__del__`), immediately run `PRAGMA query_only = ON` and `PRAGMA trusted_schema = OFF` (closing connection if either fails), and grep `src/` for all `.c` callers before removing/wrapping `MDB.c`.

---

## 1. Exact File-by-File Implementation Specifications

### 1.1 `src/db_updater.py` — Keyed Reentrant Lock Registry & Zero-Write `check_only`
1. **Lock Registry & Safe Open:**
   - Replace `_MASTER_DB_UPDATE_THREAD_LOCK = threading.RLock()` with:
     ```python
     @dataclass
     class _PathLockEntry:
         rlock: threading.RLock = field(default_factory=threading.RLock)
         os_depth: int = 0
         waiters: int = 0
     ```
     guarded by `_LOCK_REGISTRY_GUARD = threading.Lock()` and `_PATH_LOCKS: dict[Path, _PathLockEntry] = {}`.
   - Helper `_acquire_path_entry(canonical_path)` increments `entry.waiters += 1` under `_LOCK_REGISTRY_GUARD`; `_release_path_entry(canonical_path, entry)` decrements `entry.waiters -= 1` and deletes `canonical_path` from `_PATH_LOCKS` when `entry.waiters == 0 and entry.os_depth == 0`.
   - Helper `_acquire_rlock_bounded(rlock, *, deadline, timeout_val, lock_name, cancel_event)` polls `rlock.acquire(timeout=wait_s)` identically to today (preserving `DatabaseUpdateCancelledError` precedence over `DatabaseUpdateError` timeout).
   - Helper `_open_lock_file_nofollow(lock_path: Path)`:
     - Check `lock_path.parent` and `lock_path` (if `os.path.lexists(lock_path)`) are not symlinks or Windows reparse points (`_is_reparse_or_symlink` helper via `lstat()` + `FILE_ATTRIBUTE_REPARSE_POINT`).
     - POSIX: `flags = os.O_RDWR | os.O_CREAT | getattr(os, "O_NOFOLLOW", 0)`; `fd = os.open(lock_path, flags, 0o600)`; translate `ELOOP` / symlink `OSError` to `DatabaseUpdateError`. Return `os.fdopen(fd, "r+b")`.
     - Windows: capture `pre_stat = lock_path.lstat()` if `os.path.lexists(lock_path)` else `None`; open `lock_path.open("a+b")`; if `pre_stat is not None` and not `os.path.samestat(pre_stat, os.fstat(f.fileno()))`, close and raise `DatabaseUpdateError`.
   - `_master_db_update_lock(db_path: Path | str, cancel_event: threading.Event | None = None, *, timeout: float | None = None) -> Iterator[None]`:
     - Canonicalize `canonical_path = Path(db_path).expanduser().resolve()`.
     - Acquire `entry.rlock` with bounded wait.
     - If `entry.os_depth > 0`: increment `entry.os_depth += 1`, `try: yield finally: entry.os_depth -= 1`. (Zero re-open, zero self-deadlock!)
     - If `entry.os_depth == 0`: `lock_path.parent.mkdir(parents=True, exist_ok=True)`, open via `_open_lock_file_nofollow(lock_path)`, acquire OS lock (`msvcrt.LK_NBLCK` / `fcntl.LOCK_EX | fcntl.LOCK_NB`) with bounded deadline & `cancel_event`, set `entry.os_depth = 1`, `try: yield finally: entry.os_depth = 0; unlock; close`. Never unlink `lock_path`!
   - `_master_db_inprocess_lock(db_path: Path | str, cancel_event: threading.Event | None = None, *, timeout: float | None = None) -> Iterator[None]`:
     - Acquires ONLY `entry.rlock` for `canonical_path` (zero directory creation, zero `.update.lock` file creation).
2. **`ensure_latest_detailed(..., check_only=True)`:**
   - Compute `canonical_db = Path(self.db_path).expanduser().resolve()` and `canonical_lock = canonical_db.with_name(f".{canonical_db.name}.update.lock")`.
   - If `not check_only`: run under `_master_db_update_lock(canonical_db, cancel_event, timeout=validated_timeout)`.
   - If `check_only`:
     - If `canonical_lock.exists()`: run under `_master_db_update_lock(canonical_db, cancel_event, timeout=validated_timeout)`.
     - Else: run under `_master_db_inprocess_lock(canonical_db, cancel_event, timeout=validated_timeout)`; if `not canonical_lock.exists()`: return result; else (a concurrent process created the lock mid-check) re-run once cleanly under `_master_db_update_lock(canonical_db, cancel_event, timeout=validated_timeout)`!

---

### 1.2 `src/cdb_anchor_map.py` — Two-Pass Single-Copy Classifier, Scoped Progress Ticks & Mandatory Collision Arbitration
1. **Constants & Signature:**
   - `SINGLE_COPY_AUTO_MIN_MATCHED_SPECS = 16`
   - `_SINGLE_COPY_NARROW_DB_MIN_V1_TABLES = 200` (distinguishes real ~1,000-table `10072000`+ DBs from synthetic 1–10 table `missing_twin` tests during narrow category-scoped `--export-cdb-text` runs).
   - Update `resolve_cdb_anchor_map(...)` to accept:
     - `copy_layout: Literal["auto", "twin", "single"] = "auto"`
     - `immutable: bool = False` (safe default for standalone external SQLite callers; `build_derived_master_db` passes `immutable=(source_kind == "cdb_v3")`!).
     - Keep `single_copy_inventory_sha256: str | None = None` intact!
   - Also thread `immutable: bool = False` cleanly into internal `_stage_categories_from_sqlite()` when `export_cdb_nonstory_texts()` operates on external `decoded_sqlite` vs app-owned temp SQLite decoded from `0003.cdb`!
2. **Progress-Tick Reset & Error Wrapping (`Qwen 1.6`):**
   - Store mutable `progress_ticks = [0]` for the connection's `_bounded_progress()` handler, and reset `progress_ticks[0] = 0` before each spec in Pass 1 and before each twin digest hash in Pass 2 so 380 tables never exhaust one cumulative counter while every single table remains strictly bounded by `limits.max_sqlite_progress_ticks`.
   - Wrap `sqlite3.Error` (including `OperationalError("interrupted")`) across `resolve_cdb_anchor_map` and raise staged `CdbError("anchor_resolution", ...)`.
3. **Two-Pass Matching & Layout Classification (`F-01`, `Qwen 1.1`, Trap 4):**
   - **Pass 1:** Match every `spec` in `scoped_specs` via `_match_table_candidate`, collecting `_Pass1SpecMatch(spec, is_required, candidates_count, matched_entries, ambiguity_errors, secondary_miss_errors)`.
   - Compute `v1_inventory_sha256 = hashlib.sha256("\n".join(sorted(index.by_name)).encode("utf-8")).hexdigest()`.
   - Compute `twin_matched = sum(1 for m in pass1 if len(m.matched_entries) == 2)` and `singleton_matched = sum(1 for m in pass1 if len(m.matched_entries) == 1)`.
   - Check `all_matched_mandatory_singletons = all(len(m.matched_entries) == 1 for m in pass1 if (not m.spec.optional) and m.matched_entries)`.
   - Classify `(single_copy_layout, layout_detection_reason)`:
     - `copy_layout == "single"` → `(True, "explicit_single")`
     - `copy_layout == "twin"` → `(False, "explicit_twin")`
     - `copy_layout == "auto"`:
       1. If `single_copy_inventory_sha256` matches `v1_inventory_sha256` → `(True, "pinned_inventory_sha256")`.
       2. Else if `twin_matched == 0` and `singleton_matched >= SINGLE_COPY_AUTO_MIN_MATCHED_SPECS` and `all_matched_mandatory_singletons` → `(True, "structural_singleton_quorum")`.
       3. Else if `len(scoped_specs) < SINGLE_COPY_AUTO_MIN_MATCHED_SPECS` and `len(index.by_name) >= _SINGLE_COPY_NARROW_DB_MIN_V1_TABLES` and `twin_matched == 0` and `singleton_matched > 0` and `all_matched_mandatory_singletons` and `anchor_specs is not None` and `len(anchor_specs) >= SINGLE_COPY_AUTO_MIN_MATCHED_SPECS`: run a fast quorum check over the remaining unscoped specs in `anchor_specs` (stopping early as soon as either `twin_matched > 0` → `twin_default` or total `singleton_matched >= SINGLE_COPY_AUTO_MIN_MATCHED_SPECS` → `structural_singleton_quorum_probe`!) — so narrow category-scoped `--export-cdb-text --export-categories homescreen` ALSO survives `10072000`+ patches cleanly without relaxing synthetic small-DB tests!
       4. Else → `(False, "twin_default")`.
   - Record `"copy_layout_mode": "single" if single_copy_layout else "twin"`, `"layout_detection_reason": layout_detection_reason`, and `"v1_inventory_sha256": v1_inventory_sha256` in the returned report.
4. **Pass 2 Copy-Count & Mandatory-Preserving Collision Arbitration (`Trap 8`):**
   - Enforce `len == 1` when `single_copy_layout` (reporting `reason="unexpected_copy_count"` on mismatch) and `len == 2` otherwise (preserving `missing_twin` / `ambiguous_mapping`).
   - In physical-table collision arbitration (`owners` list for each `phys_table`):
     - Split `owners` into `mandatory_owners = [name for name in owners if not specs_by_name[name].optional]` and `optional_owners = [name for name in owners if specs_by_name[name].optional]`.
     - If `len(mandatory_owners) == 1` and `optional_owners`: keep `mandatory_owners[0]` resolved and evict ONLY `optional_owners` into `unresolved_tables` with `reason="physical_table_collision"`!
     - Otherwise (≥2 mandatory owners, or only optional owners): evict all `owners` as before.

---

### 1.3 `src/cdb_master_adapter.py` — Contract Revision, Locked Promotion, `isolation_level=None` & Optional Isolation
1. **Contract Fingerprint (`F-08`):**
   - Add `RESOLVER_ALGORITHM_REVISION = 2` (import `SINGLE_COPY_AUTO_MIN_MATCHED_SPECS` from `.cdb_anchor_map`).
   - Include `"resolver_algorithm_revision": RESOLVER_ALGORITHM_REVISION` and `"single_copy_auto_min_matched_specs": SINGLE_COPY_AUTO_MIN_MATCHED_SPECS` in `compute_adapter_contract_sha256(...)`.
2. **Optional Isolation Policy (`F-09`, `Qwen 1.4`, Trap 5 & 6):**
   - Update `_LOCAL_MAPPING_FAILURES` to include `"unexpected_copy_count"` and `"mapping_review_required"`.
   - Document the 3-tier optional policy (`mandatory`, `optional_absence_only`, `optional_isolated`) clearly above `_LOCAL_MAPPING_FAILURES`.
   - In `_copy_resolved_tables_to_derived`:
     - Accept `immutable: bool = True` and pass it into `_open_readonly_source(source_sqlite, limits, immutable=immutable)`.
     - Reset the source connection's progress-tick counter at the start of every spec (`Qwen 1.6`).
     - Open `dest_conn = sqlite3.connect(str(staged_dest), isolation_level=None)` (`Trap 6`), run `PRAGMA journal_mode = DELETE`, `PRAGMA synchronous = NORMAL`, `BEGIN`.
     - Inside optional `SAVEPOINT optional_projection`:
       ```python
       dest_conn.execute("SAVEPOINT optional_projection")
       try:
           _copy_projection(source_conn, dest_conn, spec, info)
       except (_ProjectionMismatch, sqlite3.IntegrityError) as exc:
           dest_conn.execute("ROLLBACK TO optional_projection")
           dest_conn.execute("RELEASE optional_projection")
           reason = (
               "projection_mismatch"
               if isinstance(exc, _ProjectionMismatch)
               else "projection_integrity_error"
           )
           _skip_projection(anchor_report, spec.logical_name, "schema_build", reason)
       else:
           dest_conn.execute("RELEASE optional_projection")
       ```
     - Catch unhandled `sqlite3.Error` around the copy loop: execute best-effort `dest_conn.execute("ROLLBACK")` if `dest_conn.in_transaction`, and raise `CdbMasterAdapterError(f"Derived SQLite copy failed: {exc}", stage="schema_build") from exc`.
3. **Locked Reuse/Build/Promotion & Zero Raw `OSError` Leaks (`Qwen 1.3`, `O4`, Traps 1, 2, 7):**
   - In `build_derived_master_db()`:
     - Always pass `copy_layout="auto"`, `single_copy_inventory_sha256=_SINGLE_COPY_INVENTORY_SHA256`, and `immutable=(source_kind == "cdb_v3")` to `resolve_cdb_anchor_map` (even when custom `anchor_specs` are supplied!).
     - Lazily import `_master_db_update_lock`, `DatabaseUpdateError`, and `_write_atomic_backup` from `.db_updater`.
     - Wrap `_can_reuse_existing(...)` + decode/resolve/copy/validate + atomic promotion inside `with _master_db_update_lock(target_db):` (translating `DatabaseUpdateError` → `CdbMasterAdapterError(..., stage="atomic_output_write")`).
     - Record `"copy_layout_mode"`, `"layout_detection_reason"`, `"v1_inventory_sha256"`, and `"resolver_algorithm_revision"` in `cdb_master_provenance.json`.
     - Replace lossy `"Non-ASCII diagnostic omitted."` (`L863`) with `w if w.isascii() else w.encode("ascii", "backslashreplace").decode("ascii")` (zero raw JP bytes, preserves full diagnostic signal).
     - Wrap staging provenance write, backup creation (using `_write_atomic_backup` or temp+fsync+replace), `os.replace(staged_db, target_db)`, `os.replace(staged_prov, prov_path)`, and rollback restore (`os.replace(restore_path, target_db)`) in `try/except OSError` converting every error into `CdbMasterAdapterError(..., stage="atomic_output_write")` with both primary and rollback details if rollback fails.

---

### 1.4 `src/coneshell_v3.py` — `immutable` Parameter, `query_only=ON`, exFAT Atomic Fallback & Typed Error Codes
- `_sqlite_uri(path: Path, *, immutable: bool = True) -> str` → `build_sqlite_file_uri(path, mode="ro", immutable=immutable)`.
- `validate_obfuscated_sqlite(path: Path, limits: ReadLimits, *, immutable: bool = True) -> dict[str, Any]`: connect with `_sqlite_uri(path, immutable=immutable)` and immediately execute `connection.execute("PRAGMA query_only = ON")`.
- `_atomic_promote(..., overwrite=False)`: try `os.link(staged_path, dest_path, follow_symlinks=False)` first; ONLY on unsupported-hardlink `OSError` (`errno` in `{EXDEV, ENOTSUP, EOPNOTSUPP, EPERM, EINVAL}` or `getattr(exc, "winerror", None) in (1, 50)` — NEVER `FileExistsError`), fall back to kernel-atomic `os.open(dest_path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_BINARY", 0), 0o600)`, stream-copy in 1 MiB chunks, `flush` + `os.fsync`, close, and unlink `staged_path` (unlinking `dest_path` if copy fails before completion).
- Replace substring error dispatch (`"requires a certificate"`, `"cryptography"`) in `inspect_cdb_v3()` (`L990-1010`) with `exc.code` checks (`"missing_dependency"`, `"missing_certificate"`, etc.).

---

### 1.5 `src/mdb.py` — `PRAGMA query_only = ON`, `PRAGMA trusted_schema = OFF`, Safe `__del__` & `.c` Cleanup
- Initialize all `__slots__` (`_mdb=None`, `_c=None`, `_lock=threading.Lock()`, `_closed=True`, `_path=None`) at the very top of `__init__` before any `Path` / `sqlite3.connect` call; guard `close()` cleanly against `_mdb is None`.
- Immediately after `sqlite3.connect(...)`, execute:
  ```python
  self._mdb.execute("PRAGMA query_only = ON")
  self._mdb.execute("PRAGMA trusted_schema = OFF")
  ```
  closing `self._mdb` on exception before re-raising; set `self._closed = False` only after both succeed.
- Run `rg "\.c\b" src/` locally to find every caller of `MDB.c` in `src/`:
  - Migrate any live internal caller to `mdb.fetchall(...)` / `mdb.fetchone(...)` / `mdb.iter_batches(...)`.
  - Remove `MDB.c` (or if an external compatibility caller must keep `.c`, return a tiny locked read-only proxy instead of exposing raw `self._c`).

---

### 1.6 `src/cdb_full_extract.py` — Multi-Pass Bounded External Sort, Generator Cleanup & Spillable Duplicate-PK Grouping
- Add `MAX_EXTERNAL_MERGE_FAN_IN = 32` and `MAX_SINGLE_ENCODED_ROW_BYTES = MAX_IN_MEMORY_SORT_BYTES` (16 MiB).
- In `_open_readonly_sqlite`: pass `immutable=False` to `_sqlite_uri(sqlite_path, immutable=False)` (keeping `PRAGMA query_only = ON`).
- Add `_read_sorted_run(path: Path)`:
  - Inside `with path.open("rb") as fh:`, read 4-byte `!I` length (`if not hdr: break`; `if len(hdr) != 4: raise CdbError("sort_run_corrupt", ...)`), validate `size <= MAX_SINGLE_ENCODED_ROW_BYTES`, read `payload = fh.read(size)` (`if len(payload) != size: raise CdbError("sort_run_corrupt", ...)`), yield `payload`.
- Add `_merge_sorted_runs_bounded(run_paths: list[Path], temp_dir: Path, *, fan_in: int = MAX_EXTERNAL_MERGE_FAN_IN)`:
  - While `len(current_runs) > fan_in`: merge slices of at most `fan_in` runs into new temp runs, closing every slice's `_read_sorted_run` generator in `finally:` and unlinking consumed runs immediately.
  - On final pass (`len(current_runs) <= fan_in`): instantiate `readers = [_read_sorted_run(p) for p in current_runs]`, `yield from heapq.merge(*readers)`, and in `finally:` call `r.close()` for every reader BEFORE unlinking all remaining run files (`Trap 10`).
- In `_iter_sorted_canonical_rows`:
  - Reject `len(encoded) > MAX_SINGLE_ENCODED_ROW_BYTES` with `CdbError("resource_limit", ...)`.
  - Spill **before** appending if `chunk_rows` is non-empty and (`len(chunk_rows) >= MAX_IN_MEMORY_SORT_ROWS` or `chunk_bytes + len(encoded) > MAX_IN_MEMORY_SORT_BYTES`).
  - Delegate spilled runs to `_merge_sorted_runs_bounded(run_paths, temp_dir)`.
- In `_sorted_tables_equal()` (`Trap 10`): wrap `iter_a` and `iter_b` in `try: ... finally: iter_a.close(); iter_b.close()` so early `return False` NEVER triggers Windows `PermissionError` on `TemporaryDirectory` cleanup!
- In `_iter_table_export_rows()` (`F-03`):
  - Track `pending_group_bytes` alongside `len(pending_group)`.
  - Normal unique/small PK groups stay in-memory (zero extra I/O).
  - When a duplicate-PK group exceeds `MAX_IN_MEMORY_SORT_ROWS` or `MAX_IN_MEMORY_SORT_BYTES`, spill `encoded_jp = _encode_canonical_row(jp_vals)` to a `TemporaryDirectory` (checking `len(encoded_jp) > MAX_SINGLE_ENCODED_ROW_BYTES` → `CdbError("resource_limit", ...)`), merge via `_merge_sorted_runs_bounded`, and decode `_decode_canonical_row(encoded_jp)` back in exact byte-identical order for `#occ1`, `#occ2`, ... (closing the merge generator in `finally:`!).

---

### 1.7 `src/path_safety.py` — Cross-Platform POSIX Backslash & Strict UNC Host Validation
- Tighten `_validate_unc_remainder` to reject `@`, `:`, `[`, `]`, `;`, `/`, `\`, and control chars (`ord(ch) < 0x20`) in `host`, in addition to `?#% \t\r\n`.
- In `_strip_windows_extended_prefix(raw_path: str)`:
  - `is_windows_or_unc = (os.name == "nt") or raw_path.startswith(("\\\\", "//")) or (len(raw_path) >= 2 and raw_path[0].isascii() and raw_path[0].isalpha() and raw_path[1] == ":")`
  - If `is_windows_or_unc`: run exact existing Windows backslash/extended-prefix/UNC logic (100% compatible with `tests/test_sqlite_uri.py` on Ubuntu & Windows).
  - Else if `raw_path.startswith("/")`: return `raw_path` directly without `.replace("\\", "/")`, so `build_sqlite_file_uri` percent-encodes POSIX `\` as `%5C`.
  - Else: raise `ValueError(f"SQLite file URI requires an absolute path: {raw_path!r}")`.

---

## 2. Files Strictly in Scope (Track 2 of 6)

- `src/db_updater.py`
- `src/cdb_master_adapter.py`
- `src/cdb_anchor_map.py`
- `src/cdb_full_extract.py`
- `src/coneshell_v3.py`
- `src/mdb.py`
- `src/path_safety.py`
- *(Only if `rg "\.c\b" src/` finds a live internal `MDB.c` caller: minimal migration of that caller in `src/`.)*

**Strictly OUT OF SCOPE for Track 2:**
- `src/cdb_adapter_anchors.py` (keep `_OPTIONAL_CONTENT_TABLES` strict unless live inspection proves otherwise), `src/cdb_wave1_data.py`, `src/cdb_wave2_data.py`, `src/cdb_skill_anchors.py`.
- `src/db_browser.py`, `src/dataminer.py`, `src/delta_update.py`, `src/gui.py`, `src/ui/*`, `src/cli.py`.
- Any `tests/*` edits/runs, version/doc bumps, `git push`, PR, or merge.

---

## 3. Open Critique & Alternative Solutions Space for Smart Agent (Senior AI Peer)

Smart Agent is explicitly encouraged to inspect the live files in `D:\Kyouka-audit-marathon` and **challenge, simplify, or propose a cleaner solution** on any of these points:

1. **Narrow category-scoped `--export-cdb-text` on `10072000`+ (`Trap 4`):** Evaluate whether probing remaining unscoped specs in `anchor_specs` when `len(scoped_specs) < 16` and `len(index.by_name) >= 200` is the cleanest zero-false-positive design, or whether inspecting `export_cdb_nonstory_texts()` reveals an even simpler way to pass layout context without touching synthetic tests.
2. **External `decoded_sqlite` `immutable=False` & `_same_file_snapshot` (`Trap 9`):** Confirm in live `src/coneshell_v3.py::validate_obfuscated_sqlite()` that opening an external WAL-mode SQLite file with `mode=ro` (`immutable=False`) + `PRAGMA query_only = ON` never alters `mtime_ns`/`ctime_ns` of the main `.db` file (so `_same_file_snapshot(before, path.lstat())` stays green!). If WAL recovery or SHM creation could affect anything on a read-only external DB, flag it cleanly.
3. **`cdb_full_extract._iter_table_export_rows` duplicate-PK spill:** Verify whether `record_key` is guaranteed identical for all rows sharing a `pending_pk_token` (check `_format_pk_tokens()` live: integer tuple vs JSON tuple). If a hypothetical edge case could produce two different `record_key` strings for one `pk_token`, preserve per-row `record_key` cleanly without changing the sort key order (`_encode_canonical_row(jp_vals)`).
4. **ASCII warning escaping (`cdb_master_adapter.py:863`, `Qwen O4`):** Verify whether any existing contract/test specifically asserts `"Non-ASCII diagnostic omitted."` or if `backslashreplace` escaping is strictly superior (still 100% ASCII, zero raw JP bytes, retains diagnostic context).
5. **`F-07` (value-anchor scalar normalization) & `Qwen 1.5` (`NOT NULL` on derived PK DDL):** Intentionally NOT forced in §1 to avoid breaking existing 380-table anchor digests or retail tables with nullable composite keys. Flag if you spot any safe, zero-breakage improvement; otherwise confirm deferral cleanly.
6. **`F-05` (pathname TOCTOU):** Deliberately NOT adding a 500 MB full-DB private temp copy on every `validate_obfuscated_sqlite` / `resolve_cdb_anchor_map` / `MDB` open. Confirm whether any cheap descriptor/handle improvement is worth adding without hurting cold/warm performance.

---

## 4. Track 2 Completion & Checkpoint Contract (Tests Deferred)

1. Verify syntax ONLY (do NOT run `unittest` or `pytest`):
   - `py -3.12 -m py_compile src/db_updater.py src/cdb_master_adapter.py src/cdb_anchor_map.py src/cdb_full_extract.py src/coneshell_v3.py src/mdb.py src/path_safety.py` (plus any other touched `src/*.py`).
   - Run `git diff --check` and confirm zero raw Japanese characters in all added/modified lines.
2. Create ONE clean local checkpoint commit in `D:\Kyouka-audit-marathon` on `fix/v1-1-7-audit-remediation-marathon` directly on top of `07978947`:
   - `checkpoint(2/6): harden CDB single-copy resilience, reentrant DB locks, MDB read-only, URI safety, and bounded full-extract sort`
   - Do **NOT** `git push`, open a PR, or merge.
3. Publish a concise handoff report to `D:\A\Kyouka-Asset-Explorer\Reports\2027-01-01-track2-implementation-report.md` (on `main` of `D:\A`) ending with `[HANDOFF: READY FOR TRACK 3 (S03+S05) — TESTS DEFERRED]`, recording local checkpoint SHA (`2/6`), changed files, decisions on §3 critique items, and the Remaining Verification checklist for the Final Chores Session.
