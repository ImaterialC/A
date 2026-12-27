# Implementation Plan (Rev 2 — Tempered) — Quria GUI Usability, Local OCR Integration & GitHub MCP Translation Loop

- **Date:** 2026-12-27
- **Author:** Lead Project AI (`ImaterialC/Quria-Texture-Studio`)
- **Status:** Rev 2 (Adversarially Tempered against live `v0.1.10` source) — Ready for PR A Execution
- **Baseline:** `ImaterialC/Quria-Texture-Studio` `main` @ `6386a41c6e34d87e95b01668f85d262f033166cf` (`v0.1.10`)
- **Related Repos:** `ImaterialC/A` (shared coordination & `Quria/SerifTL/` translation board), `ImaterialC/PriconneRe-TL` (canonical glossary & active patch tree), `ImaterialC/Kyouka-Asset-Explorer-Beta` (`v1.0.148` Master DB & JP texture sync)

---

## 1. Tempering Changelog (v1 -> Rev 2)

Adversarial review of Draft v1 (`c2bb348b`) against verified `v0.1.10` source (`jp_check.py`, `jp_sources.py`, `widgets.py`, `main_window.py`, `serif/module.py`, `serif/text_resolver.py`) uncovered five concrete flaws now resolved in Rev 2:

1. **Silent DB Mismatch & Unsaved-Config Revert (`jp_check.py` / `main_window.py`):** In `v0.1.10`, `check_target()` raises `CheckError` before `JPCheck` records Kyouka's `db_path`, so the GUI cannot offer a 1-click DB switch; additionally, editing `sources.master_db` without clicking `Save config.json` silently reverts to stale `master.db` on next launch. Rev 2 records `kyouka_db_path` on mismatch, exposes a 1-click **`Switch to Kyouka DB`** action (saving `config.json` cleanly when confirmed), passively detects `<master_db.parent>/kyouka_asset_explorer.py` when `kyouka_sync.root` is empty, and shows an unsaved-config marker (`Save config.json *`).
2. **`CheckerboardImageWidget` Missing File Path & Drag-In/Out Decoupling (`widgets.py`):** `CheckerboardImageWidget` in `v0.1.10` does not retain `self._path`, and Draft v1 prematurely coupled CSV translation import into PR A before PR C's validator exists. Rev 2 stores `self._path` cleanly on `CheckerboardImageWidget`, keeps PR A focused on rock-solid **Show Location**, **Drag-Out PNG**, **Drag-In on `SourcePickerRow`**, and **Drag-In PNG row-locate** on `QuriaMainWindow`, and places CSV/JSON translation import in one unified path in PR B/C.
3. **Local OCR Runtime Discovery & Active Dictionary Protection (PR B):** The local OCR tool bloating `D:\Quria-Texture-Studio` may live in a separate `.venv` or standalone folder rather than Quria's main Python interpreter, and `config.json` actively points `serif_dictionary` at `_work/quria_serif/serif_master.csv`. Rev 2 mandates local disk + `_work/quria_serif/run_serif_ocr.py` inspection first, supports both in-process and isolated subprocess OCR backends, and explicitly protects `serif_master.csv` during any `_work/` bloat cleanup.
4. **Zero-Auth GitHub MCP Workflow (PR C):** Local `gh` may be unauthenticated on Windows. Rev 2 makes **GitHub MCP translation requests work even with zero local GitHub token**: if a token is available, Quria commits `batches_in/<batch>.csv` to `ImaterialC/A` and pins the SHA URL; if no token is present, Quria saves the CSV locally and inlines the untranslated rows directly in the generated GitHub MCP prompt while instructing the AI to commit `batches_out/<batch>_out.csv` to `ImaterialC/A`. Public read/import (`batches_out/*.csv`) works unauthenticated with `ETag`/`304`.
5. **`serif_overrides.json` vs `serif_dictionary` Lifecycle Bug (PR B/C):** In `src/quria/modules/serif/module.py`, `override = (text_res.source == "serif_override" and text_res.resolved)` forces an already-installed `Re_Image/` asset back into `BUCKET_SPECIAL_STYLE` on subsequent runs, whereas `serif_dictionary` cleanly settles into `BUCKET_EXISTING` once promoted. Rev 2 routes OCR JP transcriptions and imported GitHub translations into the configured `serif_dictionary` CSV (creating/wiring a canonical CSV if unset), reserving `serif_overrides.json` strictly for deliberate manual replacements.

