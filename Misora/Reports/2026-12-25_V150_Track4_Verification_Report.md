# v1.5.0 Track 4 verification

2026-12-25 · Windows 11, Python 3.12.10 · baseline `417c40f028bbe48bf9b1f7e55639a9c1a58aacb4`.

Source commit `76b2bc7266702780ffe754573a304de703f6d981` and index commit `3b33490f85bd36a373324c4663bf31594f06bd6e` were pushed to [Misora-Editor main](https://github.com/ImaterialC/Misora-Editor/commit/3b33490f85bd36a373324c4663bf31594f06bd6e). The work was already on `main`. Internal version remains `1.4.15.38`.

## Verification

All Python commands used `python -B -W error::SyntaxWarning` with `PYTHONDONTWRITEBYTECODE=1`.

| Command or gate | Result |
|---|---|
| Workflow Step A, BOM-safe in-memory compile | `COMPILE PASS: 228 tracked Python files (utf-8-sig, in-memory)` before commit, 4 new files also compiled; after commit `COMPILE PASS: 232 tracked Python files (utf-8-sig, in-memory)` |
| Import `core`, `core.setup_wizard`, `core.bundle_import` | `RULE 22 PASS: tkinter and UnityPy not loaded` |
| Import the four specified UI modules | `STANDALONE UI PASS: no misora or default Tk root` |
| `-m unittest -v` with the 43 suites in [Step D](https://github.com/ImaterialC/Misora-Editor/blob/main/.github/workflows/ci-headless.yml) | `Ran 456 tests in 33.873s`, `OK (skipped=2)` · 454 PASS / 2 SKIP / 0 FAIL / 0 ERROR |
| `tools/generate_symbol_index.py` then `--check` | `WROTE: docs/architecture/MISORA_SYMBOL_INDEX.md`, `CHECK PASS: docs/architecture/MISORA_SYMBOL_INDEX.md` · rechecked after index commit |

The Step D run included MOD-03, 06, 07 and 11 AST locks, PA-02b headless, MeCab Ruby and Glossary desktop preferences. All passed. Skips were non-Windows token persistence and optional CDN smoke (`MISORA_CDN_ROOT` unset).

### Live Tk

Each module ran with `-m unittest -v` in its own process.

| Module | PASS | SKIP | FAIL | ERROR | Output |
|---|---:|---:|---:|---:|---|
| `tests.test_v15_track4_live_tk` | 6 | 0 | 0 | 0 | `Ran 6 tests in 34.503s` · `OK` |
| `tests.test_p3_s05_treeview_csif` | 4 | 0 | 0 | 0 | `Ran 4 tests in 14.633s` · `OK` |
| `tests.test_p3_s14_toolbar_search_ui` | 5 | 0 | 0 | 0 | `Ran 5 tests in 25.168s` · `OK` |
| `tests.test_p3_s15_selection_drawer_open` | 4 | 0 | 0 | 0 | `Ran 4 tests in 21.881s` · `OK` |
| `tests.test_pa02b_live_tk` | 6 | 0 | 1 | 0 | `Ran 7 tests in 48.312s` · `FAILED (failures=1)` |
| `tests.test_v15_s11b_scanner_save_preview` | 6 | 0 | 0 | 0 | `Ran 6 tests in 45.675s` · `OK` |
| `tests.test_v15_s11e_polish_splash_menu_tooltips` | 9 | 0 | 0 | 0 | `Ran 9 tests in 53.437s` · `OK` |

The sole failure is the documented [TEST_DEBT E.4](https://github.com/ImaterialC/Misora-Editor/blob/main/docs/project/TEST_DEBT.md) `test_04_options_modal_preview_font_stability_grid_layout_and_zero_teardown_leaks`. It expected at least three direct grid buttons in MTL and found zero. The same test and assertion failed on the isolated baseline. The Paths fixture was updated to traverse the new scroll canvas before checking the existing MTL assertion. The new Track 4 keypad fixture exercises the registered keypad binding through Return because synthetic keypad events did not dispatch on this Windows Tk installation.

## Hygiene and scope

`git ls-files '*.pyc'` returned 0. The 106 pre-existing local cache files were preserved. No `assets/icons` changes. `PROJECT_STATE.md` is 6768 bytes and `AGENTS.md` is 5093 bytes. Step D still has 43 suites. `git diff --check` passed. Native 125% DPI visual checks and real Explorer drag-and-drop remain pending in Manual QA.

Added `core/bundle_import.py`, `core/setup_wizard.py`, `ui/dialogs/setup_wizard.py`, `tests/test_v15_track4_live_tk.py`.

Modified `core/script_codec.py`, `misora.py`, `ui/dialogs/common.py`, `ui/dialogs/options_modal.py`, `ui/subtitle_editor.py`, `ui/mixins/chrome.py`, `ui/mixins/panels.py`, `ui/mixins/shell_integration.py`, `tests/test_bugfix_w1b_replace_undo_save_kernel.py`, `tests/test_bugfix_w3a_ui_shell_codec.py`, `tests/test_pa02b_headless_contract.py`, `tests/test_pa02b_live_tk.py`, `PROJECT_STATE.md`, `docs/architecture/ARCHITECTURE.md`, `docs/architecture/MISORA_SYMBOL_INDEX.md`, `docs/project/MILESTONES.md`, `docs/project/MANUAL_QA.md`.

Rollback by reverting the index and source commits in reverse order, then regenerate N-4 if indexed source changes.
