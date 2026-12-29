# Misora Story CLI — Main Menu Directory/TruthVersion Overview, Universal Progress Bars & Anti-Stuck Load Hardening

**Date:** 2026-12-29  
**Baseline:** `Misora v1.6.2` (`release/v162-integrity-and-inspection`)  
**Scope:** Story CLI interactive launcher and orchestration (`core/story_*.py`, `core/installed_bundles.py`, `core/bundle_integrity.py`, `core/translation_inspector.py`, `core/lipsync_others.py`). Zero changes to desktop Tk GUI and zero changes to `core/story_worker.py` (stays pure stdlib, zero `core.*` imports).

---

## Goal Description

Currently, `MISORA STORY - Main Menu` (`story.bat` / `core/story_launcher.py`) has four critical UX and reliability gaps:

1. **No directory visibility on the Main Menu:** Users must enter `5. Settings / Paths` to inspect which folders (`CDN root`, `TL project`, `Output`, `Glossary`, `Work dir`, `Master DB`, `Kyouka`, `Web repo`, `Config`) are active or where they were resolved from (`saved`, `auto`, `env`, `cli`, `default`).
2. **Missing critical metadata:** Important operational state — especially **TruthVersion** (per family + source + cache freshness), Master DB TruthVersion/health, Misora version, and per-type (`ADV` / `LipSync` / `Movie`) Local vs. Listed vs. Installed vs. Backlog breakdown — is hidden from the Main Menu.
3. **Slow, silent loading with no progress bars:** Startup and menu commands appear frozen because:
   - `kyouka_inventory.json` (up to 32 MiB) is parsed **3 separate times** (once per family).
   - `RedirectedResources/` is walked **3 separate times** (once per family).
   - Every run's receipts re-read and SHA-256 hash installed `.unity3d` bundles on every menu refresh.
   - `Library.inspect()` opens every untranslated local `LipSync` `.unity3d` bundle via **UnityPy** on **every** menu load and **again** on Option 1, with no cache and no progress output.
   - Options `1, 2, 3, 4, 6, 7, 8, 10, 11` perform heavy disk/UnityPy/Git/Kyouka work with either total silence (up to 5 minutes for Kyouka) or flooding raw lines.
