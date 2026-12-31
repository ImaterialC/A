# Misora `v1.6.9` — UI Highlight/Selection, Broken Shortcuts (`Ctrl+F` / NumLock / Entry `Ctrl+A` / Root Leaks), and Workspace Focus/Edit Recovery Plan (Rev 2 — Sharpened Deep Audit)

- **Date:** 2027-01-01
- **Revision:** **Rev 2 (19 live-code-verified P0/P1 defects; supersedes Rev 1 `74c3498d`)**
- **Status:** **EXECUTION-READY (100% VERIFIED AGAINST `ImaterialC/Misora-Editor` `main@97de8575db66` via Riri `ai-slices@91e4f0a46b3f`)**
- **Target Repository:** `ImaterialC/Misora-Editor`
- **Verified Baseline:** `main @ 97de8575db668d6d7f2d8a1afd9aa9fb87565623` (`v1.6.8`) · `ai-slices @ 91e4f0a46b3f9508e7b41ab206deb3d4edc65166`
- **Target Branch:** `fix/v169-ui-highlight-shortcuts-focus` (off `main@97de8575db66`)
- **Version Policy (`DEC-31`):** Bump `__init__.py` `__version__` from `"1.6.8"` to `"1.6.9"`.

---

## 1. Objective

Resolve **19 live-code-verified P0/P1 desktop GUI/input defects** across all three problem clusters reported by the owner:
1. **Shortcuts (`S-01`..`S-05`):** Windows NumLock/ScrollLock `0x0008`/`0x0020` Alt-mask bug breaking `Ctrl+F`/`Ctrl+H`/all `Ctrl+...` and hijacking `Ctrl+C/X/V/A/S` into Box Cut/Copy/Paste; `Ctrl+F` / `Ctrl+Shift+F` / `Ctrl+H` CapsLock/modal/AltGr/collapsed-dock/AI-panel gaps; `Ctrl+A` broken in every `tk.Entry`; root `self.bind(...)` shortcuts leaking from auxiliary fields (`search_entry`, `replace_entry`, `txt_raw`, `txt_mtl_all_scratchpad`, `DebugConsoleView.text`) to mutate/undo the story in the background; `Ctrl+MouseWheel` navigating behind modals.
2. **UI Highlight & Selection (`H-01`..`H-08`):** `exportselection=True` across 16+ widgets wiping selections across panels; `Shift+Up`/`Shift+Down` jumping boxes on first/last line; no-op `<KeyRelease>` AND live typing yanking scroll to `matches[0]`; missing/unreadable selection contrast & `inactiveselectbackground` (plus `bottom_dock.py` & `dual_view.py` clobbering theme selection colors); `<B1-Motion>` stray highlight explosions from line `1.0` on click-list `tk.Text` widgets (`txt_results`, `txt_opened_files`, `txt_mtl_all_list`, `txt_glossary`, Box 0 meta headers); All Script active/selected `body_border` overwritten by `_populate_as_card_body` & `dual_view.py` + ghost `"sel"` selections; `on_clear_search_highlights()` forgetting `_as_box0_card.txt_summary`; `on_replace_next()` not highlighting matched box; `RubyCanvasView` lacking focus-out selection dimming.
3. **Focus & Workspace Editability Recovery (`F-01`..`F-07`):** `_get_active_text_widget()` returning read-only panels + `apply_ngui_wrapper()`/`on_insert_ruby()` focus-race committing the wrong widget; Search jump leaving Preview `legacy` active (`txt_dialogue` disabled & unmapped); `DarkMenuBar.dismiss()` destroying `overrideredirect(True)` grab window with synchronous `focus_set()` (broken on Windows + steals focus back on outside click); missing `<Button-1>`/`<FocusIn>` editability/owner recovery on `txt_dialogue` + `speaker_autocomplete` `after_idle(focus_force)` stealing focus; `txt_box0_summary` missing `<<Cut>>`/`<<Paste>>` commit bindings; Preview `legacy` exit leaving focus dead & `editor_full` disabling `txt_dialogue` mid-typing; All Script -> Dialogue synchronous `focus_set()` before geometry maps.

---

## 2. Live-Code-Verified Defect Matrix (`main@97de8575db66` / `ai-slices@91e4f0a46b3f`)

### Track 1 — Shortcuts & Input Routing (`S-01` .. `S-05`)

