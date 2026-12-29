# Dialogue Preview 2-Mode Bottom-Anchored — Test & Chores Report

- **Date:** 2026-12-29
- **Feature Commit:** `f5c3d4f0` (`feat(ui): redesign Preview with bottom-anchored fixed-size Split and 3-condition Legacy fallback`)
- **Test / N-4 Commit:** `c425f4e0` (`test(ui): add 2-mode Preview live Tk suite and refresh symbol index`)
- **Pushed Target:** `origin/main` (`083b2032..c425f4e0`, fast-forward)
- **Cleanup:** Removed worktree `D:\Misora-Editor-preview-2mode` and deleted branch `fix/preview-2mode-bottom-anchored`. Local `D:\Misora-Editor` `main` (`4985237d`, 4 unrelated Story reset/recovery commits ahead of `083b2032`) was preserved untouched and not pushed.

## Test Results (Windows 11 / Python 3.12.10 / Tk 8.6 / `PYTHONDONTWRITEBYTECODE=1` / `-B -W error::SyntaxWarning`)

| Suite | Result |
|---|---|
| All 48 CI Headless Suites (`.github/workflows/ci-headless.yml`) | **PASS** (`644` run, `6` skipped, `0` fail, `0` error, `35.136s`) |
| `tests.test_preview_2mode_live_tk` (new) | **PASS** (`4/4` OK — fixed `820x134` frame never shrinks, game-accurate colors, zero `♪`, live `Actor:` → nameplate sync, raised z-order, bottom-anchored Mode 1 Split, 3-condition Mode 2 Legacy fallback & caret/selection restore, live `CHANGE_WINDOW`/`TEXT_SIZE`/`Q-18` Ruby parity) |
| `tests.test_p3_s18_game_preview` | **PASS** (`3/3` OK — updated `cstyle_*` check to calibrated `_preview_px` & 2-mode cycle) |
| `tests.test_v15_s03_all_script_preview_paste` (`test_probe_3`) | **PASS** (updated explicit `set_preview_mode("off")` return-to-editor step) |
| `tests.test_v15_s09_core_fixes_54d` (`test_probe_5`, `test_probe_5b`) | **PASS** (`2/2` OK) |
| `tests.test_v15_s10_all_script_quick_edit` (`test_probe_4`) | **PASS** (updated header title expectation for Split/Full) |
| `tests.test_v15_s11c_quick_edit_unified` (`test_probe_4`) | **PASS** |
| `tests.test_v15_s11e_polish_splash_menu_tooltips` (`test_probe_1`) | **PASS** (updated Split keeps editor packed; Legacy hides `gd_editor_viewport` / unmaps `clean_editor_row` & `clean_scroll_x`) |
| `tests.test_t01_empty_state_overlay` | **PASS** |
| `tests.test_pa02b_live_tk` | **PASS** (`7/7` OK) |
| `tests.test_v161_theme_live_tk` | **PASS** |
| `tests.test_v154_adv_live_tk` | **PASS** (`8/8` — `test_07` flaked once on picker focus in batched run, passed `1/1` in isolation) |
| `tools/generate_symbol_index.py` + `--check` (N-4) | **CHECK PASS** |
| `.pyc` count check | **0** new `.pyc` files |

## Pre-Existing Baseline Note (Out of Scope, Unmodified)

- `tests.test_v15_s11b_scanner_save_preview.TestV15S11bScannerSavePreview.test_probe_3_dialogue_preview_has_zero_red_blocks_while_editor_keeps_markers` line 562 expects red `line_overflow` on a 60-digit line (`"1234567890" * 6`), which is pre-existing baseline debt from the `s23-normal` `57/60d` calibration (`tier2` amber highlights `4.57..4.60`, `vert` underlines `4.0..4.60`, red starts past `60d`). Left unmodified to keep this task strictly scoped.
