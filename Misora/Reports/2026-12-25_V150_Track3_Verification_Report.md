# v1.5.0 Track 3 Verification Report

**Date:** 2026-12-25  
**Repository:** `ImaterialC/Misora-Editor`  
**Verified baseline:** `main@5d6df2ad47b5ad4a0d073d7645da95850f5bd793`  
**Delivered main:** `417c40f028bbe48bf9b1f7e55639a9c1a58aacb4`  
**Python:** Windows Python 3.12 (`py -3.12`)  
**Internal version:** `1.4.15.38` (unchanged)

## Verification

| Gate | Result |
|---|---|
| BOM-safe in-memory compile | PASS — 229 tracked and new Python files |
| Rule 22 (`import core` imports neither `tkinter` nor `UnityPy`) | PASS |
| Standalone `ui.dialogs.inject_dialog` import (no `misora`, no Tk root) | PASS |
| Hosted CI Step D suite set | PASS — 43/43 suites; 447 tests, 445 passed, 2 skipped, 0 failures, 0 errors |
| Live Tk requested suites | 31 passed, 1 skipped, 1 documented pre-existing failure, 0 errors (33 total) |
| Paths & Folders live checks | PASS — grid layout, external editor default, browse, tooltip, clear, and reset |
| Track 3 integration checks | PASS — single/all-dirty planning, destination inject, source preservation, backup/hash registry, XU003, shortcut routing, DEC-19 sync and UI labels |
| N-4 index check before and after merge | PASS |
| `.pyc` baseline | PASS — 106 before and 106 after; no `.pyc` deleted; 0 tracked |
| DEC-04 `assets/icons/**` diff | PASS — empty |
| `PROJECT_STATE.md` | PASS — 6,469 bytes (limit 15,360) |
| `__version__` | PASS — `1.4.15.38` |

The only live Tk failure was the documented `tests.test_pa02b_live_tk::test_04_options_modal_preview_font_stability_grid_layout_and_zero_teardown_leaks`. It fails at the pre-existing MTL category assertion: `Expected uniform grid buttons in category mtl` (`0 not greater than or equal to 3`). This matches `docs/project/TEST_DEBT.md` E.4. The suite continued; all other live tests passed. The Paths & Folders assertions after that failing loop were run separately and passed. No Track 3 production-logic failure was observed.

## Exact commands

BOM-safe compile was run in memory with `codecs.decode(path.read_bytes(), "utf-8-sig", errors="strict")` and `compile(source, rel, "exec")` for every tracked `.py` plus `core/inject_workflow.py` and `ui/dialogs/inject_dialog.py`:

```powershell
PowerShell `$script` contained the inline Python shown by the preceding description; invoked with: `py -3.12 -B -W error::SyntaxWarning -c $script`.
py -3.12 -B -W error::SyntaxWarning -c "import sys, core; assert 'tkinter' not in sys.modules; assert 'UnityPy' not in sys.modules"
py -3.12 -B -W error::SyntaxWarning -c "import sys, tkinter; import ui.dialogs.inject_dialog; assert 'misora' not in sys.modules; assert tkinter._default_root is None"
```

The exact 43 modules from `.github/workflows/ci-headless.yml` Step D were run with bytecode writes disabled for subprocesses:

```powershell
$env:PYTHONDONTWRITEBYTECODE = '1'
py -3.12 -B -W error::SyntaxWarning -m unittest -v `
  tests.test_bugfix_w1a_core_data_safety `
  tests.test_bugfix_w1b_replace_undo_save_kernel `
  tests.test_bugfix_w2a_search_engine_mixin `
  tests.test_bugfix_w2b_mtl_concurrency_drawer `
  tests.test_bugfix_w3a_ui_shell_codec `
  tests.test_mod_01_ui_foundation_extract `
  tests.test_mod_02_ui_widgets_extract `
  tests.test_mod_03_ui_dialogs_common_extract `
  tests.test_mod_04_ui_dialogs_mtl_extract `
  tests.test_mod_05_ui_dialogs_xuat_extract `
  tests.test_mod_06_ui_mixins_chrome_extract `
  tests.test_mod_07_ui_mixins_panels_extract `
  tests.test_mod_08_ui_mixins_side_drawer_extract `
  tests.test_mod_09_ui_mixins_speaker_autocomplete_extract `
  tests.test_mod_10_ui_mixins_all_script_view_extract `
  tests.test_mod_11_ui_mixins_shell_integration_extract `
  tests.test_mod_12_ui_mixins_mtl_drawer_extract `
  tests.test_mod_13_ui_mixins_search_replace_extract `
  tests.test_glossary_v4_core `
  tests.test_script_codec `
  tests.test_s9a_search_unicode `
  tests.test_stab_w1_04_v2_empty_and_inject_contract `
  tests.test_stab_w1_05_ast_voice_span `
  tests.test_stab_w1_06_xuat_mixed_eol_safety `
  tests.test_stab_w1_07_xuat_norm_escape_index `
  tests.test_stab_w1_10_batch_rawbytes_mock_deepcopy `
  tests.test_stab_w1_11_bundle_external_fingerprint `
  tests.test_bugfix_w3b_audit_hardening `
  tests.test_pa01_layout_helpers `
  tests.test_pa01_layout_contract `
  tests.test_pa02a_headless_contract `
  tests.test_pa02b_headless_contract `
  tests.test_pa03_headless_contract `
  tests.test_pa04_headless_contract `
  tests.test_pa05a_headless_contract `
  tests.test_pa05b_headless_contract `
  tests.test_mecab_ruby_headless_contract `
  tests.test_glossary_desktop `
  tests.test_glossary_desktop_preferences `
  tests.test_story_family `
  tests.test_story_workflow_headless_contract `
  tests.test_sub01_subtitle_model_and_codecs `
  tests.test_sub01_subtitle_io_and_search
```

Live Tk command:

```powershell
$env:PYTHONDONTWRITEBYTECODE = '1'
py -3.12 -B -W error::SyntaxWarning -m unittest -v `
  tests.test_v15_s11b_scanner_save_preview `
  tests.test_stab_w2_03_t08b1_narrow_reachability `
  tests.test_pa02b_live_tk `
  tests.test_sub02_subtitle_workspace_ui `
  tests.test_pa04_live_tk
```

Index and hygiene commands:

```powershell
py -3.12 -B -W error::SyntaxWarning tools/generate_symbol_index.py
py -3.12 -B -W error::SyntaxWarning tools/generate_symbol_index.py --check
py -3.12 -B -W error::SyntaxWarning tools/generate_symbol_index.py --check
(Get-ChildItem -Path . -Recurse -File -Filter *.pyc | Measure-Object).Count  # 106
(git ls-files '*.pyc' | Measure-Object).Count                               # 0
git diff --quiet -- assets/icons                                             # empty diff
```

## Delivery

- Commit 1 (source, tests, docs; index excluded): `b2be8cf0ad930e290db0ad65a1558182fc177616`
- Commit 2 (generated symbol index only): `93904fb71118dd1b7a4ec2281d460fcf89db0ca2`
- No-ff merge on `main`: `417c40f028bbe48bf9b1f7e55639a9c1a58aacb4`
- `git push origin main` succeeded; remote `main` was advanced from `5d6df2a` to `417c40f`.
- Rollback: revert merge commit `417c40f028bbe48bf9b1f7e55639a9c1a58aacb4` on `main`.
