# Leave-it-to-Mimi — Implementation Plan: Optional Kyouka CLI Auto-Sync Integration

- **Date:** 2026-12-26
- **Status:** Draft v1 (Lead AI concrete technical plan — pending Smart Agent `/plan` tempering AND Lead Kyouka confirmation of `--update-master-db --json` CLI contract)
- **Baseline Repo:** `ImaterialC/Leave-it-to-Mimi` `main` @ `c125507f59b35f4070f7f9214f4de566cbe10204`
- **Upstream Dependency:** `Mimi/Comms/2026-12-26_Lead_Mimi_Request_To_Lead_Kyouka_MasterDB_Update_CLI.md` (`ImaterialC/Kyouka-Asset-Explorer-Beta` headless `--update-master-db --json` CLI contract)

---

## 1. Goal & Architectural Principle

Allow `Leave-it-to-Mimi` users to opt in (via `local_config.json`) to automatically checking for and applying JP Master DB updates via **Kyouka's official headless CLI** before Mimi's `auto-sync` runs:

1. **Zero CDN/CDB Duplication in Mimi:** Mimi remains 100% Python 3.12 stdlib-only and offline toward Cygames CDN. Kyouka remains the sole owner of `TruthVersion` detection, `0003.cdb` download/decryption, anchor mapping, OS update locking, and `master_cdb_derived.db` atomic replacement.
2. **Active-Dispatch Safety First:** If Mimi has an open active translation dispatch (`manifest.get_pointer(cfg).get("active") == True`), Kyouka auto-update is **automatically skipped** so `master_cdb_derived.db` is never mutated under an active frozen dispatch (which would trigger snapshot/DB-SHA drift).
3. **Zero Menu-Loop Stall:** In `mimi.bat` (`run_launcher()`), Kyouka auto-update runs **once at launcher startup** (`check_kyouka=True`), never on subsequent menu-redraw refreshes (`check_kyouka=False`), and can be bypassed on demand via `--no-kyouka-update`.
4. **Offline-Resilient Default:** With default `on_error: "warn_and_continue"`, network outages, timeouts, or temporary Kyouka errors emit a concise `[WARN]` and allow Mimi to continue seamlessly using the existing local `master_cdb_derived.db`.

---

## 2. Config Contract (`config/default_config.json` & `src/mimi/config.py`)

### Portable Defaults (`config/default_config.json`)
Keep all machine-specific paths empty and opt-in disabled so portable defaults remain clean:
```json
  "kyouka_sync": {
    "enabled": false,
    "kyouka_root": "",
    "python_executable": "",
    "timeout_seconds": 180,
    "on_error": "warn_and_continue"
  }
```

### Example User Override (`local_config.json`)
```json
  "kyouka_sync": {
    "enabled": true,
    "kyouka_root": "D:/Kyouka-Asset-Explorer-Beta",
    "timeout_seconds": 180,
    "on_error": "warn_and_continue"
  }
```

### Dataclass & Validation (`src/mimi/config.py`)
Add `@dataclass(slots=True) class KyoukaSyncConfig`:
- `enabled: bool = False` (strict bool via `_require_bool_setting`)
- `kyouka_root: Path | None = None` (empty string / `None` -> `None`; when `enabled=True` and `kyouka_root is None`, resolve fallback to `cfg.derived_db_path.parent` ONLY if `kyouka_asset_explorer.py` exists there)
- `python_executable: str = ""` (empty string / `None` -> use `sys.executable`; if non-empty, must be a clean executable path or command name, never passed to `shell=True`)
- `timeout_seconds: int = 180` (validated integer `5 <= timeout_seconds <= 1800`)
- `on_error: str = "warn_and_continue"` (allowlist: `{"warn_and_continue", "fail"}`)

Attach `kyouka_sync: KyoukaSyncConfig = field(default_factory=KyoukaSyncConfig)` to `MimiConfig`.

---