---

## 2. Hard Invariants & Guardrails (Non-Negotiable)

- **Dependency hygiene:** Core + CLI depend ONLY on Python 3.10+ stdlib and `Pillow>=10.0.0`. `PySide6>=6.6.0` remains optional `[gui]`. Local OCR remains strictly optional (never required by offline CI `unit-tests` or `gui-smoke`).
- **Provenance protection:** `Manual/` is strictly read-only across all operations; `Global/` is read-only during `run` and strict add-only during `promote`. OCR, drag-and-drop, and GitHub translation imports NEVER write directly into `Global/`, `Manual/`, `Re_Color/`, `Re_Fit/`, or `Re_Image/`.
- **UNMAPPED_TEXT guardrail:** Imported translations containing raw Japanese script (`contains_japanese_script()`), empty `en_text`, invalid filenames, or control characters are rejected before writing to any dictionary/override file.
- **Zero secrets in config/logs:** Never store GitHub tokens in `config.json` or log them. Resolve optional write tokens dynamically at runtime (`QURIA_GITHUB_TOKEN`, `GITHUB_TOKEN`, `GH_TOKEN`, non-interactive `git credential fill`, `gh auth token`).
- **Version governance:** Never manually edit `src/quria/version.py` or `.github/version-bumps.log` in feature/fix PRs (post-merge Actions handles `z+1` bumps).

---

## 3. Phased Delivery Sequence (3 Sequential PRs)

---

### PR A — GUI Usability, Drag-and-Drop, Show Location & UX Bug Fixes (`v0.1.11`)

Zero new dependencies; fixes every immediate desktop UX blocker verified on `main@6386a41c`.

#### A1. Master DB Mismatch 1-Click Switch & Kyouka Auto-Detect (`core/jp_check.py`, `gui/jp_sources.py`, `gui/main_window.py`)
- Add `kyouka_db_path: str | None = None` to `JPCheck` (`core/jp_check.py`). Populate it from Kyouka's validated absolute `db_path` response *before* `check_target()` raises on mismatch, and record a clear warning showing both paths.
- In `JPSourceBar` (`gui/jp_sources.py`):
  - When `report.kyouka_db_path` is present and differs from `config.sources.master_db`, display a prominent **`Switch to Kyouka DB`** button alongside the warning. Clicking it updates `row_master_db` to `report.kyouka_db_path`, syncs config, saves `config.json` (when `config.config_path` is set), refreshes preflight, and re-runs `Check JP sources`.
  - When `kyouka_sync.root` is empty, check passively if `sources.master_db.resolved_local_path(...).parent / "kyouka_asset_explorer.py"` exists as a regular file; if so, offer a 1-click **`Use detected Kyouka folder`** button (never mutating config without click).
- Unsaved-config indicator: mark **`Save config.json *`** whenever source/setting fields diverge from the last loaded/saved `config.json` snapshot, clearing the `*` upon save.

#### A2. `NO_METADATA` Override Guardrail (`gui/main_window.py`)
- In Serif mode, when the selected row has `dec.mapping_status == "NO_METADATA"`:
  - Do NOT silently accept and save text into `serif_overrides.json` that `SerifTextureModule.run()` will ignore (`if record is None and source is None: continue`).
  - Disable/guard override submission with a clear message telling the user why (`Unit <uid> is not in the currently selected Master DB`) and pointing them to **`Switch to Kyouka DB`** / **`Update JP sources`** + **`Run Pipeline`**.

