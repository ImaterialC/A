# Implementation Plan — Quria GUI Usability, Local OCR Integration & GitHub MCP Translation Loop

- **Date:** 2026-12-27
- **Author:** Lead Project AI (`ImaterialC/Quria-Texture-Studio`)
- **Status:** Draft v1 — Awaiting Owner Review & Approval (NOT implementation authorization; no agent dispatched yet)
- **Baseline:** `ImaterialC/Quria-Texture-Studio` `main` @ `6386a41c6e34d87e95b01668f85d262f033166cf` (`v0.1.10`)
- **Related Repos:** `ImaterialC/A` (shared coordination/translation board), `ImaterialC/PriconneRe-TL` (glossary & active patch tree), `ImaterialC/Kyouka-Asset-Explorer-Beta` (`v1.0.148` Master DB & JP texture sync)

---

## 1. Problem Statement & Goals

Live usage of `Quria v0.1.10` surfaced four concrete workflow bottlenecks that still force manual typing or external chat round-trips whenever new Priconne banners release:

1. **Silent DB mismatch & dead-end Serif override UX:** When `sources.master_db` still points at legacy `master.db` while Kyouka updates `master_cdb_derived.db`, `JPSourceBar` hides `Update JP sources` behind a path-mismatch warning. Worse, `SerifOverrideDialog` (`Add / Edit EN Serif Text...`) allows typing and saving overrides on `NO_METADATA` rows even though `SerifTextureModule.run()` skips `record is None` before reading `serif_overrides.json`.
2. **Missing desktop file ergonomics:** Users cannot right-click a table row or preview image to reveal the file in Explorer (**Show Location**), nor drag-and-drop PNGs/CSVs/folders out of or into Quria.
3. **Unintegrated local OCR & folder bloat:** An ad-hoc OCR + translation batch pipeline already exists under `_work/quria_serif/` (`run_serif_ocr.py`, `audit_serif_ocr.py`, `tl_workspace/setup_tl_workspace.py`, `tl_workspace/merge_and_qa.py`, `tl_workspace/prompts/prompt_batch_*.md`) and local OCR assets/caches have inflated disk usage, yet Quria itself has no official OCR button/command to read new `UNMAPPED_TEXT` JP Serif PNGs.
4. **No closed-loop GitHub MCP translation workflow:** Quria cannot package newly OCR'd untranslated lines into a GitHub batch, generate a ready-to-use **GitHub MCP** translation prompt (for any MCP-capable AI), or detect & import newly committed translations from GitHub automatically.

**Target Outcome:** Make Quria self-sufficient end-to-end:
`JP Sync (Kyouka) -> Local OCR (unmapped Serif PNGs) -> GitHub MCP Batch & Prompt Export -> Auto-Detect & Import Translated CSV from GitHub -> Render Drafts & Promote`.

---

## 2. Hard Invariants & Guardrails (Non-Negotiable)

- **Dependency hygiene:** Core + CLI remain Python 3.10+ stdlib + `Pillow>=10.0.0`. `PySide6>=6.6.0` remains optional `[gui]`. Local OCR engine bindings remain optional (`[ocr]` extra / runtime auto-detection) so offline CI (`unit-tests`, `gui-smoke`) never requires heavy OCR packages.
- **Provenance protection:** `Manual/` is strictly read-only across all operations; `Global/` is read-only during `run` and strict add-only during `promote`. OCR, drag-and-drop, and GitHub translation imports NEVER write directly into `Global/`, `Manual/`, `Re_Color/`, `Re_Fit/`, or `Re_Image/`.
- **UNMAPPED_TEXT guardrail:** Imported translations containing raw Japanese script (`contains_japanese_script()`) or empty `en_text` are rejected before entering `serif_overrides.json` / `serif_dictionary`.
- **Portable config & secret hygiene:** `config.json` / `default_config.json` never store machine-specific defaults or GitHub tokens. GitHub auth tokens (only needed for writing batches/PRs; public reads work unauthenticated) are resolved dynamically at runtime from environment/credential helpers (`QURIA_GITHUB_TOKEN`, `GITHUB_TOKEN`, `GH_TOKEN`, `git credential fill`, `gh auth token`), never persisted to JSON or logged.
- **Version governance:** Never manually edit `src/quria/version.py` or `.github/version-bumps.log` in feature/fix PRs (post-merge Actions handles `z+1` bumps).