## 3. Subprocess Adapter (`src/mimi/extract/kyouka_sync.py`)

Create a focused, stdlib-only module (~120–160 LOC, zero `mimi.ops.protocol` coupling):

### Data Model
```python
@dataclass(frozen=True, slots=True)
class KyoukaSyncResult:
    attempted: bool
    status: str  # "disabled" | "skipped_flag" | "skipped_active_dispatch" | "up_to_date" | "updated" | "rebuilt_local" | "offline_fallback" | "error"
    updated: bool = False
    previous_truth_version: str | None = None
    truth_version: str | None = None
    db_path: str | None = None
    elapsed_ms: int = 0
    warnings: tuple[str, ...] = ()
    error: str | None = None
```
Provide `.to_dict()` for JSON CLI/report serialization.

### Core Function: `sync_kyouka_master_db(...)`
```python
def sync_kyouka_master_db(
    cfg: MimiConfig,
    *,
    active_dispatch_id: str | None = None,
    enabled_override: bool | None = None,
    force: bool = False,
) -> KyoukaSyncResult:
```

Exact execution flow:
1. **Disabled / Flag Bypass:**
   - If `enabled_override is False`: return `KyoukaSyncResult(attempted=False, status="skipped_flag")`.
   - If `not cfg.kyouka_sync.enabled` and `enabled_override is not True`: return `KyoukaSyncResult(attempted=False, status="disabled")`.
2. **Active-Dispatch Guard:**
   - If `active_dispatch_id` is truthy: return `KyoukaSyncResult(attempted=False, status="skipped_active_dispatch", warnings=(f"Skipped Kyouka MasterDB update while active dispatch {active_dispatch_id} is open.",))`.
3. **Entrypoint & Path Safety Validation:**
   - Resolve `root_dir = cfg.kyouka_sync.kyouka_root` (or `cfg.derived_db_path.parent` if `cfg.derived_db_path` is configured and `kyouka_root` is unset).
   - Verify `root_dir` is an existing directory and `entrypoint = root_dir / "kyouka_asset_explorer.py"` exists as a regular non-symlink file (reject symlinks/reparse points via `lstat`).
   - Build `argv = [python_exe, str(entrypoint), "--update-master-db", "--json"]` (+ `["--force"]` if `force=True`).
   - Note on `python_exe`: if `cfg.kyouka_sync.python_executable` is unset, default to `sys.executable`. (Open question for `/plan`: verify whether Kyouka uses the same Python 3.12 installation as Mimi or a local `.venv` inside `kyouka_root`.)
4. **Subprocess Invocation (`shell=False`):**
   - Run `subprocess.run(argv, cwd=str(root_dir), capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=cfg.kyouka_sync.timeout_seconds, env={**os.environ, "PYTHONUTF8": "1", "PYTHONDONTWRITEBYTECODE": "1"})`.
   - Never pass `shell=True`, never interpolate user config strings into shell commands.
5. **Output Parsing & Path Parity Guard:**
   - Parse `stdout` strictly as JSON dict (`json.loads`).
   - Accept Kyouka contract statuses: `"up_to_date"`, `"updated"`, `"rebuilt_local"`, `"offline_fallback"`, `"error"`, `"cancelled"`.
   - **DB Path Mismatch Check:** If Kyouka's returned `db_path` is non-empty and `cfg.derived_db_path` is configured, compare resolved paths (`os.path.normcase(os.path.abspath(...))`). If they differ, emit a clear warning (`"Kyouka updated <kyouka_db> but Mimi is configured to read <mimi_db>."`) so misconfigured dual copies never fail silently.
   - **Unsupported Flag Detection:** If exit code == `2` and stderr mentions `unrecognized arguments: --update-master-db`, emit an actionable warning (`"Installed Kyouka version does not yet support --update-master-db; pull latest Kyouka or disable kyouka_sync."`).
