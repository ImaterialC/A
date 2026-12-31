# Misora `v1.6.9` — UI Highlight/Selection, Broken Shortcuts (`Ctrl+F` / NumLock), and Workspace Focus/Edit Recovery Implementation Plan

- **Date:** 2027-01-01
- **Status:** **EXECUTION-READY (VERIFIED DIRECTLY AGAINST `ImaterialC/Misora-Editor` `main@97de8575db66` via Riri `ai-slices@91e4f0a46b3f`)**
- **Target Repository:** `ImaterialC/Misora-Editor`
- **Verified Baseline:** `main @ 97de8575db668d6d7f2d8a1afd9aa9fb87565623` (`v1.6.8`) · `ai-slices @ 91e4f0a46b3f9508e7b41ab206deb3d4edc65166`
- **Target Branch:** `fix/v169-ui-highlight-shortcuts-focus` (off `main@97de8575db66`)
- **Version Policy (`DEC-31`):** Bump `__init__.py` `__version__` from `"1.6.8"` to `"1.6.9"`.

---

## 1. Objective

Resolve three severe desktop GUI/input defects reported by the owner and 100% verified in live source (`main@97de8575db66` / `ai-slices@91e4f0a46b3f`):
1. **Broken keyboard shortcuts (`Ctrl+F`, `Ctrl+H`, `Ctrl+C/X/V/A`, `Ctrl+S`, `Ctrl+B/I/U`, etc.)** — root-caused to a critical Windows NumLock/Alt bitmask bug (`0x0008` treated as `Alt` on Windows Tk!), missing `MisoraShortcuts` coverage on viewer/search widgets, CapsLock `<Control-F>` misrouting, and `AIPromptPanel` blocking `Ctrl+F`/`Ctrl+H`.
2. **Severe UI Highlight / Selection bugs** — root-caused to `exportselection=True` on `txt_dialogue` and 11+ other widgets wiping selection across panels, `<Up>`/`<Down>` firing box navigation during `Shift+Up`/`Shift+Down` text selection, no-op `<KeyRelease>` calling `_highlight_dialogue_matches().see(...)` and yanking viewport/rebuilding tags on every selection keystroke, low-contrast/missing `selectbackground`/`selectforeground`/`inactiveselectbackground`, `tag_raise("sel")` gaps, and All Script card border overwrite + stale ghost selections.
3. **Switching panels or highlighting text then returning to the workspace breaks editing** — root-caused to `_get_active_text_widget()` returning read-only `tk.Text` panels, Search result jump failing to reset `_preview_user_mode` (leaving `txt_dialogue` `state="disabled"` and unmapped!), `speaker_autocomplete`'s `after_idle(focus_force)` stealing focus back from `txt_dialogue`, missing `<Button-1>`/`<FocusIn>` editability & `_widget_owners["dialogue"]` recovery on `txt_dialogue`, and Preview `legacy` exit not restoring focus.

---

## 2. Live-Code-Verified Root Causes (`main@97de8575db66` / `ai-slices@91e4f0a46b3f`)

### Group A — Broken Shortcuts (`S-01` .. `S-03`)

