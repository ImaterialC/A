# Wave 5 Implementation Plan + Final Consolidated Gate (`v1.6.10`) — Desktop GUI, Shortcuts, Preview, WCAG, Mixins, Dialogs, MTL/XUAT UI (`Seg 01 + 02 + 03 + 05 + 06`) + Full Track 0 Sign-Off

- **Author:** Lead AI (Gemini)
- **Date:** 2027-01-01
- **Target Repo:** `ImaterialC/Misora-Editor`
- **Shared Integration Branch:** `fix/v1610-v169-audit-remediation` (stacks directly on top of Wave 4 commit)
- **Parent Roadmap:** `Misora/Plans/2027-01-01_V169_Master_Implementation_Roadmap_6Waves.md`
- **Source Ledger:** `Misora/Reviews/v169_audit/2027-01-01_V169_Master_Ledger_A_GUI_Seg01_to_Seg06.md` (Segments 01, 02, 03, 05, 06)
- **Scope:** `S01-B01..B13`, `S02-B01..B22`, `S03-B01..B20`, `S05-B01..B12`, `S06-B01..B18` (plus `S06-OP07` XU003 arming-independent scan) -> followed by the **ONE Consolidated Final Gate** for `v1.6.10`.

---

## 0. Mandatory Guardrails & Agent Traps

1. **`ADJ-03` (`S01-B04` — `ui/live_preview.py:525-534`):** **DO NOT** delete the focused Split-typing early return! Keep `txt_dialogue` editable while focused so typing line 4 never yanks the user into read-only Legacy mid-sentence; update the docstring to document this intentional guard and trigger mode re-evaluation on `<FocusOut>` / explicit preview toggle.
2. **`ADJ-04` (`S01-B03` — `misora.py:1920`):** The real host attribute is **`self._ai_prompt_panel`** (`ui/mixins/side_drawer.py:203-209`). Fix ONLY `_is_auxiliary_input_widget` to read `"_ai_prompt_panel"` — do NOT rename `self._ai_prompt_panel`.
3. **Architecture & Mixin Locks:**
   - Zero module-scope `import misora` across all `ui/**/*.py` (`tests/test_architecture_guard.py`).
   - Zero `tkinter` in `ui/ruby_layout.py` and `core/**` (Rule 22).
   - Never alter `MisoraApp`'s 9-mixin MRO order (`ChromeMixin` .. `SearchReplaceMixin`).
   - Never alter `OptionsSettingsModal.CATEGORIES` (`test_mecab_ruby_headless_contract.py:1239`).
   - Zero new Tkinter widget tests or proprietary `.unity3d` fixture tests.

---

## 1. Surgical Implementation Specs (Wave 5 Coding)

### Task W5-1 — Shortcuts, Focus, DarkMenuBar & Preview (`Seg 01`: `S01-B01..B13`)
1. **`misora.py` (`S01-B01`, `S01-B03`, `S01-B08..B11`):**
   - `_is_auxiliary_input_widget` (`L1920`): fix `"ai_prompt_panel"` -> `"_ai_prompt_panel"` (`S01-B03`, `ADJ-04`).
   - `_on_misora_shortcut` (`L2046-2050`) & `_guard_root_shortcut` (`L1961-1991`): block story-mutating Shift shortcuts (including `Ctrl+Shift+V` -> `on_paste_cross_box`) whenever focus/widget is a read-only viewer (`_is_readonly_viewer_widget`, `S01-B01`).
   - `on_insert_ruby._commit` (`L1787-1799`): honor edited `b_txt` even when `selected_base` was non-empty (replace selection with `[rub:{r_txt}]{b_txt}[/rub]`, `S01-B08`).
   - `_on_entry_select_all` (`L2251-2272`): accept `(tk.Entry, ttk.Entry)` and bind class `"TEntry"` (`<Control-a>`, `<Control-A>`) alongside `"Entry"` (`S01-B09`).
   - `_bind_shortcuts` (`L2332-2359`): add CapsLock-safe uppercase twins for `<Control-S>`, `<Control-Q>`, `<Control-T>` (checking Shift bit so `Ctrl+Shift+S`/`Ctrl+Shift+T` stay distinct, `S01-B10`).
   - `_on_misora_shortcut` step 5 (`L2094`): restrict CSIF `Ctrl+V` target to `isinstance(event.widget, tk.Text)` before falling back to `_get_active_text_widget()` (`S01-B11`).
