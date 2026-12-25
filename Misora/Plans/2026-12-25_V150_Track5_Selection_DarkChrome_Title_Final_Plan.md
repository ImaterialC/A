# Finalized Implementation Plan — `v1.5.0` Track 5: All Script Excel-Like Selection & Highlighting, Dark Native Chrome, and Right-Aligned Title Version

- **Status:** Finalized Plan (audited against live codebase; awaiting Project Lead GO for execution)
- **Target Repo & Verified Baseline:** `ImaterialC/Misora-Editor` @ `main` `40033c80d4bab3dafdc13222ea0a8d2ef627c0a5` (internal `__version__ = "1.4.15.38"`, Hosted CI pinned at **43 suites**, N-4 symbol index green at `3b33490f`)
- **Supersedes Draft:** `Misora/Plans/2026-12-25_V150_Track5_Selection_DarkChrome_Title_Draft_Plan.md` (`75697e4b13e63f1e6f787b495044197c4f13410b`)
- **Master Roadmap Ledger:** `Misora/Plans/2026-12-25_Backlog_Bugs_And_Wishlist_Ledger.md` (`a643d2d131b56eb85c8fcde048e645320c47f89b`) — covers **`WISH-09`** (reconciles `T-10`), **`WISH-10`**, and **`WISH-11`**.
- **Governance & Release Policy (`DEC-01A` / `DEC-04` / `DEC-16` / Rule 22):**
  - Keep internal `__version__ = "1.4.15.38"` during Track 5 (release cut to `v1.5.0` follows in a separate PR).
  - Keep Hosted CI pinned at **43 suites** (add pure-Python headless tests to existing registered suites; add a standalone live-Tk suite `tests/test_v15_track5_live_tk.py` outside headless CI, mirroring Track 4).
  - Zero edits to `assets/icons/**` (`DEC-04`). Zero `.pyc` files (`python -B -W error::SyntaxWarning`). Regenerate & `--check` `docs/architecture/MISORA_SYMBOL_INDEX.md` (N-4) after Python changes.

---

## 1. Audit Findings, Criticisms & Architectural Improvements Over the Draft

Inspecting the live codebase and all 13 `test_mod_*` + stabilization/contract test suites uncovered **seven concrete gaps or traps** in the draft plan:

1. **`test_mod_10` strictly locks `AllScriptViewMixin` to 55 exact method names (`tests/test_mod_10_ui_mixins_all_script_view_extract.py:88-90`).**
   - Adding even one new method to `AllScriptViewMixin` fails Hosted CI.
   - **Design fix:** Place pure selection/palette math in module-level helpers (or `ui/theme_utils.py`) and host selection-anchor/step orchestration on `MisoraApp` in `misora.py`. Reuse existing `AllScriptViewMixin` methods with backwards-compatible optional `event=None` parameters (`_on_as_card_click`, `_on_as_card_sel_click`, `_on_as_box0_click`, `_on_as_box0_sel_click`) and extend `_on_as_card_key_scroll(card, direction)` to accept `"shift_up"` / `"shift_down"`.
2. **`test_stab_w2_01_t03_all_script_highlight.py::test_07` locks non-active selected cards to `bg == bg_panel` (`L157`, `L339-352`).**
   - That test predates `T-10` / `WISH-09` and confirms that **plain card clicks and `on_next_box`/`on_prev_box` MUST preserve `_selected_boxes`** (checkbox selection is persistent across pointer movement).
   - **Design fix:**
     - Keep Active Pointer background at `theme["highlight_bg"]` + `misora_pink` 2px border + `▶` badge (preserving `_highlighted_visible_indices()` and the `T-03` single-active invariant).
     - Give Selected non-active cards a distinct cool-blue tinted fill (`sel_bg` blended from `bg_panel` toward `accent_blue`), `accent_blue` 1px border, and checked icon.
     - Give **Active Pointer + Selected** cards `highlight_bg` card fill + `misora_pink` 2px border + `▶` badge **combined with** a cool-blue `left_rail` selection stripe (`sel_rail_bg`), checked icon, and `accent_blue` body outline so BOTH states are unmistakable while keeping `T-03` single-active checks intact.
     - Reconcile `tests/test_stab_w2_01_t03_all_script_highlight.py::_assert_single_active()` so non-active selected cards expect `sel_bg` while unselected non-active cards expect `bg_panel`.
