# Dialogue Preview 2-Mode Bottom-Anchored Redesign — Implementation Handoff

- **Branch:** `fix/preview-2mode-bottom-anchored` (off `083b2032`)
- **Worktree Path:** `D:\Misora-Editor-preview-2mode` (`D:\Misora-Editor` left clean/untouched)
- **Commit SHA:** `f5c3d4f0e741f29cb7570246b671952d35bdae7a` (`f5c3d4f0`)
- **Commit Message:** `feat(ui): redesign Preview with bottom-anchored fixed-size Split and 3-condition Legacy fallback`

## Changes

- [assets/preview_frames.py](file:///D:/Misora-Editor-preview-2mode/assets/preview_frames.py): Clean-room Pillow (`NO-02`) calibration matching actual *Princess Connect! Re:Dive* dialogue visuals: pearl-white `#F9F7F8 → #F2F0F3` Normal frame with `#8A7153`/`#DFBA85`/`#9E855D`/`#FFFFFF` double bronze-gold rim (removed oversized yellow corner diamonds; preserved `Feeling` cloud & `Emphasis` burst), sakura-pink gradient nameplate (`#F2AFC8 → #E787AE → #DC729D`, bronze-gold rim, subtle end curls), and `#EF9CB9` pastel-pink downward arrow.
- [ui/live_preview.py](file:///D:/Misora-Editor-preview-2mode/ui/live_preview.py): Fixed game-frame constants (`PREVIEW_FRAME_W = 820`, `PREVIEW_FRAME_H = 134`, `PREVIEW_DOCK_HEIGHT = 176`, `MIN_SPLIT_EDITOR_H = 160`, `MIN_SPLIT_VIEWPORT_W = 520`, `MIN_SPLIT_DUAL_W = 760`), 2-mode state machine (`off` → `split` → `legacy` → `off`), 3-condition Legacy evaluator (`evaluate_effective_mode`: manual 2nd click, `editor_full`, `viewport_small`), bottom-anchored vs full-area `sync_split`, caret/selection/yview save & restore across Mode 2 transitions, live `Actor:` → nameplate sync (`_live_speaker_text`), `cb_compiled` tooltip updates, coalesced viewport resize (`on_viewport_configure`), content re-evaluation (`on_dialogue_content_changed`), and `install_box_wheel` over `gd_scroll_wrap`.
- [ui/mixins/panels.py](file:///D:/Misora-Editor-preview-2mode/ui/mixins/panels.py): Separated `gd_editor_viewport` (top, scrollable `gd_canvas`) from `preview_dock_frame` (sibling inside `gd_scroll_wrap`, outside `gd_canvas`, with `preview_dock_sep` + auto-shown `preview_scroll_x`), removed buried `preview_split` PanedWindow, added live `speaker_var` preview trace, updated `_sync_preview_toggle_availability` and `_update_top_header_title` (`Dialogue`, `Dialogue + Preview (Split)`, `Dialogue Preview (Full)`, `All Script`). Preserved exact 13 `PanelsMixin` callables and 2 `tk.*Var`s (`var_dialogue_box_sel`, `speaker_var`).
- [ui/kernels/theme_style_kernel.py](file:///D:/Misora-Editor-preview-2mode/ui/kernels/theme_style_kernel.py): Decoupled `_render_dialogue_preview_frame` dimensions (`frame_w`, `frame_h`, `preview_px`) from `winfo_width()`/`winfo_height()`, completely removed the over-engineered `♪` musical note from the nameplate, calibrated colors (`#F7F6F7` fill, `#2F363E` text, `#E787AE` nameplate with single `#FFFFFF` text item, `#EF9CB9` arrow), ensured `canvas.tag_raise("preview_nameplate")`, added auto-toggled horizontal scrollregion/scrollbar (`preview_scroll_x`) without shrinking the game box, and removed the old `target_lines = 5` clamp in `_auto_resize_dialogue_box`.
- [ui/kernels/document_io_kernel.py](file:///D:/Misora-Editor-preview-2mode/ui/kernels/document_io_kernel.py): Updated `_update_views` to call `hide_story_preview` for plain-text/empty docs, `set_preview_mode(self, "off")` on Box 0, and flicker-free `sync_split(self, render=True)` after loading regular story boxes.
- [ui/kernels/box_edit_kernel.py](file:///D:/Misora-Editor-preview-2mode/ui/kernels/box_edit_kernel.py): Guarded `txt_dialogue` edits while `is_legacy_mode(self)` is active, called `on_dialogue_content_changed(self)` after dialogue edits to evaluate Condition 2 live, and rendered nameplate updates immediately on `_commit_speaker_edit`.
- [ui/kernels/adv_host_kernel.py](file:///D:/Misora-Editor-preview-2mode/ui/kernels/adv_host_kernel.py): Immediate synchronous Preview refresh on `_refresh_native_adv` (`CHANGE_WINDOW` & `TEXT_SIZE` live parity in both Mode 1 and Mode 2), immediate `on_dialogue_content_changed(self, immediate=True)` in `_on_quick_edit_changed`, and Mode 2 exit guard in `on_insert_font_size`.
- [misora.py](file:///D:/Misora-Editor-preview-2mode/misora.py): Wired `cycle_preview_mode(self)` with clear mode-specific status messages in `_on_toggle_preview_compiled`, and added Mode 2 exit guards in `apply_ngui_wrapper` and `on_insert_ruby`.

## Verification Run (Authorized Static/AST/Rule-22 Gates Only)

Executed in `D:\Misora-Editor-preview-2mode` with `PYTHONDONTWRITEBYTECODE=1` and `py -3.12 -B -W error::SyntaxWarning`:

1. **BOM-safe UTF-8-SIG in-memory compile (8 touched `.py` files):** `PASS`
2. **AST zero-runtime `import misora` across `ui/**` (71 files) + `PanelsMixin` lock (13/13 callables, 2/2 TkVars, 0 `super()`) + 9-mixin `MisoraApp` MRO:** `PASS`
3. **Fresh-process Rule 22 check (`core.*` + `ui.live_preview` zero `tkinter`/`misora`; `ui.mixins.panels` zero `misora`; `tk._default_root is None`):** `PASS`
4. **`0` new `.pyc` check across worktree:** `PASS` (`0` `.pyc` files)

**Unverified (left for Test/Chores Agent per hard stop):** No `unittest` suites, live Tk GUI runs, N-4 symbol index regeneration, merges, or pushes were run.

## Test Focus

1. **Fixed Game-Accurate Size & Horizontal Scroll:** Verify `frame_w == 820`, `frame_h == 134`, and `preview_px` stay constant across window/sash resizes; when viewport width `< 852px`, `preview_scroll_x` appears without shrinking the frame.
2. **Authentic Game Visuals & Zero Musical Note:** Verify Normal (`#F7F6F7` center `cg > 230`, bronze-gold double rim), sakura-pink nameplate (`r > 150`, `r > g + 40`, `r > b + 20`, single `#FFFFFF` text item, ZERO `♪` even when `voice_cue` is present, live synced with `Actor:` input, raised above capsule), `#2F363E` text, and `#EF9CB9` arrow.
3. **Mode 1 (`split`) Bottom-Anchored Layout:** 1st click on `Preview` packs `preview_dock_frame` at `side="bottom"` inside `gd_scroll_wrap` (above Raw Commands, outside `gd_canvas`), keeping `txt_dialogue` editable and header `"Dialogue + Preview (Split)"`.
4. **Mode 2 (`legacy`) 3-Condition Fallback & Cycle:**
   - **Condition 1 (2nd click):** `off` → `split` → `legacy` (`var_preview_compiled == True`, header `"Dialogue Preview (Full)"`, read-only `txt_dialogue`, caret/selection saved) → `off` (`var_preview_compiled == False`, caret/selection restored).
   - **Condition 2 (`editor_full`):** Adding Enter lines beyond available editor height promotes `split` → `legacy` (`reason == "editor_full"`), and switching to a shorter box or deleting lines restores `split`.
   - **Condition 3 (`viewport_small`):** Shrinking viewport below `MIN_SPLIT_EDITOR_H + dock_h` or `MIN_SPLIT_VIEWPORT_W` promotes `split` → `legacy` (`reason == "viewport_small"`), and enlarging restores `split`.
5. **ADV Command Parity & Existing Regressions:** Live `CHANGE_WINDOW` (`1=Normal`, `2=Feeling`, `3=Emphasis`), `TEXT_SIZE` (`36` + Tier Ruler `q23..q9`), `Q-18` Canvas Ruby, Quick Edit sync in Mode 1 & Mode 2, Box 0 / All Script fail-closed disable, plain-text compiled preview save (`BUG-11`), and note any legacy tests expecting 1-click toggle-off (`var_preview_compiled.set(False); _on_toggle_preview_compiled()` from `split`) or old `"Dialogue Preview"` header text.

## Remaining Chores

- Run headless & live Tk `unittest` suites (including updating/adding targeted 2-mode Preview tests as needed).
- Regenerate and verify N-4 symbol index (`tools/generate_symbol_index.py` + `--check`).
- Update docs/ledgers if required, merge to `main`, push, and clean up worktree `D:\Misora-Editor-preview-2mode`.
