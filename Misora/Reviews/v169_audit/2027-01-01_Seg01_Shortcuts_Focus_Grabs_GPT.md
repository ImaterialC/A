# Segment 01 — Blind Adversarial Audit: Shortcuts, Focus & Grabs

Baseline: `ImaterialC/Misora-Editor` `main@8ced16c5a67a0bab8b144685a136009941e8a8e9` (`v1.6.9`, confirmed by root `__init__.py`).

Scope: `misora.py` L1440–2500; `ui/legacy_seam.py`; `ui/dark_menubar.py`; `ui/mixins/speaker_autocomplete.py`; `ui/ai_prompt_panel.py`; `ui/live_preview.py`; `ui/kernels/box_edit_kernel.py`.

Method: canonical source fetched at the pinned commit. Static call-path / bindtag inspection plus small synthetic source-expression and attribute/guard probes. No Windows GUI, Tk event-loop, display-server, game-client, or UnityPy runtime was used. “PROVEN-IN-SANDBOX” means only the stated synthetic harness result, not a live Tk reproduction.

## 1. BUG (P0 / P1 / P2)

### [P2] AI Prompt editor is not recognized as an auxiliary input by root shortcut guards — PROVEN-IN-SANDBOX

**Evidence**

- `MisoraApp._is_auxiliary_input_widget` looks up `self.ai_prompt_panel.txt_ai_prompt`, not `self._ai_prompt_panel.txt_ai_prompt`: [`misora.py:1910–1925`](https://github.com/ImaterialC/Misora-Editor/blob/8ced16c5a67a0bab8b144685a136009941e8a8e9/misora.py#L1910-L1925).
- The actual owner is assigned under the underscored name by `SideDrawerMixin._build_side_drawer`: [`ui/mixins/side_drawer.py:203–209`](https://github.com/ImaterialC/Misora-Editor/blob/8ced16c5a67a0bab8b144685a136009941e8a8e9/ui/mixins/side_drawer.py#L203-L209). `AIPromptPanel.__init__` creates `txt_ai_prompt` on the panel: [`ui/ai_prompt_panel.py:298–334`](https://github.com/ImaterialC/Misora-Editor/blob/8ced16c5a67a0bab8b144685a136009941e8a8e9/ui/ai_prompt_panel.py#L298-L334).
- Root handlers rely on `_guard_root_shortcut(..., block_auxiliary=True)` for story-changing actions, including `Ctrl+L`, cross-box paste, and Ctrl+Alt box actions: [`misora.py:1961–1990`](https://github.com/ImaterialC/Misora-Editor/blob/8ced16c5a67a0bab8b144685a136009941e8a8e9/misora.py#L1961-L1990), [`misora.py:2365–2382`](https://github.com/ImaterialC/Misora-Editor/blob/8ced16c5a67a0bab8b144685a136009941e8a8e9/misora.py#L2365-L2382).
- The prompt editor's local shortcut set does not bind `Ctrl+L` or `Ctrl+Shift+V`; its blocked-key tuple is limited to `b/i/u/r/p/k/d/n`: [`ui/ai_prompt_panel.py:37–42`](https://github.com/ImaterialC/Misora-Editor/blob/8ced16c5a67a0bab8b144685a136009941e8a8e9/ui/ai_prompt_panel.py#L37-L42), [`ui/ai_prompt_panel.py:446–517`](https://github.com/ImaterialC/Misora-Editor/blob/8ced16c5a67a0bab8b144685a136009941e8a8e9/ui/ai_prompt_panel.py#L446-L517).

**Compact synthetic probe**

With the actual owner shape (`_ai_prompt_panel.txt_ai_prompt`) and the source's misspelled lookup (`ai_prompt_panel`), the auxiliary predicate returned false. Feeding that result into the same `block_auxiliary` guard decision produced:

```text
detectedAsAux=False
Ctrl+L          -> root callback runs
Ctrl+Shift+V    -> root callback runs
Ctrl+Alt+X      -> root callback runs
Ctrl+Alt+V      -> root callback runs
Ctrl+Alt+A      -> root callback runs
```

This is a synthetic attribute/guard probe, not a generated Tk key event. The source-level defect is that an AI Prompt editor focus does not activate the guard that those root bindings explicitly rely on. At minimum `Ctrl+L` can invoke the story translation-lock action rather than staying local; other guarded box actions are exposed to the same misclassification. Correct the owner lookup (or pass the panel widget explicitly), and add a regression probe that verifies the real prompt editor is classified auxiliary.

### [P2] Normal Dialogue typing bypasses live-preview content-height reevaluation — SOURCE-OBSERVED

**Evidence**

- `box_edit_kernel._on_dialogue_edited` calls `on_dialogue_content_changed(self)` after a successful text mutation: [`ui/kernels/box_edit_kernel.py:1104–1128`](https://github.com/ImaterialC/Misora-Editor/blob/8ced16c5a67a0bab8b144685a136009941e8a8e9/ui/kernels/box_edit_kernel.py#L1104-L1128).
- The stated purpose of `live_preview.on_dialogue_content_changed` is to reevaluate Condition 2 after text edits. However, when the current effective mode is `split` and focus remains on `txt_dialogue`, the function calls `render_now` and returns at L527–533. The `evaluate_effective_mode` call that detects the new text-height threshold is below that early return at L535–539: [`ui/live_preview.py:520–539`](https://github.com/ImaterialC/Misora-Editor/blob/8ced16c5a67a0bab8b144685a136009941e8a8e9/ui/live_preview.py#L520-L539).
- The threshold itself is calculated by `evaluate_effective_mode` using line count and available editor height: [`ui/live_preview.py:129–171`](https://github.com/ImaterialC/Misora-Editor/blob/8ced16c5a67a0bab8b144685a136009941e8a8e9/ui/live_preview.py#L129-L171).

**Impact**

During ordinary typing with the Dialogue editor retaining focus, crossing the `editor_full` threshold does not cause the promised Split-to-Legacy reevaluation. Each subsequent edit takes the same early return. A later focus change or viewport event may cause a sync, but the normal content-change path itself does not. Preserve the inexpensive render fast path only when the evaluated effective mode remains unchanged, or schedule/evaluate the mode before returning. This is a source control-flow finding; no visual layout result is claimed.

### Modifier-mask probe — no BUG found

`ui.legacy_seam.is_alt_modifier` uses only `0x20000` for Windows Alt and reserves `0x0008` / `0x20000` for non-Windows platforms: [`ui/legacy_seam.py:67–76`](https://github.com/ImaterialC/Misora-Editor/blob/8ced16c5a67a0bab8b144685a136009941e8a8e9/ui/legacy_seam.py#L67-L76). `_on_misora_shortcut` reads Shift `0x0001`, Ctrl `0x0004`, and delegates Alt detection: [`misora.py:2004–2011`](https://github.com/ImaterialC/Misora-Editor/blob/8ced16c5a67a0bab8b144685a136009941e8a8e9/misora.py#L2004-L2011). `_guard_root_shortcut`, the Ctrl+F/H handlers, `_on_entry_select_all`, and `AIPromptPanel._is_alt_event` all use the same helper: [`misora.py:1971–1980`](https://github.com/ImaterialC/Misora-Editor/blob/8ced16c5a67a0bab8b144685a136009941e8a8e9/misora.py#L1971-L1980), [`misora.py:2251–2265`](https://github.com/ImaterialC/Misora-Editor/blob/8ced16c5a67a0bab8b144685a136009941e8a8e9/misora.py#L2251-L2265), [`misora.py:2385–2421`](https://github.com/ImaterialC/Misora-Editor/blob/8ced16c5a67a0bab8b144685a136009941e8a8e9/misora.py#L2385-L2421), [`ui/ai_prompt_panel.py:442–444`](https://github.com/ImaterialC/Misora-Editor/blob/8ced16c5a67a0bab8b144685a136009941e8a8e9/ui/ai_prompt_panel.py#L442-L444).

Compact Windows source-expression matrix:

```text
state       is_alt   ctrl   shift
0x0008      false    false  false   NumLock
0x0020      false    false  false   ScrollLock
0x0002      false    false  false   CapsLock
0x20000     true     false  false   Alt
0x0004      false    true   false   Ctrl
0x0005      false    true   true    Ctrl+Shift
0x000c      false    true   false   Ctrl+NumLock
0x0006      false    true   false   Ctrl+CapsLock
0x20004     true     true   false   Ctrl+Alt
```

The synthetic matrix agrees with the source expressions: the Windows lock bits do not masquerade as Alt, and Shift/Ctrl are read from their expected bits. It is not a claim about Windows-generated event payloads.

## 2. OVERENGINEERED / UNPRACTICAL (OVERENG)

### [OVERENG] Duplicate All Script exit transition in `apply_ngui_wrapper` — SOURCE-OBSERVED

[ `misora.py:1469–1474`](https://github.com/ImaterialC/Misora-Editor/blob/8ced16c5a67a0bab8b144685a136009941e8a8e9/misora.py#L1469-L1474) contains the same `if self.var_continuous_view.get()` condition and transition twice. The first block sets the variable to false before calling `_on_toggle_continuous_view`; after that call, the immediately repeated condition is false, so the second body is unreachable under the stated transition. Remove the duplicate block. This is redundant control flow, not a demonstrated user-visible defect.

## 3. OPINI / KRITIK / SARAN (OPINION)

1. **Speaker focus restoration is a narrow whitelist plus `focus_force`.** `SpeakerAutocompleteMixin._restore_speaker_entry_focus` exempts only `txt_dialogue`, `txt_quick_edit`, `search_entry`, `replace_entry`, and `txt_box0_summary` from focus restoration: [`ui/mixins/speaker_autocomplete.py:376–415`](https://github.com/ImaterialC/Misora-Editor/blob/8ced16c5a67a0bab8b144685a136009941e8a8e9/ui/mixins/speaker_autocomplete.py#L376-L415). It does not name `txt_continuous`, virtualized card editors, MTL scratchpads, or the AI Prompt editor. Because it later uses `entry_speaker.focus_force()`, a focus change to one of those surfaces before the idle callback is a potential focus-steal path. Not promoted to BUG: the source alone does not establish a user-interleaving or live Windows reproduction. Prefer an ownership-based “focus still belongs to the dismissed popup/entry” predicate, or recheck the active workspace/editor immediately before forcing focus.

2. **DarkMenuBar grab and dismissal deserve transition-focused tests, not another layer of defensive code.** The implementation captures focus/grab, creates a transient grabbed Toplevel, and has distinct outside-click, focus-out, Escape, submenu and restore paths: [`ui/dark_menubar.py:109–167`](https://github.com/ImaterialC/Misora-Editor/blob/8ced16c5a67a0bab8b144685a136009941e8a8e9/ui/dark_menubar.py#L109-L167), [`ui/dark_menubar.py:231–259`](https://github.com/ImaterialC/Misora-Editor/blob/8ced16c5a67a0bab8b144685a136009941e8a8e9/ui/dark_menubar.py#L231-L259), [`ui/dark_menubar.py:294–349`](https://github.com/ImaterialC/Misora-Editor/blob/8ced16c5a67a0bab8b144685a136009941e8a8e9/ui/dark_menubar.py#L294-L349). I found no source-proven grab leak or focus loss. The valuable validation sequence is: open header → drill into submenu → click outside → reopen by Alt mnemonic → change theme with menu open → dismiss while another Toplevel owns a grab → verify original grab/focus state. Keep any such result explicitly Windows/Tk-runtime-scoped.

3. **Readonly-viewer coverage has one registration asymmetry.** `_is_readonly_viewer_widget` lists `txt_mtl_all_list`: [`misora.py:1941–1959`](https://github.com/ImaterialC/Misora-Editor/blob/8ced16c5a67a0bab8b144685a136009941e8a8e9/misora.py#L1941-L1959), but `_bind_shortcuts` does not include that widget in its `MisoraShortcuts` installation tuple: [`misora.py:2267–2297`](https://github.com/ImaterialC/Misora-Editor/blob/8ced16c5a67a0bab8b144685a136009941e8a8e9/misora.py#L2267-L2297). The MTL list is explicitly disabled and its click handler returns `"break"`: [`ui/mixins/mtl_drawer.py:383–405`](https://github.com/ImaterialC/Misora-Editor/blob/8ced16c5a67a0bab8b144685a136009941e8a9/ui/mixins/mtl_drawer.py#L383-L405), so this is not enough to establish a reachable shortcut leak. Either document that the widget cannot own keyboard focus by design, or register it consistently and test its read-only shortcut behavior.

**Tally:** BUG P0 **0** / P1 **0** / P2 **2** · OVERENG **1** · OPINION **3**.

**Verification limits:** No UnityPy installation/import, Unity bundle access, Windows GUI, display server, or Tk mainloop was used. No live event, native focus, native grab, or visual preview outcome is asserted. Findings above are source observations and explicitly scoped synthetic probes only.