| ID | Sev | Exact Live File & Lines | Proven Root Cause |
|---|---|---|---|
| **S-01** | **P0** | `misora.py:1906-1908` (`_on_misora_shortcut`), `ui/ai_prompt_panel.py:37` (`_ALT_MASK`) | On Windows Tcl/Tk, `0x0008` is **NumLock**, `0x0020` is **ScrollLock**, and **`0x20000`** is **Alt**. Treating `(state & 0x0008) or (state & 0x0020)` as `is_alt` makes `is_alt=True` on every Windows PC with NumLock ON: `Ctrl+F/H/O/N/Z/Y/T/R/B/I/U/P/L` and `Ctrl+Shift+...` skip Section 6 and fall into Tk Emacs `Text` bindings, while **`Ctrl+C/X/V/A/S` are hijacked into Section 3 (`Ctrl+Alt+...`)** — causing `Ctrl+X` to delete the entire dialogue box (`on_box_cut`) and `Ctrl+C` to copy CSIF! In `AIPromptPanel`, `_is_alt_event()` also becomes always `True`, breaking local `Ctrl+Z/Y/A/Shift+T`. |
| **S-02** | **P0** | `misora.py:1997-2023, 2107-2186`, `ui/ai_prompt_panel.py:39-41`, `ui/mixins/search_replace.py:299`, `ui/ruby_view.py:100-108` | **(a)** `_on_misora_shortcut` lacks `Ctrl+Shift+F`.<br>**(b)** CapsLock + `Ctrl+f` emits uppercase `F` and triggers `_on_ctrl_shift_f` (forcing Whole Game scope); `_on_ctrl_f`/`_on_ctrl_shift_f`/`_on_ctrl_h` ignore `grab_current()` (modal) and AltGr.<br>**(c)** `AIPromptPanel` blocks `"f"` and `"h"` in `_BLOCKED_STORY_CTRL_KEYS`.<br>**(d)** `txt_results`, `txt_opened_files`, `txt_raw`, `txt_raw_text`, `txt_glossary`, `source_text`, `txt_dialogue_preview`, `DebugConsoleView.text`, `RubyCanvasView.canvas`, `search_entry`, `replace_entry`, `folder_path_entry` lack `MisoraShortcuts` bindtag.<br>**(e)** `on_start_search()` calls `_switch_dock_tab("search")` without uncollapsing `_dock_collapsed` Left Panel. |
| **S-03** | **P0** | `misora.py:2045-2107` (`_on_text_select_all`, `_bind_shortcuts`), `ui/mixins/chrome.py:483,524,605`, `ui/mixins/panels.py:556,1610,1649` | `_on_text_select_all` only binds class `"Text"`, NOT `"Entry"`. In Tcl/Tk `entry.tcl`, `<Control-a>` moves cursor to index 0 (Emacs beginning-of-line) instead of selecting all text — breaking `Ctrl+A` in `search_entry`, `replace_entry`, `folder_path_entry`, `entry_speaker`, `entry_box0_title`, `entry_box0_subtitle`, and every modal `tk.Entry`! |
| **S-04** | **P0** | `misora.py:2119-2168` (`_bind_shortcuts`), `ui/live_preview.py:565` (`install_box_wheel`) | **(a)** Root `self.bind("<Control-...>")` bindings do NOT check `grab_current()`, AltGr, or whether focus is in an auxiliary text/entry widget (`search_entry`, `replace_entry`, `folder_path_entry`, `txt_raw` edit mode, `txt_mtl_all_scratchpad`, MTL cards, `DebugConsoleView.text`). Pressing `Ctrl+Z` in Find/Replace undoes the story document; pressing `Ctrl+P` in Raw/Log inserts `{playername}` into `txt_dialogue`!<br>**(b)** CapsLock `Ctrl+o` hits `self.bind("<Control-O>", on_open_folder)` instead of `on_open_file`.<br>**(c)** `install_box_wheel` (`navigate()`) does not check `app.grab_current()`, allowing `Ctrl+MouseWheel` to change boxes behind open modals/menus. |
| **S-05** | **P1** | `ui/mixins/panels.py:1538-1546, 1702-1708, 1845-1849`, `ui/mixins/bottom_dock.py:143-146` | Direct widget bindings `<Control-z/y/b/i/u>` only bind lowercase and lack `is_alt` (AltGr) guards; ensure `MisoraShortcuts` handles them first cleanly and direct bindings respect AltGr. |

### Track 2 — UI Highlight & Selection (`H-01` .. `H-08`)

