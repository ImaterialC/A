# M-OPS-01 Agent Dispatch UX Redesign Handoff

- **Status:** `[HANDOFF: READY FOR TESTING & CHORES]`
- **Date:** 2026-12-20
- **Source repo:** `D:\Leave-it-to-Mimi` (`ImaterialC/Leave-it-to-Mimi`)
- **Base HEAD:** `4af4b5257686c7dbc168a7cbd7e2c23489efbfab` (uncommitted local edits only; no commit/push/PR/merge on source repo)

## Changes

- `src/mimi/ops/capacity.py`
  - Added `agent_capacity(base, packs, *, entries=None, jp_chars=None, packs_limit=None)` so `agent` mode defaults to a single isolated worker job (`w01`) regardless of Web AI preset ceilings (`precision`/`standard`/`bulk-zip`), while honoring explicit `--packs-per-worker` / `--max-entries-per-worker` / `--max-jp-chars-per-worker` overrides without spurious ceiling rejections on unspecified dimensions.
- `src/mimi/ops/protocol.py`
  - Raised `ASSIGNMENT.json` read cap to `MAX_TOTAL` (64 MB) in `_load_assignment()`.
  - Added `_read_child()`, `_load_assignment()`, `_load_packet()`, `checkpoint_name_for()`, `checkpoint_binding_for()`, and `_scan_agent_index()`.
  - Optimized `agent()` (`worker.py next` / `worker.py save`) from loading and re-hashing all packs on every entry to O(1) pack load per call (and O(1) result file read on `save`), while keeping `ASSIGNMENT.json` / `README_WORKER.md` / current pack verification, unknown-file rejection, binding checks, and idempotent/conflicting save semantics intact.
  - Optimized `scan_job()` child reads via `_read_child()` (avoiding repeated ancestor `lstat` walks per checkpoint while preserving symlink/reparse/hardlink/size/TOCTOU checks).
- `src/mimi/ops/manifest.py`
  - Updated `frozen_worker()` to read `ASSIGNMENT.json` with `MAX_TOTAL` (64 MB).
- `src/mimi/ops/agent_job.py`
  - Updated `publish()` to save `PROMPT.txt` inside each `jobs/<worker>/` folder and read `ASSIGNMENT.json` with `MAX_TOTAL`.
  - Fixed O(packs × saved_entries) bottleneck in `observe()` by grouping `saved` answers by `workpack_id` in a single O(N) pass.
  - Added `has_checkpoints()`, stdlib-only Windows `copy_to_clipboard()` (`ctypes` `CF_UNICODETEXT` with graceful `False` fallback), and `format_handoff()`.
- `src/mimi/ops/dashboard.py`
  - Collapsed pack lists with `> 10` packs into a `<details><summary>Packs (N)</summary>` disclosure so Copy job path / Copy Agent Prompt stay visible at the top even for 1,479-pack runs.
- `src/mimi/ops/wizard.py`
  - Streamlined interactive `D -> 3 (Agent)` via `_choose_agent()`: skips Web AI capacity and `precision -> standard` ceiling prompts, defaults `Max packs` to `all` (or explicit count), defers unverified draft-only confirmation on read-only reuse to the single preview confirmation, and leaves `args.open = False` so Chrome is not auto-opened.
  - Wired single-job `agent_capacity()`, `job_dir` / `prompt_file` return fields, terminal handoff printing, and best-effort Windows clipboard copy on non-JSON runs (keeping `P` / `dispatch --status --open` and `github`/`zip` modes intact).
  - Updated `--close` with `_has_delivered_work()` and `_format_pack_list()`: closing an untouched dispatch (0 receipts, 0 agent checkpoints / ZIP inbox archives) leaves all packs `OPEN` and reusable (`untouched: true`, `abandoned: []`), while partial work still records pending packs in `abandoned_pack_ids`.
- `tests/test_m_ops_01_dispatch_collect.py`
  - Updated `test_scoped_reuse_pack_scoped_close_and_allow_unverified` to verify both untouched close (0 abandoned, packs reusable) and partial-work close (pending pack abandoned while other open packs stay reusable).
  - Added `test_agent_single_folder_many_packs_no_browser_and_explicit_split` covering 1,500-pack single-job capacity, interactive `D -> 3` minimal prompts (`["3", "", "", "y"]`), `PROMPT.txt` + clipboard handoff, zero browser auto-open, untouched close, and explicit `--packs-per-worker` splitting.

## Verification Performed

- `py -3.12 -m py_compile src/mimi/ops/capacity.py src/mimi/ops/protocol.py src/mimi/ops/manifest.py src/mimi/ops/agent_job.py src/mimi/ops/dashboard.py src/mimi/ops/wizard.py tests/test_m_ops_01_dispatch_collect.py` -> passed (`exit 0`).
- **Unverified (hard stop before test suites & chores):** `pytest`, `ruff`, `docs/USAGE_GUIDE.md` update, and real MasterDB `g0004` live smoke test have not been run yet.

## Test Focus

1. **Real MasterDB `g0004` smoke (run first, disposable copy or clean `g0004` workspace):**
   - Run `D -> 3 (Agent)` -> Enter (all categories) -> Enter (all 1,479 packs) -> `y`: confirm only 4 prompts, no capacity/ceiling prompts, no Chrome pop-up, 1 single `jobs/w01/` folder containing all 1,479 packs + `PROMPT.txt`, prompt printed in terminal and copied to clipboard.
   - Measure `py -3.12 worker.py next` and `worker.py save` latency inside the 1,479-pack `jobs/w01/` folder (should be sub-second instead of scanning 1,479 pack files per call).
   - Close an untouched 1,479-pack dispatch (`D -> X` / `--close`) and verify 0 packs are marked `abandoned_pack_ids` and immediate re-dispatch still sees all 1,479 open packs.
   - Verify `D -> 3` with 1 saved/held entry -> `D -> X` marks pending packs abandoned while leaving untouched open packs in the same generation reusable.
   - Verify `P` (`dispatch --status --open`) opens `worker_dashboard.html` with collapsible `<details>Packs (1479)</details>` and working Copy buttons.
2. **Regression tests & lint:**
   - `py -3.12 -m ruff check --no-cache src tests`
   - `py -3.12 -m pytest -q -ra --tb=short tests/test_m_ops_01_dispatch_collect.py` and full `pytest` suite (with `MIMI_REPORTS_DIR` isolated to `%TEMP%`).
   - Verify `github` and `zip` multi-worker behavior and `SCHEMA_VERSION == "2"` remain untouched.

## Remaining Chores

- Run the real MasterDB `g0004` smoke test listed above.
- Run `ruff` and full `pytest` suite (including the new regression tests in `tests/test_m_ops_01_dispatch_collect.py`).
- Update `docs/USAGE_GUIDE.md` Section 5 to document the single-folder `agent` UX (`PROMPT.txt`, clipboard handoff, no auto-browser, untouched `--close`).
- Commit and push changes in `Leave-it-to-Mimi` once verified.
