# M-OPS-01 External Agent Jobs Dir & Exact-Path Prompt Handoff

- **Status:** `[HANDOFF: READY FOR TESTING & CHORES]`
- **Date:** 2026-12-20
- **Source repo:** `D:\Leave-it-to-Mimi` (`ImaterialC/Leave-it-to-Mimi`)
- **Base HEAD:** `4af4b5257686c7dbc168a7cbd7e2c23489efbfab` (uncommitted local edits only; no commit/push/PR/merge on source repo)

## Changes

- `config/default_config.json`
  - Added `"agent_jobs_dir": null` under `"ops"` (keeps tracked defaults portable; set in gitignored `local_config.json`).
- `src/mimi/config.py`
  - Added `agent_jobs_dir: Path | None = None` to `OpsConfig`, `MIMI_AGENT_JOBS_DIR` to `env_map`, and type/whitespace validation + `_resolve_path()` handling in `load_config()`.
- `src/mimi/ops/manifest.py`
  - Added `_assert_no_overlap()`, `_protected_paths()`, `agent_jobs_root()`, and `agent_jobs_run_dir()`.
  - `root()` validates `ops.agent_jobs_dir` when configured (symlink/reparse checks via `safe_path()`, must not be an existing file, and must not overlap `derived_db_path`, `ref_master_db_path`, `resolved_glossary_path`, `workspace_db_path`, `priconne_tl_root`, `archive_dir`, `staging_dir`, `project_root / "src"`, or `workpack_dir/{dispatch,workpacks,inbox,responses}`).
  - `freeze()` pins `"agent_jobs_dir"` inside `manifest.json` (protected by `manifest_sha256`, never added to worker `ASSIGNMENT.json`) only when `mode == "agent"` and `ops.agent_jobs_dir` is set.
- `src/mimi/ops/agent_job.py`
  - Added `_jobs_base()` and optional `jobs_dir=None` parameter to `publish()`, `has_checkpoints()`, `observe()`, `reopen()`, and `format_handoff()`.
  - Added optional `job_dir=None` parameter to `prompt()` so `PROMPT.txt`, clipboard text, terminal handoff, and dashboard copy button emit the exact job folder path, `README_WORKER.md` path, and quoted `py -3.12 "<job_dir>\worker.py" next` / `save` commands.
- `src/mimi/ops/collector.py`, `src/mimi/ops/dashboard.py`, `src/mimi/ops/wizard.py`
  - Threaded `manifest.agent_jobs_run_dir(cfg, directory, run)` through `observe()`, `publish()`, `has_checkpoints()`, `reopen()`, `format_handoff()`, `prompt()`, dashboard `info["path"]`, and CLI result `job_dir` / `prompt_file` fields.
- `tests/test_m_ops_01_dispatch_collect.py`
  - Updated `test_agent_single_folder_many_packs_no_browser_and_explicit_split` to assert exact paths and quoted `worker.py` commands in `PROMPT.txt` / clipboard.
  - Added `test_agent_external_jobs_dir_and_protected_overlap_guards` verifying default `null`, protected-path overlap rejection, external `dispatch` -> full-path `worker.py` from a different CWD -> `collect` -> `dispatch --reopen-hold` -> final `collect`.

## Verification Performed

- `py -3.12 -m py_compile src/mimi/config.py src/mimi/ops/manifest.py src/mimi/ops/agent_job.py src/mimi/ops/collector.py src/mimi/ops/dashboard.py src/mimi/ops/wizard.py tests/test_m_ops_01_dispatch_collect.py` -> passed (`exit 0`).
- `default_config.json` JSON load assertion (`ops.agent_jobs_dir is None`) -> passed.
- `protocol.py` (`worker.py`) verified read-only: `next` and `save` already resolve `ASSIGNMENT.json`, `packs/`, `results/`, and `.worker.lock` relative to `Path(__file__).resolve().parent` (CWD-independent).
- **Unverified (hard stop):** `pytest`, `ruff`, live Windows `local_config.json` dispatch smoke test against `D:\Mimi\jobs`, and docs updates have not been run yet.

## Test Focus

1. `py -3.12 -m pytest -q -ra --tb=short tests/test_m_ops_01_dispatch_collect.py` (especially `test_agent_external_jobs_dir_and_protected_overlap_guards` and `test_agent_single_folder_many_packs_no_browser_and_explicit_split`).
2. `py -3.12 -m ruff check --no-cache src tests`.
3. Live check with `"ops": { "agent_jobs_dir": "D:\\Mimi\\jobs" }` in gitignored `local_config.json`: verify pasting `PROMPT.txt` into Codex/Antigravity opened at `D:\Mimi` runs `py -3.12 "D:\Mimi\jobs\<run>\w01\worker.py" next` / `save` without changing directories, and confirm `manifest.json`/`out/`/`state.json` remain inside `D:\Leave-it-to-Mimi\workspace\dispatch\<run>\`.
4. Confirm `github` and `zip` modes and `SCHEMA_VERSION == "2"` remain unaffected.
5. Check edge case: if `D:\Mimi` is a git clone of `ImaterialC/Mimi`, keep `jobs/` untracked (either via `.git/info/exclude` or pointing `ops.agent_jobs_dir` to a sibling folder like `D:\Mimi-jobs`) and consider whether a `symlink`/junction test on Windows should be added if needed.

## Remaining Chores

- Run `pytest` and `ruff` checks above.
- Add `"agent_jobs_dir": "D:\\Mimi\\jobs"` (or sibling folder) to gitignored `local_config.json` for local use.
- Optionally add `jobs/` to `D:\Mimi\.git\info\exclude` (or `.gitignore`) if `D:\Mimi` is a git clone of the remote board.
- Commit and push `D:\Leave-it-to-Mimi` once verified.
