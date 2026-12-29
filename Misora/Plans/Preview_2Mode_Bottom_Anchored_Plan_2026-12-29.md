# Dialogue Preview 2-Mode Bottom-Anchored Redesign — Implementation Plan

## Goal Description

Fix the broken Dialogue Preview layout where the preview canvas is buried off-screen inside the scrollable `gd_canvas` and shrinks unreadably whenever the window or pane resizes.

This redesign delivers:
1. **Fixed Game-Accurate Preview Size & Authentic Game Visuals (Zero Resize Shrink):** Decouple `frame_w`, `frame_h`, and `preview_px` from `canvas.winfo_width()` / `canvas.winfo_height()` and calibrate the clean-room Pillow assets (`assets/preview_frames.py`) + renderer (`ui/kernels/theme_style_kernel.py`) directly to the real *Princess Connect! Re:Dive* dialogue box (`820 × 134` at `6.12:1` aspect ratio, pearl-white `#F7F6F7` fill, bronze-gold double rim `#8A7153`/`#DFBA85`/`#9E855D`, pastel sakura-pink gradient nameplate `#F2AFC8 → #DC729D`, `#2F363E` dialogue text, `#EF9CB9` pink triangle arrow, and **zero musical note `♪`** on the nameplate). If the viewport is narrower than the fixed game frame, allow horizontal scroll/clipping rather than shrinking the game box.
2. **Two Explicit Preview Modes (`off` → `split` → `legacy` → `off`):**
   - **Mode 1 (`split` — 1st click on `Preview`):** Editable Dialogue above, fixed-height bottom-anchored Preview dock at the bottom edge of `gd_scroll_wrap` (above the Bottom Dock / Raw Commands drawer, outside `gd_canvas`) so it is always visible without scrolling.
   - **Mode 2 (`legacy` — full-area read-only Preview):** Replaces the editor cleanly inside `gd_scroll_wrap` under **3 explicit conditions**:
     1. **2nd click on `Preview`** while Mode 1 (`split`) is active (`off` → `split` → `legacy` → `off`).
     2. **Editor workspace is full:** Active dialogue text lines/Enter breaks approach the bottom / Raw Commands boundary and cannot coexist cleanly with the fixed-height bottom-anchored Preview.
     3. **Window is too small:** Viewport height or width cannot fit both a usable editable area and the fixed-height bottom-anchored Preview without shrinking the Preview.
3. **Full ADV Command Parity:** Ensure `CHANGE_WINDOW` (`1=Normal`, `2=Feeling`, `3=Emphasis` from `assets/preview_frames.py`), `TEXT_SIZE` (`36` + Tier Ruler `q23..q9` auto-resize), `Q-18` Canvas Ruby, `preview_frame`/`preview_capsule`/`preview_nameplate`/`preview_arrow` canvas tags, and `NO-02` clean-room assets live-update immediately in both Mode 1 and Mode 2.

---

## User Review Required

> [!IMPORTANT]
> **Base Commit Discrepancy (`083b2032` vs local `main` `4985237d`):**
> Your prompt specifies creating branch `fix/preview-2mode-bottom-anchored` off `main` (`083b2032`). In `D:\Misora-Editor`, `origin/main` is at `083b2032` while local `main` is 4 commits ahead at `4985237d` (Story reset/recovery changes in `core/story_*.py` and `story.bat`, touching zero UI files).
> - **Default plan:** Branch strictly off `083b2032` as specified. Please confirm if you prefer `083b2032` or local `main` (`4985237d`).

> [!IMPORTANT]
> **Isolated Git Worktree Strategy:**
> To satisfy both your deliverable requirement (*"Return branch name, worktree path, commit SHA"*) and the workspace rule keeping `D:\Misora-Editor` clean/uncommitted, implementation will run in a dedicated git worktree created via:
> ```powershell
> git worktree add -b fix/preview-2mode-bottom-anchored D:\Misora-Editor-preview-2mode 083b2032
> ```
> All edits, static/AST/Rule-22 checks, and the local commit will occur inside `D:\Misora-Editor-preview-2mode`, leaving `D:\Misora-Editor` completely clean.