3. **Virtualized card recycling breaks keyboard focus during sustained `Shift+Up/Down` walks.**
   - `_focus_continuous_box()` does not move Tk focus to the newly active visible card. Holding `Shift+Down` past ~10 boxes scrolls the initially focused `_AllScriptPoolCard` off-screen, recycles/hides it, and drops further key events.
   - **Design fix:** Anchor `Shift+Up/Down` stepping on authoritative `(-1 if self.is_box0_active else self.current_box_idx)` (never `card.bound_box_idx`), and after `_focus_continuous_box(new_idx)` re-focus the newly active visible card's `txt_body` (or `box0.txt_summary` / `cont_canvas`) whenever focus was inside All Script. Also bind `<Shift-Button-1>` directly on `txt_body`, `txt_source`, `txt_summary`, and `txt_source_summary` returning `"break"` so Tk's default `Text` class binding does not select characters inside read-only cards during `Shift+Click`.
4. **19 classic `tk.Scrollbar` widgets across 8 UI files ignore dark colors on Windows.**
   - Misora already calls `style.theme_use("clam")` in `_apply_styles()` (`misora.py:3080`), yet defines **zero `TScrollbar` rules** and still constructs **19 classic `tk.Scrollbar` instances** (which render native Win32 bright white/gray scrollbars regardless of theme).
   - **Verified safe:** Zero callers pass `tk.Scrollbar`-only options (`bg`, `troughcolor`, `activebackground`, `width`, `bd`), and migrating all 19 instances to `ttk.Scrollbar` trips **zero** `test_mod_*` or `test_pa02b` AST locks.
5. **36 `tk.Toplevel` creation sites (18 subclasses + 18 direct calls) should NOT be patched individually for dark title bars.**
   - Patching every dialog constructor is error-prone and risks `test_mod_11` AST locks in `ui/mixins/shell_integration.py`.
   - **Superior alternative:** Bind class-wide `self.bind_class("Toplevel", "<Map>", self._on_toplevel_map_win_chrome, add="+")` in `MisoraApp` (skipping `wm_overrideredirect()` popups such as ToolTip, Splash, and Speaker Autocomplete), apply on `MisoraApp.deiconify()` (eliminating first-reveal white title-bar flash after splash), and walk all descendant `tk.Toplevel` windows recursively in `_apply_theme_and_fonts_live()`.
6. **Windows DWM title-bar repaint & HWND resolution pitfalls:**
   - Tk's `winfo_id()` returns the inner client HWND, not the top-level frame HWND. `core/win_chrome.py` must resolve the same-process root wrapper via `user32.GetAncestor(hwnd, GA_ROOT=2)` (fallback `GetParent` -> `hwnd`) + `_is_own_window()` (matching `core/win_clipboard.py`), try `DWMWA_USE_IMMERSIVE_DARK_MODE = 20` with fallback `19`, and invoke `SetWindowPos(..., SWP_NOMOVE | SWP_NOSIZE | SWP_NOZORDER | SWP_NOACTIVATE | SWP_FRAMECHANGED)` so live Light <-> Dark toggles repaint immediately on Windows 10/11.
7. **`WISH-11` has two hidden gaps not caught in the draft:**
   - `misora.py:596` sets `self.title("Misora: Story Editor")` on startup before any file opens — without updating line 596, launching with no file omits `v<version>`.
   - `tests/test_v15_s11d_import_ux_productivity.py` has **two** failing assertions under `WISH-11`: not only line `565` (`assertEqual(title, "Misora: Story Editor")`), but also lines `504–508` (`meta_suffix_a = title_a.split(" — ", 1)[1]` asserting `len <= 65` and `endswith("…")`), because appending ` — Misora: Story Editor v<ver>` introduces a second `" — "` separator.