| ID | Severity | Exact Live File & Lines | Proven Root Cause |
|---|---|---|---|
| **S-01** | **P0 (CRITICAL WINDOWS BUG)** | `misora.py:1906-1908` (`_on_misora_shortcut`), `ui/ai_prompt_panel.py:37` (`_ALT_MASK`) | On Windows Tcl/Tk (`win/tkWinX.c`), bit **`0x0008` (`Mod1Mask`) is `NumLock`**, **`0x0020` (`Mod3Mask`) is `ScrollLock`**, and **`0x20000` is `Alt`**. Both `misora.py:1908` (`is_alt = bool((state & 0x0008) or (state & 0x0020))`) and `ui/ai_prompt_panel.py:37` (`_ALT_MASK = 0x20000 \| 0x0008 \| 0x0020`) treat **NumLock ON as `Alt` pressed**! On almost every Windows PC (where NumLock is ON by default):<br>• `Ctrl+F`, `Ctrl+H`, `Ctrl+O`, `Ctrl+N`, `Ctrl+Z`, `Ctrl+Y`, `Ctrl+T`, `Ctrl+R`, `Ctrl+B/I/U`, `Ctrl+P`, `Ctrl+L`, `Ctrl+Shift+S/Z/C/V/T/I/E` **all skip Section 6 (`if is_ctrl and not is_alt:`)** and fall into Tk's Emacs `Text` bindings (`Ctrl+F` moves cursor right 1 char, `Ctrl+B` moves left, `Ctrl+H` backspaces, `Ctrl+O` inserts newline, `Ctrl+T` transposes chars)!<br>• **`Ctrl+C/X/V/A/S/BackSpace` are HIJACKED into Section 3 (`if is_ctrl and is_alt:`)**: `Ctrl+C` copies the whole box as CSIF (`on_box_copy`), **`Ctrl+X` DELETES THE ENTIRE BOX (`on_box_cut`)**, `Ctrl+V` opens Paste Box (`on_box_paste`), `Ctrl+A` selects all boxes (`on_select_whole_story`), `Ctrl+S` saves bundle in-place (`on_save`)!<br>• In `AIPromptPanel`, `_is_alt_event()` is always `True` when NumLock is ON, breaking local `Ctrl+Z`/`Ctrl+Y`/`Ctrl+A`/`Ctrl+Shift+T`. |
| **S-02** | **P0 (`Ctrl+F` / `Ctrl+Shift+F` / `Ctrl+H` Routing Gaps)** | `misora.py:1997-2023`, `misora.py:2107-2186`, `ui/ai_prompt_panel.py:39-41`, `ui/mixins/search_replace.py:199-214,299` | **(a)** `_on_misora_shortcut` has **no `key_lower == "f"` handler** in `else: # is_shift` (`Ctrl+Shift+F`).<br>**(b)** `bind_all("<Control-f>")` vs `bind_all("<Control-F>")`: with **CapsLock ON**, plain `Ctrl+f` emits uppercase `F` and fires `_on_ctrl_shift_f` (forcing Whole Game scope!). Neither `_on_ctrl_f`, `_on_ctrl_shift_f`, nor `_on_ctrl_h` checks `grab_current()` or `is_alt` (AltGr).<br>**(c)** `ui/ai_prompt_panel.py:40` blocks `"f"` and `"h"` in `_BLOCKED_STORY_CTRL_KEYS` even though Find/Replace is read-only global navigation.<br>**(d)** Viewer/dock widgets (`txt_results`, `txt_opened_files`, `txt_raw`, `txt_raw_text`, `txt_glossary`, `source_text`, `txt_dialogue_preview`, `search_entry`, `replace_entry`, `folder_path_entry`, `RubyCanvasView.canvas`) lack `MisoraShortcuts` bindtag, so Tk's `Text` / `Entry` class bindings run before `bind_all`.<br>**(e)** `on_start_search()` calls `_switch_dock_tab("search")` without uncollapsing the Left Panel if `_dock_collapsed` is `True`. |
| **S-03** | **P1 (Direct Widget Shortcut Bindings Without Shift/Alt/CapsLock Parity)** | `ui/mixins/panels.py:1538-1546`, `ui/mixins/panels.py:1702-1708` | Direct `<Control-z/y/b/i/u>` bindings on `txt_dialogue` and `txt_box0_summary` only bind lowercase and do not check `is_alt`. Fixing `S-01` restores `MisoraShortcuts` as the primary case-insensitive, AltGr-safe dispatcher ahead of them. |

### Group B — Severe UI Highlight & Selection Bugs (`H-01` .. `H-04`)