---

## 3. Phased Delivery Sequence (3 Sequential PRs)

Splitting into 3 focused PRs keeps each diff reviewable, independently testable on Windows + CI, and immediately usable as soon as it merges.

---

### PR A — GUI Usability & Immediate UX Bug Fixes (`v0.1.11`)

Fixes every friction point encountered immediately when opening Quria, with zero external dependencies.

#### A1. Master DB Mismatch 1-Click Recovery (`gui/jp_sources.py`, `gui/main_window.py`, `core/jp_check.py`)
- Extend `JPCheck` with an optional `kyouka_db_path: str | None = None` field populated from Kyouka's `--update-master-db --check-only --json` `db_path` response even when `check_target()` detects a path mismatch.
- When `kyouka_sync.root` is empty at startup, passively check if `sources.master_db`'s parent directory contains `kyouka_asset_explorer.py` and surface a clear one-click hint (`Use detected Kyouka folder`) without silently mutating `config.json`.
- When Kyouka's `db_path` (e.g. `master_cdb_derived.db`) differs from `sources.master_db.local_path` (e.g. stale `master.db`), show a dedicated **`Switch to Kyouka DB`** button in `JPSourceBar`. Clicking it updates `row_master_db` to Kyouka's `db_path`, prompts/saves config, and immediately re-runs `Check JP sources`.

#### A2. `NO_METADATA` Override Guardrail (`gui/main_window.py`)
- In `_on_row_selected()` and `_add_override_for_selected()` (Serif mode):
  - When `dec.mapping_status == "NO_METADATA"`, do NOT silently accept text into `serif_overrides.json` that `SerifTextureModule.run()` will ignore.
  - Display an explicit actionable warning inside the button tooltip and modal: *"Unit `<uid>` is missing from the currently selected Master DB (`master.db`). Switch to Kyouka's `master_cdb_derived.db` or run **Update JP sources** first, then re-run Pipeline."*

#### A3. Right-Click Context Menu — "Show Location" & "Copy Path" (`gui/widgets.py`, `gui/main_window.py`)
- Add a shared cross-platform helper `reveal_in_file_manager(path: Path)` in `src/quria/gui/widgets.py`:
  - Windows (`os.name == "nt"`): `subprocess.Popen(["explorer", f"/select,{path.resolve()}"])` (falls back to parent dir if file missing).
  - macOS: `open -R <path>`.
  - Linux/other: `QDesktopServices.openUrl(QUrl.fromLocalFile(str(path.parent)))`.
- Attach `Qt.ContextMenuPolicy.CustomContextMenu` to:
  1. **Main pipeline table (`self.table`):** Right-click menu offers **Show JP Source Location**, **Show Staged / Product Location** (when present), **Show Active EN Location** (when installed), and **Copy Filename / Local Path**.
  2. **QC table (`self.qc_table`):** Right-click offers **Show Original / JP Snapshot Location** and **Show Generated Candidate Location**.
  3. **`CheckerboardImageWidget` (all preview panels: JP, EN, Reference, Existing, QC):** Right-click offers **Show Location in Explorer** and **Copy Image Path**.

#### A4. Drag-and-Drop Support (`gui/widgets.py`, `gui/main_window.py`)
- **Drag OUT from `CheckerboardImageWidget`:** Track mouse press/move threshold (`QApplication.startDragDistance()`) when a valid file path is loaded; start a `QDrag` carrying `QMimeData.setUrls([QUrl.fromLocalFile(str(self._path.resolve()))])` so users can drag any JP/EN/staged PNG directly out into Explorer, Photoshop, or a browser/AI chat.
- **Drag IN on `SourcePickerRow`:** Enable `setAcceptDrops(True)` on `SourcePickerRow` so dropping a file (or directory when `is_dir=True`) populates `local_edit` cleanly and emits `changed`.
- **Drag IN on `QuriaMainWindow`:** Enable `setAcceptDrops(True)` for:
  - `.png` files: match against loaded `decisions` by filename (`chara_name_*.png` / `chara_serif_*.png`) and select/focus that row in the table & preview (with clear status message if not in current run).
  - `.csv` / `.tsv` / `.json` Serif translation files (in Serif mode): offer a confirmation dialog to validate and import EN entries into `serif_overrides.json` (using the shared validator from PR C, or basic override import in PR A).

