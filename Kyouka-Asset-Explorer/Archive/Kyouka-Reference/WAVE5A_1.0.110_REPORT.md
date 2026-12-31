# Wave 5A (`1.0.110`) Delivery Report (Refs #161)

- **Branch:** `feat/wave5a-ux-cdb-polish-1.0.110`
- **Base (`origin/main`):** `86e58796c31bbc7c031ed43865a0a18587cf989e` (`1.0.109`)
- **Commit SHA:** `71973efb244d56fba1212d3e897a3c0b766a2a70`
- **Commit Message:** `fix(ui,cdb): Wave 5A tooltips, CDB panel cleanup, right-panel scroll & GIF layout (1.0.110)`
- **`git status --short`:** clean (empty output)

## Changed Files (15)

| File | Summary of Changes |
| :--- | :--- |
| `src/ui/scroll_helper.py` *(new)* | Reusable Tk 8.6 subtree-scoped mousewheel scroll controller (`SubtreeScrollController`, `attach_subtree_mousewheel`), `yscrollincrement=24`, signed fractional delta accumulator (direction-flip & `>250ms` idle reset), Windows precision touchpad + macOS native + X11 `<Button-4>`/`<Button-5>` + `<Shift-*>` support, closed `ttk.Combobox` scroll-without-mutate `"break"` lock, passthrough for `Treeview`/`Text`/`Listbox`/`Spinbox`/`Scale`/`Scrollbar`, `on_scroll` tooltip hide hook, dynamic child tagging, and `<Destroy>` cleanup. Zero `src.gui` imports. |
| `src/ui/__init__.py` | Re-exported `scroll_helper` symbols, `MAX_GIF_SIZE`, `compute_gif_budget`, and `build_bordered_tree_frame`. |
| `src/ui/download_right_panel.py` | Removed `(opt)` from `EX Equip` and `Caravan`; replaced `cdb_target_box` LabelFrame & 3 readonly regex Entry widgets with a single muted Stage A lock + `0004.cdb`/`.sig` boundary banner (`cdb_info_banner`) whose hover tooltip discloses `CDB_CDN_PATH_FILTER`, `CDB_MANIFEST_FILTER`, and `CDB_ASSETBUNDLE_FILTER`; updated `Export Directory` hint to accurately match `resolve_default_cdb_export_dir()` vs explicit override; added explicit per-widget `bind_tooltip()` calls on `Select All`, `C2 Core`, `None`, all 5 `Browse...` buttons, all 5 CDB path Entry widgets, `cdb_mode_combo`, `cdb_export_format_combo`, and all 10 category Checkbuttons (keyed per widget). |
| `src/ui/explorer_tab.py` | Added explicit `bind_tooltip()` calls to `btn_clear_search` (`Clear Filter`) and `tree`; added reusable `build_bordered_tree_frame()` (`tk.Frame` with `highlightthickness=1`, `bd=0`) wrapping `tree` + scrollbars for crisp 1px contrast border. |
| `src/ui/completion_dialog.py` | Raised `MAX_GIF_SIZE` to `(420, 200)` while preserving `MAX_GIF_FRAMES = 40` and non-upscaling `thumbnail()`; added `compute_gif_budget()` dynamic DPI/screen-height cap; packed `actions` first with `side="bottom"` inside `body` to prevent button clipping; rendered >6-line CDB summaries inside a bounded `height=6` read-only scrollable `tk.Text`. |
| `src/gui.py` | Added `HoverTooltip.hide_all()`, `_bind_tooltip_provider()` (preserving single tooltip manager + `_kyouka_tooltip_attached`), workspace-neutral `"Browse..."` fallback, `attach_subtree_mousewheel(right_canvas, right, on_scroll=HoverTooltip.hide_all)`, `yview_moveto(0.0)` reset on `!needs_scroll` and `panel_mode` switches, and Explorer `COLORS["border"]` / `COLORS["surface"]` wiring. |
| `src/__init__.py`, `README.md`, `LEDGER.md`, `IMPLEMENTATION_STATUS.md`, `docs/ledger/DELTA_AND_GUI.md` | Synchronized version `1.0.110` and documented Wave 5A changes in the owning docs. |
| `tests/test_scroll_helper.py` *(new)* | Headless & real-Tk tests for AST hygiene, bindtag order/cleanup, fractional accumulator, widget passthrough, closed-Combobox guard, tooltip hide, and GUI scroll resets. |
| `tests/test_completion_popup_and_tray.py` | Asserted `MAX_GIF_SIZE == (420, 200)` and native `Done1.gif` `(240, 130)`, plus synthetic `600x320` GIF + 10-category CDB summary under 100%/125%/150% DPI budgets, bottom-first `actions`, disabled `height=6` `tk.Text`, and `<Destroy>` cleanup. |
| `tests/test_preset_capabilities_and_ui.py` | Verified CDB panel simplification, banner + hover constants, `Export Directory` hints, per-widget explicit tooltips across all interactive CDB widgets (zero generic/misleading fallback text), label-rename resilience, and neutral `"Browse..."` fallback. |
| `tests/test_explorer_tab.py` | Verified Explorer 1px `tk.Frame` contrast border (`build_bordered_tree_frame`), zero fallback phrases across interactive Explorer widgets, and explicit `Clear Filter` + `Treeview` tooltips. |

## Verification Summary

- **`compileall`:** `python -m compileall -q src assets pae_gui.py priconne_asset_extractor.py kyouka_asset_explorer.py` — **exit code 0**.
- **Focused Suite:** `python -m unittest tests.test_scroll_helper tests.test_completion_popup_and_tray tests.test_preset_capabilities_and_ui tests.test_explorer_tab tests.test_gui_settings_and_presets tests.test_gui_localization tests.test_cdb_anchor_map -v` — **128 tests ran, OK (0 failures, 0 errors)**.
- **Full Suite:** `python -m unittest discover -s tests -v` — **747 tests ran**: **741 passed**, **5 skipped**, **1 pre-existing failure** (`test_nine_additional_story_prefix_samples_parse_without_modification` `sample='0000011.unity3d'` local fixture SHA-256 mismatch).
- **Hygiene:** Zero raw Japanese Unicode characters added in `git diff` or `src/ui/scroll_helper.py`; zero `src.gui` imports in `src/ui/`; zero `pack()`/`grid()` sibling mixing; zero tuple `pady` on `tk.Label`.