4. **Serious stuck/hang defects during loading:**
   - **Disconnected/stalling disks:** `discover_workflow_paths()` walks `recent_files` / `saved_opened_files` / siblings via `os.lstat` without checking if a drive letter is mounted, causing 20–60s Windows kernel stalls on unplugged USB or offline network drives. `_resolve()` runs *outside* `_launcher()`'s `try/except`, so a bad path or corrupt config crashes `story.bat`.
   - **Windows 10-second lock freeze:** `story_config.lock()` uses `msvcrt.locking(..., LK_NBLCK, 1)`, which on Windows internally sleeps for **10 full seconds** (10 × 1s C-runtime retry) while ignoring `Ctrl+C`, then raises an opaque `PermissionError`.
   - **Single corrupt file kills the whole scan:** One corrupted `inventory*.json`, `isolation.json`, `cdn_non_translatable.json`, `misora_config.json`, or a single corrupt/mismatched `.local/<run>.json` aborts the entire family scan or crashes the launcher (`TypeError`/`AttributeError` aren't even caught in `_ERRORS`).
   - **Corrupt / oversized bundles can OOM or deadlock:** Bundle reads lack an upper size cap; `inspect_lipsync_bundle()` passes raw bytes straight to UnityPy without pre-checking magic headers; `Audit.parallel()` uses `with ThreadPoolExecutor(...) as pool: pool.map(...)` with **no timeout**, so one hung bundle parse or dying disk read deadlocks `shutdown(wait=True)` forever.
   - **Silent/blocking subprocesses:** `story_kyouka._invoke()`, `story_web._git_process()`, and `story_launcher._pick_path()` omit `stdin=subprocess.DEVNULL` and buffer output silently until exit or timeout.

This plan delivers a complete Main Menu dashboard, universal TTY-aware loading bars across every Story operation, fast cached read-only scanning, and end-to-end anti-stuck/anti-hang hardening.

---

## User Review Required

> [!IMPORTANT]
> **Timeout & Safety Defaults:** Please confirm these proposed watchdog limits before implementation:
> - **Drive / root reachability probe:** `4.0s` per root (instant `<1ms` short-circuit on unmounted Windows drive letters via `GetLogicalDrives`).
> - **Master DB health probe:** `2.0s` read-only SQLite timeout + 16-byte header check.
> - **Per-bundle startup LipSync inspect timeout:** `15.0s` (on timeout, bundle is marked `skip/inspect_timeout` and scan continues).
> - **Per-bundle Integrity / Translation Inspector (`Option 7 / 8`) timeout:** `30.0s` (on timeout, item is marked `CORRUPT` / `PARSE_TIMEOUT` and pool shuts down non-blocking).
> - **Bundle size safety cap for Story tools:** `256 MiB` (`64 MiB` for manifest text files).

> [!IMPORTANT]
> **Interactive `Ctrl+C` Behavior:** Inside the persistent interactive launcher (`story.bat`), pressing `Ctrl+C` during a long scan, Kyouka sync, integrity check, or Git operation will cleanly terminate any child subprocess, erase the progress bar, and return to the Main Menu (rather than closing the whole terminal). Pressing `0` or `Ctrl+C` at the `Story >` prompt exits as before.

> [!NOTE]
> **Read-Only Acceleration vs. Fail-Closed Writes:** To eliminate multi-minute menu reloads, read-only menu scanning will use:
> 1. A persistent stat+MD5-fingerprinted LipSync inspection cache (`.local/lipsync_inspect_cache.json`, automatically invalidated on file size/mtime/manifest MD5 change and wiped by `Option 11 -> Clear all jobs, work & caches`).
> 2. An in-process stat-keyed SHA-256 cache for read-only receipt checks during menu refresh.
>
> **All mutating operations** (`apply`, `undo`, `reset`, `recover`, `reconcile_pending_receipt`, `verify_holds`) **always perform fresh, uncached raw-byte & receipt verification.**

---

## Proposed Main Menu Layout

```text
==================================================================
  MISORA STORY v1.6.2 - Main Menu
  All types (ADV + LipSync + Movie)
==================================================================
  Workspace & Paths
    CDN root    [saved]   D:\CDN                             [OK]
    TL project  [saved]   D:\PriconneRe-TL                   [OK]
      Output    [default] ...\RedirectedResources\Auto\Misora
      Glossary  [auto]    ...\docs\glossary                  [OK]
    Work dir    [default] D:\Misora-Editor\story_work        [OK]
    Master DB   [auto]    D:\CDN\master_cdb_derived.db       [OK · TV 10066800]
    Kyouka      [auto]    D:\Kyouka                          [OK]
    Web repo    [unset]   - (not configured)
    Config      [default] D:\Misora-Editor\misora_config.json
------------------------------------------------------------------
  Metadata & Inventory
    TruthVersion  10066800 (Kyouka cache · updated 2026-12-29 22:10)
    Type        Listed   Local  Installed    New  Changed  Backlog
    ADV          3,102   3,102      2,680      0        0      422
    LipSync         85      85         14      0        0       66
    Movie           20      20         20      0        0        0
    TOTAL        3,207   3,207      2,714      0        0      488
    Proven non-translatable: 0 skipped
    Active runs  1  |  Isolated  0  |  ADV wrap  OFF
    Legacy jobs  1 retained
    LipSync excluded (zero_translatable_rows): 5
------------------------------------------------------------------
  Health / Warnings                               (only if present)
    [!] Corrupt run record skipped: 20261201-deadbeef01.json (invalid JSON)
    [!] Web repo drive E:\ is offline — check connection or 5. Settings
------------------------------------------------------------------
   1  Start / Resume Translation
      ...
```

*Notes:*
- If families have different TruthVersions (e.g., `ADV`/`Movie` vs. `LipSync`), the TruthVersion line automatically expands to show each family's version and source (e.g., `ADV/Movie: 10066800 (Kyouka cache) · LipSync: 10066500 (disk manifest)`).
- Full directory paths are displayed verbatim without silent truncation.
- Exact strings asserted by existing tests (e.g., `Proven non-translatable: <N> skipped`) are preserved, and `_show_runs(libraries)` remains callable with a single positional argument.

---

## Architecture & Control Flow

```mermaid
flowchart TD
    A["story.bat -> _launcher()"] --> B["Safe _resolve() inside try/except"]
    B -->|Corrupt misora_config.json| R["Safe Recovery Menu (Settings / Backup+Reset / Exit)"]
    B --> C["Preflight Path & Drive Health Probe (GetLogicalDrives + 4s Timeout Spinner)"]
    C -->|Drive Offline / IO Timeout| W["Surface Diagnostic Banner + Still Allow Settings (5) / Exit (0)"]
    C -->|Healthy Roots| D["Instant Win32 LockFileEx + .lock.info"]
    D -->|Locked by PID| L["Show Holding PID & Start Time (No 10s Freeze)"]
    D --> E["Single-Pass Multi-Family Scan with StageProgress Bar"]
    E --> E1["1. Parse kyouka_inventory.json ONCE"]
    E1 --> E2["2. Single-pass RedirectedResources walk"]
    E2 --> E3["3. Receipts & runs scan (isolate corrupt JSON -> ScanWarning)"]
    E3 --> E4["4. CDN local availability check (with progress bar)"]
    E4 --> E5["5. LipSync inspect (magic check + stat/MD5 cache + 15s watchdog + bar)"]
    E5 --> F["Render Main Menu: Paths + TruthVersion + Per-Type Table + Warnings"]
```

---

## Proposed Changes

### 1. Terminal Progress Engine

#### [NEW] `core/story_progress.py`
Pure standard-library module (zero Tk, zero third-party deps) providing consistent loading feedback across every Story operation:

- **`ProgressBar(total, label, *, unit="", stream=sys.stderr, min_interval=0.08)`**:
  - Context manager (`with ProgressBar(...) as bar: bar.advance(1, detail=sid)`).
  - Live single-line `\r` rendering on TTY:
    `[████████████░░░░░░░░]  62% (1,682/2,714) · 00:08 · ETA 00:05 · storydata_1001001`
  - Automatic terminal-width clamping via `shutil.get_terminal_size((80, 24)).columns` with trailing space padding so long labels never wrap or leave ghost characters in `cmd.exe`.
  - Automatic ASCII fallback (`[#---]` / `|/-\\`) if the stream encoding cannot encode Unicode block/braille glyphs.
  - Non-TTY mode (piped stdout / redirected tests): suppresses `\r` redraw spam and emits nothing to `stdout`, keeping all scripted CLI outputs and `redirect_stdout` tests 100% clean.
  - Guaranteed line cleanup in `__exit__` (including on `Exception` or `KeyboardInterrupt`) so error messages never collide with a half-rendered bar.
- **`Spinner(label, *, timeout=None, stream=sys.stderr, min_interval=0.1)`**:
  - For indeterminate waits (Kyouka subprocess, Git network ops, SQLite DB resolution, drive probes):
    `[⠋] 00:14 / 05:00 · Kyouka sync: storydata2_assetmanifest (48 bundles) · Ctrl+C to cancel`
  - Supports both explicit `tick(detail=...)` calls from polling loops and a lightweight daemon ticker thread for blocking calls, with clean stop in `__exit__`.
- **`StageProgress(stages, *, stream=sys.stderr)`**:
  - Coordinates multi-phase operations (e.g. `[2/5] Scanning RedirectedResources...`) so startup scan, integrity checks, sync, and reset show clear phase progression without screen clutter.

---

### 2. Anti-Stuck & Disk/File Resilience Layer

#### [NEW] `core/story_resilience.py`
Pure standard-library resilience helpers eliminating every identified hang/crash vector:

- **Constants:**
  - `MAX_MANIFEST_BYTES = 64 * 1024 * 1024` (64 MiB)
  - `MAX_BUNDLE_BYTES = 256 * 1024 * 1024` (256 MiB)
  - `DEFAULT_PATH_PROBE_TIMEOUT = 4.0`
  - `DEFAULT_DB_PROBE_TIMEOUT = 2.0`
  - `DEFAULT_LIPSYNC_INSPECT_TIMEOUT = 15.0`
  - `DEFAULT_AUDIT_ITEM_TIMEOUT = 30.0`
- **Structured Health & Warning Models:**
  - `PathHealth(status: str, detail: str = "", drive_type: str = "", extra: dict | None = None)` where `status` ∈ `{"OK", "MISSING", "UNSET", "DISABLED", "DRIVE_OFFLINE", "IO_TIMEOUT", "CORRUPT", "INVALID", "ERROR"}`.
  - `ScanWarning(scope: str, code: str, message: str, path: Path | None = None)`.
- **Instant Non-Blocking Drive Presence (`is_drive_mounted(path)` & `get_drive_type(path)`):**
  - On Windows (`os.name == "nt"`), parses drive letter from `Path(path).drive` and checks `ctypes.windll.kernel32.GetLogicalDrives()` bitmask + `GetDriveTypeW()`.
  - If drive bit is `0` or `DRIVE_NO_ROOT_DIR`, immediately reports `DRIVE_OFFLINE` in `< 0.1 ms` without invoking `os.lstat` on the missing volume.
- **Bounded-Timeout Root Probe (`probe_path_health(path, *, expect="dir", timeout=4.0, spinner=None)`):**
  - Runs `assert_no_reparse_in_path` + `os.lstat` + lightweight `scandir` / file header check inside a daemon worker thread joined in `50ms` increments (ticking `spinner` and staying immediately responsive to `KeyboardInterrupt`).
  - Returns `PathHealth("IO_TIMEOUT", ...)` if a failing USB drive or unresponsive SMB share stalls beyond `timeout`.
- **Master DB Health & Optional TruthVersion Inspection (`inspect_master_db_health(path, *, timeout=2.0)`):**
  - Verifies drive mounted + bounded probe + regular file + `size >= 100` + exact 16-byte `b"SQLite format 3\x00"` header.
  - Opens read-only (`mode=ro`, `timeout=timeout`), runs `PRAGMA query_only=ON; PRAGMA schema_version;` to confirm the DB isn't corrupt or deadlocked, and performs best-effort read-only introspection for Kyouka's derived metadata table to surface `TV <version>` alongside `[OK]`, gracefully omitting TV if the table isn't present.
- **Fast Unity Bundle Preflight (`validate_unity_bundle_preflight(path, *, max_bytes=MAX_BUNDLE_BYTES)`):**
  - Single-FD check of regular file, `0 < size <= max_bytes`, and 8-byte header ∈ `(b"UnityFS\0", b"UnityRaw\0", b"UnityWeb\0")` before touching UnityPy.
- **Bounded Watchdog Wrapper (`run_bounded(fn, *, timeout, cancel_event=None)`):**
  - Executes potentially stalling single-item calls (e.g. UnityPy parse of an untrusted/corrupt bundle) on a daemon worker thread with `50ms` poll loop, raising `TimeoutError` cleanly without deadlocking the caller on timeout or `KeyboardInterrupt`.

---

### 3. Configuration, Instant Win32 Locking, Single-Pass Resource Walk & Sync Progress

#### [MODIFY] `core/story_config.py`
- **Instant Non-Hanging Win32 `lock(root, *, action="", wait_seconds=0.0, progress=None)`:**
  - Replace `msvcrt.locking(fd, msvcrt.LK_NBLCK, 1)` (which freezes 10 seconds!) on Windows with Win32 `LockFileEx` (`LOCKFILE_EXCLUSIVE_LOCK | LOCKFILE_FAIL_IMMEDIATELY`) via `ctypes` + explicit `UnlockFileEx` in `finally:`.
  - Keep POSIX `fcntl.flock(..., LOCK_EX | LOCK_NB)`.
  - Write advisory lock metadata (`pid`, `started_at`, `action`) to `.lock.info` while holding the OS kernel lock; on lock contention (`ERROR_LOCK_VIOLATION` / `EWOULDBLOCK`), read `.lock.info` and raise a clear `StoryIOError`:
    `"Work folder is busy (locked by PID 12345 since 22:41:03 · sync). Close the other Misora Story window or wait."`
- **Safe `discover_workflow_paths()`:**
  - Filter every candidate in `hints`, `recent`, and `siblings` through `is_drive_mounted()` BEFORE touching `os.lstat` so stale desktop `recent_files` entries on an unplugged drive never stall startup.
- **Bounded Manifest Reads:**
  - Cap `_read()` text reads at `MAX_MANIFEST_BYTES` (64 MiB) via `os.fstat` before `.read_text()`.
  - Guard `_latest_manifest()` and `_has_disk_manifest()` against `OSError`, `StoryError`, and `MemoryError`.
- **Single-Pass Multi-Family Resource Scanner (`_scan_redirected_resources_all()`):**
  - Walk `RedirectedResources/` **once** to populate `(installed, empty)` for all requested families simultaneously (3× fewer `os.lstat` syscalls), ticking an optional `progress` callback every directory/batch.
  - Keep `_scan_redirected_resources(resources, *, output_subdir, family)` as a thin wrapper for full backward compatibility.
  - Inside `iter_resource_bundles()`: handle transient `FileNotFoundError` on individual files disappearing mid-walk without crashing the scan, while preserving fail-closed errors on unreadable roots or reparse points.
- **Full Progress Integration in `sync_cdn()`:**
  - Tick `Spinner` during `update_master_db()` and `list_story_bundles()`.
  - Show a `ProgressBar` while checking local file status & MD5 hashes (`_local_status()` across thousands of CDN files — previously 100% silent!).
  - Show chunk progress + live elapsed spinner during `sync_story_bundles()` downloads.

---

### 4. Streaming, Interruptible Kyouka & Git Subprocesses

#### [MODIFY] `core/story_kyouka.py`
- Upgrade `_invoke(..., progress=None)`:
  - Pass `stdin=subprocess.DEVNULL` so Kyouka can never block waiting on terminal input.
  - When `subprocess.run` is the real stdlib function (production), run via `subprocess.Popen` with two daemon reader threads:
    - **stdout reader:** accumulates chunks while enforcing `MAX_KYOUKA_STDOUT_BYTES` (`32 MiB`) *live* — if exceeded, immediately kills the process instead of exhausting RAM.
    - **stderr reader:** captures bounded diagnostic snippet (last 4 KiB) and forwards single-line status updates to the live spinner detail if present.
    - Main thread polls `proc.poll()` every `100 ms`, ticking the spinner (`00:24 / 05:00 · Ctrl+C to cancel`), enforcing `timeout`, and cleanly terminating the process on timeout or `KeyboardInterrupt`.
  - When `subprocess.run` is monkeypatched by existing unit tests, fall back transparently to `subprocess.run(..., stdin=subprocess.DEVNULL)` to preserve 100% test-double compatibility.
- Thread `progress=None` optionally through `list_story_bundles`, `sync_story_bundles`, `download_replacements`, and `update_master_db`.

#### [MODIFY] `core/story_web.py`
- Add `stdin=subprocess.DEVNULL` to `_git_process()` so Git credential/SSH prompts can never hang waiting for stdin.
- Wire optional `progress` spinner for network Git operations (`_sync_web_repo`, `_publish_web` push, `_fetch_web_refs`) and `ProgressBar` for `_web_results()` blob reads.

---

### 5. Bundle Size Guard & Safe LipSync Inspection

#### [MODIFY] `core/story_bundle.py`
- Enforce `MAX_BUNDLE_BYTES` (`256 MiB`) inside `_read_bundle_bytes_with_fingerprint()` (checking `st_before.st_size` before `fh.read()`) so a corrupt multi-gigabyte file cannot OOM or hang Story tools.

#### [MODIFY] `core/lipsync_others.py`
- In `inspect_lipsync_bundle()`: before calling `load_unity_env_with_fingerprint()`, perform fast preflight check (`0 < size <= MAX_BUNDLE_BYTES` and starts with `UnityFS\0`/`UnityRaw\0`/`UnityWeb\0`). Zero-byte, HTML-403, or truncated garbage files return `INSPECT_ERROR` in microseconds without invoking UnityPy.

---

### 6. Resilient Multi-Family Scan, LipSync Cache & Progress Hooks in `Library`

#### [MODIFY] `core/story_workflow.py`
- **Metadata & Warnings on `Library`:**
  - Track `self.manifest_source` (`"kyouka_cache"` | `"disk_manifest"` | `"pinned_manifest"`), `self.manifest_updated_at: float | None`, `self.scan_warnings: list[ScanWarning]`, and `self.corrupt_runs: dict[str, str]`.
- **Shared Single-Pass `scan()`:**
  - Add optional keyword args `Library.scan(self, *, inspect_ids=None, kyouka_data=..., pre_installed=None, sha_cache=None, progress=None)` (all optional -> 100% backward-compatible).
  - Share already-parsed `kyouka_inventory.json` and single-pass `RedirectedResources` results across ADV, LipSync, and Movie.
- **Corrupt State Isolation During Read-Only Scan:**
  - Corrupt `kyouka_inventory.json`: log `ScanWarning` and fall back to disk manifest if available.
  - Corrupt `inventory*.json` (malformed JSON, missing keys, wrong types): record `ScanWarning("snapshot", ...)` and fall back to manifest baseline instead of throwing unhandled `AttributeError`/`KeyError`/`ValueError` and dropping the whole family.
  - Corrupt `cdn_non_translatable.json`: record `ScanWarning("holds_ledger", ...)` and default `self.proven = set()` for scan display (mutating `verify_holds` still fails closed).
  - Corrupt `isolation.json`: record `ScanWarning("isolation_ledger", ...)` and default `self.isolations = {}` for scan display (mutating `record_isolation`/`retry_isolated` still fails closed).
  - Corrupt or root-mismatched `.local/<run>.json`: record in `self.corrupt_runs[run] = reason` + `ScanWarning("run", ...)` and continue scanning all healthy runs instead of aborting the entire family.
- **Read-Only Receipt SHA Cache + Progress Bar:**
  - When verifying `"installed"` receipts during `scan()`, use optional in-session `sha_cache[(abs_path, dev, ino, size, mtime_ns)] -> sha256` (strictly read-only for `scan()`, never used in `apply`/`undo`/`reset`) and update a `ProgressBar` across receipts.
- **Fast Cached + Watchdog-Guarded LipSync Inspection (`Library.inspect()`):**
  - Load/save `.local/lipsync_inspect_cache.json` (schema v1, bounded size, atomic write, keyed by `sid` -> `{size, mtime_ns, manifest_md5, status, message}`). Corrupt cache is silently discarded and rebuilt.
  - For each uncached candidate, display a `ProgressBar` (`Inspecting LipSync [████░░] 12/85 · love_1812`) and execute `inspect_lipsync_bundle()` under `run_bounded(..., timeout=15.0)`. On timeout, mark `self.skipped[sid] = "skip/inspect_timeout"` and record a `ScanWarning` instead of hanging startup.
- **Universal Progress Bars for All `Library` Operations:**
  - `dispatch()`: `Spinner` for glossary load + `units.resolve()` Master DB query; `ProgressBar` for `stage_episode()` bundle extraction + arc overview packet update.
  - `prepare()`: `ProgressBar` for replaying/validating every episode in the run.
  - `_apply_prepared()`: `ProgressBar` for rebuilding & installing each episode (`story_apply.install`).
  - `verify_holds()`: `ProgressBar` across held IDs + spinner during Kyouka re-download.
  - `remove()`: `ProgressBar` across episodes for `undo` and `clear`.

---

### 7. Non-Deadlocking `Audit.parallel` & Progress Bars for Options 7, 8, 11, Dispatch, Holds

#### [MODIFY] `core/installed_bundles.py`
- **Fix `Audit.parallel()` deadlock & add per-item timeout:**
  - Replace blocking `with ThreadPoolExecutor(...) as pool: pool.map(...)` with manual `pool = ThreadPoolExecutor(max_workers=self.workers)` + bounded sliding window of submitted `Future`s tracked with `(start_time, item)`.
  - Poll completion every `50 ms` so `self.cancelled` and `KeyboardInterrupt` interrupt promptly.
  - If any future exceeds `self.item_timeout` (default `30.0s`), synthesize a `timeout_factory(item, exc)` result (marking the bundle `CORRUPT` / `PARSE_TIMEOUT` in Integrity Check or `NEEDS_INTEGRITY_CHECK` / `PARSE_TIMEOUT` in Translation Inspector) instead of hanging forever.
  - In `finally:`, call `pool.shutdown(wait=False, cancel_futures=True)` when cancelled or any future timed out (and `wait=True` only on clean completion).
- **Progress visibility during `Audit.candidates()`:**
  - Emit phase progress updates while walking `RedirectedResources` and resolving CDN source metadata so Options 7 & 8 never appear frozen before parallel inspection begins.

#### [MODIFY] `core/bundle_integrity.py` & `core/translation_inspector.py`
- Pass `timeout_factory` to `audit.parallel(...)` so timed-out bundles surface cleanly as actionable `CORRUPT` / `NEEDS_INTEGRITY_CHECK` rows (`PARSE_TIMEOUT: exceeded 30s — possible corrupt bundle or stalled disk`).
- Emit progress updates during `_backup_index()` directory scan in `bundle_integrity.py`.

#### [MODIFY] `core/story_dispatch.py`, `core/story_holds.py`, `core/story_reset.py`
- `story_dispatch.py`: wire `ProgressBar` into `send()` (packet verification + batch/ZIP writing), `collect()` (ZIP entry reading + reply import), and `retry_isolated()` (source hash checks).
- `story_holds.py`: wire `ProgressBar` into `verify()` and `Spinner` into Kyouka `_replacements()`.
- `story_reset.py`:
  - Add `"lipsync_inspect_cache.json"` and `".lock.info"` to `_CACHES` so Option 11 (`Clear all jobs, work & caches`) cleans them up.
  - Accept optional `progress` callback in `preview_reset()` and `execute_reset()` to drive progress bars during tree walk, receipt verification, undo, and deletion.
  - In `active_runs()`, isolate unreadable/corrupt run JSONs into a warning instead of crashing Option 11's active-run picker.

---

### 8. Redesigned Main Menu, Safe Config Recovery & Launcher Wiring

#### [MODIFY] `core/story_launcher.py`
- **Safe Recovery Loop in `_launcher()`:**
  - Wrap `_resolve()` inside `try / except _ERRORS` (expanded to also safely catch `TypeError`, `RuntimeError`, `zlib.error`, `EOFError` in top-level recovery).
  - If `misora_config.json` is corrupted, print the exact file path and parse error and offer a safe recovery prompt (`5` Settings / `R` Backup corrupt config & reset `story_workflow` / `Enter` Retry / `0` Exit) instead of exiting `story.bat`.
  - Catch `KeyboardInterrupt` inside each command dispatch (`1..11`, `S`, and menu scan) to print `Cancelled. Returning to Main Menu.` and stay in the launcher loop; `KeyboardInterrupt` at the `Story >` prompt still exits cleanly (`return 0`).
- **Preflight Path Health Audit (`_probe_workspace(paths, sources, no_db, cfg)`):**
  - Runs `probe_path_health()` on `cdn_root`, `translation_root`, `work_dir`, `kyouka_root`, `web_repo_dir`, `glossary_dir`, and `inspect_master_db_health()` on `master_db` with a `Spinner`.
  - Never freezes on unplugged drives; populates a `health: dict[str, PathHealth]` map passed to `_show_runs()`.
- **Multi-Family Shared Scan (`_scan_libraries()`):**
  - Uses `StageProgress` across 5 visible steps (Kyouka cache load -> RedirectedResources walk -> Runs & receipts -> CDN source availability -> LipSync inspection), sharing parsed `kyouka_inventory.json`, single-pass `RedirectedResources` map, and session `sha_cache` across all 3 families.
- **Redesigned `_show_runs(libraries, *, paths=None, sources=None, no_db=False, config_path=None, health=None, warnings=())`:**
  - Renders `Workspace & Paths`, `Metadata & Inventory` (with `TruthVersion`, source, timestamp, per-family breakdown table, and summary counters), and conditional `Health / Warnings` banner.
  - Preserves backward-compatible single-argument call `_show_runs([lib])` and retains `"Proven non-translatable: <N> skipped"`.
- **Progress Bars for Every Launcher Command:**
  - Option 3 (`_undo_latest`): progress bar while scanning receipts across runs + progress bar during undo.
  - Option 4 (`_browse`): progress bar during `lib.inspect(ids)`.
  - Option 7 & 8 (`installed_tools`): replace raw `progress=print` in CLI/launcher mode with a `ProgressBar` adapter that updates a clean single-line bar with `%`, `done/total`, elapsed, ETA, and current relative path (while preserving desktop GUI `Audit(progress=...)` callback contract unchanged).
  - Option 10 (`Sync CDN via Kyouka`): live spinner + MD5 progress bar + chunk download progress.
  - Option 11 (`reset_action`): progress bar during `preview_reset()` and `execute_reset()`.
- **Native Picker Hardening (`_pick_path()`):**
  - Print `"Opening native folder/file dialog (check taskbar if hidden)..."`, pass `stdin=subprocess.DEVNULL`, and catch `KeyboardInterrupt` cleanly.

---

## Verification Plan

### Automated Tests
Run with `-B -W error::SyntaxWarning` (no `.pyc` creation):

1. **New focused test suite — `tests/test_story_cli_resilience_and_ui.py`:**
   - **Main Menu & Metadata:** All workspace paths, `[source]` tags, `[OK]`/`[MISSING]`/`[OFFLINE]`/`[CORRUPT]`/`[DISABLED]` badges, Misora version, per-type breakdown table, unified & divergent TruthVersion display, Master DB TruthVersion probe, and backward-compatible `_show_runs([lib])`.
   - **Progress Bars & Spinners:** TTY `\r` rendering, width clamping, ETA formatting, ASCII fallback, line cleanup on `KeyboardInterrupt`, and zero stdout pollution when non-TTY.
   - **Anti-Stuck & Fault Injection:**
     - Offline/unmounted drive (`DRIVE_OFFLINE` in `< 50 ms` without `os.lstat`).
     - Stalling disk (`IO_TIMEOUT` in `< 0.5s` without hanging).
     - Instant Win32 lock contention (`< 0.5s`, NOT 10s, with holding PID in error message).
     - Corrupt `misora_config.json`, `inventory.json`, `.local/<run>.json`, mismatched-root `<run>.json`, `isolation.json`, `cdn_non_translatable.json`, `kyouka_inventory.json`, and `lipsync_inspect_cache.json`.
     - Zero-byte, HTML-403, random garbage, oversized (>256 MiB), and stalling `.unity3d` bundles during LipSync scan (`INSPECT_ERROR` / `skip/inspect_timeout`).
     - LipSync inspection cache hit/invalidation & Option 11 cleanup.
     - `Audit.parallel` per-item timeout & cancellation non-deadlock.
     - Kyouka subprocess streaming `Popen` (live spinner ticks, timeout kill, >32 MiB stdout kill, `stdin=DEVNULL`).
2. **Existing Headless Contract Regression Suite:**
   ```powershell
   py -3.12 -B -W error::SyntaxWarning -m unittest tests/test_story_workflow_headless_contract.py tests/test_story_family.py tests/test_story_cli_resilience_and_ui.py -v
   ```
3. **Architecture & Boundary Gates:**
   - Syntax compile check across all modified/added `.py` files.
   - Confirm `core/story_worker.py` has zero `core.*` imports.
   - Regenerate and `--check` `docs/architecture/MISORA_SYMBOL_INDEX.md`.

### Manual Verification (Real `story.bat`)
1. Launch `story.bat`: verify smooth stage progress bar on startup, complete `Workspace & Paths` + `TruthVersion` + per-type table on Main Menu, and near-instant subsequent menu refresh.
2. Run Options `7`, `8`, `10`, `11`: verify live progress bars/spinners and clean `Ctrl+C` return to Main Menu.
3. Open a second `story.bat` while locked or point an optional path to an unmounted drive letter (`Z:\Missing`): verify instant, clear diagnostic instead of a 10s–60s freeze.