| ID | Sev | Exact Live File & Lines | Proven Root Cause |
|---|---|---|---|
| **H-01** | **P0** | `panels.py:556,1510,1563,1680,1770,1792`, `bottom_dock.py:122,224`, `mtl_drawer.py:399,427,665`, `chrome.py:483,524,605`, `debug_console.py:364`, `subtitle_editor.py:114-116` | 16+ `tk.Text`/`tk.Entry` widgets use `exportselection=True` (default or explicit on `txt_quick_edit`). Highlighting text in ANY panel (Log, Raw Commands, Quick Edit, Search, MTL, Subtitle) immediately wipes the active selection in `txt_dialogue` or another panel. |
| **H-02** | **P0** | `adv_host_kernel.py:409,725-745`, `box_edit_kernel.py:1026-1031`, `panels.py:1532,1536-1537` | **(a)** `_on_dialogue_key_up`/`_on_dialogue_key_down` do NOT check Shift/Ctrl/Alt modifiers; pressing `Shift+Up` on line 1 or `Shift+Down` on last line jumps boxes and destroys text selection.<br>**(b)** `_on_dialogue_edited()` runs `_auto_resize_dialogue_box()`, `_highlight_ngui_tags()`, and `_highlight_dialogue_matches()` even on `old_tx == new_tx` (every arrow/Shift/Ctrl+A key release!).<br>**(c)** `_highlight_dialogue_matches()` unconditionally calls `self.txt_dialogue.see(matches[0])`, violently yanking scroll back to match #1 both on selection keys AND while typing on later lines! |
| **H-03** | **P0** | `theme_utils.py`, `theme_style_kernel.py:254-261,368-369,497-502,1371-1372,1750`, `bottom_dock.py:534-540,560-571`, `dual_view.py:1049-1058,1182-1193,1374-1384`, `all_script_view.py:1281-1312,1860-1872`, `debug_console.py`, `subtitle_editor.py:154-160,582` | **(a)** No dedicated WCAG selection palette or `inactiveselectbackground`: `txt_dialogue` uses pale `highlight_bg` + `misora_pink`; `entry_editor`, `txt_raw`, `txt_mtl_all_*`, `DebugConsoleView.text`, `SubtitleWorkspaceController.text/original`, and `card.txt_source` have missing/unreadable Dark Mode selection colors.<br>**(b)** `bottom_dock.py:_update_bottom_tab_styles` and `dual_view.py:apply_theme` overwrite `selectbackground=theme["highlight_bg"]` on every tab switch/refresh.<br>**(c)** `_highlight_ngui_tags_for_widget` (`else:`), `_highlight_dialogue_matches`, `_populate_as_card_body`, `_focus_continuous_box`, and `SubtitleWorkspaceController.jump` add `ngui_tag`/`search_hit` without raising `"sel"` to the top. |
| **H-04** | **P0** | `panels.py:182,248`, `mtl_drawer.py:420`, `side_drawer.py:txt_glossary`, `all_script_view.py:467,498` | Click-list `tk.Text` widgets (`txt_results`, `txt_opened_files`, `txt_mtl_all_list`, `txt_glossary`) return `"break"` on `<Button-1>` without blocking `<B1-Motion>`/`<Shift-B1-Motion>`/`<Double-Button-1>`/`<Triple-Button-1>`! A 2px drag while clicking runs Tk's `tk::TextSelectTo` from uninitialized `"anchor"` (`1.0`), painting a giant stray highlight across the entire list! Box 0 `lbl_meta`/`lbl_src_meta` also allow `<B1-Motion>` stuck header highlights. |
| **H-05** | **P1** | `all_script_view.py:1283-1284,1327-1328,1661-1709`, `dual_view.py:1182-1193,1374-1384` | **(a)** `_bind_as_pool_card` runs `_populate_as_card_body` AFTER `_patch_as_card_header`, and `populate_pool_card_source` / `populate_box0_card_source` overwrite `highlightbackground=theme["border"]` — erasing the active/selected `body_border`!<br>**(b)** Clicking another All Script card leaves ghost `"sel"` highlights stuck on previous read-only cards (`txt_body`, `txt_source`, `txt_summary`). |
| **H-06** | **P1** | `adv_host_kernel.py:345-372`, `search_replace.py:821-824` | `on_clear_search_highlights()` forgets `self._as_box0_card.txt_summary`, so Box 0 search highlights stay permanently stuck in All Script after Clear Highlights or closing Search. |
| **H-07** | **P1** | `replace_kernel.py:209-216` (`on_replace_next`) | Advancing to the next matching box via Replace (`Ctrl+H`) without prior Find never sets `active_search_options` / `_search_highlights_active = True`, leaving the found match completely unhighlighted. |
| **H-08** | **P1** | `ui/ruby_view.py:98-115,377-390` | `RubyCanvasView` never dims/distinguishes selection on `<FocusOut>`, making stale Ruby selections look simultaneously active with `txt_dialogue`. |

### Track 3 — Workspace Focus & Editability Recovery (`F-01` .. `F-07`)