| ID | Severity | Exact Live File & Lines | Proven Root Cause |
|---|---|---|---|
| **H-01** | **P0 (Cross-Widget Selection Wiping)** | `ui/mixins/panels.py:556,1510,1563,1680,1770,1792`, `ui/mixins/bottom_dock.py:122,224`, `ui/mixins/mtl_drawer.py:399,427,665`, `ui/mixins/chrome.py:483,524,605` | `txt_dialogue`, `txt_box0_summary`, `txt_continuous`, `txt_all_script`, `txt_dialogue_preview`, `entry_speaker`, `txt_raw`, `txt_mtl_all_list`, `txt_mtl_all_scratchpad`, MTL card `scratch`, `search_entry`, `replace_entry`, and `folder_path_entry` all default to `exportselection=True` (and `txt_quick_edit` explicitly sets `exportselection=True` at `bottom_dock.py:122`). Highlighting text in ANY panel immediately wipes the active selection in `txt_dialogue` or any other widget! |
| **H-02** | **P0 (Selection Keys Destroy Highlight & Yank Scroll)** | `ui/kernels/adv_host_kernel.py:725-745`, `ui/kernels/box_edit_kernel.py:1026-1031`, `ui/mixins/panels.py:1532,1536-1537` | **(a)** `_on_dialogue_key_up` / `_on_dialogue_key_down` (bound to `<Up>` / `<Down>`) do NOT check Shift/Ctrl/Alt modifiers. Because Tk `<Up>` matches `<Shift-Up>`, pressing **`Shift+Up` on line 1** or **`Shift+Down` on the last line** jumps to the previous/next dialogue box and destroys the user's text selection!<br>**(b)** Every `<KeyRelease>` in `txt_dialogue` (including `Shift+Left/Right/Up/Down`, `Home/End`, `Ctrl+A`) invokes `_on_dialogue_edited()`. In the `old_tx == new_tx` no-op branch (`box_edit_kernel.py:1027-1031`), it still runs `_auto_resize_dialogue_box()`, `_highlight_ngui_tags()`, and `_highlight_dialogue_matches()` — which calls **`self.txt_dialogue.see(f"1.0 + {matches[0][0]}c")`**, violently yanking the viewport back to the first search match on every arrow/selection key release! |
| **H-03** | **P0 (Broken Selection Contrast, Missing `inactiveselectbackground`, & `tag_raise("sel")` Gaps)** | `ui/mixins/panels.py:1518-1519,1572-1573`, `ui/kernels/theme_style_kernel.py:254-261,368-369,497-502,1371-1372,1750`, `ui/mixins/all_script_view.py:1281-1312,1860-1872` | **(a)** `txt_dialogue` & preview use pale `highlight_bg` + `misora_pink` foreground and ZERO `inactiveselectbackground`; `entry_editor` (`search_entry`, `replace_entry`, `entry_box0_*`, MTL scratchpads) and `txt_raw` have NO `selectbackground`/`selectforeground` configured at all (unthemed/unreadable in Dark Mode).<br>**(b)** `theme_style_kernel.py:1750` (`_highlight_ngui_tags_for_widget` `else:` branch) raises `ngui_tag` without raising `search_hit` or `sel`. `_highlight_dialogue_matches()`, `_populate_as_card_body()`, and `_focus_continuous_box()` add `search_hit` without calling `tag_raise("sel")` afterward. |
| **H-04** | **P1 (All Script Border Overwrite & Ghost Text Selections)** | `ui/mixins/all_script_view.py:1283-1284,1327-1328,1661-1709` | **(a)** `_bind_as_pool_card` calls `_patch_as_card_header()` (setting active/selected `body_border`) BEFORE `_populate_as_card_body()`, which immediately overwrites `highlightbackground=t["border"], highlightcolor=t["border"]` (`L1283-1284`).<br>**(b)** Clicking another card in All Script leaves stale `"sel"` highlights stuck visually on previously highlighted read-only cards (`txt_body`/`txt_source`/`txt_summary`). |

### Group C — Switching Panels / Highlighting Text → Returning to Workspace Breaks Editing (`F-01` .. `F-04`)