> [!NOTE]
> **Two Focused Companion Touches (`assets/preview_frames.py` & `ui/kernels/adv_host_kernel.py`):**
> - `assets/preview_frames.py`: Calibrate the clean-room Pillow Normal frame (`#F7F6F7` pearl-white fill + `#8A7153`/`#DFBA85`/`#9E855D` double bronze-gold rim, removing oversized yellow corner diamonds), sakura-pink gradient nameplate (`#F2AFC8 → #E787AE → #DC729D` with bronze-gold rim & subtle end scroll flourishes), and `#EF9CB9` triangle arrow to match the actual *Princess Connect! Re:Dive* client screenshots (`NO-02` clean-room Pillow only).
> - `ui/kernels/adv_host_kernel.py`: Add minimal hooks in `_refresh_native_adv` and `_on_quick_edit_changed` so `CHANGE_WINDOW` / `TEXT_SIZE` and Quick Edit update the Preview synchronously in both Mode 1 and Mode 2.

---

## Architecture Overview

### Layout Hierarchy Before vs After

```mermaid
flowchart TD
    subgraph Before["Current Layout (Broken)"]
        B_TV["top_view"] --> B_SW["gd_scroll_wrap"]
        B_SW --> B_GC["gd_canvas (scrollable)"]
        B_GC --> B_GI["gd_inner"]
        B_GI --> B_PS["preview_split (PanedWindow inside gd_canvas!)"]
        B_PS --> B_DS["dual_split (txt_dialogue)"]
        B_PS --> B_PC["dialogue_preview_canvas (buried off-screen & shrinks)"]
    end

    subgraph After["Redesigned Layout (Bottom-Anchored / Full-Area)"]
        A_TV["top_view"] --> A_SW["gd_scroll_wrap (Dialogue viewport above Bottom Dock)"]
        A_SW --> A_EV["gd_editor_viewport (top, expand=True; hidden in Legacy)"]
        A_EV --> A_GC["gd_canvas + gd_vscroll"]
        A_GC --> A_GI["gd_inner -> dual_split -> txt_dialogue"]
        A_SW --> A_PD["preview_dock_frame (OUTSIDE gd_canvas!)"]
        A_PD --> A_SEP["preview_dock_sep (1px border, Split only)"]
        A_PD --> A_PC["dialogue_preview_canvas (fixed 760x142 game frame)"]
        A_PD --> A_SX["preview_scroll_x (auto-shown only when narrower than frame)"]
    end
```

### 2-Mode State Machine & 3-Condition Legacy Fallback

```mermaid
stateDiagram-v2
    [*] --> Off : user_mode="off"
    Off --> Split : 1st click on Preview (fits viewport & editor)
    Off --> LegacyAuto : 1st click on Preview (Cond 2 editor_full or Cond 3 viewport_small)
    Split --> LegacyManual : 2nd click on Preview (Cond 1)
    Split --> LegacyAuto : Lines fill editor (Cond 2) or Viewport shrinks (Cond 3)
    LegacyAuto --> Split : Shorter box / lines deleted / Viewport enlarged
    LegacyAuto --> Off : Click Preview (exits Preview cleanly)
    LegacyManual --> Off : 3rd click on Preview
    Split --> Off : Switch to All Script / Box 0 / Close doc
    LegacyManual --> Off : Switch to All Script / Box 0 / Close doc / NGUI format button
    LegacyAuto --> Off : Switch to All Script / Box 0 / Close doc / NGUI format button
```

- **State ownership (zero new `tk.*Var` in `PanelsMixin`):**
  - `app._preview_user_mode`: `"off" | "split" | "legacy"`
  - `app._preview_effective_mode`: `"off" | "split" | "legacy"`
  - `app._preview_fallback_reason`: `None | "manual" | "editor_full" | "viewport_small"`
- **`var_preview_compiled` sync:** Always `True` when `_preview_effective_mode in ("split", "legacy")`, `False` when `"off"`.
- **Zero oscillation guarantee:** `gd_scroll_wrap`'s dimensions `(vp_w, vp_h)` are controlled by `v_paned`, NOT by switching between Split and Legacy inside `gd_scroll_wrap`. Thus re-evaluating Conditions 2 & 3 on `<Configure>` cannot create a feedback loop.

---

## Proposed Changes

### Preview State Machine & Layout Controller