| ID | Sev | Exact Live File & Lines | Proven Root Cause |
|---|---|---|---|
| **F-01** | **P0** | `misora.py:1475-1479,1789-1791,1825-1859`, `box_clipboard_raw_kernel.py:255-295`, `pa01_layout.py:678-699` | **(a)** `_get_active_text_widget()` returns ANY focused `tk.Text` including read-only panels (`txt_results`, `txt_opened_files`, `txt_raw` read-only, `txt_raw_text`, `source_text`, `txt_dialogue_preview`, `txt_glossary`, `txt_mtl_all_list`, `DebugConsoleView.text`), breaking toolbar Cut/Paste/Format/SelectAll and `_commit_widget_edit(None)`.<br>**(b)** `apply_ngui_wrapper()` and `on_insert_ruby()` re-query `_get_active_text_widget()` AFTER `_insert_text_wrapper()` instead of committing the exact widget that was mutated — a Windows Tk focus race where `focus_set()` hasn't pumped yet! |
| **F-02** | **P0** | `ui/mixins/search_replace.py:795-796,849-854`, `ui/live_preview.py:356-441` | `_select_result_index()` only calls `var_preview_compiled.set(False)` without `set_preview_mode(self, "off", render=False)`. The subsequent `_update_views()` -> `sync_split()` still sees `_preview_user_mode == "legacy"` (or `"split"` falling back), re-disables `txt_dialogue`, and unpacks `gd_editor_viewport`! |
| **F-03** | **P0** | `ui/dark_menubar.py:82,91-95,202-209,277-310` | **(a)** `DarkMenuBar.dismiss()` destroys an `overrideredirect(True)` grab window and calls synchronous `prev_focus.focus_set()`, which fails on Windows Win32 focus chain (same bug `speaker_autocomplete` had to fix with `after_idle`) — leaving the editor dead to keyboard input after closing any Dark menu!<br>**(b)** Clicking outside the open menu (`click()` -> `self.dismiss()`) passes `restore=True`, stealing focus back to `prev_focus` instead of letting the newly clicked widget (`txt_dialogue`) take focus.<br>**(c)** `mnemonic()` does not check `grab_current()`. |
| **F-04** | **P0** | `ui/mixins/panels.py:1532`, `ui/mixins/speaker_autocomplete.py:368-395`, `ui/kernels/box_edit_kernel.py:1005-1019` | **(a)** `txt_dialogue` has no `<Button-1>`/`<FocusIn>` recovery guard: if `_widget_owners["dialogue"]` is stale or `state="disabled"` / popdown / grab lingers after returning from another panel, typing is silently ignored by `_on_dialogue_edited()` and disappears on navigation.<br>**(b)** `SpeakerAutocompleteMixin._restore_speaker_entry_focus()` calls `entry_speaker.focus_force()` via `after_idle`, stealing focus back if user already clicked into `txt_dialogue`. |
| **F-05** | **P0** | `ui/mixins/panels.py:1697-1709` (`txt_box0_summary`) | `txt_box0_summary` binds `<KeyRelease>` ONLY — missing `<<Cut>>` and `<<Paste>>` commit bindings (unlike `txt_dialogue` and `txt_quick_edit`), so Cut/Paste edits in Box 0 Synopsis are dropped if user doesn't press another key! |
| **F-06** | **P1** | `ui/live_preview.py:160-169,310-445,484-496` | Exiting `legacy` preview leaves focus `None`/trapped inside hidden preview widgets; `on_dialogue_content_changed()` can flip `split -> legacy` (`state="disabled"`) mid-typing while `txt_dialogue` is actively focused! |
| **F-07** | **P1** | `ui/mixins/all_script_view.py:665-672` (`_on_toggle_continuous_view`) | Returning from All Script to Dialogue calls `target_w.focus_set()` synchronously before `gd_scroll_wrap` finishes mapping, often failing to activate caret/focus in `txt_dialogue` until clicked again. |

---

## 3. Concrete Execution-Ready Fix Specification

### Track 1 — Shortcut & Input Routing Fixes (`S-01` .. `S-05`)
1. **Platform-safe Alt mask helper (`ui/legacy_seam.py` or `misora.py` + `ui/ai_prompt_panel.py`):**
   - Add `is_alt_modifier(state: int) -> bool`:
     - On `sys.platform == "win32"`: `bool(int(state or 0) & 0x20000)` ONLY (never `0x0008` NumLock or `0x0020` ScrollLock!).
     - On non-Windows: `bool(int(state or 0) & (0x0008 | 0x20000))`.
   - Use in `misora.py:_on_misora_shortcut` (`L1908`), `misora.py:_on_ctrl_f`/`_on_ctrl_shift_f`/`_on_ctrl_h`, `ui/ai_prompt_panel.py:_is_alt_event` (`L37, L347-349`), and `adv_host_kernel.py:_on_dialogue_key_up`/`_down`.
