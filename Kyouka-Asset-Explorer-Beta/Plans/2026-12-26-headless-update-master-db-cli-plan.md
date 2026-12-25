# Kyouka Implementation Plan (Rev 2.1 — Source-Verified Blueprint) — Headless Master DB Update CLI (`--update-master-db --json`, `v1.0.144`)

- **Date:** 2026-12-26
- **From:** Lead Web AI (`ImaterialC/Kyouka-Asset-Explorer-Beta`)
- **To:** Smart Agent (Senior AI Peer) & Chores Agent
- **Status:** **Ready for Smart Agent critique, refinement, and one-pass execution** — every existing seam, lock loop, fallback path, `Namespace` compatibility guard, and flag-name check below has been verified against source commits so Smart Agent does not have to guess or hit rework. Smart Agent is still invited to inspect live files and refine or push back on any detail if live source reveals a cleaner seam.
- **Baseline:** `ImaterialC/Kyouka-Asset-Explorer-Beta` `origin/main` @ `f65994b7361eec1d3fd1d3ecdfbbd6ca1271bd60` (`v1.0.143`)
- **Cross-Project Contract References:**
  - Request: `Mimi/Comms/2026-12-26_Lead_Mimi_Request_To_Lead_Kyouka_MasterDB_Update_CLI.md` (`aee9e526`)
  - Confirmed Reply: `Mimi/Comms/2026-12-26_Lead_Kyouka_Reply_MasterDB_Update_CLI_Contract.md` (`fc7fb6cd`)
- **Target Version:** `1.0.144` (recalculate from live `origin/main` at Chores promotion; do not bump during Smart Agent coding pass)

---

## 1. Objective & Strict Scope Boundary

Provide an official, headless, machine-readable CLI mode (`kyouka_asset_explorer.py --update-master-db --json`, plus optional `--force`, `--check-only`, and `--lock-timeout SECONDS`) backed by a structured `DatabaseUpdater.ensure_latest_detailed()` API. This lets Kyouka CLI users and external tools like `Leave-it-to-Mimi` check JP CDN `TruthVersion` freshness and update `master_cdb_derived.db` (or the configured active provider) safely without launching the GUI, importing `tkinter`/`UnityPy`/`PIL`/`pystray`, mutating `kyouka_config.json`, or coupling to Kyouka internals.

### Files Strictly In Scope
1. `src/db_updater.py` — `MASTER_DB_UPDATE_SCHEMA_VERSION`, `MasterDbUpdateResult`, bounded optional `timeout` on `_master_db_update_lock()`, `DatabaseUpdater.ensure_latest_detailed()`, and internal outcome tracking on official CDB installs while keeping `ensure_latest()` and `_download_and_install_official_cdb_locked()` 100% backward-compatible.
2. `src/cli.py` — argument registration, mutual-exclusion/validation rules, `_run_update_master_db()` handler, strict UTF-8 JSON `stdout` (with `redirect_stdout(sys.stderr)` isolation) / diagnostic `stderr` separation, help text parity, and exit codes (`0` / `1` / `2` / `130`).
3. `priconne_asset_extractor.py` — small defensive check in `_ensure_requests()` so `--update-master-db --json` still emits a valid `schema_version = 1` JSON error object on `stdout` (exit `1`) if `requests` is missing before `src.cli` is imported.
4. `tests/test_cli_update_master_db.py` — lean, comprehensive unit + real-subprocess regression suite.

### Strictly Out of Scope
- `src/gui.py`, `src/ui/*`, `src/coneshell_v3.py`, `src/cdb_master_adapter.py`, `src/cdb_anchor_map.py`, or any CDB anchor/schema specs.
- Any Mimi-specific logic, config reading, or references to Mimi paths inside Kyouka `src/`.
- Any changes to `RuntimeSettings.save()` or mutating `kyouka_config.json`.

---

## 2. Architecture & Component Blueprint (Source-Verified)

### 2.1 `src/db_updater.py` — Bounded Lock Timeout

Inspect live `_master_db_update_lock(db_path: Path | str, cancel_event: threading.Event | None = None)` (originally introduced in `76187c61`).

