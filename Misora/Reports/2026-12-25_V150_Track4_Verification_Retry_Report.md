# v1.5.0 Track 4 verification retry

2026-12-25 · Windows 11, Python 3.12.10. [Misora-Editor main](https://github.com/ImaterialC/Misora-Editor/commit/40033c80d4bab3dafdc13222ea0a8d2ef627c0a5) was pushed at `40033c80d4bab3dafdc13222ea0a8d2ef627c0a5`. The branch was already main. Internal version remains `1.4.15.38`.

The PA-02b live test now checks both Paths and MTL buttons inside their scroll canvases. Its grid and teardown assertions remain in place. The resolved test debt entry was updated. No production code changed in this retry.

## Verification

All Python runs used `-B -W error::SyntaxWarning` and `PYTHONDONTWRITEBYTECODE=1`.

| Gate | Result |
|---|---|
| Step A BOM-safe compile | `COMPILE PASS: 232 tracked Python files (utf-8-sig, in-memory)` |
| Rule 22 | `RULE 22 PASS: tkinter and UnityPy not loaded` |
| Standalone UI imports | `STANDALONE UI PASS: no misora or default Tk root` |
| 43 Step D suites | `Ran 456 tests in 32.534s` · `OK (skipped=2)` · 454 PASS / 2 SKIP / 0 FAIL / 0 ERROR |
| N-4 generator and check | `WROTE: docs/architecture/MISORA_SYMBOL_INDEX.md` · `CHECK PASS: docs/architecture/MISORA_SYMBOL_INDEX.md` |

The two skips were non-Windows token persistence and optional CDN smoke (`MISORA_CDN_ROOT` unset). MOD-03, 06, 07 and 11 locks and the requested headless contracts passed.

| Live Tk module | PASS | SKIP | FAIL | ERROR | Output |
|---|---:|---:|---:|---:|---|
| `tests.test_v15_track4_live_tk` | 6 | 0 | 0 | 0 | `Ran 6 tests in 30.490s` · `OK` |
| `tests.test_p3_s05_treeview_csif` | 4 | 0 | 0 | 0 | `Ran 4 tests in 11.554s` · `OK` |
| `tests.test_p3_s14_toolbar_search_ui` | 5 | 0 | 0 | 0 | `Ran 5 tests in 26.521s` · `OK` |
| `tests.test_p3_s15_selection_drawer_open` | 4 | 0 | 0 | 0 | `Ran 4 tests in 23.065s` · `OK` |
| `tests.test_pa02b_live_tk` | 7 | 0 | 0 | 0 | `Ran 7 tests in 49.751s` · `OK` |
| `tests.test_v15_s11b_scanner_save_preview` | 6 | 0 | 0 | 0 | `Ran 6 tests in 34.883s` · `OK` |
| `tests.test_v15_s11e_polish_splash_menu_tooltips` | 9 | 0 | 0 | 0 | `Ran 9 tests in 49.468s` · `OK` |

## Hygiene

Zero tracked `.pyc` files, 106 pre-existing local cache files preserved, zero icon changes. `PROJECT_STATE.md` is 6768 bytes and `AGENTS.md` is 5093 bytes. Step D remains at 43 suites. `git diff --check` passed. Native 125% DPI and Explorer drag-and-drop remain pending manual QA.

Changed `tests/test_pa02b_live_tk.py` and `docs/project/TEST_DEBT.md`. Roll back by reverting the linked commit.