2. **Unified `Ctrl+F` / `Ctrl+Shift+F` / `Ctrl+H` & Safe Auxiliary-Widget Isolation (`misora.py`, `ui/ai_prompt_panel.py`, `ui/mixins/search_replace.py`):**
   - In `misora.py:_on_misora_shortcut`:
     - Add `elif key_lower == "f": self.on_show_find_in_files(); return "break"` in `else: # is_shift`.
     - Detect **auxiliary text/entry widgets** (`search_entry`, `replace_entry`, `folder_path_entry`, `txt_raw` when `_raw_edit_mode` is True, `txt_mtl_all_scratchpad`, MTL card scratchpads, `DebugConsoleView.text`): when `event.widget` is an auxiliary widget, ONLY allow non-mutating global navigation/file shortcuts (`Ctrl+F`, `Ctrl+Shift+F`, `Ctrl+H`, `Ctrl+S`, `Ctrl+Shift+S`, `Ctrl+Alt+S`, `Ctrl+O`) and return `None` for text-editing keys (`Ctrl+Z/Y/C/X/V/A/B/I/U/R/P/N/L/T`) so they stay local and never leak to root!
     - Also when `event.widget` is a read-only viewer (`txt_results`, `txt_opened_files`, `txt_raw` read-only, `txt_raw_text`, `txt_glossary`, `source_text`, `txt_dialogue_preview`, `RubyCanvasView.canvas`), allow `Ctrl+F`, `Ctrl+Shift+F`, `Ctrl+H`, `Ctrl+S`, `Ctrl+Shift+S`, `Ctrl+Alt+S`, `Ctrl+O`, `Ctrl+Z`, `Ctrl+Y`, `Ctrl+Shift+Z`, `Ctrl+T`, `Ctrl+Shift+T`, `Ctrl+Shift+C/V/I/E`, `Ctrl+L`, `Ctrl+N`, `Ctrl+Alt+X/C/V/A/BackSpace`, while keeping `Ctrl+C`/`Ctrl+A` native to the viewer (and blocking stray `Ctrl+P/B/I/U/R` from mutating `txt_dialogue` unseen, or letting them act only on editable workspace widgets!).
   - In `misora.py:_on_ctrl_f`, `_on_ctrl_shift_f`, `_on_ctrl_h`:
     - Guard `self.grab_current() not in (None, self)` -> `return None`.
     - Guard `is_alt_modifier(getattr(_e, "state", 0))` -> `return None`.
     - In BOTH `_on_ctrl_f` and `_on_ctrl_shift_f`, route strictly by `is_shift = bool(int(getattr(_e, "state", 0) or 0) & 0x0001)` (`on_show_find_in_files()` iff `is_shift`, else `on_show_find()`), neutralizing CapsLock!
   - In `misora.py:_bind_shortcuts`:
     - Install `MisoraShortcuts` on `txt_results`, `txt_opened_files`, `txt_raw`, `txt_raw_text`, `txt_glossary`, `txt_dialogue_preview`, `source_text`, `raw_text_ruby_view.canvas`, `source_ruby_view.canvas`, `DebugConsoleView.text`, `search_entry`, `replace_entry`, `folder_path_entry`.
     - Add `self.bind_class("Entry", "<Control-a>", self._on_entry_select_all)` and `<Control-A>` (AltGr-safe, selects `0..end`, sets `icursor("end")`, returns `"break"`).
     - Guard root `self.bind(...)` handlers (`Ctrl+O/O`, `Ctrl+S`, `Ctrl+Z/Y`, `Ctrl+P/R/T/L`, etc.) via a small helper in `misora.py` checking: (1) `grab_current() in (None, self)`, (2) not `is_alt_modifier` for non-Alt shortcuts, (3) for `<Control-O>` check `is_shift` (`on_open_folder()` only when `is_shift`, else `on_open_file()`), and (4) do NOT fire story-mutating root shortcuts (`Ctrl+Z/Y/P/R/N/B/I/U`) when focus is in an auxiliary `tk.Entry` / `ttk.Entry` / `txt_ai_prompt` / MTL scratchpad / `txt_raw` edit mode!
   - In `ui/live_preview.py:install_box_wheel` (`navigate()`): guard `if app.grab_current() not in (None, app): return None`.
   - In `ui/ai_prompt_panel.py:39-41`: remove `"f"` and `"h"` from `_BLOCKED_STORY_CTRL_KEYS`.
   - In `ui/mixins/search_replace.py:299` (`on_start_search`): if `getattr(self, "_dock_collapsed", False)`: call `self._set_left_panel_visible(True)` before `_switch_dock_tab("search")`.