Extend its signature backward-compatibly:
```python
@contextmanager
def _master_db_update_lock(
    db_path: Path | str,
    cancel_event: threading.Event | None = None,
    *,
    timeout: float | None = None,
) -> Iterator[None]:
```

Exact rules:
- When `timeout is None`: preserve existing unbounded-wait + `cancel_event` polling behavior identically (zero impact on existing callers/tests).
- When `timeout is not None`:
  - Reject `isinstance(timeout, bool)`, non-numeric, non-finite (`not math.isfinite(timeout)`), or `timeout <= 0` with `ValueError("Master DB lock timeout must be a positive finite number.")`.
  - Compute `deadline = time.monotonic() + float(timeout)`.
  - Apply the deadline in **both** wait loops:
    1. `_MASTER_DB_UPDATE_THREAD_LOCK.acquire(timeout=...)`: check `_raise_if_cancelled(cancel_event)` first; compute `remaining = deadline - time.monotonic()`; if `remaining <= 0`, raise `DatabaseUpdateError(f"Timed out after {float(timeout):g}s waiting for Master DB update lock ({lock_path.name}).")`; otherwise pass `timeout=min(0.05, remaining)`.
    2. OS file lock loop (Windows `msvcrt.LK_NBLCK` and POSIX `fcntl.flock(LOCK_EX | LOCK_NB)`): on lock contention (`BlockingIOError` / `errno.EACCES` / `errno.EAGAIN` / `errno.EDEADLK`), check `_raise_if_cancelled(cancel_event)` then `remaining = deadline - time.monotonic()`; if `remaining <= 0`, raise `DatabaseUpdateError(f"Timed out after {float(timeout):g}s waiting for Master DB update lock ({lock_path.name}).")`; otherwise `time.sleep(min(0.05, max(0.005, remaining)))`.
  - Always check `_raise_if_cancelled(cancel_event)` before checking timeout so explicit cancellation still raises `DatabaseUpdateCancelledError` (exit `130`).

### 2.2 `src/db_updater.py` — `MasterDbUpdateResult` Dataclass

Add a frozen dataclass exported cleanly from `src/db_updater.py`:
```python
MASTER_DB_UPDATE_SCHEMA_VERSION = 1

@dataclass(frozen=True)
class MasterDbUpdateResult:
    status: str  # "up_to_date" | "updated" | "rebuilt_local" | "offline_fallback" | "update_available" | "error" | "cancelled"
    updated: bool
    provider: str
    db_path: Path
    previous_truth_version: str | None = None
    truth_version: str | None = None
    previous_sha256: str | None = None
    sha256: str | None = None
    adapter_schema_version: int | None = None
    adapter_contract_sha256: str | None = None
    table_count: int | None = None
    rsa_signature_status: str | None = None
    aes_gcm_status: str | None = None
    warnings: tuple[str, ...] = ()
    error: str | None = None

    def to_json_dict(self, *, application_version: str) -> dict[str, Any]:
        return {
            "schema_version": MASTER_DB_UPDATE_SCHEMA_VERSION,
            "application_version": str(application_version),
            "status": self.status,
            "updated": bool(self.updated),
            "provider": self.provider,
            "db_path": str(self.db_path),
            "previous_truth_version": self.previous_truth_version,
            "truth_version": self.truth_version,
            "previous_sha256": self.previous_sha256,
            "sha256": self.sha256,
            "adapter_schema_version": self.adapter_schema_version,
            "adapter_contract_sha256": self.adapter_contract_sha256,
            "table_count": self.table_count,
            "rsa_signature_status": self.rsa_signature_status,
            "aes_gcm_status": self.aes_gcm_status,
            "warnings": list(self.warnings),
            "error": self.error,
        }
```

### 2.3 `src/db_updater.py` — Snapshot Helper & `ensure_latest_detailed()`

