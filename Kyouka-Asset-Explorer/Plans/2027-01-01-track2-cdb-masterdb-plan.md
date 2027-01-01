# Implementation Plan — Marathon Track 2 of 6
## CDB Single-Copy Resilience (`10072000`+), Adapter Locking, `MDB` Read-Only, `path_safety` POSIX/UNC & Full-Extract Bounds (`S01`)

- **Target Repository:** `ImaterialC/Kyouka-Asset-Explorer`
- **Shared Marathon Worktree & Branch:** `D:\Kyouka-audit-marathon` · `fix/v1-1-7-audit-remediation-marathon` (continuing directly on top of Track 1 `checkpoint(1/6)`).
- **Audit Evidence Closed by Track 2:** `S01` — `GPT F-01`..`F-09` (with live-compatibility guard on `F-07`), `Qwen 1.1`, `1.3`..`1.14`, `O-03`, `O4`.
- **Explicitly Excluded / By-Design (Do NOT Change):**
  - `Qwen 1.15` (no pinned Cygames RSA SPKI key — intentional by-design policy; keep honest `skipped_by_config`/`partial` wording).
  - Do NOT break existing 380-table SHA-256 value anchors in `cdb_adapter_anchors.py` / `cdb_skill_anchors.py` / `cdb_wave1_data.py` / `cdb_wave2_data.py`.
  - Do NOT author/run `unittest`/`pytest` suites, bump `1.1.7`, edit root docs, or push/PR (all deferred to Final Chores Session).

---

## 1. Live-Verified Defects, Compatibility Traps & Exact Design Specifications

