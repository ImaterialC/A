# Implementation Plan (Part B / Session 1) — Official Local Serif OCR Integration & Workspace Bloat Cleanup

- **Date:** 2026-12-27
- **Author:** Lead Project AI (`ImaterialC/Quria-Texture-Studio`)
- **Status:** Ready for Smart Agent Session 1 (stacked on Part A checkpoint; consolidated verification/PR/merge deferred until after Part C)
- **Parent Overview Plan:** `Quria/Plans/2026-12-27-serif-ocr-github-mcp-and-gui-ux.md` (`aeb86bef`)
- **Worktree & Branch:** `D:\Quria-Texture-Studio-gui-ux-pr-a` on `feat/gui-usability-and-db-switch` (base `origin/main` @ `6386a41c6e34d87e95b01668f85d262f033166cf`, `v0.1.10`, containing uncommitted Part A handoff `aa526314`)

---

## 1. Delivery Strategy (Stacked 2-Session Build + 1x Final Chores)

To avoid 3x repeated Windows disposable test setups and CI waits while keeping diffs cleanly reviewable:

1. **Checkpoint 1 (Start of Session 1):** Before touching any Part B files, commit the existing verified-compile Part A work locally on `feat/gui-usability-and-db-switch` (NO push, NO PR yet) so Part A and Part B remain cleanly separated in local Git history.
2. **Session 1 (This Plan — Part B):** Implement official local Serif OCR (core + CLI + GUI) and safe `_work/` bloat cleanup, run `py_compile`, commit Part B locally as **Checkpoint 2** (NO push/PR), and publish handoff report `Quria/Reports/2026-12-27-serif-ocr-part-b-handoff.md`.
3. **Session 2 (Part C Plan):** Stack GitHub MCP translation prompt export & auto-detect import on top of Checkpoint 2.
4. **Final Consolidated Chores Pass (1x):** Run end-to-end Windows verification across Parts A + B + C, full `pytest` + offscreen PySide6 smoke, docs, lint, push, single PR #11, CI, squash-merge, auto-bump, local `main` pull, and worktree cleanup.

---

## 2. Mandatory Local Discovery Pre-Check (Before Editing Code)

Because local disk contents and `_work/quria_serif/run_serif_ocr.py` internals are not verified remotely, Session 1 begins with a quick read-only inspection on the workstation:

1. **Inspect existing OCR scripts & dictionary schema:**
   - Read `_work/quria_serif/run_serif_ocr.py` and `_work/quria_serif/audit_serif_ocr.py` to confirm the exact OCR library/engine, image preprocessing (matte color, padding, upscaling), symbol normalization, and Python environment currently used.
   - Read the header and sample rows of `_work/quria_serif/serif_master.csv` so Quria's non-destructive CSV writer preserves 100% column compatibility.
2. **Audit local folder bloat (`D:\Quria-Texture-Studio`):**
   - Measure top directories by size (MB) inside `D:\Quria-Texture-Studio` to pinpoint what inflated the folder (e.g., local OCR venv/models, cached `_work/` staging/reports, or legacy tracked `_work/` files). Record the exact breakdown in the handoff report.

---

## 3. Concrete Architecture & File Scope

### 3.1 Configuration (`src/quria/core/config.py`, `src/quria/defaults/default_config.json`, `config.example.json`)
Add a portable `SerifOcrConfig` (`ocr` section) with zero hardcoded machine paths:
```json
"ocr": {
  "engine": "auto",
  "python": "",
  "python_args": []
}
```
- `engine`: `"auto"` (default: auto-detects installed local OCR runtime matching `run_serif_ocr.py`) or explicit backend name.
- `python` / `python_args`: optional interpreter override when the local OCR packages live in a separate venv/interpreter from Quria's main Python; empty uses current `sys.executable` first (and optional safe auto-detection of a sibling/repo OCR venv if discovered in Step 2).
- Must survive `save_config()` / `load_config()` / `config_to_dict()` round-trips cleanly.

### 3.2 Modular OCR Service (`src/quria/modules/serif/ocr.py` — New)
- **Zero mandatory dependencies in core:** Never import heavy OCR packages at module import time; `src/quria/` core + CLI remain Python stdlib + Pillow only so offline CI (`unit-tests`, `gui-smoke`) passes without OCR installed. Add optional `[ocr]` extra in `pyproject.toml` if appropriate.
- **Dual execution seam:**
  - **In-process backend:** When the local OCR library is importable in the active interpreter, run directly (lazy import inside engine class) with the proven Serif banner preprocessing from `run_serif_ocr.py`.
  - **Subprocess backend (`shell=False`, `-X utf8`, bounded timeout):** When `ocr.python` points to a separate interpreter/venv, invoke a clean stdlib-parseable JSON worker so Quria GUI/CLI works even when OCR is isolated in another venv.
  - **Graceful missing-engine error:** If no OCR runtime is available, return a clear, actionable message without crashing Quria.
