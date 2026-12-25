# Kyouka Implementation Plan — Headless Master DB Update CLI (`--update-master-db --json`, `v1.0.144`)

- **Date:** 2026-12-26
- **From:** Lead Web AI (`ImaterialC/Kyouka-Asset-Explorer-Beta`)
- **To:** Smart Agent (Senior AI Peer) & Chores Agent
- **Baseline:** `ImaterialC/Kyouka-Asset-Explorer-Beta` `origin/main` @ `f65994b7361eec1d3fd1d3ecdfbbd6ca1271bd60` (`v1.0.143`)
- **Cross-Project Contract References:**
  - Request: `Mimi/Comms/2026-12-26_Lead_Mimi_Request_To_Lead_Kyouka_MasterDB_Update_CLI.md` (`aee9e526`)
  - Confirmed Reply: `Mimi/Comms/2026-12-26_Lead_Kyouka_Reply_MasterDB_Update_CLI_Contract.md` (`fc7fb6cd`)
- **Target Version:** `1.0.144` (recalculate from live `origin/main` at Chores promotion; do not bump during Smart Agent coding pass)

---

## 1. Objective & Scope Boundary

Add a clean, headless, machine-readable CLI mode to Kyouka (`--update-master-db`, with optional `--json`, `--force`, `--check-only`, and `--lock-timeout`) so Kyouka users and downstream tools like `Leave-it-to-Mimi` can check CDN `TruthVersion` freshness and safely update `master_cdb_derived.db` (or the configured active Master DB provider) without opening the GUI, importing `tkinter`/`UnityPy`/`PIL`, or coupling to internal Kyouka Python modules.

**Strictly In Scope:**
1. **`src/db_updater.py`:**
   - Add a frozen dataclass `MasterDbUpdateResult` capturing structured update outcomes without breaking `DatabaseUpdater.ensure_latest() -> Path`.
   - Add `DatabaseUpdater.ensure_latest_detailed(..., force: bool = False, check_only: bool = False, lock_timeout: float | None = None) -> MasterDbUpdateResult` (with `ensure_latest(...)` delegating cleanly or sharing the exact locked implementation).
   - Add optional `timeout: float | None = None` support to `_master_db_update_lock(...)` (also resolving Segment 1 Audit F5 on bounded headless lock waits without breaking existing unbounded/cancel-polled callers when `timeout=None`).
   - Capture pre/post DB truth version, SHA-256, adapter schema/contract metadata, table count, RSA/AES-GCM provenance status, and bounded zero-JP warnings truthfully across all 5 non-error states (`up_to_date`, `updated`, `rebuilt_local`, `offline_fallback`, `update_available`).
2. **`src/cli.py`:**
   - Register `--update-master-db`, `--json`, `--force`, `--check-only`, and `--lock-timeout` in `_build_arg_parser()`.
   - Enforce mutual-exclusion & validation rules in `main()`:
     - `--update-master-db` is mutually exclusive with `--gui`, `--cli`, `--manifest`, `--retry-failed`, `--validate-sample`, `--inspect-cdb`, `--export-cdb-text`, `--export-unity-text`, `--resolve-alias`, `--explain`.
     - `--json`, `--force`, `--check-only`, `--lock-timeout` require `--update-master-db`.
     - `--check-only` cannot be combined with `--force`.
     - `--lock-timeout` must be positive (`> 0` and finite) when provided.
   - Dispatch `--update-master-db` with `RuntimeSettings.load()` (read-only — never writes `kyouka_config.json`), honoring active `master_db_source`, `master_db_custom_url`, `output_dir`, timeouts, and retries.
   - Enforce strict `stdout`/`stderr` separation when `--json` is passed:
     - Reconfigure `stdout` to UTF-8 if supported.
     - Route all `on_log` progress lines strictly to `stderr`.
     - Emit **exactly one UTF-8 JSON object** (`schema_version = 1`) on `stdout` for EVERY outcome (`0`, `1`, `130`), including unexpected exceptions and `KeyboardInterrupt`.
   - In non-`--json` mode, print a concise human-readable English summary and return the exact same exit codes (`0` / `1` / `130`).