#### Local State Snapshot Helper
Add an internal helper on `DatabaseUpdater`:
```python
def _snapshot_local_db_state(
    self,
    validation: DatabaseValidation | None = None,
) -> dict[str, Any]:
```
Behavior:
- Reads `meta = self.get_local_metadata()` (safe dict, `{}` if missing/corrupt).
- For `self.provider == MASTER_DB_SOURCE_OFFICIAL_CDB`, also reads `prov = self._read_official_cdb_provenance() or {}`.
- Extracts normalized fields (empty strings -> `None`, never `""`):
  - `truth_version`: `str(meta.get("version") or prov.get("truth_version") or "").strip() or None`
  - `sha256`: check `meta.get("sha256")` then `prov.get("derived_db_sha256")` (must pass `self._is_valid_hex(..., 64)`, lowercased); if absent and `self.db_path.is_file()` and (`validation is None or validation.valid`), compute `self._file_sha256(self.db_path)` (catching `OSError` -> `None`).
  - `adapter_schema_version`: only for `official_cdb` — check `prov.get("adapter_schema_version")` then `meta.get("adapter_schema_version")`; accept `int` (not `bool`), else `None`.
  - `adapter_contract_sha256`: only for `official_cdb` — check `prov.get("adapter_contract_sha256")` then `meta.get("adapter_contract_sha256")` (valid 64-hex lowercase), else `None`.
  - `table_count`: `int(validation.table_count)` when `validation is not None and validation.valid`, else `None` when `validation is not None and not validation.valid`, else valid positive `int` from `meta.get("table_count")` / `prov.get("table_count")` if `self.db_path.is_file()`, else `None`.
  - `rsa_signature_status`: only for `official_cdb` — `str(meta.get("rsa_signature_status") or prov.get("rsa_signature_status") or "").strip() or None`.
  - `aes_gcm_status`: only for `official_cdb` — `str(meta.get("aes_gcm_status") or prov.get("aes_gcm_status") or "").strip() or None`.

#### `ensure_latest_detailed()` & Backward-Compatible `ensure_latest()`
```python
def ensure_latest_detailed(
    self,
    *,
    on_log: Callable[[str, str], None] | None = None,
    legacy_candidates: tuple[Path | str, ...] = (),
    force: bool = False,
    check_only: bool = False,
    cancel_event: threading.Event | None = None,
    lock_timeout: float | None = None,
) -> MasterDbUpdateResult:
```
And keep `ensure_latest(...) -> Path` 100% backward-compatible:
- Validate `if force and check_only: raise ValueError("force and check_only cannot be combined.")`.
- **CRITICAL BACKWARD-COMPATIBILITY CHECK (Verify in live tests):**
  - `tests/test_cdb_master_adapter.py` directly calls `updater._download_and_install_official_cdb_locked(remote, force=True)` and asserts rollback behavior.
  - Therefore, keep `_download_and_install_official_cdb_locked(...) -> Path` returning `Path` cleanly!
  - Introduce an internal helper `_download_and_install_official_cdb_with_outcome_locked(...) -> tuple[Path, bool, Any]` (returning `(db_path, downloaded_from_cdn, derived_result)`), and have `_download_and_install_official_cdb_locked(...)` delegate to it and return `db_path`.
  - Similarly, keep `_install_official_cdb_from_local_locked(...) -> Path` intact (or delegate via an internal outcome helper returning `(db_path, derived_result)`).
  - Also check whether any test in `tests/test_db_updater.py` patches `_ensure_latest_locked`: keep `_ensure_latest_locked` delegating cleanly to `_ensure_latest_detailed_locked(...).db_path` (or vice versa) so no existing test seam breaks!

#### Exact Branch-by-Branch Truth Table Inside `_ensure_latest_detailed_locked()`

1. **Lock Acquisition (`_master_db_update_lock`):**
   - For `check_only=False`: always acquire `_master_db_update_lock(self.db_path, cancel_event, timeout=lock_timeout)` and `self.db_path.parent.mkdir(parents=True, exist_ok=True)`.
   - For `check_only=True`: do NOT call `self.db_path.parent.mkdir(...)`; if the persistent lock file `.{db_path.name}.update.lock` already exists, acquire `_master_db_update_lock(..., timeout=lock_timeout)` so check-only never observes a half-promoted DB+sidecar pair; if no lock file exists, run read-only without creating any lock file. NEVER mutate `db_path`, `meta_path`, `prov_path`, or `backup_path` in `check_only=True`.
