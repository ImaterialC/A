# Misora/Reviews/v169_audit/2027-01-01_Seg01_Shortcuts_Focus_Grabs_Qwen.md

**Target:** `ImaterialC/Misora-Editor` @ `main` — canonical `8ced16c5a67a0bab8b144685a136009941e8a8e9` (`v1.6.9`)
**Monolith slices:** `83794b7d0d3e3dced41b12b1842a7c2a9c6a4187` (`misora` 04/05, `ui__ai_prompt_panel` 01, `ui__kernels__box_edit_kernel` 03)
**Auditor:** Qwen · blind adversarial · Segment 01 (Shortcuts / Focus / Grabs) · 2027-01-01
**Scope exclusions honored:** no UnityPy, no Windows display. All runtime evidence is from synthetic stubs / AST.

> **Method & line-number integrity.** Raw files were fetched verbatim; slice line counts were reconciled to the declared ranges (`misora04`=503, `misora05`=507, `panel01`=547, `box_edit03`=385) after restoring PEP8 double-blank lines between *module-level* defs that the raw fetcher collapsed (class-method single blanks unaffected). `orig_line = slice_start + local_line − 1`. Probes run in a synthetic Tk mirror that reproduces real tkinter semantics: `Tk` is **not** a `Widget` subclass; `ttk.Entry` is a `Widget` but **not** a `tk.Entry`; `sys.platform` forced to `win32`; Windows modifier matrix per brief (`0x8` NumLock, `0x20` ScrollLock, `0x20000` Alt, `0x1` Shift, `0x2` CapsLock, `0x4` Ctrl).
> **Probe legend:** **P1** = modifier matrix · **P2** = aux/viewer/workspace isolation · **P3** = focus/edit recovery & v1.6.9 regressions.
> **Labels:** every BUG/OVERENG is `PROVEN-IN-SANDBOX` (executed verbatim logic + asserted) or `SOURCE-OBSERVED` (static reading; runtime path not fully exercised). Handlers outside the supplied slices (`on_paste_cross_box`, `_commit_box_edit`, `_shortcut_wrap`/`apply_ngui_wrapper`, `on_toggle_lock_current_box`) are treated as black boxes; findings stop at the proven dispatch/state boundary.

---

## 1. BUG (`P0` / `P1` / `P2`)

### P0 — none proven
No load-time crash, silent data destruction, or unrecoverable state was demonstrated within scope.

### P1

**BUG-01 · `P1` · `PROVEN-IN-SANDBOX` — Read-only viewers leak `Ctrl+Shift+V` into story mutation (`on_paste_cross_box`).**
`misora.py::_on_misora_shortcut` viewer guard at **L2046–2050** only fires when `not is_shift`:
```
if self._is_readonly_viewer_widget(widget) and is_ctrl and not is_alt and not is_shift:
    if key_lower in ("c","a"): return None
    if key_lower in ("p","b","i","u","r","v","x"): return "break"
```
With Shift held the guard is skipped and step 6 (Shift branch) calls `self.on_paste_cross_box()` (dispatcher step 6, `_on_misora_shortcut` L1992+). The root fallback is equally permissive: `_guard_root_shortcut` (**L1961–1991**) has `block_auxiliary` but **no read-only-viewer check**, and `<Control-Shift-V>/<Control-Shift-v>` are bound with `block_auxiliary=True` only (**L2365–2366**).
*Probe P2:* `widget=txt_results` and `widget=txt_raw_text` (both classified read-only by `_is_readonly_viewer_widget`, L1941) with `state=Ctrl|Shift`, keysym `V` → returned `"break"`, **`on_paste_cross_box` invoked**. Same event with focus on a viewer through `_guard_root_shortcut(block_auxiliary=True)` → callback fired; with focus on `search_entry` (aux) → blocked. `Ctrl+V`/`Ctrl+R` on viewers are correctly blocked, proving the Shift asymmetry is the defect. Cross-box paste mutates the document while the user is reading a search/raw/glossary/preview surface — a direct violation of the stated isolation contract. (`Ctrl+Z/Y` likewise reach app undo/redo from viewers; lower concern, app-global by design.)