3. **Tests (`tests/test_cli_update_master_db.py`):**
   - Cover all statuses (`up_to_date`, `updated`, `rebuilt_local`, `offline_fallback`, `update_available` via `--check-only`, `error`, `cancelled`), lock timeout, `--force`, flag validation errors (exit `2`), pure-JSON `stdout` (zero log leakage when `on_log` fires), `RuntimeSettings.load()` read-only non-mutation, zero-JP output check, and a real subprocess import-isolation test verifying `tkinter`, `src.gui`, `UnityPy`, and `PIL` are NOT in `sys.modules`.

**Strictly Out of Scope:**
- Any GUI (`src/gui.py`, `src/ui/*`) changes.
- Any CDB anchor/schema changes or `src/coneshell_v3.py` / `src/cdb_master_adapter.py` behavior changes.
- Any Mimi-specific logic, config reading, or references to Mimi paths inside Kyouka `src/`.

---

## 2. Exact Contract Details to Implement & Verify

### 2.1 JSON Payload (`schema_version = 1`)
```json
{
  "schema_version": 1,
  "application_version": "1.0.144",
  "status": "up_to_date",
  "updated": false,
  "provider": "official_cdb",
  "db_path": "D:\\Kyouka-Asset-Explorer-Beta\\master_cdb_derived.db",
  "previous_truth_version": "10071910",
  "truth_version": "10071910",
  "previous_sha256": "de49cfe1...",
  "sha256": "de49cfe1...",
  "adapter_schema_version": 3,
  "adapter_contract_sha256": "...",
  "table_count": 380,
  "rsa_signature_status": "skipped_by_config",
  "aes_gcm_status": "authenticated",
  "warnings": [],
  "error": null
}
```

### 2.2 Status & Exit Code Truth Table
- `up_to_date` (`updated=False`, exit `0`): Remote checked cleanly; `_needs_update()` is `False` (and `force=False`).
- `updated` (`updated=True`, exit `0`): Downloaded newer `0003.cdb` (or third-party/custom DB) from CDN/HTTP and atomically installed target DB.
- `rebuilt_local` (`updated=True`, exit `0`): Rebuilt `master_cdb_derived.db` locally from a verified local `masterdata_master_0003.cdb` without downloading from CDN (e.g., adapter contract bump on same TruthVersion, `--force` with verified local CDB, or offline local rebuild).
- `offline_fallback` (`updated=False`, exit `0`): Remote check raised `DatabaseUpdateError`, but existing local DB is valid (and contract-current for `official_cdb`). Record the remote error reason in `warnings`.
- `update_available` (`updated=False`, exit `0`): **Only when `--check-only` is set** and an update/rebuild is needed; keeps `previous_truth_version` as local version, `truth_version` as remote version when known (or local fallback), and performs zero file writes.
- `error` (`updated=False`, exit `1`): `DatabaseUpdateError`, lock timeout (`DatabaseUpdateError`), missing `cryptography`/`requests`, validation failure, or unexpected exception.
- `cancelled` (`updated=False`, exit `130`): `DatabaseUpdateCancelledError` or `KeyboardInterrupt`.

### 2.3 Subtle Edge Cases for Smart Agent to Double-Check
1. **Accurate `updated` vs `rebuilt_local` detection in `_download_and_install_official_cdb_locked()`:**
   - Currently `_download_and_install_official_cdb_locked` checks `self._find_verified_local_cdb(...)` first; if found, it skips CDN download and calls `_install_official_cdb_from_local_locked(...)`. If NOT found, it downloads via `RobustDownloader` and then calls `_install_official_cdb_from_local_locked(...)`.
   - Tracking `downloaded_from_cdn: bool` cleanly distinguishes `"updated"` (`downloaded_from_cdn=True`) vs `"rebuilt_local"` (`downloaded_from_cdn=False`, including offline rebuild). Both have `updated=True` and exit `0`.
