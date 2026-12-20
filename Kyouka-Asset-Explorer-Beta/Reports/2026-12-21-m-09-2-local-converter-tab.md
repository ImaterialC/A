# M-09 PR 2 — Offline Converter tab extraction (`LocalConverterTab`)

[HANDOFF: READY FOR TESTING & CHORES]

Branch `refactor/m-09-2-local-converter-tab` based on `main` @ `56c68403ce894434a5a9406745e7c7900ca870e7` (`v1.0.124`), targeting `v1.0.125`.

Commits:
- `20ade09` — `test(gui): characterize Converter tab behavior before M-09.2 extraction`
- `398eeae` — `Extract offline Converter tab controller with immutable request snapshot (M-09.2, v1.0.125)`

## Changes

- **`src/ui/local_converter_tab.py` (new):** Flat UI module importing only stdlib (`dataclasses`, `pathlib`, `tkinter`, `typing`) and `.palette.COLORS`. Defines immutable `LocalConvertRequest` (`paths: tuple[Path, ...]`, trimmed `file_filter`, `overwrite`, 6 conversion flags), `LOCAL_ASSET_FILETYPES`, `CLEAR_LIST_TOOLTIP`, `OVERWRITE_TOOLTIP`, and `LocalConverterTab` (owns all widgets, `_paths: list[Path]`, and 8 Tk vars: 7 `BooleanVar` + 1 `StringVar`). Default dialog helpers resolve `tkinter.filedialog` / `tkinter.messagebox` at call time (`None` defaults) and ignore empty folder cancel (`""`). `submit()` returns `False` on empty queue after calling `notify_empty`, or `True` after emitting `LocalConvertRequest` via `on_submit`. Danger tooltips are emitted through `register_tooltip`.
- **`src/gui.py`:** Direct import of `LocalConvertRequest` and `LocalConverterTab` (`src/ui/__init__.py` untouched). Replaced `self._local_paths`, `_build_tab_local_converter`, `_add_local_files`, `_add_local_folder`, `_clear_local_files`, and `_start_local_convert` with `self._local_converter_tab` and `_dispatch_local_convert(request)`. App retains `RuntimeSettings` copy (`enable_convert=True`), `DownloadMode` string mapping (`"redownload"` / `"skip"`), `targets = list(request.paths)`, `literal=False`, and `_run_in_background()` dispatch (preserving `_closing` silent return and `_busy` `"Task in Progress"` guard). Queue persists after dispatch; `common["Clear List"]` left untouched.
- **`tests/test_local_converter_tab.py` (new):** Commit 1 adds 7 black-box characterization tests verified passing on unmodified `56c68403` and unmodified after extraction. Commit 2 adds 4 standalone callback-only / AST hygiene / no-legacy-app-attribute tests.
- **`tests/test_completion_popup_and_tray.py`:** Subprocess `sys.modules` guard now also imports `src.ui.local_converter_tab` (confirming `PIL`, `pystray`, and `src.gui` stay unloaded; note `src/__init__.py` itself eagerly imports `src.config` and `src.dataminer`).
- **`docs/ledger/DELTA_AND_GUI.md`, `src/__init__.py`, `README.md`, `LEDGER.md`:** Added owning-doc entry for `src/ui/local_converter_tab.py` and bumped version to `1.0.125`.

## Test Focus

- Commit 1 baseline (`56c68403`): `python -m unittest tests/test_local_converter_tab.py -v` — 7 passed (0.926s).
- Post-extraction unmodified Commit-1 suite: 7 passed (0.558s).
- Focused suites (`test_local_converter_tab.py`, `test_preset_capabilities_and_ui.py`, `test_gui_localization.py`, `test_completion_popup_and_tray.py`, `test_progress_telemetry.py`): 99 passed (7.060s).
- `python -m compileall -q src tests`, headless import guard (`src.gui`, `PIL`, `pystray` absent), and `git diff --check`: passed.
- Full discovery (`python -m unittest discover -s tests -q`): 1004 ran, 5 skipped, 1 unrelated pre-existing external-sample failure:
  - `test_story_sample_acceptance.RealStorySampleAcceptanceTests.test_nine_additional_story_prefix_samples_parse_without_modification (sample='0000011.unity3d')`: local file SHA-256 `28ca3161...` != expected `4c6e682d...` (file in local sample dir differs from fixture hash; skips in CI when external sample dir is absent).
- Unverified: interactive native Windows Tk visual check (layout, hover danger tooltips, scrolling) and GitHub Actions Windows + Ubuntu CI on pushed PR head.

## Remaining Chores

- Push `refactor/m-09-2-local-converter-tab`, open PR targeting `main`, and verify exact-head Windows + Ubuntu CI.
- Perform interactive visual hover/layout/scroll check on native Windows Tk if desired for M-09 Checkpoint Review.
- Recalculate `1.0.125` patch bump from live `main` before merging if another PR lands first.
- M-09 Checkpoint Review (stop/go gate before PR 3+ GUI slices).