2. **`ui/live_preview.py` & `ui/kernels/box_edit_kernel.py` (`S01-B02`, `S01-B04`, `S01-B12`, `S01-B13`):**
   - `_ensure_txt_dialogue_editable` (`live_preview.py:242-264`): check `not app.is_box_locked(idx)` (mirroring `box_edit_kernel.ensure_dialogue_workspace_ready:1052`) so toggling Preview never unlocks a locked box (`S01-B02`).
   - `on_dialogue_content_changed` (`L520-539`): keep focused Split-typing guard (`ADJ-03`), clarify docstring, and schedule mode re-evaluation on `<FocusOut>` (`S01-B04`).
   - `install_box_wheel.navigate` (`L558-607`): consume `remainder // 120` notches on Windows and apply smooth threshold accumulation on non-Windows (`S01-B13`).
   - `box_edit_kernel._on_dialogue_edited` (`L1107`): add `0 <= idx < len(self.current_doc.boxes)` guard (`S01-B12`); fix `logger.exception` stray arg at `L1237`.
3. **`ui/mixins/speaker_autocomplete.py` & `ui/dark_menubar.py` (`S01-B05`, `S01-B06`, `S01-B07`):**
   - `_restore_speaker_entry_focus` (`speaker_autocomplete.py:375-417`): check generic workspace/auxiliary editor predicate (covering All Script cards, AI Prompt, Raw edit, QE segments, MTL scratchpads) instead of hardcoded 5-tuple, and remove nested `self.update()` (`S01-B05`).
   - `DarkMenuBar.show` (`dark_menubar.py:103-106`): capture/preserve `previous_focus` *before* internal `dismiss()` across header hops (`S01-B06`); in `click()` (`L225-253`), if clicked widget has `takefocus=="0"` (Label/Frame), restore `previous_focus` (`S01-B07`).

### Task W5-2 — Preview NGUI Fidelity, WCAG Contrast Floor, Ruler & Ruby (`Seg 02`: `S02-B01..B22`)
1. **`ui/preview_ruby.py` & `ui/kernels/theme_style_kernel.py` (`S02-B01`, `S02-B02`, `S02-B11`, `S02-B15`, `S02-B16`):**
   - Support `[color=...]`, `[/color]`, `[c]hex[/c]` in BOTH `preview_ruby.parse_markup` (`L105-158`) and `theme_style_kernel._insert_compiled_ngui_text` (`L1493-1626`) (`S02-B01`).
   - Clear `colors`/`color_stack` on `[/]` in BOTH renderers (`S02-B02`).
   - Re-raise `search_hit` and `sel` tags after `_insert_compiled_ngui_text` in `_render_dialogue_preview_frame` (`S02-B11`).
   - Format hidden Text mirror ruby with inline `base(reading)` separator (`S02-B15`); degrade nested ruby tags gracefully without leaking `[/rub]` (`S02-B16`); measure nameplate with bold font matching rendered bold text (`S02-B17`).
2. **`ui/theme_utils.py`, `ui/pa01_layout.py` & `ui/kernels/theme_style_kernel.py` (`S02-B03..B10`, `S02-B12`, `S02-B18..B20`):**
   - `best_contrast_fg` (`theme_utils.py:162-172`): when neither candidate meets `4.5:1` (e.g. `#14141a` vs `#ffffff` on `#7a7a7a`), fall back to pure `#000000` vs `#ffffff` floor (`S02-B08`).
   - Route `get_pa01_box_cluster_palette()` (`pa01_layout.py:841-867`), `compiled_ruby`/`compiled_player` (`theme_style_kernel.py:601-626`), semantic label roles (`Header.TLabel`, `Muted.TLabel`, `label_accent`, `label_voice`, `L192-197,714-717`), and `ribbon_primary_btn` hover (`L202-208`) through contrast-safe `_ensure_wcag_fg` / `contrast_safe_accent_fg` (`S02-B03..B06`, `S02-B18`).
   - Unify light/dark classification on one surface (`bg_panel`) across `theme_utils.py` & `theme_style_kernel.py` (`S02-B10`); add contrast-safe `fg` token + collision loop in `get_all_script_card_palette()` (`S02-B09`).
   - Apply `selectbackground`/`selectforeground`/`inactiveselectbackground` consistently to `entry_box0_title/subtitle`, `entry_speaker`, `txt_results`, `txt_opened_files`, `txt_glossary` (`S02-B12`).
   - `measure_box0_summary_metrics` (`pa01_layout.py:1235-1281`): preserve leading/trailing spaces & count whitespace-only paragraphs accurately (`S02-B07`).
   - Guard `bind_editor_reflow` (`pa01_layout.py:557-612`) against duplicate `<Configure>` stacking (`S02-B19`); scale `assets/icon.py:_create_fallback_icon` coordinates proportionally to `size` (`S02-B20`).