**BUG-02 · `P1` · `PROVEN-IN-SANDBOX` (state flip) / `SOURCE-OBSERVED` (mutation gate) — Preview sync re-enables a *locked* box's editor.**
`ui/live_preview.py::_ensure_txt_dialogue_editable` (**L242–264**) unconditionally sets `txt_dialogue.state="normal"` whenever `current_doc` exists and `is_box0_active` is false — it never consults `is_box_locked`. It is invoked from `sync_split` off/split branches (**L337+**) and `hide_story_preview`. The sibling recovery routine `box_edit_kernel.py::ensure_dialogue_workspace_ready` explicitly guards `... and not self.is_box_locked(idx)` (**L1052**) before re-enabling, establishing the intended invariant *locked ⇒ disabled*.
*Probe P3:* stub app with `current_box_idx=0`, `is_box_locked(0)=True`, `txt_dialogue.state="disabled"` → after `_ensure_txt_dialogue_editable(app)` state became `"normal"`. Toggling Preview off/split (or leaving Legacy) therefore unlocks the editor UI for a locked box. Whether keystrokes then persist depends on `_commit_box_edit` (out of slice); even if the commit gate holds, the editability contract is broken and edits will appear-then-revert. Recommend adding the same `is_box_locked` guard here.

### P2

**BUG-03 · `P2` · `PROVEN-IN-SANDBOX` — AI-panel attribute name divergence breaks Rule-3 aliasing guard.**
`misora.py::_get_active_text_widget` reads `getattr(self, "_ai_prompt_panel", None)` (**L1841**) while `_is_auxiliary_input_widget` reads `getattr(getattr(self, "ai_prompt_panel", None), "txt_ai_prompt", None)` (**L1920**). Two different attribute names for the same panel; at most one matches the host.
*Probe P2:* with `app.ai_prompt_panel` set (public) and `app._ai_prompt_panel` unset, focusing `txt_ai_prompt` → `_get_active_text_widget()` returned **`txt_dialogue`** instead of `None`; setting the underscore alias too → `None`. When the host stores the public name, the AI-exclusion branch is dead and any `_commit_widget_edit(None)` / `on_insert_ruby` fallback while the AI prompt is focused aliases to the dialogue editor. Unify the attribute name.

**BUG-04 · `P2` · `PROVEN-IN-SANDBOX` — Condition-2 (“editor_full”) Legacy fallback is dead while the user is typing.**
`ui/live_preview.py::on_dialogue_content_changed` (**L492–510**): in the non-immediate path, when `prev_eff=="split"` and `focus_get() is txt_dialogue` it calls `render_now(app)` and **returns before** `evaluate_effective_mode`/`schedule`.
*Probe P3:* split mode, focus on `txt_dialogue`, `evaluate_effective_mode` stubbed to return `("legacy","editor_full")` → only `render_now` ran, effective mode stayed `"split"`, `sync_split` never called. With focus on any other widget the fallback fired correctly. The auto-expand-to-Legacy feature therefore never triggers in its primary scenario (active editing) and only fires on unrelated focus/resize events — contradicting the function’s own docstring (“Re-evaluate Condition 2 … after text edits”). Fix: still `schedule(app)` (or evaluate) after the focused-render fast path.

**BUG-05 · `P2` · `PROVEN-IN-SANDBOX` — Speaker autocomplete `focus_force()` steals focus from editors outside a hard-coded 5-tuple.**
`ui/mixins/speaker_autocomplete.py::_restore_speaker_entry_focus` (**L375–417**) bails only if `cur_focus in active_editors` (**L392–398**: `txt_dialogue, txt_quick_edit, search_entry, replace_entry, txt_box0_summary`), otherwise calls `entry_speaker.focus_force()` (**L406**) and `self.update()` (**L410**).
*Probe P3:* `cur_focus=txt_dialogue`/`search_entry` → no steal; `cur_focus=txt_ai_prompt` or a continuous-view card → **`focus_force` called**, `update()` re-entered. Continuous cards, `txt_raw` (raw-edit), QE segments, MTL scratchpads and the AI prompt are all unprotected, so a deferred restore yanks focus back to the speaker entry. `ensure_dialogue_workspace_ready` mitigates only `txt_dialogue` via `_speaker_focus_restore_cancelled` (box_edit_kernel **L1030**). Use a generic “is workspace editor” predicate; drop the nested `update()` (reentrancy hazard).

**BUG-06 · `P2` · `PROVEN-IN-SANDBOX` — `DarkMenuBar.show` captures `previous_focus` *after* `dismiss`, losing the originating editor across header hops.**
`ui/dark_menubar.py::show` (**L103–106**) does `self.dismiss()` then `self.previous_focus = self.app.focus_get()`. When a menu is already open (hover/`open_header` → `show`), the inner `dismiss` destroys the focused listing and schedules a restore; the new capture therefore records the transient listing/root, not the original editor. `dismiss(restore=True)` (**L297–343**) later restores to that stale target.
*Probe P3 (faithful focus model + verbatim `dismiss`):* open File (prev=editor) → hop to Edit (prev became the transient listing) → drain idle → Escape → focus **not** restored to the editor. Capture `previous_focus` before the internal dismiss (or carry it forward when `self.window` is already set).