#### [MODIFY] [live_preview.py](file:///d:/Misora-Editor/ui/live_preview.py)
- Define calibrated fixed game-frame constants (measured directly from the actual *Princess Connect! Re:Dive* game client `1253 × 204` → `6.14:1`):
  - `PREVIEW_FRAME_W = 820`
  - `PREVIEW_FRAME_H = 134` (`6.12:1` aspect ratio matching the real game box)
  - `PREVIEW_STAGE_PAD_X = 16` (`852px` natural stage width)
  - `PREVIEW_STAGE_PAD_TOP = 26` (clears `-18px` nameplate protrusion with `8px` top breathing room)
  - `PREVIEW_STAGE_PAD_BOTTOM = 16`
  - `PREVIEW_DOCK_HEIGHT = 176` (`134 + 26 + 16`)
  - `MIN_SPLIT_EDITOR_H = 160` (ruler + horizontal scrollbar + ~4 visible editable lines)
  - `MIN_SPLIT_VIEWPORT_W = 520` (normal Dialogue) / `MIN_SPLIT_DUAL_W = 760` (Dual View active)
- Implement mode inspection & control helpers:
  - `get_user_mode(app)`, `get_effective_mode(app)`, `get_fallback_reason(app)`
  - `is_active(app)`, `is_split_mode(app)`, `is_legacy_mode(app)`
  - `evaluate_effective_mode(app, user_mode, *, raw_text=None) -> tuple[str, str | None]`:
    - Evaluates **Condition 3 (`viewport_small`)** against realized `gd_scroll_wrap` dimensions (`vp_w > 1 and vp_h > 1`): checks `vp_h < dock_h + MIN_SPLIT_EDITOR_H` or `vp_w < min_w` (where `dock_h` accounts for `PREVIEW_DOCK_HEIGHT + 1` plus `16px` if horizontal scrollbar is needed). Unmapped/withdrawn windows (`<= 1px`) do not falsely trigger `viewport_small`.
    - Evaluates **Condition 2 (`editor_full`)** using active dialogue font `linespace + 6` (`spacing1=3, spacing3=3`) times `(line_count + 1)` vs `avail_text_h = vp_h - dock_h - editor_chrome_h` (using nominal `520px` fallback height when unmapped so huge multi-line scripts still trigger deterministically in headless checks).
  - `cycle_preview_mode(app) -> tuple[str, str | None]`:
    - Handles click cycling (`off -> split -> legacy -> off`, or `legacy (auto) -> off` so clicking `Preview` while already in auto-Legacy exits cleanly).
    - Preserves idempotent `var_preview_compiled == False` reset when already `"off"`.
  - `set_preview_mode(app, mode: str, *, render: bool = True)`:
    - Explicit mode setter used by All Script / Box 0 / format-button exits and teardown.
  - `sync_split(app, *, render: bool = True)`:
    - Keeps the existing public name for full compatibility.
    - Packs `preview_dock_frame` at `side="bottom", fill="x", expand=False` (before `gd_editor_viewport`) in Mode 1 (`split`), or forgets `gd_editor_viewport` and packs `preview_dock_frame` at `side="top", fill="both", expand=True` in Mode 2 (`legacy`), or forgets `preview_dock_frame` and restores `gd_editor_viewport` in Mode `"off"`.
    - Saves `(file_path, box_idx, is_box0, caret, sel_range, y_top)` when entering Mode 2 (`legacy`) and restores it when leaving Mode 2 back to Mode 1 or `"off"`.
    - Keeps `txt_dialogue` populated and `_widget_owners["dialogue"]` intact in Mode 2 while setting `state="disabled"`, so `AdvInspector._adv_flush()` still works for live `CHANGE_WINDOW` / `TEXT_SIZE` edits in Mode 2!
    - Updates `cb_compiled` tooltip (`set_tooltip_text`) to reflect active mode + auto-fallback reason, and calls `app._update_top_header_title()`.
  - `on_viewport_configure(app)` & `on_dialogue_content_changed(app, *, immediate: bool = False)`:
    - Coalesces `<Configure>` resize/sash events via the existing single `_live_preview_timer` (already cleaned up in `lifecycle_prefs_kernel.py`) so zero new timer leaks can occur.
    - Re-evaluates Conditions 2 & 3 dynamically on text edits, box switches, and viewport resizes.
  - **Live Actor → Nameplate sync in `render_now(app)`:**
    - Resolve live speaker as `app.speaker_var.get() if app._widget_owner_matches("speaker") else box.speaker` (matching how `txt_dialogue` is read live for text) so the Preview nameplate always matches the `Actor:` input identically, even while typing.
  - Update `install_box_wheel(app)` surfaces from `(app.gd_canvas, app.continuous_wrap)` to `(app.gd_scroll_wrap, app.continuous_wrap)` so `Ctrl+MouseWheel` box navigation also works over the bottom-anchored and full-area Preview.