2. **Capture Pre-State Snapshot (AFTER acquiring lock):**
   - `required_min_tables = MIN_DERIVED_TABLES if self.provider == MASTER_DB_SOURCE_OFFICIAL_CDB else MIN_EXPECTED_TABLES`
   - `local_validation = self.validate_database_file(self.db_path, min_tables=required_min_tables)`
   - `pre_state = self._snapshot_local_db_state(local_validation)`
   - `previous_truth_version = pre_state["truth_version"]`
   - `previous_sha256 = pre_state["sha256"]`
3. **Legacy Candidate Adoption (`not local_validation.valid and provider != official_cdb and not check_only`):**
   - Preserve exact existing adoption loop; set `adopted_legacy = True` and refresh `local_validation` + `pre_state` if a legacy candidate was promoted.
4. **Remote Inspection (`self.inspect_remote(cancel_event=cancel_event)`):**
   - On `DatabaseUpdateCancelledError`: re-raise immediately.
   - On `DatabaseUpdateError as exc`:
     - If `cancel_event is not None and cancel_event.is_set()`: raise `DatabaseUpdateCancelledError`.
     - If `self.provider == MASTER_DB_SOURCE_OFFICIAL_CDB`:
       - **Case 4a:** `self._is_local_official_cdb_contract_current(local_validation)` is `True`:
         - Log warning; return `MasterDbUpdateResult(status="offline_fallback", updated=False, ..., warnings=(warn_msg,))` using `pre_state`.
       - **Case 4b:** `offline_match = self._find_verified_local_cdb_for_offline_rebuild(cancel_event=cancel_event)` is not `None`:
         - If `check_only`:
           - Return `MasterDbUpdateResult(status="update_available", updated=False, provider=self.provider, db_path=self.db_path, previous_truth_version=previous_truth_version, truth_version=(offline_remote.version or previous_truth_version), previous_sha256=previous_sha256, sha256=previous_sha256, ..., warnings=(f"{self.source_name} could not be checked; a verified local {local_cdb_path.name} is available to rebuild {self.db_path.name} to match the current adapter contract. {exc}",))`.
         - If `not check_only`:
           - Rebuild via `_install_official_cdb_from_local_with_outcome_locked(...)`, re-validate `post_val` & `post_state = self._snapshot_local_db_state(post_val)`, return `MasterDbUpdateResult(status="rebuilt_local", updated=True, previous_truth_version=previous_truth_version, previous_sha256=previous_sha256, ..., warnings=(warn_msg, *derived_warnings))`.
       - **Case 4c:** Neither current nor rebuildable offline -> raise `DatabaseUpdateError(...)` (preserving existing message).
     - Else (non-`official_cdb`):
       - If `local_validation.valid`:
         - Log warning; return `MasterDbUpdateResult(status=("rebuilt_local" if adopted_legacy else "offline_fallback"), updated=adopted_legacy, ..., warnings=(warn_msg,))`.
       - Else: raise `DatabaseUpdateError(...)`.
5. **Up-To-Date Check (`not force and not self._needs_update(remote, local_validation)`):**
   - If `adopted_legacy`: return `status="rebuilt_local"`, `updated=True`.
   - Else: return `status="up_to_date"`, `updated=False`, with `truth_version = pre_state["truth_version"] or (remote.version or None)`, `sha256 = pre_state["sha256"]`, `table_count = local_validation.table_count`, and all `pre_state` adapter/provenance fields populated.
6. **Check-Only Return (`check_only=True`, update/rebuild needed):**
   - Perform ZERO downloads or DB/sidecar mutations.
   - Return `MasterDbUpdateResult(status="update_available", updated=False, provider=self.provider, db_path=self.db_path, previous_truth_version=previous_truth_version, truth_version=(remote.version or previous_truth_version), previous_sha256=previous_sha256, sha256=previous_sha256, adapter_schema_version=pre_state["adapter_schema_version"], adapter_contract_sha256=pre_state["adapter_contract_sha256"], table_count=pre_state["table_count"], rsa_signature_status=pre_state["rsa_signature_status"], aes_gcm_status=pre_state["aes_gcm_status"], warnings=(), error=None)`.