### Track 2 — Highlight & Selection Overhaul (`H-01` .. `H-08`)
1. **WCAG Selection Palette (`ui/theme_utils.py`):**
   - Add `get_text_selection_palette(theme: Dict[str, str]) -> Dict[str, str]` returning `{"bg", "fg", "inactive_bg"}`:
     - Distinct from `bg_editor`, `bg_panel`, and `highlight_bg` across all 4 built-in themes + custom themes, with `wcag_contrast_ratio(bg, fg) >= 4.5` and softer `inactive_bg` when widget loses focus.
2. **`exportselection=False` + Uniform Selection Styling Everywhere:**
   - Set `exportselection=False` on `txt_dialogue`, `txt_dialogue_preview`, `txt_box0_summary`, `txt_continuous`, `txt_all_script`, `entry_speaker`, `txt_quick_edit` (`True -> False`), `txt_raw`, `txt_mtl_all_list`, `txt_mtl_all_scratchpad`, MTL card `scratch`, `search_entry`, `replace_entry`, `folder_path_entry`, `DebugConsoleView.text`, `SubtitleWorkspaceController.text` & `.original`.
   - Apply `sel_pal["bg"]`, `sel_pal["fg"]`, and `inactiveselectbackground=sel_pal["inactive_bg"]` (for `tk.Text`) in:
     - `theme_style_kernel.py` (`_apply_theme_and_fonts_live`, `_render_dialogue_preview_frame`)
     - `ui/mixins/bottom_dock.py` (`_update_bottom_tab_styles`, `_apply_raw_text_ruby_theme`)
     - `ui/dual_view.py` (`apply_theme`, `_apply_source_ruby_theme`, `populate_pool_card_source`, `populate_box0_card_source`)
     - `ui/mixins/all_script_view.py` (`_bind_as_box0_card`, `_populate_as_card_body`)
     - `ui/mixins/mtl_drawer.py` (`_apply_mtl_all_script_theme_tags`, `_rebuild_mtl_drawer_cards`)
     - `ui/ai_prompt_panel.py` (`apply_theme`)
     - `ui/dialogs/debug_console.py` (`apply_theme`)
     - `ui/subtitle_editor.py` (`apply_theme`)
3. **Stop Destroying Selection & Yanking Scroll (`adv_host_kernel.py`, `box_edit_kernel.py`, `theme_style_kernel.py`, `subtitle_editor.py`):**
   - `adv_host_kernel.py`: guard `_on_dialogue_key_up` & `_on_dialogue_key_down` to `return None` whenever Shift (`0x0001`), Ctrl (`0x0004`), or Alt (`is_alt_modifier`) is held.
   - `box_edit_kernel.py`: in `_on_dialogue_edited()`, return `False` immediately on `old_tx == new_tx` (story) and `old_content == new_content` (plain text) without resizing, re-tagging, or calling `_highlight_dialogue_matches()`.
   - `adv_host_kernel.py`: add `scroll_to_first: bool = True` to `_highlight_dialogue_matches()`, pass `scroll_to_first=False` during live typing (`_on_dialogue_edited`, `_on_quick_edit_changed`), and call `self._raise_dialogue_tags(self.txt_dialogue)` after adding `"search_hit"`.
   - `theme_style_kernel.py`: in `_highlight_ngui_tags_for_widget` (`else:` branch), raise `ngui_tag`, then `search_hit`, then `sel`.
   - `subtitle_editor.py`: call `self.text.tag_raise("sel")` after `tag_add("search_hit", ...)` in `jump()`.
4. **Stop Stray `<B1-Motion>` List Highlights (`H-04`):**
   - Bind `<B1-Motion>`, `<Shift-B1-Motion>`, `<Double-Button-1>` (where not already bound), and `<Triple-Button-1>` -> `lambda _e: "break"` on `txt_results`, `txt_opened_files`, `txt_mtl_all_list`, `txt_glossary`, and Box 0 `lbl_meta`/`lbl_src_meta` (done in `misora.py:_bind_shortcuts` or existing `__init__` without changing any mixin callable count!).