| ID | Severity | Exact Live File & Lines | Proven Root Cause |
|---|---|---|---|
| **F-01** | **P0 (`_get_active_text_widget` Returns Read-Only Non-Editor Panels)** | `misora.py:1825-1859`, `ui/kernels/box_edit_kernel.py:888-909`, `ui/kernels/box_clipboard_raw_kernel.py:255-295`, `ui/pa01_layout.py:678-699` | `_get_active_text_widget()` returns **any** focused `tk.Text` — including read-only `txt_results`, `txt_opened_files`, `txt_raw` (when not in edit mode), `txt_raw_text`, `source_text`, `txt_dialogue_preview`, `txt_glossary`, `txt_mtl_all_list`, and `debug_console_view.text`! Highlighting text in any of those panels causes ribbon Cut/Paste/Format/Select All and `_commit_widget_edit(None)` to target the read-only panel and silently fail! |
| **F-02** | **P0 (Search Jump With Preview ON Leaves `txt_dialogue` Disabled & Unmapped)** | `ui/mixins/search_replace.py:795-796,849-854`, `ui/live_preview.py:356-441` | `_select_result_index()` only calls `self.var_preview_compiled.set(False)` without calling `set_preview_mode(self, "off", render=False)`. The subsequent `self._update_views()` → `sync_split()` still sees `_preview_user_mode == "legacy"` (or `"split"` falling back to `"legacy"`), sets **`txt_dialogue` to `state="disabled"`**, unpacks `gd_editor_viewport`, and `txt_dialogue.focus_set()` focuses a hidden disabled widget! |
| **F-03** | **P0 (No Click/Focus Recovery Guard on `txt_dialogue` + Speaker `focus_force()` Theft)** | `ui/mixins/panels.py:1532`, `ui/mixins/speaker_autocomplete.py:368-395`, `ui/kernels/box_edit_kernel.py:1005-1019` | **(a)** `txt_dialogue` has no `<Button-1>` / `<FocusIn>` recovery guard: if returning from another panel/view/popup with stale `_widget_owners["dialogue"]` or lingering `state="disabled"` / popdown / grab, `_on_dialogue_edited()` silently returns `False` on every keystroke so edits never commit and disappear on navigation.<br>**(b)** `SpeakerAutocompleteMixin._accept_speaker_autocomplete_selection()` schedules `after_idle(self._restore_speaker_entry_focus)` which calls `entry_speaker.focus_force()`, forcibly stealing OS focus away if the user already clicked into `txt_dialogue`. |
| **F-04** | **P1 (Preview `legacy` Exit Leaves Focus Dead; `editor_full` Yanks Active Typing)** | `ui/live_preview.py:160-169,310-445`, `ui/kernels/box_edit_kernel.py:1045` | Exiting Legacy Full Preview (via toggle, box switch, or `hide_story_preview`) restores `txt_dialogue` `state="normal"` without restoring focus when focus was in `preview_dock_frame` or `None`, leaving keyboard input dead. Furthermore, `on_dialogue_content_changed()` can flip Split -> Legacy Full mid-keystroke when `txt_dialogue` is actively focused, disabling `txt_dialogue` under the user's cursor! |

---

## 3. Concrete Execution-Ready Fix Specification

### Track 1 — Shortcut & Windows Modifier Repair (`S-01`, `S-02`, `S-03`)
1. **Shared platform-safe Alt mask helper (in `ui/legacy_seam.py` or `ui/kernels/box_edit_kernel.py` + `misora.py` & `ui/ai_prompt_panel.py`):**
   - Define:
     ```python
     _WIN_ALT_MASK: int = 0x20000
     _NONWIN_ALT_MASK: int = 0x0008 | 0x20000
     ```
     and `is_alt_modifier(state: int) -> bool`:
     - On `sys.platform == "win32"`: returns `bool(state & 0x20000)` ONLY (explicitly ignoring `0x0008` NumLock and `0x0020` ScrollLock!).
     - On non-Windows (`linux`/`darwin`): returns `bool(state & (0x0008 | 0x20000))`.
   - Wire into **`misora.py:_on_misora_shortcut`** (`L1908`) AND **`ui/ai_prompt_panel.py:_is_alt_event`** (`L37, L347-349`).
   - Audit `tests/` for any Windows test that fabricates a synthetic `SimpleNamespace(state=0x0008)` to represent `Alt` — update only if a synthetic unit test hardcodes X11 `0x0008` on `win32` (never regress real Windows NumLock safety!).