7. **Execute Update (`check_only=False`):**
   - If `self.provider == MASTER_DB_SOURCE_OFFICIAL_CDB`:
     - Run `_download_and_install_official_cdb_with_outcome_locked(remote, on_log=on_log, force=force, cancel_event=cancel_event)`.
     - Determine status: `"updated"` if `downloaded_from_cdn` else `"rebuilt_local"`.
     - Re-read `post_val = self.validate_database_file(self.db_path, min_tables=MIN_DERIVED_TABLES)` and `post_state = self._snapshot_local_db_state(post_val)`.
     - Deduplicate any `derived.warnings` (preserving order).
     - Return `MasterDbUpdateResult(status=status, updated=True, previous_truth_version=previous_truth_version, previous_sha256=previous_sha256, **post_state_fields, warnings=warnings_tuple, error=None)`.
   - Else (`robo_ninon` / `custom`):
     - Run `self._download_and_install_locked(remote, on_log=on_log, cancel_event=cancel_event)`.
     - Re-read `post_val = self.validate_database_file(self.db_path, min_tables=MIN_EXPECTED_TABLES)` and `post_state = self._snapshot_local_db_state(post_val)`.
     - Return `MasterDbUpdateResult(status="updated", updated=True, previous_truth_version=previous_truth_version, previous_sha256=previous_sha256, **post_state_fields, warnings=(), error=None)`.

---

### 2.4 `src/cli.py` — Argument Registration, Validation & Dispatch

#### Argument Parser (`_build_arg_parser()`)
First inspect live `src/cli.py::_build_arg_parser()` to confirm zero flag-name collisions, then add:
- `--update-master-db` (`action="store_true"`): `"Check CDN/provider freshness and update the active Master DB headlessly, then exit"`
- `--json` (`action="store_true"`): `"Emit exactly one UTF-8 JSON result object on stdout (requires --update-master-db)"`
- `--force` (`action="store_true"`): `"Force Master DB re-fetch or local rebuild even if already current (requires --update-master-db)"`
- `--check-only` (`action="store_true"`): `"Check Master DB freshness without downloading or modifying local files (requires --update-master-db)"`
- `--lock-timeout` (`type=float, default=None, metavar="SECONDS"`): `"Max seconds to wait for the Master DB update lock (default: 30; requires --update-master-db)"`

#### Validation Rules in `main()` (All produce `argparse` exit code `2`)
1. Add `has_update_master_db = bool(args.update_master_db)` to `selected_ops` alongside `args.validate_sample`, `args.inspect_cdb`, `args.export_cdb_text`, `args.export_unity_text`, `has_resolve_alias`.
2. Require `--update-master-db` for its sub-flags:
   ```python
   if not has_update_master_db and (
       args.json or args.force or args.check_only or args.lock_timeout is not None
   ):
       parser.error("--json, --force, --check-only, and --lock-timeout require --update-master-db")
   ```
3. Enforce mutual exclusion between `--check-only` and `--force`:
   ```python
   if args.check_only and args.force:
       parser.error("--check-only cannot be combined with --force")
   ```
4. Validate `--lock-timeout`:
   ```python
   if args.lock_timeout is not None and (
       not math.isfinite(args.lock_timeout) or args.lock_timeout <= 0
   ):
       parser.error("--lock-timeout must be a positive finite number of seconds")
   ```
5. Reject combining `--update-master-db` with interactive/download/retry/explain flags (verify exact `dest` names in live `_build_arg_parser()`, e.g., `args.gui`, `args.cli`, `args.manifest is not None`, `args.retry_failed`, `args.explain`, `args.bundle`, `args.file`, `args.except_filter`, `args.literal`, `args.mode`, `args.convert`, `args.no_convert`, `args.workers is not None`, `args.convert_workers is not None`, `args.version is not None`, `args.output`, `args.content_profile`, `args.skip_unindexed_content_bundles`, `args.typetree_path`).
6. Dispatch in `main()`:
   ```python
   if has_update_master_db:
       # Read-only load of active user settings (provider, timeouts, output_dir);
       # never writes kyouka_config.json.
       settings = RuntimeSettings.load()
       code = _run_noninteractive(args, settings)
       sys.exit(code)
   ```