- **Banner preprocessing & normalization:**
  - Composite RGBA Serif PNGs onto an optimal high-contrast matte background, trim/pad cleanly (matching verified preprocessing in `run_serif_ocr.py`).
  - Normalize JP whitespace/punctuation and retain Serif symbols (`♪`, `★`, `♥`, `…`, `—`).
  - Flag low-confidence / empty / suspicious reads cleanly without crashing the batch.
- **Incremental default & auto-resolution:**
  - Default target set: ONLY `UNMAPPED_TEXT` Serif rows that currently lack `jp_text` (so a 2-unit banner release OCRs only ~6 PNGs in seconds, never all 1,289).
  - Also supports single-image OCR (`ocr_single_serif_image(path, config)`) and explicit `--ids` / `--overwrite-jp`.
  - Immediately checks `SerifTextResolver` (`jp_to_en` + `Text/Character/*.txt`) on each newly OCR'd `jp_text`; any verified EN match resolves automatically.
- **Non-destructive `serif_dictionary` CSV persistence (CRITICAL):**
  - Write newly OCR'd `jp_text` (and any auto-resolved `en_text`) into the configured `sources.serif_dictionary` CSV (preserving existing columns/rows and **never overwriting** non-empty `en_text` unless explicitly requested). If `sources.serif_dictionary` is unset, create/update a canonical CSV (e.g., `<work_dir>/serif_dictionary.csv`) and report its path.
  - **Do NOT write OCR-only entries into `serif_overrides.json`** for normal unmapped items, because `SerifTextureModule.run()` treats `serif_override` hits as deliberate manual overrides that pull already-promoted `Re_Image/` assets back into `BUCKET_SPECIAL_STYLE`. Reserve `serif_overrides.json` for explicit manual overrides (or single-row edits in `SerifOverrideDialog`).
  - Atomic CSV write (temp file in same directory + `os.replace`) with UTF-8-SIG encoding matching existing Quria CSV reports.

### 3.3 CLI Integration (`src/quria/cli/main.py`)
Add subcommand group `quria serif`:
- `quria serif ocr --config config.json [--ids 142001,142101] [--overwrite-jp] [--json]`
  - Runs the incremental OCR pipeline headlessly (no PySide6 import).
  - Emits concise summary in text mode (engine used, scanned count, OCR'd count, auto-resolved EN count, updated dictionary path, suspect/failed items) or a single `schema_version: 1` JSON object with `--json`.
  - Exit codes: `0` (completed with 0 failures), `1` (OCR unavailable, config error, or failed items).

### 3.4 PySide6 GUI Integration (`src/quria/gui/main_window.py`)
- **Serif Toolbar button (`Run Local OCR`):**
  - Visible in Serif mode; runs incremental OCR on current unmapped/missing-JP Serif rows (or selected rows if desired) inside `TaskWorker`, disabling conflicting actions during execution and restoring controls on every exit path.
  - Updates `self.decisions` / table preview and logs exact counts (e.g., *"OCR complete: 6 transcribed, 0 auto-resolved EN, saved to serif_master.csv"*).
- **Single-image button inside `SerifOverrideDialog` (`OCR This Image`):**
  - Runs local OCR on the selected row's JP PNG and populates `self.jp_edit` immediately (non-blocking or fast single-image call with clear error message if OCR engine unavailable).
- **Config Drawer:** Expose compact optional OCR launcher/engine settings (or preserve `config.ocr` cleanly on `Save config.json`).

### 3.5 Safe `_work/` Bloat Cleanup
- Remove strictly obsolete tracked historical logs/scratch directories from Git (`_work/merge-check.log`, `_work/pr2-*`, `_work/revision_name_serif`, `_work/serif-*.log`, `_work/serif-check.png`, `_work/serif-verification.json`) ONLY after confirming zero references in `src/`, `tests/`, or `config.example.json`.
- **Strictly preserve:** `_work/quria_serif/serif_master.csv` (actively referenced by local `config.json`), user-local `config.json`, `name_overrides.json`, `serif_overrides.json`, and local OCR model caches (report reclaimable untracked/cache sizes in the handoff report instead of deleting caches silently).

---

## 4. Hard Invariants & Stop Contract (Session 1)

- Do NOT edit `src/quria/version.py` or `.github/version-bumps.log`.
- Core + CLI must remain Qt-free and pass without OCR packages installed.
- `Manual/` strictly read-only; `Global/`, `Re_Fit/`, `Re_Image/` untouched by OCR.
- Keep unit tests lean (mocked OCR backend covering preprocessing, normalization, `Text/Character/*.txt` auto-match, non-destructive CSV merge, and missing-engine handling).
- Stop after coding, `py_compile`, and local Checkpoint 2 commit on `feat/gui-usability-and-db-switch` (NO push, NO PR); publish handoff report `Quria/Reports/2026-12-27-serif-ocr-part-b-handoff.md` in `ImaterialC/A` including the local OCR/bloat findings and Remaining Verification checklist for the final consolidated Chores pass.