2. **Complete `Ctrl+F` / `Ctrl+Shift+F` / `Ctrl+H` & `MisoraShortcuts` coverage (`misora.py`, `ui/ai_prompt_panel.py`, `ui/mixins/search_replace.py`):**
   - In `misora.py:_on_misora_shortcut`:
     - Add `elif key_lower == "f": self.on_show_find_in_files(); return "break"` to the `else: # is_shift` branch (`Ctrl+Shift+F`).
   - In `misora.py:_on_ctrl_f`, `_on_ctrl_shift_f`, `_on_ctrl_h`:
     - Guard: if `self.grab_current() not in (None, self)`: `return None` (don't steal shortcuts from modal dialogs or `DarkMenuBar`!).
     - Guard: if `is_alt_modifier(getattr(_e, "state", 0))`: `return None` (preserve AltGr!).
     - For `_on_ctrl_f` AND `_on_ctrl_shift_f`: inspect `is_shift = bool(int(getattr(_e, "state", 0) or 0) & 0x0001)`! If `is_shift`: call `self.on_show_find_in_files()`, else call `self.on_show_find()`. (Eliminates CapsLock triggering Whole Game Find!)
   - In `misora.py:_bind_shortcuts`:
     - Install `MisoraShortcuts` on additional non-isolated viewer/search widgets too: `txt_results`, `txt_opened_files`, `txt_raw`, `txt_raw_text`, `txt_glossary`, `txt_dialogue_preview`, `source_text` (via `getattr(getattr(self, "_dual_view_controller", None), "source_text", None)`), `search_entry`, `replace_entry`, `folder_path_entry` — while making sure inside `_on_misora_shortcut` that when `event.widget` is `search_entry` / `replace_entry` / `folder_path_entry` or `txt_raw` (in edit mode), standard text keys (`Ctrl+Z/Y/C/X/V/A`) stay native to that entry and ONLY global app keys (`Ctrl+F/Shift+F/H/S/O`) fire!
   - In `ui/ai_prompt_panel.py:39-41`:
     - Remove `"f"` and `"h"` from `_BLOCKED_STORY_CTRL_KEYS` (leaving mutating story keys `("b", "i", "u", "r", "p", "k", "d", "n")` blocked) so `Ctrl+F` and `Ctrl+H` open the Find/Replace bar cleanly even while focus is in the AI Prompt drawer.
   - In `ui/mixins/search_replace.py:299` (`on_start_search`):
     - If `getattr(self, "_dock_collapsed", False)` and `callable(getattr(self, "_set_left_panel_visible", None))`: call `self._set_left_panel_visible(True)` before `_switch_dock_tab("search")` so search results are immediately visible!

### Track 2 — Highlight & Selection Overhaul (`H-01`, `H-02`, `H-03`, `H-04`)
1. **Dedicated WCAG Selection Palette (`ui/theme_utils.py`):**
   - Add pure-Python `get_text_selection_palette(theme: Dict[str, str]) -> Dict[str, str]` returning `{"bg", "fg", "inactive_bg"}`:
     - Crisp, unmistakable selection background distinct from `bg_editor` and `highlight_bg` (e.g., Light themes: distinct soft-violet/periwinkle `#c9b3f5` with `#14141a` text, `inactive_bg="#e2d6f8"`; Dark themes: rich visible violet/blue `#4a3a70` or `action_colors(theme)[0]`-blended fill with `#ffffff` text, `inactive_bg="#332a4a"`), guaranteed `wcag_contrast_ratio(bg, fg) >= 4.5` across all 4 built-in presets and arbitrary custom themes!
2. **`exportselection=False` & Unified Selection Styling Across All Widgets (`ui/mixins/panels.py`, `ui/mixins/bottom_dock.py`, `ui/mixins/mtl_drawer.py`, `ui/mixins/chrome.py`, `ui/kernels/theme_style_kernel.py`):**
   - Set `exportselection=False` on `txt_dialogue`, `txt_dialogue_preview`, `txt_box0_summary`, `txt_continuous`, `txt_all_script`, `entry_speaker`, `txt_quick_edit` (change `True -> False`), `txt_raw`, `txt_mtl_all_list`, `txt_mtl_all_scratchpad`, MTL card `scratch`, `search_entry`, `replace_entry`, `folder_path_entry`. (Zero new methods or TkVars on any mixin!)
   - In `theme_style_kernel.py:_apply_theme_and_fonts_live()` and `_render_dialogue_preview_frame()`: apply `selectbackground=sel_pal["bg"]`, `selectforeground=sel_pal["fg"]`, and `inactiveselectbackground=sel_pal["inactive_bg"]` (for `tk.Text`) uniformly across ALL editor/viewer `tk.Text` and `entry_editor`/`entry_speaker` widgets (including `txt_raw`, `txt_raw_text`, `txt_mtl_all_list`, `txt_mtl_all_scratchpad`, MTL cards, `txt_dialogue`, `txt_quick_edit`, `txt_box0_summary`, `txt_continuous`, `txt_all_script`, `txt_dialogue_preview`, `search_entry`, `replace_entry`, `folder_path_entry`).
   - Also apply `sel_pal` in `ui/dual_view.py` (`source_text`, `source_ruby_view`) and `ui/ai_prompt_panel.py` (`txt_ai_prompt`) and `ui/mixins/all_script_view.py` (`_bind_as_box0_card`, `_populate_as_card_body`).
3. **Stop Destroying Selection on Arrow/Shift Keys (`ui/kernels/adv_host_kernel.py`, `ui/kernels/box_edit_kernel.py`, `ui/kernels/theme_style_kernel.py`):**
   - In `adv_host_kernel.py:_on_dialogue_key_up` & `_on_dialogue_key_down`:
     - Immediately `return None` if `int(getattr(_event, "state", 0) or 0) & (0x0001 | 0x0004 | alt_mask)` — so `Shift+Up`/`Shift+Down` ALWAYS extends text selection instead of jumping boxes!
   - In `box_edit_kernel.py:_on_dialogue_edited`:
     - In BOTH story-doc `if old_tx == new_tx:` AND plain-text `if old_content == new_content:` branches: **return `False` immediately without calling `_auto_resize_dialogue_box()`, `_highlight_ngui_tags()`, or `_highlight_dialogue_matches()`!**
   - In `adv_host_kernel.py:_highlight_dialogue_matches`:
     - Add `scroll_to_first: bool = True` kwarg (pass `scroll_to_first=False` when called during live typing in `_on_dialogue_edited()`, keep `True` on Search result jump).
     - Call `self._raise_dialogue_tags(self.txt_dialogue)` right after adding `"search_hit"` so `"sel"` ALWAYS renders on top!
   - In `theme_style_kernel.py:_highlight_ngui_tags_for_widget` (`else:` branch): raise `ngui_tag`, then `search_hit`, then `sel` (guarded with `tk.TclError`).
4. **All Script Border & Ghost-Selection Cleanup (`ui/mixins/all_script_view.py`):**
   - In `_bind_as_pool_card`: call `self._populate_as_card_body(card, box_idx)` BEFORE `self._patch_as_card_header(card, box_idx)` and remove the border overwrite from `_populate_as_card_body()` so active/selected `body_border` is preserved!
   - Ensure `_populate_as_card_body` and `_focus_continuous_box` call `tag_raise("sel")` after `tag_add("search_hit", ...)`.
   - In `_on_as_card_click` & `_on_as_box0_click`: clear stale `"sel"` ranges from all other visible pool cards (`txt_body`/`txt_source`) and Box 0 (`txt_summary`) when switching active card!

### Track 3 — Workspace Focus & Editability Recovery (`F-01`, `F-02`, `F-03`, `F-04`)
1. **Strict Editable-Widget Resolution in `misora.py:_get_active_text_widget()`:**
   - Only return `focused` directly when `focused` is an editable workspace editor:
     - `txt_dialogue`, `txt_continuous`, `txt_quick_edit` / `_qe_seg_widgets`, `txt_box0_summary` (only when `box0_visible`), `_card_widgets[...]["txt"]`, or `txt_raw` (ONLY when `getattr(self, "_raw_edit_mode", False)` is `True`), AND `str(focused.cget("state")) != "disabled"`.
   - Never return read-only viewer widgets (`txt_results`, `txt_opened_files`, `txt_raw` read-only, `txt_raw_text`, `source_text`, `txt_dialogue_preview`, `txt_glossary`, `txt_mtl_all_list`, `debug_console_view.text`) as the active editing target — fall through cleanly to the active workspace editor (`txt_dialogue` / `txt_box0_summary` / `txt_continuous`).
   - Keep `on_text_copy()` (`box_clipboard_raw_kernel.py`) smart: if a read-only `tk.Text` currently has focus AND a non-empty `"sel"` range, copy from that focused widget; otherwise copy from `_get_active_text_widget() or self.txt_dialogue`.
2. **Search Jump Preview Shutdown (`ui/mixins/search_replace.py:795-796`):**
   - Replace bare `self.var_preview_compiled.set(False)` in `_select_result_index()` with:
     ```python
     if getattr(res, "file_type", "") != "subtitle_bundle":
         from ui.live_preview import get_effective_mode, get_user_mode, set_preview_mode
         if (
             self.var_preview_compiled.get()
             or get_user_mode(self) != "off"
             or get_effective_mode(self) != "off"
         ):
             set_preview_mode(self, "off", render=False)
             self.var_preview_compiled.set(False)
     ```
3. **Deterministic Workspace Click/Focus Recovery (`ui/kernels/box_edit_kernel.py` + `misora.py:_bind_shortcuts` + `ui/mixins/speaker_autocomplete.py`):**
   - Add `ensure_dialogue_workspace_ready(self, event=None)` in `ui/kernels/box_edit_kernel.py` and bind `<Button-1>` (with `add="+"`) and `<FocusIn>` (with `add="+"`) on `self.txt_dialogue` inside `misora.py:_bind_shortcuts()` (zero edits to `PanelsMixin` callable/TkVar count!).
   - `ensure_dialogue_workspace_ready(self)` performs:
     1. Cancel/dismiss any open `DarkMenuBar`, `AdvInspector` picker, or speaker autocomplete popup (setting `self._speaker_focus_restore_cancelled = True`).
     2. If `(self.current_doc is not None or self.current_file_path is not None)` and `not getattr(self, "is_box0_active", False)` and `not (getattr(self, "var_continuous_view", None) and self.var_continuous_view.get())`:
        - Check `not is_legacy_mode(self)` and `not (not self.current_doc and self.var_preview_compiled.get())`.
        - Ensure `self.txt_dialogue.config(state="normal")` if stuck `"disabled"`.
        - If `not self._widget_owner_matches("dialogue")`: re-stamp `self._stamp_widget_owner("dialogue", self._expected_widget_owner("dialogue"))` ONLY when `self.txt_dialogue` is mapped and holds the current document's active box (or plain text) — and if the content somehow drifted from the active box while unfocused/unowned, sync it cleanly from `current_doc.boxes[current_box_idx].clean_text` first!
     3. On `<Button-1>`, ensure `self.txt_dialogue.focus_set()` so clicking back from a Canvas (`RubyCanvasView`, `cont_canvas`), disabled `tk.Text` (`txt_raw`, `txt_results`, `source_text`), or drawer ALWAYS transfers keyboard focus back to `txt_dialogue`!
   - In `ui/mixins/speaker_autocomplete.py:_restore_speaker_entry_focus`:
     - Abort if `getattr(self, "_speaker_focus_restore_cancelled", False)` is `True` OR if `self.focus_get()` is already an active editor widget (`txt_dialogue`, `txt_quick_edit`, `search_entry`, `replace_entry`, `txt_box0_summary`). Reset the flag in `_accept_speaker_autocomplete_selection()`.
4. **Preview Split/Legacy Focus & Typing Stability (`ui/live_preview.py`):**
   - When exiting `"legacy"` to `"split"` or `"off"` in `sync_split()` / `hide_story_preview()`, restore keyboard focus to `txt_dialogue` if current focus is `None` or inside `preview_dock_frame` / `dialogue_preview_canvas` / `txt_dialogue_preview`.
   - In `on_dialogue_content_changed()`: when `txt_dialogue` currently holds keyboard focus (`app.focus_get() is txt_dialogue`) and `get_effective_mode(app) == "split"`, do NOT yank `txt_dialogue` into read-only `legacy` (`editor_full`) mid-keystroke — keep Split editable (the editor already scrolls inside `gd_canvas`) and simply schedule Preview re-render! Preserve `evaluate_effective_mode()` Condition 2/3 contract for box loads, window resize, and unit tests.

---

## 4. Hard Invariants & Verification Gates
- **Zero mixin AST regressions:** Preserve exact callable and `tk.*Var` counts on `PanelsMixin` (13/2), `ChromeMixin` (16/16), `AllScriptViewMixin` (55), `MtlDrawerMixin` (26), `SpeakerAutocompleteMixin` (21/0), `SearchReplaceMixin` (20), `BottomDockMixin`, `SideDrawerMixin`, and `ShellIntegrationMixin`.
- Zero module-scope `import misora` across `ui/**`; Rule 22 preserved; `core/story_worker.py` and `assets/icons/**` (`DEC-04`) untouched.
- Bump `__init__.py` `__version__` to `"1.6.9"` (`DEC-31`).
- **Required Live Windows Tk regression tests (Chores pass):**
  1. Windows `event.state` with NumLock (`0x0008`) & ScrollLock (`0x0020`) ON: verify `Ctrl+F` opens Find bar, `Ctrl+H` opens Replace bar, `Ctrl+C` copies selected text (NOT `on_box_copy`), `Ctrl+X` cuts selected text (NOT `on_box_cut`), `Ctrl+A` selects text (NOT `on_select_whole_story`), `Ctrl+B` wraps `[b]...[/b]`, while real Windows `Alt` (`0x20000`) + `Ctrl+C/X/V/A` still executes Box actions!
  2. CapsLock ON + `Ctrl+f` (uppercase `F`, `is_shift=False`) opens Find bar without forcing Whole Game scope; `Ctrl+Shift+F` (`is_shift=True`) opens Find in Whole Game; `Ctrl+F` from `txt_ai_prompt`, `txt_results`, `txt_raw`, `source_text` opens Find bar; `Ctrl+F` while modal grab is active does NOT steal focus.
  3. Selection/highlight tests: `exportselection=False` preserves `txt_dialogue` selection when highlighting in `txt_raw` / `txt_quick_edit` / `source_text` / `search_entry`; `Shift+Up` on line 1 & `Shift+Down` on last line extend text selection without jumping boxes; arrow/Shift key releases on unchanged text do NOT yank scroll to search match #1; `"sel"` tag stays above `search_hit` & `ngui_tag`; All Script card border survives `_bind_as_pool_card` and ghost `"sel"` clears when clicking another card.
  4. Focus/edit recovery tests: highlight text in `txt_raw` / `source_text` / `txt_results` / `txt_ai_prompt` / `RubyCanvasView` -> click back to `txt_dialogue` -> type -> verify edit commits to `current_doc`, marks dirty, and supports Undo; jump to Search result while Preview Legacy/Split is ON -> verify Preview exits cleanly and `txt_dialogue` is `state="normal"`, mapped, focused, and editable.
