# Row 3 Insert Box and toolbar tooltips

Row 3 **Insert** should create a blank continuation after the active dialogue box, even when the clipboard contains text. People pasting boxes should find **Edit → Paste Dialogue Box(es)...** beside the experimental command. The **Replace** tooltip should point to **Ctrl+Alt+V** for the chooser.

**Implementation proposal for Lead approval · 2026-12-25**

[Misora main at e01622d7](https://github.com/ImaterialC/Misora-Editor/tree/e01622d7934abd1b20ba8ad5122ed8f19b878b02) · [Lead draft at 5879378d](https://github.com/ImaterialC/A/blob/5879378d92ef0e1ff5f788419be35b596b960453/Misora/Plans/2026-12-25_Toolbar_InsertBox_PA04_And_Tooltips_Draft_Plan.md) · Proposed branch `fix/toolbar-insert-box-pa04-tooltips`

## Decision and scope

Keep **Select · Cut · Copy · Insert · Replace** between four text actions and two history actions. Keep the icons, spacing, fallback labels (`S`, `✂`, `C`, `+`, `⇄`) and compact breakpoint (760 px). At 768 px the labeled row still has to fit. A sixth button would spend width we have no measurements to justify. A context menu alone would hide Paste-Insert from users looking for the missing action. The trade-off is one extra choice for mouse users who previously pasted directly with Insert.

- **Insert** calls `self.on_insert_continuation_box` directly, like **Edit → Insert Continuation Box (Experimental)...**. Keep `box_insert` and the wide label `Insert`. Neither path reads the clipboard.
- **Paste Dialogue Box(es)...** calls `self.on_box_paste` with its defaults, exactly like **Ctrl+Alt+V**. It offers Insert / Replace / Cancel for usable box content. Preserve empty or invalid input handling, native snapshots and the armed glossary-envelope intercept. Do not read the clipboard to enable a menu item.
- **Replace** keeps `lambda: self.on_box_paste(mode="replace")`. It goes directly to guarded replacement. Preserve the requirement for a matching number of selected, valid, unlocked dialogue targets. Exclude Meta. Keep existing confirmations and feedback.
- **T-09** already has direct Replace and three-state Select. Reconcile its remaining Insert request with PA-04 and document the displaced paste path. Leave the T-19 Meta selection default, T-07 coverage expansion, layout redesign and game-client sign-off separate.

**Approval boundary.** Issue #38 Option 1A / PR #39 authorized menu-only PA-04. Approval here must explicitly extend that surface and accept changing the action behind the existing Insert icon under DEC-04. Preserve the verified icon assignments and selection trio. Keep PA-04 **EXPERIMENTAL**. No publication of this plan authorizes code changes.

**Version decision.** Propose the draft's `1.4.15.38` for a UI follow-up outside stabilization, subject to Lead agreement. DEC-01A separates public and internal versions. DEC-16 requires an increment for a completed stabilization code session. If classified as stabilization, revise the allowlist and coordinate the version change first. PA-02a, PA-03, PA-04, PA-05b and MeCab Ruby headless contracts all assert the literal version. No version change for planning or documentation.

## What the baseline establishes

The clean local checkout at `docs/docs-12-post-pr72-ledger-sync@ef3f434a` and the requested main commit have identical Git trees (`d4f885427dccfadce724f7bb4a0fb47f106f3c8e`). The local draft matches the linked commit. Source and test references below use that tree. Verification comprised direct inspection and an isolated Windows Tk probe. No application suite, patched UI, native DPI matrix or game-client test ran during planning.

[panels.py L1099–1136](https://github.com/ImaterialC/Misora-Editor/blob/e01622d7934abd1b20ba8ad5122ed8f19b878b02/ui/mixins/panels.py#L1099-L1136) forces `mode="insert"`, bypassing the chooser. This explains the Lead's earlier #003 Iroha → #004 narration report with `3—Oops!` on the clipboard. That example was not independently reproduced. The current wiring and tooltip text are sufficient evidence for the change.

### Menu placement and keyboard routes

In `ui/mixins/chrome.py:270–312` the Edit menu has `tearoff=0`. Append Paste **after** capturing `_idx_edit_insert_continuation` and **before** the following separator. Start disabled, set `accelerator="Ctrl+Alt+V"`, then capture `_idx_edit_paste_boxes = self.edit_menu.index("end")`. Build once.

| Entry | Baseline | Planned |
|---|---:|---:|
| Undo / Redo | 0 / 1 | 0 / 1 |
| Insert Continuation Box | 23 | 23 |
| Paste Dialogue Box(es) | absent | 24 |
| Separator / Copy Script / Paste Script | 24 / 25 / 26 | 25 / 26 / 27 |

Only Undo and Redo use fixed Edit positions in the updater (L768/771). No test found depends on the shifted numbers. S04 and S11e inspect menu labels, PA-04 uses the captured index, and Movie saves actual indices. S11e L721–722 rejects contiguous `insert box` and `dual` in lowercased menu text. Keep the complete existing continuation label.

**Leave Ctrl+Shift+N unbound.** In `misora.py:4141–4271,4445–4501`, the editor bindtag handles unshifted Ctrl+N as `on_box_new()`. Shifted branches and root bindings do not assign Ctrl+Shift+N. P3 S13 does not reserve it. An experimental accelerator adds focus and Movie routing work without solving the toolbar problem. Preserve Ctrl+V, Ctrl+Shift+V (cross-box script paste), Ctrl+N and both Ctrl+Alt+V routes. The bindtag can pass Ctrl+Alt through in Movie mode to a root binding. Guard the handlers even when the menu is disabled.

## Implementation sequence

Limit production changes to the following four files. Preserve one Tk root, UI-thread calls, existing mixin order, legacy callable resolution and module boundaries. Add no mixin methods, Tk variables, module-level `import misora`, `super()` calls or new timers.

### 1. Derive both states in `ui/pa01_layout.py`

Use a pure module function returning a continuation reason (eligible or a specific inhibition) and an independent Paste flag. Derive eligibility from the reason once. Read host fields via `vars(app).get(...)` to support partially constructed Tk hosts. Use `getattr(doc, "supports_structural_edits", True)`. Evaluate Movie first, then the document and its capabilities.

| Context | Toolbar Insert and Edit continuation | Edit Paste |
|---|---|---|
| Movie session, even with a stale story | Disabled · Movie | Disabled |
| No document | Disabled · open story | Disabled |
| LipSyncOthers or other nonstructural document | Disabled · unsupported | Enabled with boxes and a valid anchor, Replace remains possible |
| Structural ADV with zero boxes | Disabled · empty | Enabled · insert at beginning |
| Meta active with dialogue boxes | Disabled · Meta | Enabled · insert before #1 |
| Missing, boolean, non-integer, negative or out-of-range active index | Disabled · select dialogue | Disable chooser when a non-Meta box anchor is invalid |
| Active ADV index in range, including 0 | Enabled | Enabled · insert after active box or replace eligible selection |

`is_box0_active` distinguishes Meta from the first real box. Neither the speaker pin, a locked source nor multi-selection supplies a different continuation anchor. Preserve the host's execution-time validation.

Add a lightweight `sync_box_actions(app)` using this result. Independently update the existing button and the two captured menu entries. Skip missing or destroyed widgets and unavailable indices individually. Handle Tk teardown locally. Change state only when needed, preserve transient enabled hover, use `arrow` when disabled and `hand2` when enabled. Update the existing tip via `set_tooltip_text` only on change. Avoid rebuilding cards, reattaching bindings, reading editor text or touching undo during sync.

### 2. Wire `ui/mixins/panels.py` and `ui/mixins/chrome.py`

Construct `btn_box_insert` disabled with the initial open-story tip, existing PA-01 icon and direct handler. Apply the copy and contrast rules below. Keep `btn_box_new` and `btn_box_paste` created, unmapped, with fallback text and tips. Keep `btn_dash` parented to the root and unmapped.

Add the Edit entry above. Replace the duplicate continuation test at `chrome.py:774ff` with the shared sync at the start of `_sync_edit_menu_states`, independent of menu absence and undo-journal failures. Keep the menu postcommand and Undo/Redo logic. Preserve MOD-07's 13 callables and two variables (`var_dialogue_box_sel`, `speaker_var`, both `master=self`), MOD-06's 16 callables and 16 variables, MOD-10's 55 and MOD-12's 26 callables.

### 3. Cover transitions and invocation in `misora.py`

| Path inspected | Required change |
|---|---|
| `ui/mixins/all_script_view.py:1513–1547,1646–1686` · Meta click, real card click, programmatic focus, plus legacy host click at L6063–6074 | All reach `_sync_header_controls_for_card` after active state changes. Sync once at its entrance (L6144), before the no-document and Meta branches. Leave the mixin untouched. |
| All Script lock icon at L1488–1494 → host `_on_toggle_card_lock` L8832–8878 | Sync immediately after setting the index and clearing Meta. Continuous mode may only patch the lock, skipping the header. Selection-only clicks must leave the active source alone. |
| Double-click, view toggle, Dialogue navigation, open/switch, undo/redo, PA-04 and reset | Reuse `_update_views` and existing Edit refreshes (L5171–5173, 5253, 5278, 5347, 5441, 6880, 12419–12420, 12830–12833). No extra reset call or full redraw. |
| Movie entry and exit | Sync after `_subtitle_workspace.show` before the early return at L5194. On exit use the normal refresh after `hide`. Edit postcommand recomputes both entries. Leave `ui/subtitle_editor.py:167–205` unchanged. Neither label matches its static blocked prefixes. A second owner saving and restoring old states could restore stale eligibility. |

Add a `vars(self).get("subtitle_session")` early exit to both `on_box_paste` and `on_insert_continuation_box` before flush, clipboard, modal or mutation. Preserve their return conventions. Guard an invalid non-Meta anchor in the default chooser route too. It formats `current_box_idx + 1` at L7076 and computes the same insertion index at L7296. Keep direct Replace independent of that anchor. Preserve existing valid empty and Meta routes.

**Reuse the entire PA-04 transaction** (`misora.py:6678–6880`, `core/continuation_box.py`, `ui/dialogs/continuation_warning.py`, Technical Spec § Experimental Continuation Box). Keep undo-batch rejection, pending edit flush, revalidation after the modal, safe Cancel / Escape / close and hazard-forced prompts even with session skip. Retain the six active-record checks (91, 92, 122, 14, 80, 125), skipping tombstones.

Keep the anchor `_get_box_record_span(source_box)[1] + 1`, one blank print #6 or tag #35 with speaker, kind and appropriate extra arguments, local touch #10 separation, no 12/9 voice or lip-sync, and DEF-01 space / v2 `\e`. Verify one `DocumentRecordsDelta` restores records, locks, selection and modified UIDs on undo/redo. No new JP keys, changes to XUAT mapping, persistence, engine, modal or legacy `on_box_new()`. Retain DEC-07/08/19/20.

## DEC-03 copy and presentation

### Exact copy changes

Use one existing 350 ms tooltip per control. For Insert prefix every message with `Insert Continuation Box (Experimental) — `, followed by the applicable text.

| State | Message |
|---|---|
| Eligible | Add a blank dialogue box after this one with the same speaker and no audio or lip-sync |
| Movie | Unavailable in Movie Subtitle mode |
| No document | Open a story file first |
| No boxes | This story has no dialogue box to continue |
| Meta | Select a dialogue box after Meta (Dialogue Box #0) |
| Nonstructural | Unavailable for LipSyncOthers bundles |
| Invalid index | Select a dialogue box to continue |

Use `This document does not support insertion` for any other nonstructural type. Apply these remaining replacements in `panels.py`.

| Control | Tooltip |
|---|---|
| `btn_box_replace` | Replace Dialogue Box(es) — Overwrite the selection from the clipboard (Ctrl+Alt+V for Insert or Replace) |
| `btn_box_cut` | Cut Dialogue Box(es) — Cut selected boxes or the current dialogue box (Ctrl+Alt+X) |
| `btn_box_copy` | Copy Dialogue Box(es) — Copy the selection or active box as CSIF (Ctrl+Alt+C) |
| `btn_pin_speaker` | Pin Speaker — Use the pin for navigation and Ctrl+N. Insert keeps the active speaker |
| `cb_cont` | All Script — Switch between Dialogue and All Script views |
| `cb_compiled` | Compiled Preview — Toggle read-only formatting preview in Dialogue view |
| `btn_color` | NGUI Color — Apply the active hex color [RRGGBB] |
| `btn_grad` | NGUI Gradient — Apply the active vertical gradient [top-bottom] |
| `btn_size` | Font Size — Choose a size for the selection or caret |
| `btn_rail_mtl` | MTL Drawer — Toggle machine translation (Ctrl+T) |
| `btn_rail_ai` | AI Prompt Drawer — Toggle the AI prompt panel |
| `btn_rail_glossary` | NGUI Glossary — Toggle the tag reference (F1) |

The pin affects navigation and legacy New. Cut and Copy have fallback paths (`misora.py:6901–6980`). Size opens a menu and also works at a caret (L7648–7688). Ctrl+T correctly routes through `on_open_translator_assistant` to `_toggle_side_drawer("mtl")` (`ui/mixins/mtl_drawer.py:194–196`). Clear Color already reads `Clear NGUI Color — Insert the default color reset tag ([-])`. Keep it, the other ribbon actions, compatibility tools, Save, Sync, selection controls and footer tips as shipped.

### Test locks verified against disk

- `tests/test_pa01_layout_contract.py:130–131,212–224` checks source substrings. Replace the forced Insert lambda assertion and exactly four old tip expectations below. Keep direct Replace. Assert the new commands and tips on the intended controls, so a hidden compatibility button cannot satisfy them.

  - `Cut Selected Dialogue Box(es) (Ctrl+Alt+X)`
  - `Copy Selected Dialogue Box(es) (Ctrl+Alt+C)`
  - `Insert Dialogue Box(es) from Clipboard`
  - `Replace Dialogue Box(es) from Clipboard`

- Preserve `Select All — Select text in the active editor (Ctrl+A)`, `Translation Lock (Ctrl+L) — Protect active dialogue box from batch/paste/replace`, `Advisory dialogue box ruler marker:`, `Revert Dialogue Box — Discard unsaved edits on the active dialogue box` and selection/toast fragments at L207–211.
- `test_v15_s11e_polish_splash_menu_tooltips` L585–588 checks the import dialog's partial label and tooltip for “Some selected” and rejects “One selected”. L724–794 checks attachment, text and delay on covered subsets. No additional proposed tip has an exact text equality there. Preserve PA-01 icon dimensions and format-button styling.
- Keep the `test_pa01_layout_helpers` L406–424 and S11d strings verbatim, including `Select All Dialogue Boxes — 0 selected`, `Some selected — 1/3 dialogue boxes selected (click to select all dialogue boxes)` and `Deselect All Dialogue Boxes — All 3/3 dialogue boxes selected` with live counts. T-02 separately pins `Previous Dialogue Box (Alt+Left / Alt+Up)` and `Next Dialogue Box (Alt+Right / Alt+Down)`. Retain S04 fallback/placement, P3 S15 counts and T-08a clamping.

### Disabled appearance and interaction

A transparent isolated Tk window used the current classic button options, 16 px PA-01 icon and real `create_tooltip` with `py -3.12 -B -` on Windows build 26100, Python 3.12.10, Tk 8.6.15 at 96 DPI. Disabled `invoke()` and synthetic enter / press / release produced **zero callbacks**. All four tooltip labels were mapped with matching text after 390 ms (350 ms setting). All four enabled controls invoked successfully.

`SystemDisabledText` resolved to `#6d6d6d`. The measured color ratios are weak. Set Insert's `disabledforeground` at construction and during `ribbon_box_btn` theme refresh (`misora.py:2154–2161`) using `_wcag_muted_fg(theme["fg_muted"], box_pal["btn_bg"], box_pal["btn_fg"])` from `ui/theme_utils.py`. Target at least 4.5:1 for readable disabled text.

| Preset | Box background | Default ratio | Calculated replacement | Ratio |
|---|---|---:|---|---:|
| Misora Purple & White | `#e4d7f7` | 3.79 | `#675683` | 4.75 |
| Clean Daylight | `#e4d7f7` | 3.79 | `#565f72` | 4.69 |
| Misora Classic (Dark) | `#35294c` | 2.58 | `#9898a8` | 4.70 |
| Midnight Violet | `#35294c` | 2.58 | `#a093c3` | 4.74 |

These are color calculations. Inspect native disabled icon dimming and text visually, especially in compact mode. `ui/widgets.py:74–219` updates visible labels in place and has no automatic wrapping. Use a deliberate line break at the action boundary if a long tip exceeds the work area. Verify clamping again on an open tip changing state. Preserve `on_destroy` cleanup.

## Delivery and acceptance

### Coding handoff after approval

Start `fix/toolbar-insert-box-pa04-tooltips` from `e01622d7934abd1b20ba8ad5122ed8f19b878b02` in a clean workspace. Check for drift and keep unrelated work intact. Change only the four production files above. Run at most one BOM-safe in-memory syntax pass using `py -3.12 -B -W error::SyntaxWarning` and `compile()` on the four UTF-8-sig sources. Skip tests, lint, formatting, index and source docs in this phase. Publish one concise `[HANDOFF: READY FOR TESTING & CHORES]` report in `ImaterialC/A/Misora/Reports/` with changes, test focus, pending chores and any blockers. Stop there.

### Chores and verification after handoff

Extend only these existing suites. Do not add a 44th CI registration.

| File under `tests/` | Required regression evidence |
|---|---|
| `test_pa01_layout_contract.py` | Scope command and copy checks to each widget and menu entry. Verify ordering, accelerator, correct default versus forced mode and preserved legacy stubs. |
| `test_pa01_layout_helpers.py` | Exercise every state row and reason, including missing fields, invalid indices and contradictory Movie/story state. Cover a dead button with live menu and vice versa, idempotent sync, tip reuse and palette ratios. |
| `test_pa04_live_tk.py` | Drive real toolbar and menu invocations and synthetic keyboard events. Verify single dispatch, guard behavior and immediate transitions **without** forcing a refresh or posting Edit first. Check menu posting separately. |

1. **Routing and recovery.** Seed plain text distinct from the active line, pin a different speaker and watch clipboard reads. Test cancellation and acceptance, pending edits, source drift, session skip with and without hazards, one-step undo/redo, lock and selection preservation. Compare menu and toolbar outcomes. Exercise Meta ↔ #1 in both views, card lock, focus, double-click, document switch, reset, Movie entry/exit and LipSyncOthers. Disabled clicks and `invoke()` must do nothing. Hover must still explain the reason.
2. **Clipboard and shortcuts.** Test the new Edit item and Ctrl+Alt+V on valid native and plain input, chooser Cancel, empty ADV, Meta, after #N, valid and invalid replacement, empty clipboard and armed glossary. Confirm direct Replace skips the chooser. In Movie, verify keyboard, direct and UI calls perform no story paste or continuation. Assert Ctrl+N legacy behavior and Ctrl+Shift+N pass-through.
3. **Windows suites.** Use `py -3.12 -B -W error::SyntaxWarning -m unittest -v` with the following `tests.` modules in an isolated checkout. Record environment, actual commands, pass/skip/failure/error counts and skipped reasons. A skipped display test leaves its behavior unverified.

   - `test_pa04_live_tk`, `test_stab_w2_03_t08b1_narrow_reachability`, `test_v15_s04_layout_drawer_controls`, `test_v15_s11e_polish_splash_menu_tooltips`, `test_p3_s13_ribbon_shortcuts`, `test_p3_s15_selection_drawer_open`, `test_t08a_tooltip_clamping`.
   - `test_s2_dirty_contract`, `test_phase1_manual_verification`, `test_v15_s09_core_fixes_54d`, `test_stab_w1_09_jpkey_provenance_xuat_clear`, `test_s8b4_ui_polishing`, `test_t02_next_tooltip`, `test_v15_s11d_import_ux_productivity`.

4. **Disposable smoke.** Use a copy of `D:\A\Misora\sample\7023000.unity3d`. Preserve the original, user settings and clipboard. On a spoken box with a fresh session verify warning, blank same-speaker insertion, no copied voice or clipboard text, then undo. Repeat both paste routes and direct Replace. Inspect Light and Dark at 100% and real 125% Windows scaling, 946×720 and 768×720 labeled, 620×560 compact. Verify Redo fits inside `actions_bar`, no overlap, icon-only mode and fallback labels, disabled affordance, live theme changes, edge placement and tooltip teardown. Record actual dimensions and DPI.
5. **Documentation.** Update `docs/specs/TECHNICAL_SPEC.md` § PA-04 and `docs/project/FEATURES.md` T-09 after implementation. Record the approved scope and any remaining proposal explicitly. Add a distinct completion record to `docs/project/MILESTONES.md` once verified. Preserve the historical PA-04 row, Issue #38 authorization markers and open `MANUAL_QA.md` gate. Client verification still needs narration, spoken, voiced multi-segment, pre-choice/staging and final-before-end scenarios with Lead sign-off.
6. **N-4 and CI.** After committing indexed source, run `py -3.12 -B tools/generate_symbol_index.py` and repeat with `--check`. Require `CHECK PASS` and commit only generated `docs/architecture/MISORA_SYMBOL_INDEX.md` separately. Baseline header `4f647fe5` differs from the generator's latest indexed source `95d81e07`. Record baseline drift separately. Never hand-edit the index.
7. **Release evidence.** Mirror `.github/workflows/ci-headless.yml` A–E with Python 3.12 including BOM-safe compile, hygiene, Rule 22 (`import core` loads neither UnityPy nor Tk), parity, all 43 registered suites and zero bytecode. Require zero failures/errors, explain skips and preserve read-only CI permissions. Verify no icon changes both locally and via `git diff --name-only e01622d7...HEAD -- assets/icons`. On authorized PR delivery check the exact head, both OS jobs and all other required checks. Inspect Step C itself because PRs tolerate N-4 failures. A fixed “3/3” count cannot establish parity.

**Rollback.** If routing, safety or reachability fails, withhold delivery. For a landed change, revert the scoped implementation, associated assertions and current status updates together, restore menu-only PA-04 and clipboard Insert, and regenerate/check the index against the revert. Keep historical records, user files and the client QA gate intact.