#### A5. Verification for PR A
- Offscreen PySide6 tests covering `Switch to Kyouka DB` visibility/action, `NO_METADATA` override guard, context menu action availability, `CheckerboardImageWidget` path storage & drag MIME payload, and `SourcePickerRow` drop acceptance.
- Real Windows GUI smoke: right-click -> Show Location opens Explorer highlighting the exact PNG; drag PNG out of preview into Explorer/Notepad; drag `master_cdb_derived.db` onto Master DB field; verify `142001`/`142101` flow cleanly.

---

### PR B — Official Local OCR Integration & Bloat Audit (`v0.1.12`)

Promotes the existing ad-hoc OCR capability into a clean, repeatable Quria workflow while keeping core dependencies lean and auditing local disk bloat.

#### B1. Local Inspection Pre-Step (First Step of PR B Implementation)
*Note: The exact Python OCR library imported by `_work/quria_serif/run_serif_ocr.py` and the exact disk sizes under `D:\Quria-Texture-Studio` are `TO VERIFY LOCALLY` on disk before writing the adapter.*
- Inspect `_work/quria_serif/run_serif_ocr.py`, `_work/quria_serif/audit_serif_ocr.py`, and the local Python/venv/model directories to confirm:
  1. Exact OCR engine(s) already installed on the workstation (e.g. RapidOCR / PaddleOCR / EasyOCR / MangaOCR / Tesseract / Windows WinRT OCR).
  2. Exact source of folder bloat (whether duplicated `_work/` staging/galleries, committed legacy `_work/` artifacts in Git, or local model caches/venvs).

#### B2. Modular OCR Adapter (`src/quria/modules/serif/ocr.py`)
- Design a thin, pluggable `SerifOcrEngine` protocol with auto-detection of the already-installed local OCR runtime (zero mandatory dependency added to `requirements.txt`; optional `[ocr]` extra in `pyproject.toml`).
- Preprocessing tailored to Priconne Serif banners (verified against `_work/quria_serif/run_serif_ocr.py`):
  - Composite transparent RGBA coral-pink/white-halo banner onto an optimal high-contrast matte background, trim/pad margins cleanly, and run JP text recognition.
  - Normalize OCR output (fullwidth punctuation/spaces, common Serif symbols `♪`, `★`, `♥`, `…`, `—`, line-break cleanup) and emit per-item confidence / suspect flags.
- **Scoped execution (fast & incremental):**
  - Default target: ONLY current `UNMAPPED_TEXT` Serif PNGs that lack `source_text_jp` (so a 2-unit banner update only OCRs 6 PNGs in seconds, never re-OCRing all 1,289 files).
  - Also supports targeting selected rows from GUI or explicit `--ids` / `--files` in CLI.
- **Auto-resolve via existing translations:** After OCR produces `jp_text`, immediately query `SerifTextResolver` (`jp_to_en` + `Text/Character/*.txt`). Any exact JP match resolves to EN automatically; unresolved items persist their `jp_text` into `serif_overrides.json` (preserving any existing `en` text, never overwriting) and refresh `reports/unmapped_serifs.csv`.

#### B3. CLI & GUI Wiring (`src/quria/cli/main.py`, `src/quria/gui/main_window.py`)
- **CLI:** `quria serif ocr --config config.json [--ids 142001,142101] [--overwrite-jp] [--json]`
- **GUI (Serif mode):**
  - Add **`Run Local OCR`** button in the Serif toolbar (and inside `SerifOverrideDialog` as a quick **"OCR This Image"** button to auto-fill the JP transcription box).
  - Runs in a background `TaskWorker` with progress/status reporting, then refreshes table rows so `JP Text` is immediately visible and ready for translation export.