---

## 2. Design Decisions for Project Lead Sign-Off

1. **Disjoint-Selection-Preserving `Shift` Range (Base + Live Range):** Plain card clicks and `Alt+Up/Down` continue to **preserve** existing checked boxes (`_selected_boxes`), matching `test_stab_w2_01::test_07` and Misora's checkbox workflow. During a `Shift+Arrow` / `Shift+Click` gesture, Misora tracks `_as_shift_range` against a frozen base set (`prev_selected - prev_shift_range`), so:
   - Starting from 0 selected and pressing `Shift+Down` 3x then `Shift+Up` 1x cleanly **extends and shrinks** `{2,3,4,5}` -> `{2,3,4}` (and crosses anchor cleanly to `{1,2}`).
   - Previously checked disjoint boxes outside the active shift-range (e.g., checking Box #1, clicking Box #5, then `Shift+Clicking` Box #8) are **preserved** (`{0, 4, 5, 6, 7}`) rather than wiped.
   - *(Alternative: pure Excel replace mode where any `Shift+Click`/`Shift+Arrow` wipes unrelated checked boxes.)*
2. **`Shift+Click` on Checkbox vs Card Body:**
   - `Shift+Click` on a **card body/header** selects the range AND moves Active Pointer to the clicked card (so immediate `Shift+Up/Down` continues from there).
   - `Shift+Click` on a **checkbox (`lbl_sel`)** selects the range from anchor to that box while keeping Active Pointer unchanged (consistent with plain checkbox clicks not hijacking your editing/Insert-Box pointer).
3. **Speaker Pin vs `Shift+Up/Down`:** In All Script view (where all boxes render contiguously even when Speaker Pin is ON), `Shift+Up/Down` steps strictly by visual slot order (`±1`, including Box 0 if present), while plain `on_prev_box`/`on_next_box` keeps Speaker Pin jumping.
4. **Optional `<Escape>` in All Script:** Pressing `<Escape>` while focus is on an All Script card/canvas and `_selected_boxes` is non-empty can clear selection (when no modal/search bar/popup consumes it). Confirm if desired or keep `<Escape>` a no-op.

---

## 3. Architecture & State Flow

```mermaid
stateDiagram-v2
    [*] --> Normal: is_active=False, is_selected=False
    Normal --> ActivePointer: Click card / Nav (bg=highlight_bg, border=2px misora_pink, badge=▶)
    Normal --> SelectedOnly: Checkbox click / Shift-range (bg=sel_bg, border=1px accent_blue, badge=◆)
    ActivePointer --> ActiveAndSelected: Shift+Up/Down or Checkbox click (bg=highlight_bg, border=2px misora_pink, left_rail=sel_rail_bg, body_border=accent_blue, badge=▶)
    SelectedOnly --> ActiveAndSelected: Click card / Shift+Click card
    ActiveAndSelected --> ActivePointer: Uncheck / Deselect All
    ActiveAndSelected --> SelectedOnly: Move pointer away
```

```mermaid
flowchart LR
    A["MisoraApp._apply_theme_and_fonts_live()"] --> B["_apply_styles(): clam TScrollbar Dark/Light"]
    A --> C["core/win_chrome.py: apply_windows_dark_title_bar_to_tk(self, is_dark)"]
    A --> D["Recursive walk of descendant tk.Toplevel windows"]
    E["bind_class('Toplevel', '<Map>')"] --> F["Skip wm_overrideredirect() popups"]
    F --> C
    G["MisoraApp.deiconify()"] --> C
```

---

## 4. Proposed Changes

### Component 1 — `WISH-09`: All Script Excel-Like Range Selection & 4-State Pointer-vs-Selected Visuals

#### `[MODIFY]` `ui/theme_utils.py`
Add pure-Python color blending (`blend_hex_color`) and `get_all_script_card_palette(theme, *, is_active, is_selected)` (zero Tk dependency, WCAG >= 4.5 guaranteed across all 4 built-in presets and custom themes, plus collision fallback if custom `accent_blue` blend equals `bg_panel` or `highlight_bg`).

| State | `card_bg` / `hdr_bg` | `rail_bg` | `border_col` | `border_w` | `body_border` | Badge |
|---|---|---|---|---|---|---|
| Normal | `bg_panel` | `bg_panel` | `border` | `1` | `border` | `◆` |
| Active Pointer only | `highlight_bg` | `highlight_bg` | `misora_pink` | `2` | `border` | `▶` |
| Selected only | `sel_bg` | `sel_rail_bg` | `accent_blue` | `1` | `accent_blue` | `◆` |
| Active Pointer + Selected | `highlight_bg` | `sel_rail_bg` | `misora_pink` | `2` | `accent_blue` | `▶` |

#### `[MODIFY]` `ui/mixins/all_script_view.py`
- **Preserve `test_mod_10` lock strictly:** Keep **exactly the same 55 callables** on `AllScriptViewMixin`.
- Add pure module-level helpers (not on `AllScriptViewMixin`):
  - `_compute_as_selectable_order(doc: Any) -> List[int]`: returns `[-1, 0, ..., N-1]` if `doc.has_metadata()` else `[0, ..., N-1]`.
  - `_compute_as_shift_selection(order, current_selected, anchor, target, prev_shift_range) -> Tuple[Set[int], Set[int], int]`: deterministic extend/shrink/anchor-cross range solver preserving disjoint base selections.
- **`_AllScriptPoolCard.__init__` & `_AllScriptBox0Card.__init__`:**
  - Pass `e` into `_on_as_card_click(c, e)`, `_on_as_card_sel_click(c, e)`, `_on_as_box0_click(e)`, `_on_as_box0_sel_click(e)`.
  - Bind `<Shift-Button-1>` on `txt_body`, `txt_source`, `txt_summary`, `txt_source_summary` to call `_on_as_card_click(c, e)` / `_on_as_box0_click(e)` and return `"break"` (suppressing Tk's default `Text` class character-selection on read-only cards).
  - Bind `<Shift-Up>` and `<Shift-Down>` on `txt_body`, `txt_source`, `txt_summary`, `txt_source_summary` (calling `_on_as_card_key_scroll(c, "shift_up"|"shift_down")` on pool cards, and routing Box 0 through `self.app._on_as_shift_arrow(-1|1)`), returning `"break"`.
  - Bind `<Up>` / `<Down>` on `_AllScriptBox0Card` (`txt_summary`, `txt_source_summary`), and focus `card.txt_body` / `box0.txt_summary` on plain card clicks so keyboard arrows work immediately after clicking anywhere on a card.
- **`_apply_as_card_visual_state(self, card, is_active)` & `_bind_as_box0_card(self)`:**
  - Apply `get_all_script_card_palette(t, is_active=is_active, is_selected=is_selected)` in-place across `card`, `left_rail`, `sel_slot`, `lock_slot`, `content_col`, `hdr`, `dual_hdr`, `body_wrap`, `lbl_sel`/`lbl_lock` icon `bg_hex=rail_bg`, and `txt_body`/`txt_summary` `highlightbackground=body_border`.
  - Preserve `resolve_legacy_callable("best_contrast_fg", best_contrast_fg)` calls (required by `test_mod_10::test_03`).
- **Event handlers (backwards-compatible optional `event: Optional[tk.Event] = None`):**
  - `_on_as_card_click(self, card, event=None)` / `_on_as_box0_click(self, event=None)`: Shift (`state & 0x0001`) calls `self._as_apply_shift_range(target_idx, move_pointer=True)`; non-Shift preserves `_selected_boxes`, moves pointer, sets `_as_selection_anchor = target_idx`, `_as_shift_range = None`.
  - `_on_as_card_sel_click(self, card, event=None)` / `_on_as_box0_sel_click(self, event=None)`: Shift calls `self._as_apply_shift_range(target_idx, move_pointer=False)`; non-Shift toggles single box, sets `_as_selection_anchor = target_idx`, `_as_shift_range = None`.
  - `_on_as_card_key_scroll(self, card, direction)`: handles `"shift_up"` / `"shift_down"` via `self._on_as_shift_arrow(-1|1)`, preserving existing `line_cnt > 3` internal scroll behavior for plain `"up"`, `"down"`, `"prior"`, `"next"` (`test_v15_s10::test_probe_3`).
  - `_on_select_all_boxes`, `_on_deselect_all_boxes`, `_on_toggle_select_box_mode`: reset `_as_shift_range = None` (and clear `_as_selection_anchor` on deselect/disable).

#### `[MODIFY]` `misora.py` & `ui/mixins/panels.py`
- In `MisoraApp.__init__`: initialize `self._as_selection_anchor: Optional[int] = None` and `self._as_shift_range: Optional[Set[int]] = None`.
- Add `MisoraApp` host methods (outside `AllScriptViewMixin` so `test_mod_10` stays at 55):
  - `_as_apply_shift_range(self, target_idx: int, *, move_pointer: bool) -> None`
  - `_on_as_shift_arrow(self, delta: int) -> str` (steps pointer ±1 along `_compute_as_selectable_order`, updates range, and re-focuses active visible card's `txt_body` / `box0.txt_summary` / `cont_canvas` so sustained keyboard walks survive pool recycling)
  - `_reset_as_selection_anchor(self) -> None` (called on `open_file`, `close_file`, `on_select_whole_story`, `on_insert_continuation_box`, `on_delete_artificial_box`, structural `_apply_delta`, and Auto Word Wrap auto-insert).
- In `ui/mixins/panels.py` (`_build_main_panels`): bind `<Shift-Up>` / `<Shift-Down>` on `self.cont_canvas` and `self.txt_all_script` — **never** on global `self` or editable `tk.Text`/`tk.Entry` widgets.

---

### Component 2 — `WISH-10`: Pure-Stdlib Windows DWM Dark Title Bar & Full Dark/Light Scrollbar Theming

#### `[NEW]` `core/win_chrome.py`
Pure-stdlib, zero-Tk Windows DWM helper modeled after `core/win_clipboard.py`:
- `DWMWA_USE_IMMERSIVE_DARK_MODE = 20`, `DWMWA_USE_IMMERSIVE_DARK_MODE_BEFORE_20H1 = 19`, `GA_ROOT = 2`, `SWP_FRAMECHANGED_FLAGS = 0x0037`.
- `resolve_top_level_hwnd(hwnd: int) -> Optional[int]`: uses `user32.GetAncestor(hwnd, GA_ROOT)` (fallback `GetParent` -> `hwnd`) gated by `_is_own_window()` (`IsWindow` + `GetWindowThreadProcessId == os.getpid()`).
- `apply_windows_dark_title_bar(hwnd: int, enabled: bool) -> bool`: safe `False` no-op on non-Windows; tries `DWMWA=20`, falls back to `19`, and triggers `SetWindowPos(..., SWP_FRAMECHANGED_FLAGS)` for immediate live repaint without stealing focus.
- `apply_windows_dark_title_bar_to_tk(window: Any, enabled: bool) -> bool`: duck-typed (zero `tkinter` import), skips `wm_overrideredirect()` borderless popups, deduplicates repeated `(top_hwnd, enabled)` calls via `window._misora_dwm_dark_state`, swallows `TclError`/`OSError`.

#### `[MODIFY]` `misora.py`
1. **DWM Dark Title Bar Lifecycle Integration:**
   - Add `_apply_windows_title_bar_theme(self, window: Any = None) -> None` and `_on_toplevel_map_win_chrome(self, event: Any) -> None` on `MisoraApp`.
   - Bind `self.bind_class("Toplevel", "<Map>", self._on_toplevel_map_win_chrome, add="+")` (guarded by `not getattr(self, "_destroyed", False)` and `self.winfo_exists()`).
   - Call `_apply_windows_title_bar_theme(self)` in `deiconify()` right after `super().deiconify()`.
   - In `_apply_theme_and_fonts_live()`: apply to `self` and recursively walk all live descendant `tk.Toplevel` windows (catching nested dialogs such as `OptionsSettingsModal -> MTLSettingsDialog`).
2. **Dark & Light `TScrollbar` (`clam`) Styling in `_apply_styles()`:**
   - Configure `"TScrollbar"`, `"Vertical.TScrollbar"`, and `"Horizontal.TScrollbar"` with dark/light theme-derived `troughcolor`, `background`, `bordercolor`, `darkcolor`, `lightcolor`, `arrowcolor`, `gripcount=0`, `relief="flat"`, plus `style.map(...)` for `disabled`, `pressed` (`misora_pink_active`), and `active` hover states.

#### `[MODIFY]` Migrate all 19 remaining classic `tk.Scrollbar` widgets to `ttk.Scrollbar`
Zero `tk.Scrollbar`-specific options exist and zero `test_mod_*` or `test_pa02b` AST locks are impacted:
- `ui/mixins/panels.py` (7): `res_scroll_y`, `res_scroll_x`, `files_scroll_y`, `files_scroll_x`, `gd_vscroll`, `self.clean_scroll_x`, `self.cont_scroll_y`.
- `ui/mixins/bottom_dock.py` (4): `self.qe_scroll_y`, `self.qe_scroll_x`, `raw_scroll_y`, `raw_scroll_x`.
- `ui/mixins/mtl_drawer.py` (2): `vscroll`, `list_scroll`.
- `ui/mixins/side_drawer.py` (1): `g_scroll`.
- `ui/dual_view.py` (1): `self.source_scroll_x` + `from tkinter import ttk`.
- `ui/ai_prompt_panel.py` (1): `self._scroll_y` (`Optional[ttk.Scrollbar]`).
- `ui/dialogs/debug_console.py` (2): `ybar`, `xbar`.
- `ui/dialogs/mtl.py` (1): `sb` (`AIPromptSettingsDialog`).

---

### Component 3 — `WISH-11`: Right-Aligned Window Title Version

#### `[MODIFY]` `misora.py`
- **`MisoraApp.__init__` (`L596`):** Update initial title to `self.title(f"Misora: Story Editor v{__version__}")`.
- **`MisoraApp._build_window_title(self) -> str` (`L6847-6873`):**
  - No file open: `Misora: Story Editor v<version>`
  - File open without metadata: `<*>filename.unity3d — Misora: Story Editor v<version>`
  - File open with Box 0 metadata (sanitized, `<= 65`-char Q-12 truncation with `…`): `<*>filename.unity3d — Episode Title (Sub) — Misora: Story Editor v<version>`

---

### Component 4 — Tests & Index Parity

#### `[MODIFY]` Registered Headless CI Suites (keeping Hosted CI pinned at 43 suites)
- `tests/test_bugfix_w3a_ui_shell_codec.py`: pure-Python tests for `core/win_chrome.py` (non-Windows no-op, mocked Win32 `DWMWA=20`, `20 -> 19` fallback, foreign-HWND rejection, `overrideredirect` skip, state cache) and `MisoraApp._build_window_title()` (`WISH-11` full matrix).
- `tests/test_pa02b_headless_contract.py`: pure-Python tests for `WISH-09` (`_compute_as_selectable_order`, `_compute_as_shift_selection` extend/shrink/anchor-cross/disjoint-base/Box 0, `get_all_script_card_palette` 4-state distinctness + WCAG >= 4.5 + custom-theme collision guard) plus static guard verifying zero `tk.Scrollbar(` calls remain in `misora.py`/`ui/` and `TScrollbar` styling exists in `_apply_styles()`.

#### `[MODIFY]` Pre-Existing Live-Tk Test Reconciliations
- `tests/test_stab_w2_01_t03_all_script_highlight.py`: reconcile `_assert_single_active()` (`L154-159`) so non-active selected cards expect `sel_bg` (`!= bg_panel`, `!= highlight_bg`) while unselected non-active cards expect `bg_panel`.
- `tests/test_v15_s11d_import_ux_productivity.py`: reconcile `test_probe_4` (`L504-508` middle-segment Q-12 truncation + right-aligned version check, and `L565` base title `f"Misora: Story Editor v{misora.__version__}"`).

#### `[NEW]` `tests/test_v15_track5_live_tk.py`
Standalone live-Tk regression suite (excluded from headless CI, mirroring Track 4):
- Virtualized 35-box All Script `Shift+Down`/`Shift+Up` walk across pool recycling (pool cap <= 1,000, 0 `_render_continuous_view()` calls, focus persistence, extend/shrink/anchor-cross, Box 0 inclusion, `Shift+Click` on card vs checkbox).
- 4-state card rendering in Light & Dark themes + verification that `Shift+Up/Down` in `txt_quick_edit` retains native text selection.
- `ttk.Scrollbar` dark/light `TScrollbar` style verification + DWM hook invocation on `deiconify()`, `Toplevel` `<Map>`, and live theme switch.
- Live startup, dirty `*` prefix, Box 0 edit/undo, and tab-close title bar checks (`WISH-11`).

#### `[REGENERATE]` `docs/architecture/MISORA_SYMBOL_INDEX.md`
Run `python -B -W error::SyntaxWarning tools/generate_symbol_index.py` and `--check` (N-4).

---

## 5. Verification Plan

### Automated Verification
1. **CI Step A/B/E parity:** BOM-safe in-memory compile across all tracked `.py` files + `0 .pyc` files check.
2. **CI Step C (N-4):** `python -B -W error::SyntaxWarning tools/generate_symbol_index.py --check`.
3. **CI Step D (All 43 Headless Suites):** Exact 43-suite command from `.github/workflows/ci-headless.yml` (`0 FAIL / 0 ERROR`).
4. **Live Windows Tk Suites:**
   `python -B -W error::SyntaxWarning -m unittest -v tests.test_v15_track5_live_tk tests.test_stab_w2_01_t03_all_script_highlight tests.test_v15_s11d_import_ux_productivity tests.test_v15_s10_all_script_quick_edit tests.test_p3_s15_selection_drawer_open tests.test_pa02b_live_tk`

### Manual Verification (Native Windows 10/11 Visual QA)
1. Launch Misora in **Misora Classic (Dark)** and **Midnight Violet** -> verify native OS window title bar is dark on first reveal (no white flash) and every scrollbar (Opened Files, Search Results, Dialogue horizontal, All Script vertical, Bottom Dock Quick Edit/Raw/Log, Right Drawer MTL/AI Prompt/Glossary, Dual View, and open dialogs) renders dark flat scrollbars with pink active press.
2. Live-switch to **Misora Purple & White** and **Clean Daylight** with Options & Settings open -> verify main window and open dialog switch title bar and scrollbars cleanly to Light mode without reopening.
3. Open a multi-box story in **All Script** -> verify `Shift+Down`/`Shift+Up` across 15+ boxes smoothly scrolls and highlights the range in cool blue while Active Pointer (`▶` + 2px pink border) stays unmistakable, `Shift+Click` selects ranges without selecting card text, and `Shift+Up/Down` in Quick Edit still selects text normally.
4. Check window title bar with no file, clean file, and dirty file + Box 0 metadata -> confirm `*filename — Episode Title — Misora: Story Editor v1.4.15.38`.