**BUG-07 · `P2` · `PROVEN-IN-SANDBOX` — Outside-click on a non-focusable surface drops editor focus.**
`ui/dark_menubar.py::click` (**L225–253**): the else-branch calls `self.dismiss(restore=False)` (**L233**) and `_focus_clicked` skips widgets whose `takefocus=="0"` (**L241**). Clicking a Label/Frame/panel background (very common) therefore neither focuses the clicked widget nor restores the previous editor focus.
*Probe P3:* click target = Label (`takefocus="0"`) → `dismiss(restore=False)`, `_focus_clicked` skipped, editor focus not restored. Fall back to `previous_focus` when the clicked widget is non-focusable.

**BUG-08 · `P2` · `PROVEN-IN-SANDBOX` — Insert-Ruby dialog discards the user-edited “Base Text” when a selection existed.**
`misora.py::on_insert_ruby` closure `_commit` (**L1787–1799**): `if selected_base: self._insert_text_wrapper(f"[rub:{r_txt}]","[/rub]")` — `b_txt` (the editable Base field) is **not** passed; `_insert_text_wrapper` (**L1593**) then re-wraps the live widget selection.
*Probe P3:* `selected_base="ORIGINAL"`, user typed Base=`"USER_EDITED"` → wrapper received `default_inner=""` (edited text dropped); with no selection the edited Base is honored. The Base entry is editable but silently ignored whenever a selection pre-existed. Pass `default_inner=b_txt` (or replace the selection with `b_txt`) in both branches.

**BUG-09 · `P2` · `PROVEN-IN-SANDBOX` + `SOURCE-OBSERVED` — `Ctrl+A` select-all does not cover `ttk.Entry`.**
`misora.py::_on_entry_select_all` (**L2251–2264**) rejects anything that is not `isinstance(w, tk.Entry)`; `ttk.Entry` is not a `tk.Entry` subclass. Additionally `_bind_shortcuts` installs the handler via `bind_class("Entry", ...)` (**L2271–2272**), which does not match the ttk class `TEntry`.
*Probe P2:* `tk.Entry` → `"break"` + `selection_range(0,end)`; `ttk.Entry` → `None` (no select-all; Emacs line-start wins). Any ttk entry (dialogs/options) keeps inconsistent Ctrl+A behavior. Bind `TEntry` too and accept `ttk.Entry` in the handler.

**BUG-10 · `P2` · `SOURCE-OBSERVED` + `PROVEN-IN-SANDBOX` (binding-table) — CapsLock kills root-level `Ctrl+S/Q/T` on untagged focus targets.**
`misora.py::_bind_shortcuts` (**L2267**) binds `<Control-s>` (**L2332**), `<Control-q>` (**L2337**) and `<Control-t>` lowercase only (no `<Control-S>/<Control-Q>/<Control-T>`), unlike `o/O`, `r/R`, `p/P`, `z/Z`, `y/Y`, `l/L`. With CapsLock on, Ctrl+letter yields an uppercase keysym; tagged editors survive via the dispatcher’s `key_lower`, but untagged targets (ttk buttons, dialog widgets, root) match no root binding → Save/Quit/Translator silently dead.
*Probe P1/P2:* the `bind_all` find handlers `_on_ctrl_f`/`_on_ctrl_shift_f` (**L2395/L2409**) are CapsLock-safe (Shift-bit tested), confirming the intended pattern; the root `s/q/t` bindings lack the uppercase twins. Add uppercase variants or route root shortcuts through the dispatcher.

**BUG-11 · `P2` · `PROVEN-IN-SANDBOX` — CSIF `Ctrl+V` hands non-Text widgets to the paste kernel.**
`misora.py::_on_misora_shortcut` step 5 (**L2094**): `w = event.widget if isinstance(event.widget, tk.Widget) else self._get_active_text_widget()`. Because `Tk` is *not* a `Widget`, root focus correctly falls back — but any `Label/Button/Canvas` (which *are* `Widget`s) is passed straight to `_handle_editor_csif_paste`.
*Probe P2:* clipboard `"CSIF:…"`, widget=Label → `csif_paste(btn)`; widget=Tk root → `csif_paste(txt_dialogue)` (fallback). Resolve to a Text editor (or `_get_active_text_widget`) unless `isinstance(event.widget, tk.Text)`.