#### B4. Disk Bloat Cleanup Policy
- Produce a clear disk-usage breakdown in the PR B report (top directories by MB in `D:\Quria-Texture-Studio`).
- Remove obsolete committed `_work/` historical logs/temp folders from Git tracking (where already superseded by `docs/reports/` and `.gitignore`, keeping `_work/quria_serif/serif_master.csv` or migrating it cleanly to a canonical data path if still referenced by `config.json`).
- Never delete user model caches or `config.json` silently; report exact reclaimable paths if outside `_work/`.

#### B5. Verification for PR B
- Unit tests with mocked OCR backend covering RGBA matte preprocessing, JP normalization, `Text/Character/*.txt` auto-resolution, non-destructive `serif_overrides.json` merge, and graceful messaging when no OCR engine is installed.
- Real Windows smoke on the 6 new Christmas Serif PNGs (`142001*`, `142101*`): run `quria serif ocr` and GUI `Run Local OCR`, confirm accurate JP transcription (e.g. `えっへん！ ミミ隊長におまかせあれ♪`), confirm zero mutations to `Alpha/Serif/`.

---

### PR C — GitHub MCP Translation Request Generator & Auto-Detect Import (`v0.1.13`)

Closes the automation loop so any GitHub-MCP-capable AI can translate new Serif batches without manual file uploads, and Quria automatically picks up completed translations from GitHub.

#### C1. Configuration Contract (`src/quria/core/config.py`, `default_config.json`, `config.example.json`)
Add a portable `github_tl` config section (empty/safe defaults, zero tokens in config):
```json
"github_tl": {
  "enabled": false,
  "repo": "ImaterialC/A",
  "branch": "main",
  "path_prefix": "Quria/SerifTL",
  "glossary_repo": "ImaterialC/PriconneRe-TL",
  "glossary_path": "docs/glossary/glossary.json"
}
```

#### C2. Lightweight Stdlib GitHub Client (`src/quria/core/github_tl.py`)
- Pure Python stdlib (`urllib.request`, `json`, `base64`, `hashlib`, `subprocess` with `shell=False`) — zero new dependencies.
- **Credential resolution (only required for remote writes; public repo reads work without auth):**
  1. Env vars: `QURIA_GITHUB_TOKEN`, `GITHUB_TOKEN`, `GH_TOKEN`
  2. `git credential fill` (`host=github.com`, `protocol=https`, non-interactive `GCM_INTERACTIVE=never`, 10s timeout)
  3. `gh auth token` (if `gh` CLI is installed and authenticated, 10s timeout)
  - Never print/log token values; redact from any error strings.
- **Rate-limit friendly read checks:** Persist `ETag` per directory check in `_work/quria_serif/github_tl_state.json` (`If-None-Match` -> `304 Not Modified` costs 0 core rate-limit quota).

#### C3. Translation Batch & GitHub MCP Prompt Generator (`src/quria/modules/serif/tl_sync.py`)
- Reuses the proven schema from `_work/quria_serif/tl_workspace/` (`batches_in/*.csv`, `batches_out/*_out.csv`):
  - **Input batch (`<path_prefix>/batches_in/YYYY-MM-DD_<batch_id>.csv`):**
    `filename,unit_id,variant,variant_label,character,character_jp,jp_dimensions,jp_text`
  - **Expected output batch (`<path_prefix>/batches_out/YYYY-MM-DD_<batch_id>_out.csv`):**
    `filename,en_text,lore_notes`