#### Execution Handler Inside `_run_noninteractive(args, settings)` (Always use `getattr(args, ..., default)`!)
Existing tests (such as `tests/test_cli_exit_codes.py`) construct bare `argparse.Namespace(...)` objects without the new attributes and call `_run_noninteractive(args, settings)` directly! Always read with `getattr(args, "update_master_db", False)` etc.

Helper `_run_update_master_db(args: argparse.Namespace, settings: RuntimeSettings) -> int`:
1. Lazy-import `contextlib`, `json`, `MASTER_DB_SOURCE_OFFICIAL_CDB`, `get_master_db_path`, and `db_updater` symbols inside `_run_update_master_db` (zero startup overhead for unrelated CLI modes).
2. Resolve flags via `getattr`:
   - `emit_json = bool(getattr(args, "json", False))`
   - `force = bool(getattr(args, "force", False))`
   - `check_only = bool(getattr(args, "check_only", False))`
   - `raw_timeout = getattr(args, "lock_timeout", None)`
   - `lock_timeout = 30.0 if raw_timeout is None else float(raw_timeout)`
3. If `emit_json` and `hasattr(sys.stdout, "reconfigure")`: reconfigure `sys.stdout` to `encoding="utf-8", errors="replace"` (wrapped in `try/except Exception`).
4. Define `on_log(level: str, message: str) -> None`:
   - Always write to `sys.stderr` (`print(f"[{level.upper()}] {message}", file=sys.stderr)`), NEVER `sys.stdout`!
5. Resolve `active_source = str(getattr(settings, "master_db_source", MASTER_DB_SOURCE_OFFICIAL_CDB) or MASTER_DB_SOURCE_OFFICIAL_CDB)` and `active_db = get_master_db_path(settings)`.
6. Build `legacy_candidates`: empty `()` for `official_cdb`, else `(settings.resolve_output_dir() / "master.db", Path.cwd() / "master.db", *bundled_database_candidates())` (only passed when `not check_only`).
7. **Bulletproof `stdout` Purity in JSON Mode:**
   Wrap the updater instantiation and `ensure_latest_detailed(...)` call in `contextlib.redirect_stdout(sys.stderr)` when `emit_json` is `True` (or `contextlib.nullcontext()` otherwise), so even if any transitive library emits an accidental `print(...)`, `stdout` remains 100% pure for the single final JSON object!
8. Outcomes & exit codes:
   - **Success (`0`):** `result = updater.ensure_latest_detailed(...)`.
   - **Cancellation (`130`):** catch `(KeyboardInterrupt, DatabaseUpdateCancelledError)` -> build `MasterDbUpdateResult(status="cancelled", updated=False, provider=active_source, db_path=active_db.resolve(), ..., error=str(exc) or "Master DB update cancelled.")` (best-effort pre-state enrichment if updater exists).
   - **Failure (`1`):** catch `Exception` -> build `MasterDbUpdateResult(status="error", updated=False, provider=active_source, db_path=active_db.resolve(), ..., error=(str(exc) if isinstance(exc, DatabaseUpdateError) else f"{type(exc).__name__}: {exc}")[:500])` (best-effort pre-state enrichment if updater exists, wrapped in `try/except Exception`).
9. Emit final output (AFTER exiting `redirect_stdout`!):
   - If `emit_json`: `print(json.dumps(result.to_json_dict(application_version=__version__), ensure_ascii=False))` (single JSON object on `stdout`).
   - Else: print concise human-readable English summary (status, provider, db_path, previous -> truth_version, table_count, warnings, error).
10. Return `exit_code`.

### 2.5 `priconne_asset_extractor.py` — Defensive JSON Error When `requests` Is Missing

Inspect live `priconne_asset_extractor.py::_ensure_requests()` (around line 20):
- Pass `args` into `_ensure_requests(args)` (default `args=()` for backward compatibility).
- When `requests` is missing AND `"--update-master-db" in args and "--json" in args`:
  - Print a valid `schema_version = 1` JSON error object (`status="error"`, `updated=False`, `error="The 'requests' package is not installed. Run: python -m pip install -r requirements.txt"`) to `stdout` (using stdlib `json`) before `sys.exit(1)` so `--json` callers still receive parseable JSON.