3. **`ui/ruby_view.py` & `ui/dialogue_ruler.py` (`S02-B13`, `S02-B14`, `S02-B21/B22`):**
   - Add horizontal scrollbar (or wrap/clamp oversized tokens in `ruby_layout.py`) for `RubyCanvasView` (`S02-B13`); clarify `dialogue_ruler.py` docstring or sync `xview()` offset (`S02-B14`).

### Task W5-3 — Workspace Mixins, Dual View, Subtitle Editor & Debug Console (`Seg 03`: `S03-B01..B20`)
1. **`ui/dialogs/debug_console.py` (`S03-B01`, `S03-B05`, `S03-B07`, `S03-B10..B15`):**
   - `_broadcast`/`set_paused` (`L125-150`): detach view ONLY when `not view.winfo_exists()` (never on transient render exception, `S03-B01`).
   - `_render` (`L482-509`): gate `see("end")` on tail-follow (`yview()[1] >= 0.999`) + incremental append when filter/search unchanged (`S03-B10`).
   - `open_popout` (`L161-202`): early-return if `self._stopped` (`S03-B11`).
   - Materialize `items = list(items)` before `if not items: return` in `_append` (`S03-B12`); guard `attach` setter (`S03-B15`); surface pause-overflow indicator (`S03-B13`); use monotonic entry ID for `start` seed dedupe (`S03-B14`); add `exportselection=False` on `_search_entry` (`S03-B05`) & `master=self` on `StringVar` (`S03-B07`).
2. **`ui/dual_view.py` & `ui/mixins/all_script_view.py` (`S03-B02`, `S03-B04`, `S03-B08`, `S03-B16..B18`):**
   - Replace `O(document)` tuple key in `DualViewController._snapshot_for_index` (`L605-660`) with an `O(1)` monotonic document/snapshot revision counter bumped on canonical doc mutations (`S03-B02`).
   - Skip `populate_pool_card_source` work when `not (self.active and all_script)` (`S03-B18`); reset `requested=False` on `split.add` failure in `_set_active` (`S03-B17`).
   - `all_script_view.py`: pass `lo=dlg_start_slot` directly to `bisect_right` without slicing (`L1484-1490`, `S03-B04`); clear ghost `"sel"` on non-active cards in `_focus_continuous_box` (`L1863-1926`, `S03-B08`); capture active card caret offset when leaving All Script with a doc open (`L624-692`, `S03-B16`).
3. **`ui/mixins/side_drawer.py`, `panels.py`, `bottom_dock.py`, `ui/subtitle_editor.py` (`S03-B03`, `S03-B05..B07`, `S03-B09`, `S03-B19`, `S03-B20`):**
   - Wire `_side_drawer_pinned` into narrow-layout auto-collapse in `ui/pa01_layout.py` (suppress collapsing right drawer when pinned) AND fix initial pin icon to `📍` (`S03-B03`, `S03-B06`).
   - Add `exportselection=False` to `entry_box0_title/subtitle`, `ent_glossary_filter`, `source_box0_title/subtitle`, and subtitle `find`/timing entries (`S03-B05`); convert positional `tk.*Var` masters to `master=` (`S03-B07`).
   - Bind `<Shift-Button-1>` -> `"break"` on disabled click lists (`txt_glossary`, `txt_results`, `txt_opened_files`, `S03-B09`).
   - Guard `restore_original` (`by_uid.get(uid)`) and `populate` (`passes.get(s.filter, passes["all"])`) in `ui/subtitle_editor.py` (`S03-B19`, `S03-B20`).