**BUG-12 · `P2` · `SOURCE-OBSERVED` — `_on_dialogue_edited` indexes `boxes[current_box_idx]` without a bounds guard.**
`box_edit_kernel.py::_on_dialogue_edited` (**L1086**, index at **L1107** `box = self.current_doc.boxes[idx]`) trusts `current_box_idx`; siblings `_live_dialogue_text` and `ensure_dialogue_workspace_ready` (**L1052**) bounds-check. A stale index after box deletion/merge raises `IndexError` on the next keystroke. Add `0 <= idx < len(boxes)`.

**BUG-13 · `P2` · `PROVEN-IN-SANDBOX` — Box-wheel navigation drops multi-notch overshoot; non-Windows is hyper-sensitive.**
`ui/live_preview.py::install_box_wheel.navigate` (**L558–607**): on Windows `remainder` resets to 0 after a single navigation, so `delta=240` (two notches) advances only one box; on non-Windows the accumulator is bypassed and every tiny delta navigates.
*Probe P3:* Windows deltas `[120,120,40,40,40,-120,240]` → `['prev','prev','prev','next','prev']` (240→1 nav); non-Windows `[1,-1,2,-2]` → one nav per tick. Windows is the primary target (overshoot loss = minor UX); macOS trackpads would race through boxes. Consume `remainder // 120` notches and apply the same accumulation on Aqua.

---

## 2. OVERENGINEERED / UNPRACTICAL (`OVERENG`)

**OV-01 · `SOURCE-OBSERVED` — `DarkMenuBar` is a full custom menu engine.**
`ui/dark_menubar.py` (esp. `show` L103, `populate` L163, `key` L268, `check_focus` L288, `dismiss` L297) reimplements native menu behavior with a stripped-bindtag `Listbox`, manual mnemonics, drill-down stack, work-area clamping and a grab/focus restore dance. This is a large, fragile surface for a menubar and is the root of BUG-06/07. A native `tk.Menu` with dark theming (already used for the light path in `sync_menubar` L27) would remove most of this code and the focus bugs.

**OV-02 · `SOURCE-OBSERVED` — Pixel-calibrated 3-condition preview fallback with magic constants.**
`ui/live_preview.py::evaluate_effective_mode` (**L115–160**) hard-codes chrome heights (`22/22/16/30`), a nominal unmapped viewport (`_NOMINAL_UNMAPPED_VP_H=520`) and a `26px` line fallback (`_measure_editor_line_px`), and counts only `\n` (ignoring word-wrap). The heuristic is brittle across fonts/DPI/wrap and, per BUG-04, doesn’t even run during editing. Prefer measuring the actual rendered text extent or a simpler “editor scrolled to bottom” signal.

**OV-03 · `SOURCE-OBSERVED` — `legacy_seam` uncached dynamic host resolution.**
`ui/legacy_seam.py` (`_get_legacy_host_module` L15–37, `resolve_legacy_symbol/callable` L39–51, `_LegacyHost.__getattr__` L53–58) re-resolves every symbol on every access and dual-detects `misora` vs `__main__` by `Path(...).name == "misora.py"`. The patchability goal is reasonable, but the per-access `sys.modules`/`hasattr`/`Path` churn on hot paths (tooltips, contrast helpers) is heavier than needed; a cached module handle invalidated on reload would suffice.

**OV-04 · `SOURCE-OBSERVED` — Speaker autocomplete focus machinery.**
`ui/mixins/speaker_autocomplete.py` (`_accept…` L353, `_restore_speaker_entry_focus` L375, `_on_speaker_focus_out` defer L419+, `_on_speaker_focus_out_deferred` L427) layers `after_idle` + `focus_force` + nested `update()` + `_suppress_speaker_popup` + `_speaker_focus_restore_cancelled` + a 20 ms FocusOut defer. The interacting flags are hard to reason about and still leak focus (BUG-05). A single “pending restore token” checked against a generic editor predicate would be simpler and safer.

**OV-05 · `SOURCE-OBSERVED` — `_get_active_text_widget` candidate enumeration.**
`misora.py::_get_active_text_widget` (**L1832–1888**) builds a long editable-candidate list plus continuous/box0/dialogue fallback tiers, yet still aliases the AI prompt (BUG-03). The complexity does not buy correctness; a single registry of live editable editors keyed by owner stamp would be shorter and auditable.

**OV-06 · `SOURCE-OBSERVED` — Global `<Map>` bindtag injection for box-wheel.**
`ui/live_preview.py::install_box_wheel` (**L558–607**) seeds every descendant, hooks app-wide `<Map>` to re-tag virtualized cards, and injects a custom bindtag ahead of widget/class tags. For “Ctrl+Wheel = prev/next box” this is a lot of moving parts (and BUG-13). A single class-level wheel binding on the two scroll surfaces with event-forwarding would cover virtualized children without per-widget tag surgery.