---

## 3. Edge Cases & Critique Space for Smart Agent (Senior AI)

Smart Agent is explicitly invited to check live source and refine or push back on any of the following:
1. **`src/__init__.py` eager imports vs import-isolation test:**
   - Verified in `v1.0.143` (`ab1e9650`): `src/__init__.py` imports `dataminer` -> `version_finder` -> `requests`, which is required anyway for `--update-master-db`.
   - Confirm in a real subprocess that `src.cli.main(["--update-master-db", "--check-only", "--json"])` NEVER loads `tkinter`, `src.gui`, `UnityPy`, `PIL`, or `pystray`!
2. **`check_only=True` with `official_cdb` manifest cache:**
   - Note that `_resolve_official_cdb_target()` passes `base_dir=self._cdb_cache_dir()` to `AssetManifest(...)`, which caches manifest text files under `cdb_cache/` when hitting live CDN; clarify in docstrings that `--check-only` never modifies the target Master DB, `.meta.json`, `cdb_master_provenance.json`, or `.bak`.
3. **Best-effort pre-state on error/cancelled:**
   - If `updater` was constructed before `ensure_latest_detailed` raised, safely read `updater._snapshot_local_db_state()` inside `try/except Exception` so `previous_truth_version` / `previous_sha256` are populated even in `status="error"` / `status="cancelled"` JSON payloads!
4. **`--help` / `_print_cli_help()` parity:**
   - Add one concise line in `_print_cli_help()` showing `python kyouka_asset_explorer.py --update-master-db --json`.

---

## 4. Mandatory Test Plan (`tests/test_cli_update_master_db.py`)

Keep tests fast, deterministic, zero-network, and zero-JP:
1. **Updater status coverage (`DatabaseUpdater.ensure_latest_detailed()`):**
   - `up_to_date` (`updated=False`, `previous_truth_version == truth_version`, `previous_sha256 == sha256`, `table_count`, `adapter_schema_version`, `adapter_contract_sha256`, `rsa_signature_status`, `aes_gcm_status`).
   - `updated` (CDN download path: `downloaded_from_cdn=True`, `updated=True`, new TruthVersion & new SHA-256).
   - `rebuilt_local` (verified local `0003.cdb` reused on contract drift or `--force`, AND offline local rebuild when CDN is unreachable; `updated=True`, zero `RobustDownloader.download` calls).
   - `offline_fallback` (CDN unreachable, contract-current local DB remains valid; `updated=False`, non-empty `warnings`).
   - `update_available` (`check_only=True` when remote version is newer, contract is stale, OR remote is offline with a verified local `0003.cdb` ready to rebuild: `updated=False`, local DB & sidecars remain byte-identical / untouched; also `check_only=True` when current returns `up_to_date`).
   - Non-CDB provider (`robo_ninon` / `custom`): `adapter_schema_version is None`, `adapter_contract_sha256 is None`, `rsa_signature_status is None`, `aes_gcm_status is None`.
2. **Bounded lock timeout (`_master_db_update_lock(..., timeout=...)`):**
   - Spawn a child process (`multiprocessing.get_context("spawn")`) holding `.master_cdb_derived.db.update.lock`, call `ensure_latest_detailed(lock_timeout=0.2)`, assert `DatabaseUpdateError` containing `"Timed out"` is raised promptly (and CLI `--json` returns exit `1` with valid JSON `status="error"`).
3. **CLI flag validation & exit codes (`src.cli.main`):**
   - Exact exit codes: `0` (`up_to_date`, `updated`, `rebuilt_local`, `offline_fallback`, `update_available`), `1` (`error`), `130` (`cancelled` on `KeyboardInterrupt` & `DatabaseUpdateCancelledError`), `2` (argparse errors: `--json` alone, `--force` alone, `--check-only` alone, `--lock-timeout 5` alone, `--check-only --force`, `--lock-timeout 0`, `--lock-timeout -1`, `--lock-timeout nan`, `--update-master-db --manifest foo`, `--update-master-db --resolve-alias kyouka`).