### Task W5-4 — Options Modal, Dialog Grabs/Geometry & Lifecycle (`Seg 05`: `S05-B01..B12`)
1. **Shared Modal-Grab Helper (`ui/dialogs/common.py` -> consumed by `options_modal`, `AutoWordWrapDialog`, `continuation_warning`, `tier2_restore_dialog`, `inject_dialog`, `setup_wizard`):**
   - Add `acquire_modal_grab(win)` (calls `win.update_idletasks()`, saves previous grab, acquires `grab_set()` with 1 retry) + `release_modal_grab(win, prev_grab)` so `tier2_restore_dialog` never leaves orphans (`S05-B05`) and `AutoWordWrapDialog` never grabs before `_build_ui` (`S05-B06`).
2. **Individual Seg 05 Fixes:**
   - `ai_log_tab.py:253-277`: check `_save_user_prefs()` return; roll back & show error on `False` (`S05-B01`).
   - `lifecycle_prefs_kernel.py`: show synchronous warning/confirmation on exit-time prefs-save failure (`L195-212`, `S05-B02`); move `completed_destroy = True` *after* `self.destroy()` (`L134-215`, `S05-B08`); reset touched prefs fields cleanly to defaults on corrupt-config recovery (`L623-824`, `S05-B09`).
   - `continuation_warning.py:333-358`: route `_fit_and_center` through `ui.geometry.sanitize_window_geometry` with monitor work area (`S05-B03`).
   - `bundle_tools_kernel.py`: in `finish_many` (`L212-231`), surface explicit toast/status when closed-tab reopen is skipped (or reopen in background without stealing active focus, `S05-B04`); in `reserve_many` rollback (`L201-210`), wrap each `open_file` in `try/except` and re-raise original error (`S05-B10`).
   - `bundle_audit_common.py:728-753`: on `close(shutdown=True)`, wait briefly/keep `_bundle_mutating` until non-daemon writer acknowledges cancellation (`S05-B07`).
   - `options_modal.py:377-409`: preserve unsaved drafts across ALL categories (not just `mtl`/`appearance`, `S05-B11`).
   - `common.py` `AutoWordWrapDialog`: disable Apply when `total_boxes == 0` and persist `_ww_allow_tier2_tolerance`/`_ww_auto_insert_boxes` only after successful apply (`S05-B12`).

### Task W5-5 — MTL Drawer, Batch Dialog, Assistant, XUAT Cache & Glossary UI (`Seg 06`: `S06-B01..B18` + `S06-OP07`)
1. **`ui/dialogs/mtl_batch_dialog.py` (`S06-B01`, `S06-B18`):**
   - Validate `var_delay.get()` and build engine BEFORE setting `_is_running = True`; wrap `_begin_batch` setup in `try/except` restoring idle state; in `_on_close`, use `getattr(self, "_worker_cancel", None)` and release grab + `destroy()` immediately whenever no poll is active (`S06-B01`).
   - Compute `_cache_skipped`/`_cache_fallbacks` over eligible targets only and separate `_is_running` re-entrancy message (`S06-B18`).
2. **`ui/mixins/mtl_drawer.py` & `ui/mtl_drawer_helpers.py` (`S06-B02`, `S06-B03`, `S06-B08`, `S06-B14`):**
   - Preserve user-edited scratchpad drafts per `(context, engine)` across box navigation and Dialogue<->All Script mode switch (`S06-B02`), and across transient XUAT loading in `_flush_mtl_all_scratchpad` (`S06-B08`).
   - Protect user-typed drafts against late *manual* engine arrivals (if current text != `provider_text` and non-empty, keep draft + show "Edited (result available)" instead of wiping + `edit_reset()`, `S06-B03`).
   - Only allocate `req_revs` / replace cancel event / increment `_mtl_single_pending` after gate checks pass and `t.start()` succeeds (wrap in `try/except`, `S06-B14`).
3. **`ui/kernels/mtl_host_kernel.py`, `xuat_host_kernel.py`, `ui/xuat_cache.py` (`S06-B04..B07`, `S06-B15..B17`):**
   - Roll back AST on `undo_journal.record()` failure in drawer Apply, All Script Apply Selected, and F8 poll (`mtl_host_kernel.py:408-429,543-568,1135-1176`, `S06-B04`).
   - Pass `allow_manual_override=True` consistently in `_on_mtl_all_script_apply_all` (`L890`, `S06-B17`).
   - `xuat_host_kernel.py`: give `_publish_xuat(..., *, unavailable=CacheState.FAILED)` default (`S06-B06`); fan out supersession notification to ALL joined `_xuat_index_callbacks` (`L244-260`, `S06-B05`); check/lift existing Import dialog BEFORE rebuilding index in `on_import_from_xuat` (`L486-521`, `S06-B07`).
   - `xuat_cache.py`: preserve `stale`/`("stale",)` in `invalidate_engines` else-branch (`L546-551`, `S06-B15`); make XUAT card scratchpad read-only (apply `row.value`) or preserve edits (`S06-B16`).