6. **Failure Policy (`on_error`):**
   - On `FileNotFoundError`, `subprocess.TimeoutExpired`, `OSError`, JSON decode error, non-zero exit code, or `status == "error"`:
     - Build bounded diagnostic message (stderr snippet capped at 300 chars).
     - If `cfg.kyouka_sync.on_error == "fail"`: raise `RuntimeError(...)`.
     - Otherwise (`"warn_and_continue"`): return `KyoukaSyncResult(attempted=True, status="error", warnings=(msg,), error=msg)`.

---

## 4. Integration into `auto_flow.py` & `cli.py`

### `src/mimi/ops/auto_flow.py`
1. **`auto_sync(...)` signature extension (100% backward-compatible):**
   ```python
   def auto_sync(
       cfg: MimiConfig,
       *,
       copy_snapshot: bool = False,
       check_kyouka: bool = True,
       force_kyouka: bool = False,
       progress: ProgressReporter | None = None,
   ) -> dict[str, Any]:
   ```
   - Inspect `active = _active_dispatch_summary(cfg)` **first** (read-only pointer check).
   - If `check_kyouka` and (`cfg.kyouka_sync.enabled` or `force_kyouka`):
     - Run `kyouka_res = sync_kyouka_master_db(cfg, active_dispatch_id=(active["run_id"] if active else None), enabled_override=(True if force_kyouka else None), force=force_kyouka)` inside `with prog.stage("Checking Kyouka MasterDB update"):`.
   - Else:
     - `kyouka_res = KyoukaSyncResult(attempted=False, status=("disabled" if not cfg.kyouka_sync.enabled else "skipped_flag"))`.
   - Proceed immediately into existing `derived_db_path` validation, `extract_derived_db()`, v4 materialization, Global MasterDB import, and `sync_skill_state()`. Because Kyouka already updated `master_cdb_derived.db` + `cdb_master_provenance.json` atomically on disk, Mimi's existing SHA-256 delta detector picks up any new version automatically with zero extra glue.
   - Include `"kyouka_sync": kyouka_res.to_dict()` in the returned `auto_sync` dict and extend `warnings` with `kyouka_res.warnings`.

2. **`_print_banner(...)`:**
   - When `sync_info.get("kyouka_sync", {}).get("attempted")` is `True` (or `status == "skipped_active_dispatch"`), print one concise line in the banner:
     - `updated`: `Kyouka Sync   :  Updated (v10071910 -> v10072000, 14.2s)`
     - `up_to_date`: `Kyouka Sync   :  Up to date (v10071910, 1.1s)`
     - `rebuilt_local`: `Kyouka Sync   :  Rebuilt locally (v10071910, 15.0s)`
     - `offline_fallback`: `Kyouka Sync   :  Offline fallback (using local v10071910)`
     - `skipped_active_dispatch`: `Kyouka Sync   :  Skipped (active job open)`
     - `error`: `Kyouka Sync   :  Failed (continuing with local DB; see warning below)`

3. **`run_launcher(cfg, *, check_kyouka: bool = True)`:**
   - Startup sync calls `auto_sync(cfg, check_kyouka=check_kyouka, progress=prog)`.
   - Bottom-of-loop menu refresh calls `auto_sync(cfg, check_kyouka=False, progress=prog)` so returning to the menu never triggers redundant CDN checks.

### `src/mimi/cli.py`
- On `auto-sync`:
  - Add `--no-kyouka-update` (`action="store_true"`, passes `check_kyouka=False`).
  - Add `--force-kyouka-update` (`action="store_true"`, passes `force_kyouka=True`; mutually exclusive with `--no-kyouka-update`).
- On `launcher`:
  - Add `--no-kyouka-update` (`action="store_true"`, passes `check_kyouka=False` to `run_launcher()`).

### Docs Sync
- Update `docs/USAGE_GUIDE.md` (config snippet + `--no-kyouka-update` note), `docs/README.md`, and `docs/ledger/SYSTEM_LEDGER.md`.