#### A3. Right-Click "Show Location" & "Copy Path" (`gui/widgets.py`, `gui/main_window.py`)
- Add a cross-platform helper `reveal_in_file_manager(path: Path) -> bool` in `src/quria/gui/widgets.py`:
  - Windows (`os.name == "nt"`): `subprocess.Popen(["explorer", f"/select,{resolved}"])` when `resolved.is_file()`, or `subprocess.Popen(["explorer", str(resolved)])` for an existing directory (falling back to `resolved.parent` if the file was deleted).
  - macOS: `subprocess.Popen(["open", "-R", str(resolved)])`.
  - Linux/other: `QDesktopServices.openUrl(QUrl.fromLocalFile(str(resolved.parent if resolved.is_file() else resolved)))`.
- Attach `Qt.ContextMenuPolicy.CustomContextMenu` to:
  1. **Pipeline table (`self.table`):** Right-click menu exposes **Show JP Source Location**, **Show Staged / Product Location** (if `output_path` exists), **Show Active EN Location** (if `active_en_path` exists), **Show Global Reference Location** (if `reference_path` exists), and **Copy Path / Copy Filename**.
  2. **QC table (`self.qc_table`):** Exposes **Show JP / Original Location** and **Show Generated Candidate Location**.
  3. **`CheckerboardImageWidget` (all preview panes):** Store `self._path: Optional[Path]` in `set_image_path()` and expose right-click **Show Location in Explorer** and **Copy Image Path** when `self._path` exists.

#### A4. Two-Way Drag-and-Drop (`gui/widgets.py`, `gui/main_window.py`)
- **Drag OUT from `CheckerboardImageWidget`:** Record left-button press position; once pointer movement exceeds `QApplication.startDragDistance()` while `self._path` is an existing file, start a `QDrag` with `QMimeData.setUrls([QUrl.fromLocalFile(str(self._path.resolve()))])` (and scaled preview pixmap if available). Never interfere with right-click context menu.
- **Drag IN on `SourcePickerRow`:** Enable `setAcceptDrops(True)` on `SourcePickerRow`; accept local file URLs matching `is_dir` (directory for folder pickers, file for file pickers), populate `local_edit`, and emit `changed`.
- **Drag IN on `QuriaMainWindow`:** Enable `setAcceptDrops(True)` for dropped `.png` files matching `chara_name_*.png` or `chara_serif_*.png`: locate the matching decision in `self.decisions` (resetting active bucket/search filter to `ALL` if needed), select its row, and focus it in the preview. If no run is loaded or filename is not found, log a clear status message without crashing.

#### A5. Acceptance Criteria (PR A)
- Offscreen PySide6 tests covering: `JPCheck.kyouka_db_path` + `Switch to Kyouka DB` button/action, passive Kyouka folder detection, `NO_METADATA` override block, `CheckerboardImageWidget` `_path` retention + drag MIME helper + context menu entries, `SourcePickerRow` drop validation (file vs dir), and `QuriaMainWindow` PNG drop row selection.
- Real Windows GUI verification: Explorer `/select,` highlights exact PNG on right-click; drag PNG out of preview into Explorer/desktop works; dropping `master_cdb_derived.db` onto Master DB row updates and triggers `Save config.json *`; switching to `master_cdb_derived.db` resolves `142001`/`142101` out of `NO_METADATA`.

---

### PR B — Official Local OCR Integration & Workspace Bloat Audit (`v0.1.12`)

Turns the existing local OCR tooling (`_work/quria_serif/run_serif_ocr.py` + local OCR runtime) into an official, repeatable Quria CLI + GUI feature while auditing disk bloat safely.

#### B1. Mandatory Local Discovery Pre-Check (Before Coding PR B)
Inspect on the local workstation (`D:\Quria-Texture-Studio`):
1. Read `_work/quria_serif/run_serif_ocr.py` and `_work/quria_serif/audit_serif_ocr.py` to confirm exact OCR engine, preprocessing, symbol cleanup, and interpreter/venv used.
2. Measure top disk consumers inside `D:\Quria-Texture-Studio` (distinguishing active `serif_master.csv`, legacy committed `_work/` logs/temp folders, and local OCR packages/model weights).