### 1.1 Per-Path Reentrant Cross-Process Lock & `check_only` Race Fix (`src/db_updater.py` — `F-06`, `O-03`, `Qwen 1.10`)
**Live evidence (`d3edce99`, `src/db_updater.py:298, 368-466, 1283-1307` & `tests/test_cli_update_master_db.py:296`):**
1. `_MASTER_DB_UPDATE_THREAD_LOCK = threading.RLock()` is a single module-global lock serializing unrelated DB paths (`O-03` / `1.10a`).
2. Because the thread lock is reentrant while `fcntl.flock` / `msvcrt.locking` are per-open-file-description/handle, a **same-thread nested call** to `_master_db_update_lock(same_path)` passes the `RLock` and **self-deadlocks** on the OS lock (`1.10b`). Fixing this is a **prerequisite** for locking `build_derived_master_db()` in §1.3!
3. `lock_path.open("a+b")` follows planted symlinks (`1.10c`).
4. **LIVE COMPATIBILITY TRAP (`tests/test_cli_update_master_db.py:296`):**
   - `ensure_latest_detailed(check_only=True)` currently checks `lock_path = self.db_path.with_name(...)` (using **unresolved** `self.db_path`, unlike `_master_db_update_lock`'s `Path(db_path).expanduser().resolve()`) and uses `nullcontext()` when absent (`F-06` / `1.10d`).
   - Existing `tests/test_cli_update_master_db.py:296` explicitly asserts `self.assertFalse(lock_path.exists())` after `check_only=True` on a clean directory! **Simply creating `.update.lock` on `check_only=True` will break the read-only `check_only` contract and fail CI.**

**Exact specification (`src/db_updater.py`):**
1. **Keyed, Truly Reentrant `_master_db_update_lock(db_path, cancel_event=None, *, timeout=None)`:**
   - Canonicalize `canonical_path = Path(db_path).expanduser().resolve()` and derive `lock_path = canonical_path.with_name(f".{canonical_path.name}.update.lock")`.
   - Maintain a small registry guarded by a short-lived registry mutex (`_LOCK_REGISTRY_GUARD`): per `canonical_path`, store a `_PathLockEntry(rlock=threading.RLock(), owner_thread_id=None, depth=0)`.
   - Acquire `entry.rlock` with the existing polling/deadline/cancellation loop (no longer blocking unrelated DB paths!).
   - **OS-lock reentrancy:**
     - If `entry.depth > 0` (same thread re-entering the same canonical DB path): increment `entry.depth += 1`, `yield`, and decrement in `finally` — do **NOT** open a second OS file handle or re-lock `flock`/`msvcrt`!
     - If `entry.depth == 0`: open `lock_path` safely against symlinks/reparse points:
       - POSIX: `os.open(lock_path, os.O_RDWR | os.O_CREAT | getattr(os, "O_NOFOLLOW", 0), 0o600)` (rejects planted symlink with `ELOOP`, translated to `DatabaseUpdateError`).
       - Windows: verify parent & `lock_path` (if existing) are not symlinks/reparse points (`lstat` + `FILE_ATTRIBUTE_REPARSE_POINT`), open `"a+b"`, and verify `os.path.samestat` before locking byte 0.
     - Acquire OS lock with bounded `timeout`/`cancel_event`, set `entry.depth = 1`, `yield`, and in `finally` decrement `entry.depth -= 1`, unlock and close handle when `entry.depth == 0` (keeping the persistent lock file on disk — never unlink!).
2. **Race-Safe, Zero-Write `check_only=True` in `ensure_latest_detailed()`:**
   - Compute `canonical_db = Path(self.db_path).expanduser().resolve()` and `canonical_lock = canonical_db.with_name(f".{canonical_db.name}.update.lock")`.
   - Always acquire the **in-process per-path `rlock`** (eliminating same-process races without touching disk).
   - If `canonical_lock.exists()`: acquire `_master_db_update_lock(canonical_db, cancel_event, timeout=validated_timeout)` and run `_ensure_latest_detailed_locked(...)`.
   - If `canonical_lock` does NOT exist: run `_ensure_latest_detailed_locked(...)` under the in-process per-path lock without creating `canonical_lock`, then immediately recheck `if canonical_lock.exists():` — if another process created the lock file during the check, re-run `_ensure_latest_detailed_locked(...)` once cleanly under `_master_db_update_lock(...)` so a concurrent first-run updater never produces a torn check-only snapshot while clean-directory `check_only` still creates **zero** lock files!

---

### 1.2 Patch-Resilient Single-Copy CDB Classification & Optional Isolation (`src/cdb_anchor_map.py`, `src/cdb_master_adapter.py`, `src/cdb_anchor_specs.py` — `F-01`, `F-08`, `F-09`, `Qwen 1.1`, `1.4`)
**Live evidence (`PR #213`, `bb1c2aab`, `cdb_master_adapter.py:61-64, 161-219, 443-487, 610-649, 836-850`, `cdb_anchor_map.py:988-994, 1105-1121, 1210-1243`):**
1. `_SINGLE_COPY_INVENTORY_SHA256` hashes `"\n".join(sorted(index.by_name))` (every `v1_*` table name) and is passed ONLY when `anchor_specs is None`. Any future patch that adds/renames 1 unrelated `v1_*` table or rotates salts turns `single_copy_layout=False`, breaking single-copy Master DB builds (`F-01` / `1.1`).
2. `compute_adapter_contract_sha256()` omits layout-classifier / resolver algorithm revision, so behavior fixes can silently reuse stale derived DBs (`F-08`).
3. `_LOCAL_MAPPING_FAILURES` omits `"unexpected_copy_count"` and `"mapping_review_required"` (`F-09` / `1.4.1`).
4. Optional `SAVEPOINT` envelope in `_copy_resolved_tables_to_derived` catches only `_ProjectionMismatch`, letting `sqlite3.IntegrityError` from an optional table abort the entire build (`1.4.2`).
5. Physical-table collision guard (`cdb_anchor_map.py:1210-1243`) pops **every** owner of a colliding physical table — allowing an `optional=True` spec to kill a mandatory (`optional=False`) spec (`1.4.3`).

**Exact specification:**
1. **Structural Single-Copy Classifier with Safe Threshold (`src/cdb_anchor_map.py` & `src/cdb_master_adapter.py`):**
   - Add parameter `copy_layout: Literal["auto", "twin", "single"] = "auto"` to `resolve_cdb_anchor_map(...)` (preserving backward-compatible `single_copy_inventory_sha256: str | None = None`).
   - Add constant `SINGLE_COPY_AUTO_MIN_MATCHED_SPECS = 16` (matching the 16 mandatory core tables).
   - **Two-pass match classification in `resolve_cdb_anchor_map`:**
     - Collect candidate `matched_entries` per spec first (before applying copy-count rejection).
     - Determine `single_copy_layout` and `layout_detection_reason`:
       - `copy_layout == "single"` → `True` (`"explicit_single"`).
       - `copy_layout == "twin"` → `False` (`"explicit_twin"`).
       - `copy_layout == "auto"`:
         - Fast diagnostic match: if `single_copy_inventory_sha256` matches `SHA256("\n".join(sorted(index.by_name)))` → `True` (`"pinned_inventory_sha256"`).
         - **Patch-resilient structural match:** else if `twin_matched_count == 0` (zero specs matched `len == 2`) AND `singleton_matched_count >= SINGLE_COPY_AUTO_MIN_MATCHED_SPECS` → `True` (`"structural_singleton_quorum"`).
         - Otherwise → `False` (`"twin_default"`).
     - **Why this threshold is critical:**
       - Small synthetic unit tests (1–10 tables) testing `missing_twin` have `singleton_matched_count < 16` → stay in strict twin mode → zero false regressions!
       - Real twin-layout DBs (`10071800`, `10071910`) missing 1–5 twins still have `twin_matched_count > 0` → stay in strict twin mode → fail closed on `missing_twin`!
       - `10072000` and ANY future `100720xx+` single-copy DB (with ±N unrelated `v1_*` tables or salt rotation, AND for custom `anchor_specs` ≥ 16) has `twin_matched_count == 0` and `singleton_matched_count >= 16` → cleanly activates single-copy mode and logs a warning + records `copy_layout_mode`, `layout_detection_reason`, and `v1_inventory_sha256` in provenance!
   - Pass `copy_layout="auto"` unconditionally from `build_derived_master_db()` (even when custom `anchor_specs` are supplied; keep `_SINGLE_COPY_INVENTORY_SHA256` as optional diagnostic hint).
2. **Contract Cache Invalidation (`src/cdb_master_adapter.py` — `F-08`):**
   - Introduce `RESOLVER_ALGORITHM_REVISION = 2` (or bump contract payload explicitly) and include `"resolver_algorithm_revision": RESOLVER_ALGORITHM_REVISION` and `"single_copy_auto_min_matched_specs": SINGLE_COPY_AUTO_MIN_MATCHED_SPECS` inside `compute_adapter_contract_sha256(...)` and provenance JSON so older derived DBs automatically rebuild once after these resolver fixes.
3. **Close All 3 Optional-Isolation Gaps (`src/cdb_master_adapter.py` & `src/cdb_anchor_map.py` — `F-09`, `1.4`):**
   - Add `"unexpected_copy_count"` and `"mapping_review_required"` to `_LOCAL_MAPPING_FAILURES` in `src/cdb_master_adapter.py`.
   - In `_copy_resolved_tables_to_derived` (`SAVEPOINT optional_projection`): for specs where `spec.optional and spec.isolate_optional`, catch `(_ProjectionMismatch, sqlite3.IntegrityError)` — roll back to savepoint, release savepoint, and record structured diagnostic in `optional_table_issues`. (Keep disk-full / I/O `sqlite3.OperationalError` fatal outside the optional-skip catch so genuine disk failures still fail closed!)
   - In `resolve_cdb_anchor_map()` physical-table collision arbitration (`L1210-1243`): when multiple specs claim the same physical `v1_*` table, if **exactly one** claimant is mandatory (`not spec.optional`) and all other claimants are `optional=True`, preserve the mandatory owner and mark only the optional claimants as `physical_table_collision`! If ≥2 mandatory specs collide (or only optional specs collide), fail closed on all colliding claimants as before.

---

### 1.3 Atomic Locked Adapter Promotion, Progress-Tick Scoping & External SQLite WAL Safety (`src/cdb_master_adapter.py`, `src/cdb_anchor_map.py`, `src/coneshell_v3.py` — `Qwen 1.3`, `1.5`, `1.6`, `1.7`, `1.13`, `1.14`, `O4`)
**Live evidence (`cdb_master_adapter.py:323-328, 537-540, 610-649, 831-881, 931-976`, `coneshell_v3.py:792-803, 990-1010`):**
1. `build_derived_master_db()` takes no cross-process lock; two concurrent builders can interleave `os.replace(staged_db, target_db)` and `os.replace(staged_prov, prov_path)` (`1.3`), and raw `OSError` escapes `CdbMasterAdapterError`.
2. `_open_readonly_source` uses `immutable=1` even on caller-supplied `source_kind="decoded_sqlite"`, silently ignoring `-wal` sidecars (`1.7`).
3. Single cumulative `progress_ticks` counter per connection across all 380 tables can interrupt mid-copy with raw `sqlite3.OperationalError("interrupted")` escaping `CdbError` / `CdbMasterAdapterError` (`1.6`).
4. `cdb_master_adapter.py:863` scrubs all non-ASCII warnings into `"Non-ASCII diagnostic omitted."` despite provenance JSON already using `ensure_ascii=True` (`O4`).
5. `coneshell_v3.py:792-803` `_atomic_promote` uses `os.link` with no fallback on exFAT/FAT32 (`1.13`), and error classification at `:990-1010` checks error message substrings (`"requires a certificate"`, `"cryptography"`) instead of `CdbError.code` (`1.14`).

**Exact specification:**
1. **Locked Promotion & Error Contract (`src/cdb_master_adapter.py`):**
   - Wrap the build-or-reuse + staged promotion section of `build_derived_master_db()` in `_master_db_update_lock(target_db)` (safe and deadlock-free thanks to §1.1's reentrant per-path lock!).
   - Wrap promotion `os.replace` / backup / restore `OSError`s into `CdbMasterAdapterError(..., stage="atomic_output_write")`; if rollback restore itself fails, include both the provenance failure and restore failure in the `CdbMasterAdapterError` message instead of propagating a raw `OSError`.
   - Remove the lossy ASCII-only warning replacement (`"Non-ASCII diagnostic omitted."`) if zero-JP tests still pass — **WAIT: CHECK ZERO-JP RULE!** Remember `tests/test_cdb_master_adapter.py` checks zero raw JP in *source* files and zero JP in `cdb_jp_coverage.json`; provenance JSON (`cdb_master_provenance.json`) already serializes with `ensure_ascii=True`, so escaping non-ASCII as `\uXXXX` preserves diagnostics safely without emitting raw JP bytes. Smart Agent should check whether any existing test specifically asserts `"Non-ASCII diagnostic omitted."` before changing that line!
2. **External `decoded_sqlite` WAL Safety (`src/cdb_master_adapter.py` & `src/cdb_anchor_map.py`):**
   - Keep `immutable=1` ONLY for app-owned staged temp files produced by `inspect_cdb_v3()` inside `build_derived_master_db()`.
   - For external caller-supplied SQLite inputs (`source_kind="decoded_sqlite"` and standalone `resolve_cdb_anchor_map` / `export_cdb_nonstory_texts`), open with `build_sqlite_file_uri(path, mode="ro", immutable=False)` + `PRAGMA query_only = ON` so SQLite respects locks and reads `-wal` pages honestly.
3. **Scoped Progress-Tick Budgets & Staged Interrupt Errors (`src/cdb_anchor_map.py`, `src/cdb_master_adapter.py`):**
   - Reset the per-connection tick counter per table/phase (instead of one cumulative counter across 380 tables) while preserving the per-phase ceiling against runaway queries.
   - Catch `sqlite3.Error` (including `OperationalError("interrupted")`) at `resolve_cdb_anchor_map` and `_copy_resolved_tables_to_derived` boundaries and re-raise as staged `CdbError` / `CdbMasterAdapterError`.
   - Add `NOT NULL` to declared PK columns in `_create_table_ddl` (`cdb_master_adapter.py:537-540`) ONLY if source rows have no NULL PKs (check carefully in §3 Open Critique — some legacy game tables may theoretically hold NULL in composite non-rowid keys; evaluate whether `NOT NULL` risks rejecting real retail rows!).
4. **`coneshell_v3.py` exFAT Fallback & Typed Error Codes (`1.13`, `1.14`):**
   - In `_atomic_promote` when `overwrite=False`: try `os.link(staged, dest, follow_symlinks=False)` first; ONLY on unsupported-hardlink errors (`EXDEV`, `ENOTSUP`, `EOPNOTSUPP`, `EPERM`, Windows `ERROR_NOT_SUPPORTED`/`50`), fall back to **true atomic `O_CREAT | O_EXCL`** (`os.open(dest, os.O_WRONLY | os.O_CREAT | os.O_EXCL | O_BINARY, 0o600)`), stream-copy from `staged`, `fsync`, close, and unlink `dest` on copy failure (NEVER `lexists()` + `os.replace()`!).
   - Replace `"requires a certificate" in str(exc)` / `"cryptography" in str(exc)` substring checks with explicit `CdbError.code` checks (`missing_dependency`, `missing_certificate`, etc.).

---

### 1.4 Enforce Read-Only Invariant & Thread Safety in `src/mdb.py` (`F-02`, `Qwen 1.9`)
**Live evidence (`f65994b7`, `src/mdb.py:11-89`):**
- `MDB.__init__` opens with `mode=ro` but never runs `PRAGMA query_only = ON`, allowing `ATTACH DATABASE` + `CREATE TABLE`/`INSERT` writes on a supposedly read-only connection (reproduced by GPT `F-02`).
- `MDB.c` returns the raw unlocked `self._c` cursor on the shared `check_same_thread=False` connection, bypassing `self._lock` (`1.9`).
- If `sqlite3.connect` fails in `__init__`, `__del__ -> close()` raises `AttributeError` on missing `_closed`/`_mdb`.

**Exact specification (`src/mdb.py`):**
1. Initialize `self._mdb = None`, `self._c = None`, `self._closed = True` at the very start of `__init__` before `sqlite3.connect(...)`, and guard `close()` cleanly against partial init.
2. Immediately after `sqlite3.connect(...)`, execute `self._mdb.execute("PRAGMA query_only = ON")` (closing `self._mdb` if that fails), and only then set `self._closed = False`.
3. Inspect all usages of `.c` on `MDB` across `src/` (e.g., `rg "\.c\b" src/`):
   - Migrate any internal caller using `mdb.c.execute(...)` to `mdb.fetchall(...)` / `mdb.fetchone(...)` / `mdb.iter_batches(...)`.
   - Remove the raw `.c` escape hatch (or if any public/legacy compatibility caller requires `.c`, return a tiny lock-wrapping read-only cursor proxy rather than exposing raw `self._c`).

---

### 1.5 Bound Memory & File Descriptors in `src/cdb_full_extract.py` (`F-03`, `F-04`, `1.12`)
**Live evidence (`cdb_full_extract.py:84-89, 229-263, 826-897, 1310-1352`):**
1. `_iter_sorted_canonical_rows` spills chunks at 20,000 rows / 16 MiB, then opens ALL spilled run files simultaneously in a single `heapq.merge` (`EMFILE` reproduced at 100 runs / 48 FD limit); `_read_run` does not verify `len(payload) == size`; an oversized row is appended before checking the 16 MiB cap (`F-04` / `1.12`).
2. `_iter_table_export_rows` buffers every row sharing the same `pk_token` in `pending_group` with zero row/byte limit — SQLite allows multiple `NULL`s in `TEXT PRIMARY KEY` (reproduced 12,000-row in-memory group, `F-03`).

**Exact specification (`src/cdb_full_extract.py`):**
1. **Bounded Multi-Pass External Merge (`_iter_sorted_canonical_rows`):**
   - Define `MAX_EXTERNAL_MERGE_FAN_IN = 32` and `MAX_SINGLE_ENCODED_ROW_BYTES = MAX_IN_MEMORY_SORT_BYTES` (16 MiB).
   - Before appending a row to the in-memory chunk, check `len(encoded_row) > MAX_SINGLE_ENCODED_ROW_BYTES` → raise explicit `CdbError("resource_limit", ...)` (never silently blow past the byte ceiling). Flush existing chunk *before* adding a row that would push `chunk_bytes + len(encoded_row) > MAX_IN_MEMORY_SORT_BYTES`.
   - When `len(run_paths) > MAX_EXTERNAL_MERGE_FAN_IN`, iteratively merge groups of at most `MAX_EXTERNAL_MERGE_FAN_IN` runs into new temporary run files (unlinking consumed intermediate runs immediately after each group merge) until `len(run_paths) <= MAX_EXTERNAL_MERGE_FAN_IN`, then stream the final `heapq.merge`.
   - In `_read_run`: use `with path.open("rb") as f:` (explicit close on generator exit/error) and validate `len(payload) == size`, raising `CdbError("sort_run_corrupt", ...)` on short/truncated reads.
2. **Spillable Duplicate-PK Grouping (`_iter_table_export_rows`):**
   - Track row count and approximate byte size of `pending_group`.
   - While within `MAX_IN_MEMORY_SORT_ROWS` and `MAX_IN_MEMORY_SORT_BYTES`, sort `pending_group` in memory as today (zero overhead on normal unique PKs!).
   - If a duplicate-PK group exceeds either budget, spill `pending_group` to temporary sorted runs and stream it back through the same bounded multi-pass external merge helper before yielding!

---

### 1.6 Cross-Platform `src/path_safety.py` POSIX Backslash & UNC Host Tightening (`Qwen 1.8`, `F-05` Note)
**Live evidence (`f65994b7`, `src/path_safety.py:98-195` & `tests/test_sqlite_uri.py:114-198`):**
- `_validate_unc_remainder` rejects only `?#% \t\r\n`, letting `@`, `[`, `]`, `:` into the raw URI authority (`1.8`).
- `_strip_windows_extended_prefix` runs `raw_path.replace("\\", "/")` unconditionally on every OS, breaking legal POSIX filenames containing `\` (`/data/weird\name.db`), and treats POSIX `//tmp/x.db` as UNC (`1.8`).
- **LIVE COMPATIBILITY TRAP (`tests/test_sqlite_uri.py:114-198`):** `tests/test_sqlite_uri.py` runs on Ubuntu CI and explicitly passes Windows path strings (`r"\\?\C:\..."`, `r"\\fileserver\share\..."`, `r"C:\work\master.db"`, `"//?/UNC/..."`) with `resolve=False`!

**Exact specification (`src/path_safety.py`):**
1. Tighten `_validate_unc_remainder` to reject `@`, `:`, `[`, `]`, `;`, `/`, `\`, control chars (`ord(ch) < 0x20`), in addition to `?#% \t\r\n` (accept standard hostnames / IPv4; if IPv6 bracketed literals are ever needed, reject unbracketed `:`/`@`).
2. Preserve 100% of `tests/test_sqlite_uri.py` cross-platform cases while protecting POSIX paths:
   - Detect explicit Windows-style input strings: `is_windows_input = (os.name == "nt") or raw_path.startswith(("\\\\", "//?/", "//./")) or (len(raw_path) >= 3 and raw_path[0].isascii() and raw_path[0].isalpha() and raw_path[1] == ":" and raw_path[2] in ("\\", "/"))`.
   - When `is_windows_input` is `True`: run the existing backslash-to-slash + extended-prefix/UNC normalization.
   - When `is_windows_input` is `False` (POSIX path like `/data/weird\name.db`): do **NOT** replace `\` with `/`, and collapse/handle plain POSIX leading `/` via `quote(normalized, safe="/")` (percent-encoding `\` as `%5C` cleanly in `file://...`!). Note: keep `"//?..."` and `"//./..."` rejected and verify `"//host/share/..."` UNC handling against `tests/test_sqlite_uri.py` (which tests `"//?badhost/share/a.db"` and `r"\\fileserver\share\..."`).

---

## 2. Files Strictly in Scope (Track 2 of 6)

- `src/db_updater.py`
- `src/cdb_master_adapter.py`
- `src/cdb_anchor_map.py`
- `src/cdb_full_extract.py`
- `src/coneshell_v3.py`
- `src/mdb.py`
- `src/path_safety.py`
- *(Only if needed after grepping `.c` callers of `MDB` in `src/`: minimal migration of callers in `src/` to `mdb.fetchall()`/`fetchone()`)*

**Strictly OUT OF SCOPE for Track 2:**
- `src/cdb_wave1_data.py`, `src/cdb_wave2_data.py`, `src/cdb_adapter_anchors.py` (do NOT break 380-table anchor digests!), `src/db_browser.py`, `src/dataminer.py`, `src/delta_update.py`, `src/gui.py`, `src/ui/*`, `src/cli.py`.
- Any `tests/*` edits/runs, version/doc bumps, `git push`, PR, or merge.

---

## 3. Open Critique & Alternative Solutions Space for Smart Agent (Senior AI Peer)

Smart Agent is explicitly encouraged to inspect the live files and **push back or propose a cleaner solution** on any of these design points:

1. **Single-copy auto-detection threshold (`SINGLE_COPY_AUTO_MIN_MATCHED_SPECS = 16`):** Verify against `src/cdb_anchor_map.py` and `src/cdb_master_adapter.py` whether 16 (the exact mandatory core table count) is the sharpest threshold, or whether checking "all mandatory specs matched as singletons AND `twin_matched_count == 0`" is even cleaner and immune to partial-custom-spec edge cases.
2. **Value-anchor scalar canonicalization (`GPT F-07`):** Deliberately NOT forced in §1 because altering `_normalize_anchor_scalar` would invalidate existing SHA-256 value-column anchor constants unless paired with a migration/re-hash. Evaluate whether there is a backward-compatible tightening (e.g., rejecting non-numeric TEXT when anchoring an integer column) or if `F-07` is better left documented/deferred to the next anchor re-baseline.
3. **PK `NOT NULL` in `_create_table_ddl` (`Qwen 1.5`):** Verify whether adding `NOT NULL` to derived PK columns could fail on any real Priconne retail table (e.g., nullable composite key column in any of the 380 tables). If risky without live 380-table verification, skip `NOT NULL` and keep the safe existing DDL!
4. **ASCII-only warning scrubber (`cdb_master_adapter.py:863`, `Qwen O4`):** Verify whether removing it violates any zero-JP expectation or whether replacing it with ASCII-escaped diagnostics (`text.encode("ascii", "backslashreplace").decode("ascii")`) gives the best of both worlds (preserves diagnostic context + guarantees 100% ASCII).
5. **Pathname TOCTOU (`GPT F-05`):** For `validate_obfuscated_sqlite` / `cdb_anchor_map` / `db_updater`, weigh whether copying external SQLite inputs to a private temp snapshot is too heavy for 500 MB DBs (especially on `check_only` / `MDB` opens) versus keeping existing identity rechecks and documenting the local-directory-writer threat boundary honestly. Do NOT introduce a 500 MB copy on routine opens unless genuinely warranted!
6. **`MDB.c` callers:** Grep all `src/` files for `.c` usage on `MDB` instances; if none remain (or only 1–2 easy ones), migrate and remove `.c`; otherwise wrap cleanly.

---

## 4. Track 2 Completion & Checkpoint Contract (Tests Deferred)

1. Verify syntax ONLY (do NOT run `unittest` or `pytest`):
   - `py -3.12 -m py_compile src/db_updater.py src/cdb_master_adapter.py src/cdb_anchor_map.py src/cdb_full_extract.py src/coneshell_v3.py src/mdb.py src/path_safety.py` (plus any other touched `src/*.py` if an `MDB.c` caller was migrated).
   - Confirm zero raw Japanese characters in all modified lines.
2. Create ONE clean local checkpoint commit in `D:\Kyouka-audit-marathon` on `fix/v1-1-7-audit-remediation-marathon`:
   - `checkpoint(2/6): harden CDB single-copy resilience, adapter locking, MDB read-only, URI safety, and full-extract bounds`
   - Do **NOT** `git push`, open a PR, or merge.
3. Publish a concise handoff report to `D:\A\Kyouka-Asset-Explorer\Reports\2027-01-01-track2-implementation-report.md` (on `main` of `D:\A`) ending with `[HANDOFF: READY FOR TRACK 3 (S03+S05) — TESTS DEFERRED]`, recording local checkpoint SHA (`2/6`), changed files, decisions on §3 critique items, and Remaining Verification checklist for Final Chores Session.