**OV-07 · `SOURCE-OBSERVED` — AI panel double-case binding boilerplate.**
`ui/ai_prompt_panel.py::_bind_local_shortcuts` (**L446–513**) binds every key in both cases plus `_BLOCKED_STORY_CTRL_KEYS` (**L40–42**) which includes `k/d/n` that are not all story accelerators. The intent (isolation) is fine, but the matrix is verbose and partially speculative; generating bindings from a single spec table would shrink it and avoid drift.

---

## 3. OPINI / KRITIK / SARAN (`OPINION`)

1. **Modifier handling is genuinely good — keep it centralized.** `is_alt_modifier` (legacy_seam **L61–69**) and `AIPromptPanel._is_alt_event` (panel01 **L443**) correctly ignore NumLock/ScrollLock/CapsLock on Windows (Probe P1: `0x8/0x20/0x2` → not Alt; `0x20000`/AltGr → Alt). The dispatcher’s AltGr protection (step 3 returns `None` for non-accelerator keys) and the CapsLock-safe `bind_all` find handlers are correct. Extend this same discipline to the root `s/q/t` bindings (BUG-10) and to `ttk.Entry` (BUG-09).

2. **Make the read-only/aux/workspace taxonomy a single source of truth.** BUG-01/03/05 all stem from three overlapping, hand-maintained widget lists (`_is_auxiliary_input_widget` L1910, `_is_readonly_viewer_widget` L1941, `active_editors` L392) plus divergent panel attribute names. One predicate registry (aux / viewer / editable-workspace) consulted by the dispatcher, the root guard, the speaker restore and `_get_active_text_widget` would eliminate this whole class of leak.

3. **`cycle_preview_mode` couples to an external checkbox side-effect.** `ui/live_preview.py` **L450–455**: `prev_eff=="off"` advances to `"split"` only if `var_preview_compiled.get()` is already true. This works solely because `cb_compiled` auto-toggles the var before the command runs; any direct/keyboard caller of `cycle_preview_mode` with the var false is a no-op. Make the cycle self-contained (derive intent from `prev_eff` alone) rather than relying on the checkbutton’s implicit toggle.

4. **`preview_tokens` keys on `id(current_doc)`.** `ui/live_preview.py` **L518–527**: after a document is GC’d, a new doc can reuse the same `id`, satisfying `id(owner.current_doc)==key[0]` for a stale pending key. Prefer a `weakref` to the doc (as already done for `app`) or a monotonic doc serial.

5. **Mnemonic collisions and missing keysyms.** `DarkMenuBar.__init__` binds `<Alt-{label[0].lower()}>` with `add="+"` (**L76**); two menus sharing a first letter concatenate handlers and the first `"break"` wins, making the second unreachable. Also `_on_speaker_key_release`’s skip-list (**L281–287**) omits `ISO_Level3_Shift` (AltGr), `Caps_Lock`, `Num_Lock`, `Scroll_Lock`, so pressing those modifiers opens/refreshes the popup. Use unique mnemonic letters and extend the skip-list.

6. **Logging misuse.** `box_edit_kernel.py::on_clear_dialogue_skeleton` calls `self.logger.exception(f"Failed to clear box {i}:", e)` (**L1237**); stdlib `exception(msg, *args)` treats `e` as a %-format arg, not an exception to append. Use `logger.exception("Failed to clear box %s", i)` inside the `except` block.

7. **Regression-test harness suggestion.** The defects above are all cheaply guardable: a binding-table test asserting uppercase twins for every root `Ctrl+<letter>`; a dispatch matrix test asserting no story-mutating handler fires from any viewer/aux widget for every modifier combination; a focus test asserting `previous_focus` survives a header hop and an outside-click on `takefocus=0`; and a preview test asserting Condition-2 fires while the editor holds focus. These map 1:1 to the P1/P2/P3 probes run here and would have caught BUG-01/02/04/06/07/10 before `v1.6.9`.

8. **Severity rationale.** P1 is reserved for unintended *mutation paths* (BUG-01) and broken *editability invariants* (BUG-02); focus/feature/input-fidelity defects are P2 because they are reversible and non-corrupting. No P0 was substantiated. Findings that depend on out-of-slice kernels (`_commit_box_edit`, `on_paste_cross_box`, `_handle_editor_csif_paste`) are explicitly bounded at the proven dispatch/state transition rather than over-claimed end-to-end.