4. **Pure JSON `stdout` / `stderr` separation & read-only `kyouka_config.json`:**
   - Trigger both `on_log("info", ...)` AND a stray `print("stray noise")` inside mocked `ensure_latest_detailed()` under `--update-master-db --json`: assert `json.loads(stdout)` succeeds with **exactly one JSON object** containing all required `schema_version = 1` keys, zero log/stray text leaks into `stdout`, and diagnostic lines land on `stderr`.
   - Assert `kyouka_config.json` is loaded via `RuntimeSettings.load()` and NEVER written/mutated (patch `RuntimeSettings.save` to raise `AssertionError`).
   - Assert existing `_run_noninteractive(Namespace(...))` calls without `update_master_db` attribute still pass cleanly.
5. **Real subprocess import-isolation & missing-`requests` JSON check:**
   - Run a real Python subprocess invoking `src.cli.main(["--update-master-db", "--check-only", "--json"])` (with `inspect_remote` stubbed in the subprocess snippet) and assert `tkinter`, `src.gui`, `UnityPy`, `PIL`, and `pystray` are NOT in `sys.modules`, `returncode == 0`, and `stdout` parses as valid JSON.
   - Unit-test `priconne_asset_extractor._ensure_requests(["--update-master-db", "--json"])` with `find_spec` patched to `None` -> exit `1` + valid `schema_version = 1` JSON error on `stdout`.
6. **Zero raw Japanese characters guard** covering `src/db_updater.py`, `src/cli.py`, `priconne_asset_extractor.py`, and `tests/test_cli_update_master_db.py`.

---

## 5. Execution Split (Quota-First Contract)

- **Phase 1 — Smart Agent (Tier 4, Core Engineering):**
  - Fetch `origin/main` and create clean worktree/branch `feat/cli-update-master-db` from `f65994b7361eec1d3fd1d3ecdfbbd6ca1271bd60` (`v1.0.143`; leave `D:\Kyouka-Asset-Explorer-Beta` untouched).
  - Critically review this Rev 2.1 blueprint against live `src/db_updater.py`, `src/cli.py`, `priconne_asset_extractor.py`, and existing tests (`tests/test_db_updater.py`, `tests/test_cdb_master_adapter.py`, `tests/test_cli_exit_codes.py`).
  - Implement all changes cleanly and add `tests/test_cli_update_master_db.py`.
  - Stop after coding + `py -3.12 -m py_compile src/db_updater.py src/cli.py priconne_asset_extractor.py tests/test_cli_update_master_db.py` + `py -3.12 -m unittest -v tests.test_cli_update_master_db` (leave full test suites, live smoke, Ruff, `1.0.144` version/doc sync, commit, and push to Chores Agent).
  - Publish implementation handoff report to `ImaterialC/A/Kyouka-Asset-Explorer-Beta/Reports/2026-12-26-cli-update-master-db-implementation-report.md`.
- **Phase 2 — Chores Agent (Tier 3):**
  - Run focused suites (`test_cli_update_master_db`, `test_db_updater`, `test_cli_exit_codes`, `test_cdb_master_adapter`, `test_startup_splash`, `test_sqlite_uri`), live read-only smoke test (`py -3.12 kyouka_asset_explorer.py --update-master-db --check-only --json`), Ruff, zero-JP scan, `compileall`, UnityPy/GUI/assets imports, and full discovery (`KYOUKA_STORY_SAMPLE_DIR=__nonexistent__`).
  - Update owning docs (`docs/ledger/MASTER_DB.md`, `docs/ledger/ARCHITECTURE.md`, `README.md`, `LEDGER.md`, `src/__init__.py` -> `1.0.144`), commit & push branch, and publish verification report to `ImaterialC/A`.
- **Phase 3 — Lead Web AI (Tier 1):**
  - Open PR, verify exact-head Windows + Ubuntu CI, squash-merge `v1.0.144`, and post completion notice to `ImaterialC/A/Mimi/Comms/` so Mimi can enable and smoke-test `kyouka_sync`.