2. **Legacy candidate adoption (`legacy_candidates`):**
   - For `official_cdb`, `ensure_latest()` does not adopt `master.db` into `master_cdb_derived.db`, whereas for `robo_ninon` / `custom` it may adopt a valid local/legacy candidate. Handle both cleanly in `ensure_latest_detailed()`.
3. **Never write `kyouka_config.json`:**
   - Verify `RuntimeSettings.load()` never mutates disk on read, and `--update-master-db` never calls `settings.save()`.
4. **Lock timeout behavior:**
   - Default `--lock-timeout 30` (`30.0`s) in CLI; inside `_master_db_update_lock(..., timeout: float | None = None)`, poll `LK_NBLCK` / `LOCK_NB` until `deadline` and raise `DatabaseUpdateError("Timed out waiting for Master DB update lock...")` (mapped to `status="error"`, exit `1`). Keep `timeout=None` as default on `DatabaseUpdater.ensure_latest()` so existing callers/tests are 100% unaffected.
5. **Subprocess startup import isolation:**
   - `src/__init__.py` imports `dataminer` -> `version_finder` -> `requests`, which is expected and required for `--update-master-db`. Verify `tkinter`, `src.gui`, `UnityPy`, `PIL`, and `pystray` are NEVER loaded during `python kyouka_asset_explorer.py --update-master-db --json`.
6. **Zero raw Japanese characters** in all modified/added source, test, and doc files.

---

## 3. Execution Split (Quota-First Contract)

- **Phase 1 — Smart Agent (Tier 4, Core Engineering):**
  - Fetch `origin/main` and create clean worktree/branch `feat/cli-update-master-db` from `f65994b7361eec1d3fd1d3ecdfbbd6ca1271bd60` (`v1.0.143`; leave `D:\Kyouka-Asset-Explorer-Beta` untouched).
  - Critically review this plan against live `src/db_updater.py`, `src/cli.py`, and `tests/test_db_updater.py` / `tests/test_cli_exit_codes.py`, refine any edge cases, implement `MasterDbUpdateResult` + `ensure_latest_detailed()` + `_master_db_update_lock(timeout=...)` + CLI flags, and add lean unit & subprocess tests.
  - Stop after coding and `py_compile` + targeted `tests.test_cli_update_master_db` sanity check (leave full suites, Ruff, `1.0.144` version/doc sync, commit, and push to Chores Agent).
  - Publish implementation handoff report to `ImaterialC/A/Kyouka-Asset-Explorer-Beta/Reports/2026-12-26-cli-update-master-db-implementation-report.md`.
- **Phase 2 — Chores Agent (Tier 3):**
  - Run focused suites (`test_cli_update_master_db`, `test_db_updater`, `test_cli_exit_codes`, `test_cdb_master_adapter`, `test_startup_splash`, `test_sqlite_uri`), live read-only smoke test (`py -3.12 kyouka_asset_explorer.py --update-master-db --check-only --json`), Ruff, zero-JP scan, `compileall`, and full discovery (`KYOUKA_STORY_SAMPLE_DIR=__nonexistent__`).
  - Update owning docs (`docs/ledger/MASTER_DB.md`, `docs/ledger/ARCHITECTURE.md`, `README.md`, `LEDGER.md`, `src/__init__.py` -> `1.0.144`), commit & push branch, and publish verification report to `ImaterialC/A`.
- **Phase 3 — Lead Web AI (Tier 1):**
  - Open PR, verify exact-head Windows + Ubuntu CI, squash-merge `v1.0.144`, and post completion notice to `ImaterialC/A/Mimi/Comms/` so Mimi can enable and smoke-test `kyouka_sync`.