#### B2. Pluggable Local OCR Service (`src/quria/modules/serif/ocr.py`)
- Implement a clean, optional OCR engine interface supporting both:
  - Direct in-process Python backend (when the detected OCR package is importable in Quria's interpreter), AND
  - Isolated subprocess backend (`shell=False`, `-X utf8`, JSON stdout) when OCR lives in a dedicated local venv or tool path configured under `ocr` in `config.json` (with auto-detection of the local installation).
- Reuse the proven Serif banner preprocessing (alpha compositing on optimal matte background, tight crop/pad, Japanese text recognition, punctuation/symbol normalization `♪`/`★`/`♥`/`…`/`—`).
- **Incremental default:** Target ONLY current `UNMAPPED_TEXT` Serif PNGs missing `jp_text` (or explicit `--ids` / selected GUI rows).
- **Auto-resolve before stopping:** Immediately run `SerifTextResolver` (`jp_to_en` + `Text/Character/*.txt`) on each OCR'd line; any verified EN match resolves automatically.
- **Safe persistence:** Write newly OCR'd `jp_text` (and any auto-resolved `en_text`) non-destructively into the configured `serif_dictionary` CSV (`serif_master.csv` or default `serif_dictionary.csv` if unset — never overwriting existing `en_text` or deleting unrelated rows), keeping `serif_overrides.json` clean for deliberate manual overrides.

#### B3. CLI & GUI Integration (`src/quria/cli/main.py`, `src/quria/gui/main_window.py`)
- **CLI:** `quria serif ocr --config config.json [--ids 142001,142101] [--overwrite-jp] [--json]`
- **GUI (Serif mode):**
  - Add **`Run Local OCR`** button in Serif toolbar (runs in background `TaskWorker`, logs progress, refreshes table `JP Text` column).
  - Add **`OCR This Image`** button inside `SerifOverrideDialog` to auto-fill the JP transcription box for a single banner on demand.

#### B4. Safe Disk Bloat Cleanup
- Document exact MB breakdown of `D:\Quria-Texture-Studio` in the PR B report.
- Remove obsolete committed `_work/` historical logs/temp runs from Git (`_work/pr2-*`, `_work/*.log`, `_work/revision_name_serif`) while **explicitly preserving** `_work/quria_serif/serif_master.csv` (or migrating only with explicit config continuity) and leaving local OCR model caches untouched unless explicitly authorized.

#### B5. Acceptance Criteria (PR B)
- Offline unit tests (mocked OCR backend) covering RGBA matte preprocessing, JP normalization, `Text/Character/*.txt` auto-match, non-destructive CSV merge, and graceful "OCR not installed" diagnostics.
- Real Windows smoke on the 6 Christmas Serif PNGs (`142001*`, `142101*`): `quria serif ocr` and GUI **`Run Local OCR`** accurately extract JP text (including `えっへん！ ミミ隊長におまかせあれ♪`) in seconds with zero mutations to `Alpha/Serif/`.

---

### PR C — GitHub MCP Translation Request Generator & Auto-Detect Import (`v0.1.13`)

Closes the end-to-end Serif localization loop with zero dependence on a single chat session and full support for any GitHub-MCP-capable AI.

#### C1. Portable Config (`src/quria/core/config.py`, `default_config.json`, `config.example.json`)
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
*(Zero tokens stored in config; `enabled: false` by default in portable starter config.)*

#### C2. Stdlib GitHub Adapter (`src/quria/core/github_tl.py`)
- Pure stdlib (`urllib.request`, `json`, `base64`, `subprocess` with `shell=False`, bounded timeouts).
- **Read path (zero auth required for public repos like `ImaterialC/A`):** Lists `<path_prefix>/batches_out/*.csv` using `ETag` / `If-None-Match` cached in `_work/quria_serif/github_tl_state.json` (`304 Not Modified` costs 0 API quota).
- **Optional write path (for pushing `batches_in/*.csv`):** Resolves token dynamically (`QURIA_GITHUB_TOKEN` -> `GITHUB_TOKEN` -> `GH_TOKEN` -> non-interactive `git credential fill` -> `gh auth token`), redacting secrets from all logs/errors.

#### C3. Batch Export & GitHub MCP Prompt Generator (`src/quria/modules/serif/tl_sync.py`)
- **Input batch schema (`batches_in/YYYY-MM-DD_<batch_id>.csv`):**
  `filename,unit_id,variant,variant_label,character,character_jp,jp_dimensions,jp_text`
- **Output batch schema (`batches_out/YYYY-MM-DD_<batch_id>_out.csv`):**
  `filename,en_text,lore_notes`
- **Zero-Auth Resilient Dispatch (`quria serif tl-export` + GUI "Request Translation (GitHub MCP)"):**
  1. Collects all `UNMAPPED_TEXT` rows with `jp_text` (if any lack `jp_text`, offers to run **Local OCR** first).
  2. Writes local input CSV under `_work/quria_serif/tl_batches/batches_in/`.
  3. **With GitHub write token:** Commits `batches_in/<batch>.csv` directly to `<repo>@<branch>` and builds a compact **GitHub MCP prompt** linking the exact pinned commit URL.
  4. **Without local token (Zero-Auth Fallback):** Builds a self-contained **GitHub MCP prompt** that inlines the CSV rows directly (for batches `<= 100` rows; warns cleanly if larger) AND instructs the AI to commit the finished CSV via GitHub MCP (`create_or_update_file`) directly to `<repo>` (`branch="<branch>"`) at `<path_prefix>/batches_out/YYYY-MM-DD_<batch_id>_out.csv`.
  5. Prompt always embeds exact canonical glossary pointer (`<glossary_repo>` `docs/glossary/glossary.json`), single-line banner length guidance, symbol retention (`♪`, `★`, `♥`), and strict CSV column rules. Copies to clipboard and displays in a clean copyable modal in GUI.

#### C4. Auto-Detect & Import Newly Translated Text from GitHub (`quria serif tl-check`, `quria serif tl-sync` + GUI)
- **Check (`quria serif tl-check [--json]` + non-blocking GUI check when `github_tl.enabled` is true):**
  - Checks `<path_prefix>/batches_out/*.csv` on `<repo>@<branch>` against previously imported `(path, blob_sha)` records in `_work/quria_serif/github_tl_state.json`.
  - Downloads only new/updated CSV blobs, validates every row strictly (`CHARA_SERIF_RE`, non-empty `en_text`, `<= 300` chars, single-line normalized, zero control chars, **zero Japanese script**), and counts net-new/changed translations.
  - Surfaces actionable status banner in GUI: *"GitHub TL: X new Serif translation(s) ready (`<file>`) — [Import Translations]"*.
- **Import (`quria serif tl-sync --apply` + GUI 1-click button + local CSV drag-in fallback):**
  - Merges validated translations into the configured `serif_dictionary` CSV (preserving existing `en_text` unless `--force` is passed) and records imported blob SHAs in `github_tl_state.json` (idempotent second check = 0 new).
  - Also supports importing a local `*_out.csv` file directly (drag-in or file picker) through the exact same validator.
  - Invalidates stale Serif reviews/previews and offers 1-click **`Run Pipeline`** immediately (never auto-promoting to `PriconneRe-TL`).

#### C5. Acceptance Criteria (PR C)
- Deterministic offline unit tests (mocked GitHub API) covering: batch CSV generation, both Token-Push and Zero-Auth Inline GitHub MCP prompt generation, `ETag`/`304` caching, new/updated `batches_out/*.csv` detection, rejection of Japanese-script/malformed rows, non-destructive dictionary merge, idempotent re-check, and secret redaction.
- Real Windows end-to-end smoke: export `142001`/`142101` prompt -> verify live read-only detection against `ImaterialC/A` `Quria/SerifTL/batches_out/` -> import into disposable `serif_master.csv` -> `quria run --module serif --render-drafts` renders all 6 PNG drafts cleanly with 0 manual typing.
