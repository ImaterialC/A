# Kyouka Implementation Report — Headless Master DB Update CLI (`--update-master-db --json`)

- **Date:** 2026-12-26
- **Branch / Worktree:** `feat/cli-update-master-db` @ `D:\Kyouka-Asset-Explorer-Beta-wt-cli-update-master-db` (branched from `origin/main` `f65994b7361eec1d3fd1d3ecdfbbd6ca1271bd60`, `v1.0.143`; primary checkout `D:\Kyouka-Asset-Explorer-Beta` left untouched)
- **Blueprint:** `Kyouka-Asset-Explorer-Beta/Plans/2026-12-26-headless-update-master-db-cli-plan.md` (Rev 2.1, `9924a749`)
- **Contract:** `Mimi/Comms/2026-12-26_Lead_Kyouka_Reply_MasterDB_Update_CLI_Contract.md` (`fc7fb6cd`)

---

## [HANDOFF: READY FOR TESTING & CHORES]

### Changes
- **`src/db_updater.py`**:
  - Added `MASTER_DB_UPDATE_SCHEMA_VERSION = 1`, frozen `MasterDbUpdateResult` dataclass with `to_json_dict(application_version=...)` emitting the locked 17-key `schema_version = 1` schema.
  - Added `_validate_lock_timeout()`, `_dedupe_warnings()`, and backward-compatible `timeout: float | None = None` support on `_master_db_update_lock()` covering both `_MASTER_DB_UPDATE_THREAD_LOCK` and OS file lock loops (Windows `msvcrt.LK_NBLCK` / POSIX `fcntl.flock`) while preserving cancellation precedence (`DatabaseUpdateCancelledError`).
  - Added `DatabaseUpdater._snapshot_local_db_state()`, `DatabaseUpdater.ensure_latest_detailed()`, and `_ensure_latest_detailed_locked()` covering all statuses (`up_to_date`, `updated`, `rebuilt_local`, `offline_fallback`, `update_available`) plus `check_only` read-only guarantees.
  - Added `_download_and_install_official_cdb_with_outcome_locked()` and `_install_official_cdb_from_local_with_outcome_locked()` while keeping `ensure_latest() -> Path`, `_ensure_latest_locked() -> Path`, `_download_and_install_official_cdb_locked() -> Path`, and `_install_official_cdb_from_local_locked() -> Path` 100% backward-compatible.
- **`src/cli.py`**:
  - Registered `--update-master-db`, `--json`, `--force`, `--check-only`, and `--lock-timeout SECONDS` in `_build_arg_parser()` and added CLI usage parity in `_print_cli_help()`.
  - Enforced argparse exit-code `2` validation in `main()` (sub-flags require `--update-master-db`, mutual exclusion with `--check-only`/`--force`, positive finite `--lock-timeout`, and mutual exclusion with other standalone ops, interactive, download, and filter flags).
  - Added `_run_update_master_db()` dispatched from `_run_noninteractive()` using `getattr(...)` for full backward compatibility with bare `Namespace(...)` callers. Loads `RuntimeSettings.load()` read-only (never calls `save()`), reconfigures `stdout` UTF-8, routes `on_log` to `stderr`, isolates updater execution with `contextlib.redirect_stdout(sys.stderr)` in `--json` mode, populates best-effort pre-state on error/cancellation, and emits exactly one JSON object on `stdout` across exit codes `0`, `1`, and `130`.
- **`priconne_asset_extractor.py`**:
  - Extended `_ensure_requests(args=())` to emit a valid 17-key `schema_version = 1` JSON error object on `stdout` (exit `1`) when `requests` is missing and both `--update-master-db` and `--json` are passed, without importing `src`.
  - Refined `--gui` / `--cli` pre-dispatch guards so `--update-master-db --gui` and `--update-master-db --cli` reach `src.cli.main()` and exit `2` cleanly via argparse instead of launching GUI or stripping `--cli`.
- **`tests/test_cli_update_master_db.py`**:
  - Added 16 deterministic, zero-network, zero-JP unit and subprocess tests covering all updater statuses, `check_only` immutability, non-CDB null provenance fields, cross-process bounded lock timeout, cancellation precedence, CLI exit codes (`0`/`1`/`2`/`130`), `stdout`/`stderr` JSON purity, read-only config enforcement, legacy `Namespace` compatibility, missing-`requests` JSON error, real subprocess import isolation (`tkinter`, `src.gui`, `UnityPy`, `PIL`, `pystray` absent from `sys.modules`), and zero raw Japanese characters.

### Refinements vs. Rev 2.1
1. **Eager `lock_timeout` validation:** Validated `lock_timeout` upfront in `ensure_latest_detailed()` via `_validate_lock_timeout()` so invalid values (`<= 0`, `NaN`, `inf`, `bool`) consistently raise `ValueError` even in `check_only=True` when no `.update.lock` file exists on disk.
2. **Stale-sidecar guard in `_snapshot_local_db_state()`:** Only reads `cdb_master_provenance.json` when `self.db_path.is_file()` so a missing DB does not inherit stale `previous_*` fields from leftover sidecar files.
3. **Single DB-path resolution seam in `_run_update_master_db()`:** Passes `db_path=active_db` into `DatabaseUpdater.for_settings(settings, db_path=active_db)` so `active_db` and `updater.db_path` always share the same resolved path.
4. **Entrypoint `--gui` / `--cli` mutual-exclusion pass-through:** Guarded `priconne_asset_extractor.py` so `--update-master-db --gui` and `--update-master-db --cli` are forwarded to `src.cli.main()` for argparse exit `2` instead of being intercepted early.

### Verification Run (Smart Agent Scope)
- `py -3.12 -m py_compile src/db_updater.py src/cli.py priconne_asset_extractor.py tests/test_cli_update_master_db.py` — **PASS**
- `py -3.12 -m unittest -v tests.test_cli_update_master_db` — **PASS** (16/16 tests in 5.412s)

### Test Focus
- Existing `DatabaseUpdater` / `cdb_master_adapter` / `cli` regression seams (`ensure_latest()`, `_download_and_install_official_cdb_locked()`, `_master_db_update_lock()`, bare `Namespace` callers).
- Live read-only smoke test (`py -3.12 kyouka_asset_explorer.py --update-master-db --check-only --json`) verifying real JP CDN TruthVersion check, UTF-8 single-JSON `stdout`, and exit `0`.
- Full Windows & Ubuntu CI verification after promotion.

### Remaining Chores (Unverified — For Chores Agent)
- Run focused regression suites: `test_cli_update_master_db`, `test_db_updater`, `test_cli_exit_codes`, `test_cdb_master_adapter`, `test_startup_splash`, `test_sqlite_uri`.
- Run live read-only smoke test: `py -3.12 kyouka_asset_explorer.py --update-master-db --check-only --json`.
- Run Ruff lint, zero-JP scan, `compileall`, UnityPy/GUI/assets import checks, and full unittest discovery (`KYOUKA_STORY_SAMPLE_DIR=__nonexistent__`).
- Bump version to `1.0.144` (recalculate from live `origin/main`) in `src/__init__.py`, `README.md`, and `LEDGER.md`, and update owning docs (`docs/ledger/MASTER_DB.md`, `docs/ledger/ARCHITECTURE.md`).
- Commit and push `feat/cli-update-master-db` from `D:\Kyouka-Asset-Explorer-Beta-wt-cli-update-master-db`.
