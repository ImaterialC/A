# M-09 PR 2 Implementation Plan — Extract Offline Converter Tab (`src/ui/local_converter_tab.py`)

Date: 2026-12-20
Baseline: `ImaterialC/Kyouka-Asset-Explorer-Beta` `main` @ `56c68403ce894434a5a9406745e7c7900ca870e7` (`v1.0.124`)
Branch (proposed): `refactor/m-09-2-local-converter-tab`
Target version (proposed): `1.0.125` (recalculate from live `main` at promotion)
Status: Plan awaiting owner approval (no source changes made)

## Live Baseline Note

The task prompt referenced `main` at `84371258` (`v1.0.123`) with PR #179 open for `1.0.124`. Live `main` and `origin/main` are already at `56c68403ce894434a5a9406745e7c7900ca870e7` (`v1.0.124`) — PR #179 (`M-SKILL-01`) merged on top of PR #178 (`M-09.1`).

## Design Critique & Refinements

1. **Optional injected dialog callbacks (`pick_files`, `pick_folder`, `notify_empty`)**: Default to the exact `filedialog.askopenfilenames`, `filedialog.askdirectory`, and `messagebox.showinfo` calls so production wiring stays minimal while standalone controller tests need zero module-global mocking.
2. **Self-contained danger tooltip constants**: Define `CLEAR_LIST_TOOLTIP` (`"⚠️ Remove the selected local conversion queue. This does not delete source files."`) and `OVERWRITE_TOOLTIP` (`"⚠️ Replace existing converted files. Local source files are always kept."`) in `src/ui/local_converter_tab.py`, avoiding a reverse `tooltip_text_provider` callback back into `src/gui.py`. Leave `common` in `src/gui.py` untouched.
3. **True local state ownership (no attribute mirroring)**: Repo-wide search found zero external references to `_local_paths`, `local_listbox`, `local_*_var`, or `btn_run_local_convert` outside `src/gui.py`. `KyoukaAssetExplorerApp` will keep only `self._local_converter_tab`.
4. **Match PR 1 direct imports**: Import `LocalConvertRequest, LocalConverterTab` directly from `.ui.local_converter_tab` in `src/gui.py`, leaving `src/ui/__init__.py` untouched to keep package imports light.

### Out-of-Scope Pre-Existing Findings

- `src/gui.py:823` has tooltip key `"Run Local Conversion"`, while the button text at `src/gui.py:2735` is `"Start Offline Conversion"`. Preserved as-is.
- `self.notebook` hosts 11 top-level tabs (`Download`, `Preview`, `Explorer`, `Manifests`, `Converter`, `Glossary`, `Failed`, `Spine`, `Settings`, `Metadata`, `Log`), matching `docs/ledger/DELTA_AND_GUI.md:88`.
- `src/dataminer.py` stays untouched.

## Proposed Two-Commit Scope

### Commit 1 — Pre-Move Characterization (`tests/test_local_converter_tab.py`)

Against unmodified `src/gui.py` (`56c68403`), characterize:
- Default option values (`img=True`, `story=True`, `text=True`, `spine=False`, `audio=True`, `video=False`, `overwrite=False`, `file_filter=""`).
- `Add Files...` / `Add Folder...` order, `[FOLDER] ` display prefix, and exact `Path`-equality deduplication.
- Empty submit showing `"Empty List"` info dialog without dispatching.
- Submit snapshot semantics (trimmed filter, `overwrite -> DownloadMode.REDOWNLOAD` / `SKIP`, `enable_convert=True`, 6 toggles, `literal=False`) and post-dispatch list clear / mutation isolation.
- `_set_busy(True)` locking all Converter input controls while leaving `tk.Listbox` readable/scrollable, and `_set_busy(False)` restoring them.
- Background outcomes (`skip`, `failure`, `cancelled`, `complete`) through `_run_in_background` -> `Dataminer.convert_local_files` -> `_on_pipeline_finished`.

### Commit 2 — Extraction & Wiring

- **`src/ui/local_converter_tab.py`**:
  - Flat module importing only stdlib (`dataclasses`, `pathlib`, `tkinter`, `typing`) and `.palette.COLORS`. Zero imports from `src.gui`, `src.config`, `src.dataminer`, `PIL`, or `pystray`.
  - Frozen dataclass `LocalConvertRequest(paths: tuple[Path, ...], file_filter: str, overwrite: bool, convert_images: bool, convert_storydata: bool, convert_text: bool, convert_spine: bool, convert_audio: bool, convert_video: bool)`.
  - `LocalConverterTab` owning widgets, `_paths: list[Path]`, and 7 Tk vars, exposing `frame`, read-only `paths -> tuple[Path, ...]`, `add_files()`, `add_folder()`, `clear_files()`, `build_request()`, and `submit() -> bool`.
- **`src/gui.py`**:
  - Replace `self._local_paths`, `_build_tab_local_converter`, `_add_local_files`, `_add_local_folder`, `_clear_local_files`, `_start_local_convert` with `self._local_converter_tab = LocalConverterTab(...)` and `_dispatch_local_convert(request: LocalConvertRequest)` (copies `RuntimeSettings`, maps `overwrite -> DownloadMode`, passes `targets = list(request.paths)` and `literal=False` to `Dataminer.convert_local_files` via `_run_in_background`).
- **`tests/test_local_converter_tab.py`**:
  - Add standalone callback-only `LocalConverterTab` tests (no `KyoukaAssetExplorerApp`), app integration tests, and AST import-hygiene / localization checks.
- **Version sync (recalculate from live `main` at promotion)**:
  - `src/__init__.py`, `README.md`, `LEDGER.md` -> `1.0.125`.
  - Optional one-line update to `docs/ledger/DELTA_AND_GUI.md`.

## Verification Plan

- Baseline characterization on `56c68403`: `python -m unittest tests/test_local_converter_tab.py -v`
- Post-extraction focused tests: `python -m unittest tests/test_local_converter_tab.py tests/test_preset_capabilities_and_ui.py tests/test_gui_localization.py tests/test_completion_popup_and_tray.py tests/test_progress_telemetry.py -v`
- Full discovery: `python -m unittest discover -s tests -q`
- Compile & import check: `python -m compileall -q src tests` and headless `sys.modules` guard for `src.ui.local_converter_tab`
- `git diff --check`
- Native Windows Tk manual check (layout, danger tooltips, duplicates, empty submit, busy lockout + Listbox scroll, post-dispatch clear)
- Exact-head Windows + Ubuntu CI before merge, then merged `main` CI.

## Open Questions for Owner

1. Confirm direct import in `src/gui.py` (matching PR 1) vs. re-exporting in `src/ui/__init__.py`.
2. Confirm whether to include a one-line owning-doc update in `docs/ledger/DELTA_AND_GUI.md`.
3. Confirm target branch/version bump (`1.0.125` on top of live `main` `56c68403`).