5. **All Script Borders, Ghost Selection, Box 0 Clear Highlights, Replace Next Highlight & Ruby Focus-Out (`H-05`..`H-08`):**
   - In `all_script_view.py:_bind_as_pool_card`: populate body & source BEFORE `_patch_as_card_header(card, box_idx)` (and stop `_populate_as_card_body` & `dual_view.py:populate_pool_card_source`/`populate_box0_card_source` from overwriting `highlightbackground`/`highlightcolor` with plain `theme["border"]`!). Call `tag_raise("sel")` after adding `"search_hit"`.
   - In `_on_as_card_click` & `_on_as_box0_click`: clear `"sel"` on all OTHER visible pool cards (`txt_body`/`txt_source`) and Box 0 (`txt_summary`/`txt_source_summary`).
   - In `adv_host_kernel.py:on_clear_search_highlights`: also clear `"search_hit"` from `self._as_box0_card.txt_summary`.
   - In `replace_kernel.py:on_replace_next`: before jumping to `next_idx`, set `self.active_search_options = opts` and `self._search_highlights_active = True` so `_update_views()` highlights the found match immediately.
   - In `ui/ruby_view.py`: add optional `inactive_select_bg` parameter + `<FocusIn>`/`<FocusOut>` redraw so inactive Ruby selections dim cleanly.

### Track 3 — Workspace Focus & Editability Recovery (`F-01` .. `F-07`)
1. **Strict Editable-Widget Resolution + Exact-Target Commit (`F-01`):**
   - `misora.py:_get_active_text_widget()`: only return `focused` directly when it is an editable workspace widget (`txt_dialogue`, `txt_continuous`, `txt_quick_edit` / `_qe_seg_widgets`, `txt_box0_summary` when visible, `_card_widgets[...]["txt"]`, or `txt_raw` ONLY when `_raw_edit_mode` is `True`) with `state != "disabled"`. Never return read-only viewer widgets (`txt_results`, `txt_opened_files`, `txt_raw` read-only, `txt_raw_text`, `source_text`, `txt_dialogue_preview`, `txt_glossary`, `txt_mtl_all_list`, `DebugConsoleView.text`).
   - `box_clipboard_raw_kernel.py:on_text_copy()`: if `focus_get()` is a `tk.Text` with a non-empty `"sel"` range (even read-only), copy from that focused widget; else fall back to `_get_active_text_widget() or self.txt_dialogue`.
   - `misora.py:_insert_text_wrapper()` -> return the mutated `target` widget; `apply_ngui_wrapper()` & `on_insert_ruby()` commit that exact returned `target` instead of re-polling `focus_get()`!
2. **Search Jump Preview Shutdown (`F-02`):**
   - In `ui/mixins/search_replace.py:_select_result_index()`: call `set_preview_mode(self, "off", render=False)` alongside `self.var_preview_compiled.set(False)` whenever Preview is active.
3. **DarkMenuBar Windows Focus & Outside-Click Fix (`F-03`):**
   - In `ui/dark_menubar.py`:
     - In `mnemonic()`: abort if `self.app.grab_current() not in (None, self.app)`.
     - In `click()`: when clicking outside the open menu, dismiss with `restore=False` and if `widget` under cursor is an existing focusable widget (e.g. `txt_dialogue`), defer `after_idle` focus to that clicked widget (never steal focus back to stale `prev_focus`!).
     - In `dismiss(restore=True)`: defer `prev_focus.focus_set()` via `self.app.after_idle(...)` (guarded against `_destroyed`, `winfo_exists()`, and `focus_get()` already moved elsewhere) so Windows finishes tearing down the `overrideredirect(True)` Toplevel first!
4. **Deterministic Workspace Click/Focus Recovery + Speaker `focus_force` Guard (`F-04`):**
   - Add `ensure_dialogue_workspace_ready(self, event=None)` in `ui/kernels/box_edit_kernel.py` and bind `<Button-1>` (`add="+"`) and `<FocusIn>` (`add="+"`) on `self.txt_dialogue` inside `misora.py:_bind_shortcuts()`.
   - When clicked/focused on an editable story/plain-text Dialogue box (not Box 0, not All Script, not Legacy Preview, not plain-text Preview):
     1. Cancel any open `DarkMenuBar` / `AdvInspector` / speaker autocomplete (setting `self._speaker_focus_restore_cancelled = True`).
     2. Restore `state="normal"` if stuck `"disabled"`.
     3. Re-stamp `_widget_owners["dialogue"]` if missing/stale (syncing content from `current_doc.boxes[current_box_idx].clean_text` first if unowned and drifted).
     4. On `<Button-1>`, call `self.txt_dialogue.focus_set()` so clicking from any Canvas (`RubyCanvasView`, `cont_canvas`), disabled `tk.Text`, or drawer ALWAYS transfers keyboard focus cleanly.
   - In `ui/mixins/speaker_autocomplete.py:_restore_speaker_entry_focus()`: abort if `_speaker_focus_restore_cancelled` is `True` OR if `focus_get()` is already an active editor widget (`txt_dialogue`, `txt_quick_edit`, `search_entry`, `replace_entry`, `txt_box0_summary`). Reset the cancel flag in `_accept_speaker_autocomplete_selection()`.