4. **`ui/dialogs/mtl_assistant_dialog.py` & `ui/kernels/glossary_host_kernel.py` (`S06-B09..B13`, `S06-OP07`):**
   - Assistant: record `old_seg_texts`/`new_seg_texts` + `_resolve_get_box_uid()` in `_on_apply` (`S06-B09`); add paid-engine confirmation gate to `_on_fetch_all` (`S06-B10`); route `_on_engine_change` through `commit_mtl_config_transaction` or keep dialog-local until Apply (`S06-B11`).
   - Glossary host: replace bare `raise IndexError` (`L1154`) with `messagebox.showwarning` + `return False` (`S06-B12`); restore `_modified_boxes`/`_modified_box_uids`/`current_box_idx` in ordinary-paste rollback and guard lipsync merged branch (`S06-B13`); run XU003 `[[G_...]]` leak scan on save/paste **even when glossary is disarmed** (`S06-OP07`).

---

## 2. ONE Consolidated Final Gate (`v1.6.10` Release — After Waves 0–5 Complete)

Execute **ONCE** after Wave 5's commit lands on `fix/v1610-v169-audit-remediation`:
1. **Release Metadata & Docs Sync (Final Commit 1 on branch):**
   - Bump `__init__.py` -> `__version__ = "1.6.10"` (confirm `core/mtl_engine.APP_VERSION` matches `"1.6.10"`).
   - Add `## [1.6.10] — 2027-01-01` entry in `CHANGELOG.md` summarizing Waves 0–5.
   - Update `PROJECT_STATE.md` to `v1.6.10` with actual observed verification counts below.
2. **Full Headless Verification (`PYTHONDONTWRITEBYTECODE=1`, `PYTHONUTF8=1`):**
   - `py -3.12 -B -W error::SyntaxWarning -m tests.run_tier --tier 2 -v` (all 37 suites + new Wave 0–5 regression tests: **0 FAIL, 0 ERROR**).
   - BOM-safe in-memory `compile()` across ALL tracked `.py` files including `.github/scripts/build_gemini_index.py`.
   - Confirm `0 .pyc` files & `0 __pycache__` directories.
3. **Full Deferred Track 0 Windows 11 Hardware Gate (`%TEMP%` disposable probe scripts — zero repo leftovers):**
   - **Live Windows Tk Matrix:** Phase 1 + Phase 2 (shortcuts/NumLock/AltGr/CapsLock, viewer `Ctrl+Shift+V` block, `ai_prompt_panel` isolation, locked-box Preview guard, `BatchTranslateDialog` bad-spinbox close, preview `[color=...]`/`[/]`, `DebugConsole` transient error, Dual View scroll, side-drawer pin, modal grab blocking, `DarkMenuBar` header hops & outside-click, `txt_box0_summary` Cut/Paste, focus/edit/Undo recovery).
   - **Real `UnityPy` 4-Bundle Matrix (read-only temp copies):**
     - ADV `D:\CDN\shortcut\Storydata\storydata_0000012.unity3d` round-trip.
     - Movie Subtitle `D:\CDN\a\storydata\assetbundle\storydata_movie_180100301.unity3d` using `.rows`.
     - Non-dummy LipSync (`lipsyncothers_lipsync_{love,shiori,gacha}_*.unity3d`).
     - `bundle_integrity.check_integrity` + `revert_autowrap` (including a multi-segment `youagain` fixture!) with separated `%TEMP%` Audit backup/state directories.
4. **Two-Commit N-4 & Publish:**
   - Commit all Wave 5 + release metadata changes (**Commit 1**).
   - Run `py -3.12 -B tools/generate_symbol_index.py` followed by `--check` (`CHECK PASS`).
   - Commit `docs/architecture/MISORA_SYMBOL_INDEX.md` (**Commit 2**).
   - Push `fix/v1610-v169-audit-remediation` -> open **1x PR** -> verify **Hosted CI (`ubuntu-latest` + `windows-latest`) ALL 5 STEPS GREEN** -> merge to `main` -> verify `release.yml` builds & publishes `v1.6.10` EXE + Discord announcement -> clean up branch & temp files.