- **Export / Dispatch flow (`quria serif tl-export` + GUI "Request Translation (GitHub MCP)"):**
  1. Collects all `UNMAPPED_TEXT` rows that have `jp_text` (or offers to run Local OCR first if any unmapped rows lack `jp_text`).
  2. Builds the input batch CSV locally under `_work/quria_serif/tl_batches/batches_in/`.
  3. If GitHub auth is available and `--push` / GUI checkbox is checked, commits the input batch directly to `<repo>` (`<path_prefix>/batches_in/...`) via GitHub Contents API and pins the exact commit SHA URL. If offline/unauthenticated, falls back cleanly to local CSV + inline/ready-to-commit instructions.
  4. Generates a concise, self-contained **GitHub MCP Translation Prompt** (copied to clipboard + shown in a copyable dialog in GUI):
     - Points directly to the committed `batches_in/...` file in `<repo>` (or inlines small batches <= 20 rows as fallback).
     - Points to `<glossary_repo>` `docs/glossary/glossary.json` and character context rules (canonical names, honorifics, single-line banner length awareness, preserve `♪`/`★`/`♥`).
     - Instructs the AI to commit the finished CSV directly to `<repo>` at `<path_prefix>/batches_out/YYYY-MM-DD_<batch_id>_out.csv` with exact columns `filename,en_text,lore_notes` via GitHub MCP (`create_or_update_file`).

#### C4. Auto-Detect & Import Newly Translated Text from GitHub (`quria serif tl-sync` + GUI Banner)
- **Check (`quria serif tl-check [--json]` + non-blocking GUI startup check when `github_tl.enabled` is true):**
  - Lists `<path_prefix>/batches_out/*.csv` on `<repo>@<branch>`.
  - Compares each file's Git blob `sha` against `_work/quria_serif/github_tl_state.json`.
  - Downloads only new/updated CSV blobs, validates every row (`filename` parses via `CHARA_SERIF_RE`, `en_text` non-empty, `not contains_japanese_script(en_text)`), and filters to rows that actually fill an unmapped/missing EN entry (or differ from current text).
  - Surfaces a clean status indicator / banner in GUI: *"GitHub TL: X new Serif translations detected (`2026-12-27_..._out.csv`) — [Import Translations]"*.
- **Import (`quria serif tl-sync --apply` + GUI 1-click button):**
  - Merges validated rows into `serif_overrides.json` (and optionally updates configured `serif_dictionary` if CSV) without overwriting existing manual edits unless `--force` is specified.
  - Records imported blob SHA + row count in `_work/quria_serif/github_tl_state.json` so subsequent checks report `0 new` (idempotent).
  - Invalidates stale Serif reviews/previews cleanly (same pattern as PR #10) and leaves **Run Pipeline** ready so the user sees the newly rendered drafts immediately on next click (or offers a 1-click **Import & Run Pipeline** option).

#### C5. Verification for PR C
- Deterministic offline unit tests (mocked HTTP/GitHub API) covering: batch CSV generation, MCP prompt generation (with pinned SHA URL), `ETag`/`304` handling, detection of new/updated `batches_out/*.csv`, rejection of malformed/Japanese-script rows, non-destructive merge into `serif_overrides.json`, idempotent second check, and credential redaction.
- Real end-to-end smoke test on Windows using a disposable test batch under `ImaterialC/A` (or local mocked server + live read-only check against `ImaterialC/A`): export -> detect -> import -> `quria run --module serif --render-drafts` -> confirm draft PNG rendered cleanly without manual typing.

---

## 4. Open Design Decisions for Owner Sign-Off (Before Dispatching Any Agent)

1. **GitHub Translation Board Repo:** Is `ImaterialC/A` under `Quria/SerifTL/` (`batches_in/` and `batches_out/`) the right default location for Serif translation batches, or do you prefer storing them inside `ImaterialC/Quria-Texture-Studio` or another repo?
2. **Import Destination:** When Quria imports newly translated Serif rows from GitHub, should they merge into **`serif_overrides.json`** (always active, zero config change) or directly append to **`serif_master.csv`** (`sources.serif_dictionary`), or both?
3. **Drag-and-Drop Scope in PR A:** Confirm whether you want **both** directions: dragging PNGs **out** of Quria preview panels (into browser/Photoshop/Explorer) AND dragging files/folders **into** Quria (source pickers + PNG locate + CSV import).
4. **Execution Order:** Proceed sequentially **PR A -> PR B -> PR C** (recommended so GUI usability + DB mismatch + `NO_METADATA` fix land first, then OCR, then GitHub MCP loop), with Chores Agent authorized for full verify + commit + push + PR + merge + cleanup on each green PR?