5. **Box 0 Cut/Paste Commit (`F-05`):**
   - In `misora.py:_bind_shortcuts()` (or `panels.py:1697` without adding methods): bind `<<Cut>>` and `<<Paste>>` on `self.txt_box0_summary` via `after_idle` -> `self._commit_widget_edit(self.txt_box0_summary)`.
6. **Preview Focus & Typing Stability (`F-06`) + All Script -> Dialogue Focus (`F-07`):**
   - `ui/live_preview.py`: restore focus to `txt_dialogue` (via `after_idle`) when exiting `legacy` if focus is `None` or inside `preview_dock_frame`; in `on_dialogue_content_changed()`, if `txt_dialogue` currently holds keyboard focus and `get_effective_mode(app) == "split"`, keep Split editable (schedule re-render) instead of yanking `txt_dialogue` into read-only `legacy` mid-keystroke!
   - `ui/mixins/all_script_view.py:_on_toggle_continuous_view`: when leaving All Script -> Dialogue, also schedule an `after_idle` focus guard on `target_w` so focus sticks reliably after `gd_scroll_wrap` maps.

---

## 4. Hard Invariants & Mandatory Live-Tk Verification Gates
- Preserve ALL `ui/mixins/*` callable & `tk.*Var` AST locks (`PanelsMixin` 13/2, `ChromeMixin` 16/16, `AllScriptViewMixin` 55, `MtlDrawerMixin` 26, `SpeakerAutocompleteMixin` 21/0, `SearchReplaceMixin` 20 — ZERO new methods or TkVars on any mixin class!).
- Zero module-scope `import misora` across `ui/**`; Rule 22 preserved; `core/story_worker.py` and `assets/icons/**` (`DEC-04`) untouched; `__init__.py` `__version__ = "1.6.9"`.
- **Mandatory Live Windows Tk tests (Chores pass):**
  1. **Windows NumLock/ScrollLock (`0x0008`/`0x0020`) + CapsLock + Alt (`0x20000`) matrix:** `Ctrl+F` opens Find, `Ctrl+H` opens Replace, `Ctrl+C/X/A` operate on text (NEVER `on_box_copy/cut/select_whole_story`), `Ctrl+B/I/U` wrap tags, `Ctrl+O` opens file even with CapsLock ON, real `Ctrl+Alt+C/X/V/A` (`0x20000`) execute Box actions, `Ctrl+A` selects all in `search_entry`/`entry_speaker`, `Ctrl+Z`/`Ctrl+P` in `search_entry` do NOT mutate/undo story, `Ctrl+F` from `txt_ai_prompt`/`txt_raw`/`txt_results`/`source_text`/`RubyCanvasView` opens Find bar, `Ctrl+F` & `Ctrl+Wheel` ignored while modal grab active.
  2. **Highlight & Selection matrix:** `exportselection=False` preserves `txt_dialogue` selection when highlighting in `txt_raw`/`txt_quick_edit`/`source_text`/`DebugConsoleView.text`/`search_entry`; `Shift+Up` on line 1 & `Shift+Down` on last line extend selection without box jump; arrow/Shift key releases & live typing do NOT yank scroll to `matches[0]`; `tag_raise("sel")` always above `search_hit` & `ngui_tag`; `<B1-Motion>` in `txt_results`/`txt_opened_files`/`txt_mtl_all_list`/`txt_glossary` creates ZERO stray selection; All Script active/selected `body_border` survives `_bind_as_pool_card` + Dual View, ghost `"sel"` clears across cards, `on_clear_search_highlights` clears Box 0 All Script card, `on_replace_next` highlights found match.
  3. **Focus & Edit Recovery matrix:** Highlight text in `txt_raw`/`source_text`/`txt_results`/`txt_ai_prompt`/`DebugConsoleView.text`/`RubyCanvasView` -> click back to `txt_dialogue` -> type -> commits to AST + dirty + Undo; click toolbar Cut/Paste/Bold after highlighting read-only panel -> targets `txt_dialogue` & commits; Search jump while Preview Split/Legacy ON -> cleanly exits Preview and leaves `txt_dialogue` `normal`, mapped, focused, editable; DarkMenuBar dismiss restores focus via `after_idle` & clicking `txt_dialogue` focuses `txt_dialogue`; `txt_box0_summary` `<<Paste>>`/`<<Cut>>` commits without extra keystroke; All Script -> Dialogue leaves `txt_dialogue` focused & editable.