---

### Panels Layout Hierarchy (AST-Lock Preserved)

#### [MODIFY] [panels.py](file:///d:/Misora-Editor/ui/mixins/panels.py)
- Inside `_build_main_panels` (preserving exact **13 callables** on `PanelsMixin` and exact **2 `tk.*Var`s** `var_dialogue_box_sel` & `speaker_var`):
  - Keep `self.gd_scroll_wrap` packed in `top_view` (preserving `test_t01_empty_state_overlay` and `test_pa02b_live_tk` invariants).
  - Add `self.gd_editor_viewport = self._tag_role(tk.Frame(self.gd_scroll_wrap, bg=t["bg_panel"]), "panel")` packed `side="top", fill="both", expand=True`, parenting `gd_vscroll` and `self.gd_canvas`.
  - Remove `self.preview_split` `PanedWindow` from inside `gd_inner`; pack `self.dual_split` directly inside `text_container` (`fill="both", expand=True`).
  - Create `self.preview_dock_frame` as a child of `self.gd_scroll_wrap` (unpacked initially), containing:
    - `self.preview_dock_sep` (`1px` top border divider, role `"sash"`),
    - `self.preview_scroll_x` (`ttk.Scrollbar(self.preview_dock_frame, orient="horizontal")`),
    - `self.dialogue_preview_canvas` (`tk.Canvas` with `height=180`, `xscrollcommand=self.preview_scroll_x.set`),
    - `self.txt_dialogue_preview` and `self._dialogue_preview_win` (unchanged attributes & bindings).
  - Bind `<Configure>` on `self.gd_scroll_wrap` to coalesce viewport re-evaluation via `ui.live_preview.on_viewport_configure(self)`.
- Update `_sync_preview_toggle_availability`:
  - Call `set_preview_mode(self, "off")` when `preview_disabled` (`is_cont or is_box0`).
- Update `_update_top_header_title`:
  - `"All Script"` when `var_continuous_view.get()`.
  - `"Dialogue + Preview (Split)"` when story doc & effective mode is `"split"`.
  - `"Dialogue Preview (Full)"` when story doc & effective mode is `"legacy"`.
  - `"Dialogue Preview"` when plain-text & `var_preview_compiled.get()`.
  - `"Dialogue"` otherwise.
- Update `_on_dialogue_preview_configure`:
  - Schedule re-centering / horizontal scrollregion sync via `ui.live_preview.schedule(self)`.

---

### Fixed-Size Game-Accurate Renderer, Clean-Room Assets & Editor Resize

#### [MODIFY] [preview_frames.py](file:///d:/Misora-Editor/assets/preview_frames.py)
- Keep 100% pure Pillow clean-room drawing (`NO-02` compliant) while matching actual *Princess Connect! Re:Dive* colors & visual geometry:
  - `get_dialogue_frame_image(..., window_type=1)`: sleek rounded pearl-white frame (`#F9F7F8` → `#F2F0F3` subtle vertical fill, `#F7F6F7` center passing `cg > 230`) with authentic bronze-gold double rim (`#8A7153` outer, `#DFBA85` champagne-gold band, `#9E855D` inner hairline, `#FFFFFF` inner rim); remove oversized corner diamonds. Preserve `window_type=2` (`Feeling` thought cloud) and `window_type=3` (`Emphasis` burst).
  - `get_dialogue_nameplate_image(...)`: smooth sakura-pink vertical gradient (`#F2AFC8` top → `#E787AE` mid → `#DC729D` bottom — keeping pink RGB dominance `r > 150`, `r > g + 40`, `r > b + 20`), bronze-gold double border (`#8A7153` / `#DFBA85`), subtle gold left/right end curls.
  - `get_dialogue_triangle_image(...)`: default soft pastel pink `#EF9CB9` with `#FFFFFF` outline.