---

## 5. Hard Invariants & Non-Goals

- **Invariants:**
  - Python 3.12 stdlib-only runtime; `SCHEMA_VERSION = "2"`; zero `mimi.*` imports in `src/mimi/ops/protocol.py`.
  - `config/default_config.json` keeps `kyouka_sync.enabled = false` and `kyouka_sync.kyouka_root = ""` (zero machine-specific paths).
  - Never mutate `master_cdb_derived.db` directly from Mimi; never run `rm -rf` or `mktemp`; preserve all untracked local files (`local_config.json`, `data/`, `workspace/`, `D:\Mimi\jobs\...`, `PriconneRe-TL`).
- **Non-Goals (Anti-Overengineering):**
  - Do NOT add CDN probing, `requests`, `cryptography`, or Coneshell V3 decoding to Mimi.
  - Do NOT add background daemon threads or auto-polling timers in `mimi.bat` for Kyouka updates.
  - Do NOT fall back to importing Kyouka's internal Python modules (`python -c "from src.db_updater import ..."`).

---

## 6. Verification Strategy

1. **Unit Tests (`tests/test_kyouka_sync.py`):**
   - Config defaults (`enabled=False`, portable empty strings) and validation (`timeout_seconds` bounds, invalid `on_error`, non-bool `enabled`).
   - Subprocess contract tests (mocked `subprocess.run`): `up_to_date`, `updated`, `rebuilt_local`, `offline_fallback`, `error` under `warn_and_continue` vs `fail`, `TimeoutExpired`, missing `kyouka_asset_explorer.py`, symlink rejection, unsupported `--update-master-db` (exit 2), and `db_path` mismatch warning.
   - `auto_sync()` integration: active dispatch automatically skips Kyouka update; `check_kyouka=False` skips; `--no-kyouka-update` CLI flag propagates; `run_launcher()` runs Kyouka check only on initial startup and passes `check_kyouka=False` on loop redraws.
2. **Real-Program Disposable Smoke (After Lead Kyouka Ships `--update-master-db --json`):**
   - Run `py -3.12 -m mimi --config <temp_cfg> auto-sync` against a disposable copy of `mimi.db` with `kyouka_sync.enabled=true` pointing to `D:\Kyouka-Asset-Explorer-Beta`.
   - Confirm `up_to_date` round-trip latency, `--no-kyouka-update` bypass, and byte-identical preservation of live `data/mimi.db`, `data/skill_effects/state.json`, and `C:\[Gacha]\PriconneRe-TL`.

---

## 7. Open Points for Smart Agent `/plan` Tempering (Before Coding)

1. **Python Interpreter Resolution (`python_executable`):** Should Mimi default to `sys.executable`, or also auto-detect a local `.venv\Scripts\python.exe` inside `kyouka_root` when `python_executable` is empty (in case Kyouka's third-party deps like `requests`/`cryptography`/`lz4` live in a Kyouka-specific venv rather than Mimi's stdlib Python)?
2. **Cold-Start Bootstrap (Missing `master_cdb_derived.db`):** If a user configures `kyouka_sync.enabled = true` and `kyouka_root` before ever running Kyouka once (so `derived_db_path` does not exist yet), verify whether `cli.py`'s `assert_workspace_not_aliasing_sources()` and `auto_sync()`'s existence checks run *after* `sync_kyouka_master_db()` so Kyouka can materialize the initial DB cleanly.
3. **Interactive Launcher UX:** When `mimi.bat` finishes a job (Option `2` closes the active dispatch), should the banner merely display a hint that Kyouka update will run on next launch, or should `auto_sync` remain strictly startup-only (`check_kyouka=False` inside the loop) to keep menu redraws instantaneous?
4. **Live-Config Interaction with `auto_collect_apply` / `mimi status`:** Confirm no other command besides `auto-sync` and `launcher` startup should ever trigger Kyouka subprocess execution.