#### [MODIFY] [theme_style_kernel.py](file:///d:/Misora-Editor/ui/kernels/theme_style_kernel.py)
- In `_render_dialogue_preview_frame(self, speaker, raw_text)`:
  - Replace viewport-shrinking `frame_w`/`frame_h` math with fixed game-accurate constants (`PREVIEW_FRAME_W = 820`, `PREVIEW_FRAME_H = 134`, `pad_x = round(frame_w * 0.065) = 53`, `pad_y = round(frame_h * 0.20) = 27`, `win_w = 714`, `max_inner_h = 80`).
  - **Completely remove the over-engineered musical note `♪`** (`if getattr(box, "voice_cue", None): sp_clean += "   ♪"` deleted!) so the nameplate renders the exact actor name (`sp_clean`) identically to the actual game and `Actor:` field.
  - Apply measured game colors: Normal box fill `#F7F6F7`, dialogue text `#2F363E`, nameplate fill `#E787AE` with single crisp `#FFFFFF` text item (`len(text_items) == 1`), bronze-gold border `#8A7153`, triangle arrow `#EF9CB9`.
  - Calibrate nameplate placement to actual game proportions: `plate_x1 = frame_x + round(frame_w * 0.044)` (`+36px`), `plate_y1 = frame_y - 18`, `plate_h = 27`, `plate_w = min(frame_w - 64, max(round(frame_w * 0.30), int(f.measure(sp_clean)) + 44))`.
  - Keep `base_px` and `preview_px = max(7, min(96, round(base_px * q / 23)))` strictly dependent on `PREVIEW_FRAME_W`, `PREVIEW_FRAME_H`, `d_fam`, and `q` (`TEXT_SIZE` `36` or Tier Ruler `q23..q9` auto-resize) — zero dependence on `winfo_width()`/`winfo_height()`.
  - Keep `CHANGE_WINDOW` (`1=Normal`, `2=Feeling`, `3=Emphasis` via `assets.preview_frames.get_dialogue_frame_image`), `Q-18` Canvas Ruby (`ui.preview_ruby`), `preview_frame`/`preview_capsule`/`preview_nameplate`/`preview_arrow` tags, and `NO-02` intact. Explicitly call `canvas.tag_raise("preview_nameplate")` after drawing the capsule so the nameplate always sits cleanly on top of the frame rim and never clips behind it.
  - Center `frame_x` / `frame_y` within `dialogue_preview_canvas` when larger than the game frame (`frame_x = max(PREVIEW_STAGE_PAD_X, (eff_w - frame_w) // 2)`, `frame_y = max(PREVIEW_STAGE_PAD_TOP, (eff_h - frame_h + 8) // 2)`).
  - Compute `scrollregion` to cover the full fixed frame plus any intentional text/ruby bleed; pack `self.preview_scroll_x` at `side="bottom", fill="x"` ONLY when `canvas_w > 1 and scroll_w > canvas_w + 2`, otherwise `pack_forget()` and reset `xview_moveto(0.0)`.
- In `_hide_dialogue_preview_and_restore_editor`:
  - Delegate to `live_preview.sync_split(self)` and restore `clean_editor_row` / `ruler_clean` cleanly.
- In `_apply_theme_and_fonts_live`:
  - Guard `preview_split` cleanly (only style if present; `preview_dock_frame` and `preview_dock_sep` are styled automatically via `_misora_role` `"panel"` / `"sash"`).
- In `_auto_resize_dialogue_box`:
  - Remove the old `target_lines = 5` clamp that fought `preview_split`; use `max(4, min(32, len(lines) + 1))` when in Mode 1 (`split`) and `max(7, min(32, len(lines) + 1))` when Preview is off.

---

### Document Switching, Box Edits, Host Wiring & ADV Parity

#### [MODIFY] [document_io_kernel.py](file:///d:/Misora-Editor/ui/kernels/document_io_kernel.py)
- In `_update_views`:
  - On plain-text (`not self.current_doc`) or empty story (`not self.current_doc.boxes`): call `live_preview.hide_story_preview(self)` (without clobbering plain-text compiled preview `var_preview_compiled`).
  - On Box 0 (`is_box0_active`): call `live_preview.set_preview_mode(self, "off")`.
  - On regular story box in Dialogue mode: avoid calling `_hide_dialogue_preview_and_restore_editor()` before populating `txt_dialogue` (prevents flicker); populate `txt_dialogue`, run `_auto_resize_dialogue_box()`, then call `live_preview.sync_split(self)` so Conditions 2 & 3 evaluate for the newly active box and render synchronously!

#### [MODIFY] [box_edit_kernel.py](file:///d:/Misora-Editor/ui/kernels/box_edit_kernel.py)
- In `_commit_widget_edit` and `_on_dialogue_edited`:
  - Guard `txt_dialogue` edits when `live_preview.is_legacy_mode(self)` is `True` (keeping Mode 2 read-only, while allowing Speaker and Quick Edit mutations to work and refresh Preview).
  - After committing an edit in `_on_dialogue_edited`, invoke `live_preview.on_dialogue_content_changed(self)` so adding lines/Enter breaks live-evaluates Condition 2 (`editor_full`) and updates the Preview.
- In `_commit_speaker_edit`:
  - Call `live_preview.render_now(self)` (when active) so Speaker edits update the Preview nameplate immediately in both Mode 1 and Mode 2.

#### [MODIFY] [misora.py](file:///d:/Misora-Editor/misora.py)
- In `_on_toggle_preview_compiled`:
  - Keep All Script and Box 0 fail-closed guards (calling `live_preview.set_preview_mode(self, "off")`).
  - For story docs, call `eff_mode, reason = live_preview.cycle_preview_mode(self)`, resize dialogue box, update header title, and display mode-specific status bar text.
  - Preserve plain-text compiled preview path untouched.
- In `apply_ngui_wrapper` and `on_insert_ruby`:
  - If `live_preview.is_legacy_mode(self)`, exit Legacy cleanly via `live_preview.set_preview_mode(self, "off")` before modifying `txt_dialogue`.

#### [MODIFY] [adv_host_kernel.py](file:///d:/Misora-Editor/ui/kernels/adv_host_kernel.py)
- In `_refresh_native_adv`:
  - Call `live_preview.render_now(self)` so `CHANGE_WINDOW` (`Normal`/`Feeling`/`Emphasis`) and `TEXT_SIZE` (`36`) live-update Preview immediately in both Mode 1 and Mode 2.
- In `_on_quick_edit_changed`:
  - After syncing `updated_box.clean_text` into `txt_dialogue`, call `live_preview.on_dialogue_content_changed(self, immediate=True)` so Quick Edit keeps `txt_dialogue` disabled in Mode 2, re-evaluates Condition 2 if lines changed, and live-updates Preview synchronously.

---

## Verification Plan

Per the hard constraints (**STOP BEFORE RUNNING TESTS**: do NOT run `unittest`, do NOT regenerate N-4, do NOT merge to `main`, and do NOT push), execution will run ONLY the 4 authorized verification gates inside `D:\Misora-Editor-preview-2mode` with `PYTHONDONTWRITEBYTECODE=1` and `py -3.12 -B -W error::SyntaxWarning`:

1. **BOM-Safe UTF-8-SIG In-Memory Compile:** Compile all touched `.py` files (`assets/preview_frames.py`, `ui/live_preview.py`, `ui/kernels/theme_style_kernel.py`, `ui/mixins/panels.py`, `ui/kernels/document_io_kernel.py`, `ui/kernels/box_edit_kernel.py`, `ui/kernels/adv_host_kernel.py`, `misora.py`) via `compile(Path(p).read_text(encoding="utf-8-sig"), p, "exec")`.
2. **AST & Architecture Lock Check:**
   - Zero runtime module-scope `import misora` / `from misora import ...` across all `ui/**/*.py`.
   - `PanelsMixin` AST lock: exact 13 callables, exact 2 `tk.*Var` (`var_dialogue_box_sel`, `speaker_var`), zero `super()`, `btn_dash` parented to `self` and unmapped.
   - Exact 9-mixin MRO on `MisoraApp` ending in `tk.Tk`.
3. **Fresh-Process Rule 22 Check:** Verify `core` pure-stdlib / zero-`tkinter` / zero-`misora` boundaries and `ui.live_preview` / `ui.mixins.panels` standalone import without importing `misora` or instantiating `tk._default_root`.
4. **Zero New `.pyc` Check:** Compare `.pyc` file count before vs after across the worktree (`0` new `.pyc`).

Then commit locally on `fix/preview-2mode-bottom-anchored` with message:
`feat(ui): redesign Preview with bottom-anchored fixed-size Split and 3-condition Legacy fallback`
and STOP, returning branch name, worktree path, commit SHA, changed files, and test notes for the Test/Chores Agent.
