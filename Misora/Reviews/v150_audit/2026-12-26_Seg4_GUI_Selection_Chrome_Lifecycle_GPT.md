# Misora Editor v1.5.0 — Segment 4 Adversarial GUI Audit

**Segment:** GUI Host Wiring, All Script Excel-Like Selection, Dark Native Chrome/Scrollbars, Dialogs, Shortcuts & Lifecycle Safety  
**Audit date:** 2026-12-26  
**Audited project:** `ImaterialC/Misora-Editor`  
**Audited tag / source commit:** `v1.5.0` / `bc064248a3daf9fddd31206830be6dfd473ef36f`  
**Archive destination:** `ImaterialC/A` → `Misora/Reviews/v150_audit/2026-12-26_Seg4_GUI_Selection_Chrome_Lifecycle_GPT.md`  
**Method:** independent source review + AST/pure-Python checks + live Tk tests under Xvfb; no project source was modified.

> **Evidence legend:** `[SANDBOX-REPRODUCED]` means an executable reproduction was run in this sandbox; `[CODE-VERIFIED]` means the trigger and effect are evident in the pinned source; `[HYPOTHESIS]` means native/platform verification is still required. Severity follows the Audit Charter: P0 data corruption/crash/silent loss, P1 functional/security/contract break, P2 edge-case or UX defect, P3 minor hygiene.

## Executive summary

**Five confirmed P2 findings** were reproduced or directly calculated against the v1.5.0 source:

| ID | Severity / evidence | Finding | Primary impact |
|---|---|---|---|
| S4-01 | **P2** `[SANDBOX-REPRODUCED]` | Shift-click selection endpoint is not the keyboard range cursor | A subsequent Shift+Arrow can shrink or redirect the range instead of extending from the clicked card. |
| S4-02 | **P2** `[SANDBOX-REPRODUCED]` | Structural edits leave All Script anchor/range indices stale | Cut followed by Shift+Arrow selects the wrong boxes after the indices shift. |
| S4-03 | **P2** `[SANDBOX-REPRODUCED]` | Opened Files Enter activation focuses hidden/nonexistent editor widgets | Focus remains on the file list or is sent to a hidden view instead of the active editor. |
| S4-04 | **P2** `[SANDBOX-REPRODUCED]` | Setup Wizard does not restore the Options modal's previous grab | Closing the wizard makes the still-open Options modal non-modal. |
| S4-05 | **P2** `[SANDBOX-REPRODUCED]` | Custom editor text colors can fail WCAG normal-text contrast | All Script card body text (and the shared Quick Edit editor path) can render below 4.5:1. |

No additional confirmed defect was found in DWM HWND ownership checks, tooltip/override-redirect exclusion, the ttk scrollbar migration/theme branch, the reviewed shortcut dispatch paths, or the Win32 workspace drop hit-test. Those conclusions are source-review / available-test conclusions, **not** native Windows sign-off.

## Scope and provenance

Reviewed the requested host and UI paths, with additional focused reads of `ui/mixins/all_script_view.py`, `ui/mixins/shell_integration.py`, `ui/mixins/panels.py`, `ui/mixins/bottom_dock.py`, `ui/dialogs/inject_dialog.py`, `ui/dialogs/options_modal.py`, `core/lipsync_others.py`, and the targeted tests.

The GitHub source files were fetched at the supplied v1.5.0 commit. Their local Git blob hashes matched the fetched source for the principal implementation files:

- `misora.py` — `083e714e7d2ada2d0dddf4b0ebbb49f50a7d96fb`
- `ui/mixins/all_script_view.py` — `62a857dc3309126f06396acab8fe3da031556744`
- `ui/dialogs/setup_wizard.py` — `361238c09c86ccd14cc22a07d672d27828eb0eab`
- `ui/theme_utils.py` — `bbd2ac6a0992c33d53b99ce56ff1c5fc77d99f13`
- `ui/mixins/panels.py` — `255d041f0ed207e537471a17f65f5db8d8440e8c`
- `core/win_chrome.py` — `7bba34c4cf5dba341e66b87f479e37d47d941ef2`

The Audit Charter was read at `ImaterialC/A@4cf756c8331bf04444cf40a5f0208d337574a5f0`. The project state records Windows 125% DPI and Explorer drag-and-drop as outstanding manual sign-off; this audit does not upgrade those gates.

### Findings

### S4-01 — Shift-click selection endpoint diverges from the keyboard range cursor

**Severity:** P2  
**Evidence:** `[SANDBOX-REPRODUCED]`  
**Affected:** `ui/mixins/all_script_view.py:_on_as_card_sel_click`; `misora.py:_as_apply_shift_range`, `_on_as_shift_arrow`.

**Trigger / reproduction**

1. Open an ADV story with at least four dialogue boxes in All Script mode.
2. Put the active pointer and focus on Box 1 (zero-based index `0`), with no prior shift range.
3. Shift-click the selection checkbox on Box 3 (index `2`).
4. Without moving focus to another editor, press Shift+Down.

Observed in a live Tk run under Xvfb:

```text
before:             pointer=0, selection=[], focus=Box-1 body
after Shift-click:  pointer=0, selection=[0, 1, 2], focus still Box-1 body
 after Shift-Down:  pointer=1, selection=[0, 1]
```

The second operation shrinks the selection to `{0,1}`. Excel-like continuation from the Shift-click endpoint should advance to Box 4 and select `{0,1,2,3}`.

**Root cause**

`_on_as_card_sel_click()` handles Shift-click by calling `_as_apply_shift_range(box_idx, move_pointer=False)` (`ui/mixins/all_script_view.py`, lines 1568–1574). This correctly keeps navigation on the previously active card, but it stores no independent keyboard range endpoint. `_on_as_shift_arrow()` then calculates its next target from `current_box_idx` (or Box 0) rather than the endpoint of the range last created by Shift-click (`misora.py`, lines 6984–6994). The two states disagree whenever the clicked checkbox is not on the active card.

**Impact**

A natural gesture sequence—extend a selection with Shift-click, then continue with Shift+Arrow—can reverse direction, shrink the range, or otherwise select a different set than the user intended. This is especially easy to miss because the selection immediately after Shift-click is correct.

**Fix direction**

Keep a separate logical selection endpoint/cursor (for example, `_as_shift_cursor`) distinct from `current_box_idx`. Update it on Shift-click and Shift+Arrow; calculate subsequent arrow targets from that cursor while preserving the existing `move_pointer=False` behavior. Reset it whenever the range is cleared or structurally remapped. Add a live-Tk regression that performs Shift-click on a non-active checkbox and then Shift+Down/Up without moving focus.

### S4-02 — Box cut / insert / structural undo leaves the range anchor indexed against the old document

**Severity:** P2  
**Evidence:** `[SANDBOX-REPRODUCED]` (cut sequence); adjacent insert/undo paths `[CODE-VERIFIED]`  
**Affected:** `misora.py:on_box_cut`, `on_box_paste(mode="insert")`, `BoxStructuralDelta` history application.

**Trigger / reproduction**

1. Load an ADV story with 35 boxes in All Script mode.
2. Set `current_box_idx = 0`, `_as_selection_anchor = 2`, `_as_shift_range = {2,3,4}`, and `_selected_boxes = {2,3,4}`.
3. Cut the selected boxes, then press Shift+Down.

Observed in a live Tk run under Xvfb:

```text
before cut:   pointer=0, selection=[2, 3, 4], anchor=2, range=[2, 3, 4]
after cut:    pointer=0, selection=[], anchor=2, range=[2, 3, 4], box_count=32
after Shift-Down: pointer=1, selection=[1, 2], anchor=2
```

After deletion, index `2` identifies a different surviving box. The next range is therefore based on a stale positional anchor, not the original logical item or the active pointer.

**Root cause**

`on_box_cut()` deletes boxes and clears `_selected_boxes` (`misora.py`, lines 7822–7857, especially 7851), but does not call `_reset_as_selection_anchor()` or remap the anchor/range by stable box identity. The insert branch of `on_box_paste()` similarly mutates `current_doc.boxes` and updates the pointer without clearing/remapping the range state (lines 8137–8190). The `BoxStructuralDelta` branch of undo/redo mutates box indices and resynchronizes UIDs but does not reset/remap the All Script anchor/range (lines 13501–13570).

This is inconsistent with nearby precedent: artificial-box deletion explicitly calls `_reset_as_selection_anchor()` at `misora.py:7678–7686`, and `DocumentRecordsDelta` history application also resets it at `13425–13432`.

**Impact**

After a structural edit, Shift+Arrow can select unrelated boxes. This is a state-sync defect, not just a visual highlight issue: subsequent box-level operations act on the incorrect selection set.

**Fix direction**

Make every successful box-list structural mutation update pointer, selection, anchor, and shift-range as one transaction. Either remap all three by stable box UID or clear the anchor/range and establish a fresh anchor from the resulting active pointer. Apply this consistently to cut, insert, and `BoxStructuralDelta` undo/redo. Preserve the existing UID-based selection/document sync behavior; do not clear range state for non-structural text edits. Add tests for cut, insert, undo, and redo followed by Shift+Arrow.

**Document-kind qualification:** The live reproduction uses `StoryDocument` / ADV. `LipSyncOthersDocument` exposes a `boxes` list and `has_metadata() == False`, so it shares the generic selection-order helper, but it declares `supports_structural_edits = False`; therefore the cut/insert reproduction is not claimed for LipSyncOthers. The uploaded real `.unity3d` LipSyncOthers sample could not be opened in this environment because the optional `UnityPy` package is absent (see Platform limits).

### S4-03 — Opened Files Enter activation does not resolve the visible All Script editor (and Box 0 uses a nonexistent attribute)

**Severity:** P2  
**Evidence:** `[SANDBOX-REPRODUCED]`  
**Affected:** `misora.py:_on_opened_files_activate`; `ui/mixins/all_script_view.py:_render_continuous_view`; `ui/mixins/panels.py` Box 0 widgets.

**Trigger / reproduction**

1. Load a bundle-backed story and switch to virtualized All Script mode.
2. Focus the Opened Files list and press Enter on the active document.

Observed in a live Tk run:

```text
before: focused widget = Opened Files Text
after:  focused widget = Opened Files Text
visible card editor = ..._allscriptpoolcard...txt_body
legacy txt_continuous winfo_ismapped() = 0
```

The method calls `focus_set()` on `txt_continuous`, which is hidden in the virtualized bundle path, so focus never leaves the Opened Files list.

A second branch is defective when Box 0 is active: `_on_opened_files_activate()` asks for `ent_box0_title` (`misora.py:13855–13856`), but the actual page-mode widget is `entry_box0_title`, and the active Box 0 text editor is `txt_box0_summary` (`ui/mixins/panels.py:1578–1592, 1656–1672`). In All Script mode the visible Box 0 editor is the virtual card's `_as_box0_card.txt_summary`. Since `ent_box0_title` is not created, the method falls back to `txt_dialogue`, which is not the visible Box 0 editor either.

**Root cause**

`_on_opened_files_activate()` chooses targets by coarse view flags and hard-coded widget names (`misora.py`, lines 13849–13867). It does not use the host's view-aware active-text resolution or verify `winfo_ismapped()` before attempting focus. The continuous-view branch still points at the pre-virtualization widget.

**Impact**

Keyboard navigation in Opened Files can strand focus in the list. A user presses Enter expecting to continue editing but subsequent keystrokes remain directed at the file list or disappear into a hidden widget. Box 0 makes this worse by choosing a nonexistent name and then the wrong fallback.

**Fix direction**

Resolve the current visible editing target centrally: subtitle workspace text for Movie Subtitle; the active virtualized card body (or Box 0 summary) for All Script; `txt_box0_summary` for Dialogue Box 0; and `txt_dialogue` for ordinary Dialogue. Require existence and mapped state before focusing; if no editable target is available, focus the visible editor container/canvas deliberately. Prefer reusing the existing view-aware `_get_active_text_widget()` / card-target helpers over duplicating another partial resolver. Add Track 4 live-Tk tests for bundle All Script Box N, All Script Box 0, Dialogue Box 0, and Movie Subtitle.

### S4-04 — Setup Wizard releases its own grab without restoring the Options modal's grab

**Severity:** P2  
**Evidence:** `[SANDBOX-REPRODUCED]`  
**Affected:** `ui/dialogs/setup_wizard.py:FirstRunSetupWizard.__init__`, `_close`; `ui/dialogs/options_modal.py:_on_run_setup_wizard`.

**Trigger / reproduction**

1. Open Options → Paths & Folders. The Options window acquires a grab.
2. Click “Run Setup Wizard…”. The wizard opens and acquires a new grab.
3. Close/Skip the wizard while leaving Options open.

Observed in a live Tk run under Xvfb:

```text
before wizard:   grab_current = Options Toplevel
wizard open:     grab_current = FirstRunSetupWizard
wizard closed:   grab_current = None; Options Toplevel still exists
```

The Options modal remains open, but no longer owns the modal grab; clicks/keyboard input can reach the underlying main window.

**Root cause**

`OptionsSettingsModal` obtains a grab at `ui/dialogs/options_modal.py:327–329`. Its Run Setup Wizard action calls `on_open_setup_wizard(first_run=False, from_options=True)` (`1458–1464`). The wizard unconditionally calls `self.grab_set()` (`ui/dialogs/setup_wizard.py:160–165`), but `_close()` only calls `safe_grab_release(self)` before destroying itself (`619–639`). It never saves/restores the pre-existing grab.

The repository already has a suitable pattern in `ui/dialogs/inject_dialog.py`: it captures the parent’s previous grab and restores it during teardown (`_safe_previous_grab`, `_restore_grab`, lines 79–94 and 119; restore at 586–588).

**Impact**

The app can be interacted with behind a still-open Options window. That violates modal focus expectations and can produce confusing edits while the user believes Options retains control.

**Fix direction**

Capture `grab_current()` before the wizard takes its grab; on every exit path, release the wizard and restore the previous grab if the widget still exists. Use the same defensive checks as InjectDialog. Add a regression that opens Options → wizard → close and asserts the Options window is again `grab_current()`, plus a negative case where the previous modal was destroyed before restoration.

### S4-05 — The custom All Script editor foreground does not guarantee WCAG 2.1 AA contrast

**Severity:** P2  
**Evidence:** `[SANDBOX-REPRODUCED]` (pure-Python WCAG calculation) / `[CODE-VERIFIED]` (user-controlled color path)  
**Affected:** `ui/theme_utils.py:best_contrast_fg`; `ui/mixins/all_script_view.py:_populate_as_card_body` and `_render_continuous_view`; shared Quick Edit foreground setup in `ui/mixins/bottom_dock.py`.

**Trigger / calculation**

Options → Appearance exposes independent custom color controls for `bg_editor` and `fg_text` (`ui/dialogs/options_modal.py`, `APPEARANCE_COLORS` and the custom swatch/hex controls around lines 609–635). Set both to the same gray, or choose a medium gray background with a light foreground. The All Script body calls `best_contrast_fg(t["bg_editor"], t["fg_text"], "#ffffff")` (`ui/mixins/all_script_view.py:1239`), which compares only the user-selected foreground and white.

The pure-Python contrast calculations returned:

| `bg_editor` | `fg_text` | Selected foreground | Contrast | Normal-text AA (4.5:1) |
|---|---|---|---:|---|
| `#888888` | `#888888` | `#ffffff` | **3.5449:1** | Fail |
| `#777777` | `#777777` | `#ffffff` | **4.4781:1** | Fail |
| `#9a9a9a` | `#9a9a9a` | `#ffffff` | **2.8139:1** | Fail |

For `#888888`, the existing dark fallback `#14141a` yields 5.1751:1. The project already provides `_ensure_wcag_fg()` (`ui/theme_utils.py:128–139`), but these All Script and Quick Edit body call sites use `best_contrast_fg()` with the custom foreground as the dark candidate and white as the only alternative. `best_contrast_fg()` maximizes between two colors but does not enforce a minimum contrast threshold (`115–125`).

**Root cause**

The custom theme controls permit arbitrary valid foreground/background values, while the card body and Quick Edit rendering paths choose the higher of two candidates without checking the WCAG AA threshold. The built-in-preset 4-state palette tests do not cover adversarial user-defined editor colors.

**Impact**

Normal-size dialogue text in All Script cards (and Quick Edit) becomes difficult to read for valid custom themes. The palette can be internally consistent while the foreground still fails contrast.

**Fix direction**

Use `_ensure_wcag_fg(preferred_fg, bg_editor, "#14141a", "#ffffff", min_ratio=4.5)` for normal-size editor text, and apply equivalent threshold logic to any dependent selection foreground. Alternatively validate the custom theme at input/apply time, with an accessible warning and safe fallback. Add parameterized tests for gray, saturated, and near-black backgrounds; assert at least 4.5:1 for normal-size text rather than merely asserting the selected color is one of two candidates.

## Areas checked with no additional confirmed finding

### All Script selection, pool recycling, Box 0, and palette state

- The selectable order helper intentionally includes Box 0 as index `-1` only when the document has metadata (`ui/mixins/all_script_view.py:27–37`). The live Track 5 Shift+Arrow walk traversed from Box 1 through Box 0 and back without an observed `-1` off-by-one failure.
- Pool focus is maintained during repeated Shift+Arrow card recycling in `tests/test_v15_track5_live_tk.py::test_shift_walk_recycling_and_escape`; the live suite passed. This does not cure S4-01 because the test starts with a pointer-aligned keyboard range and does not continue from a Shift-click checkbox endpoint.
- Shift-click did not leak into Tk text selection in the tested path: the Track 5 live test asserts `tag_ranges("sel")` is empty after Shift-click on body/checkbox.
- The four card visual states were exercised for the built-in light and dark presets. No state collision was found in that test. The custom text contrast issue in S4-05 is separate from the four-state surface palette.
- **LipSyncOthers qualification:** its document contract exposes `.boxes`, `has_metadata() == False`, and `supports_structural_edits = False` (`core/lipsync_others.py:315–338, 436–440`). The selection-order helper is duck-typed over `.boxes` / `has_metadata()`, so the same generic range state is relevant; however the uploaded bundle could not be opened in the host due to missing `UnityPy`. No claim is made that the ADV-only cut/insert repro in S4-02 also reproduces for LipSyncOthers. Structural box operations are explicitly rejected for LipSyncOthers.

### DWM dark chrome, popups, and scrollbars

- `core/win_chrome.py` checks `IsWindow`, verifies the HWND PID belongs to the current process, resolves a root HWND using `GetAncestor(GA_ROOT)`, and refuses foreign/invalid handles before calling `DwmSetWindowAttribute` (`76–143`). The Tk adapter rejects missing windows and `wm_overrideredirect()` windows and deduplicates `(HWND, enabled)` state (`146–185`). No unsafe HWND path was found in this read-through.
- Tooltip/popup exclusion is explicit in the `wm_overrideredirect()` guard. Actual DWM calls cannot be validated on this Linux host.
- A full source scan found **40 `ttk.Scrollbar(...)` call sites and zero `tk.Scrollbar(...)` / `tkinter.Scrollbar(...)` call sites** across 235 Python files. The shared `clam` styles configure `TScrollbar`, `Vertical.TScrollbar`, and `Horizontal.TScrollbar` for dark and light palettes (`misora.py:3467–3508`). The Track 5 live suite checked style switching and scrollbar presence. No missed classic scrollbar was found.

### Shortcut routing and document modes

- `MisoraShortcuts` is installed on the main Dialogue widgets, Box 0 editors, Quick Edit (`ui/mixins/bottom_dock.py:150`), All Script pool card Text widgets (`ui/mixins/all_script_view.py:389, 570–571`), and Movie Subtitle workspace widgets (`ui/subtitle_editor.py:146–148`).
- The central dispatcher maps Ctrl+S to Save Project, Ctrl+Shift+S to Inject, Ctrl+Alt+S to in-place Save, and Ctrl+Alt+Backspace to artificial-box deletion (`misora.py:4571–4601, 4617–4675`). Plain Ctrl+A/C/X retain native Text-class handling; Ctrl+V sniffs CSIF and invokes its chooser only for CSIF content (`4603–4615`). The text class handlers clamp the EOF sentinel, allow copy from read-only Text, and block cutting disabled Text (`4871–4927`).
- Subtitle mode explicitly maps Ctrl+Alt+S to `on_save()` and returns from the story-specific dispatcher for other Alt combinations (`4571–4578`). The root Ctrl+Alt+Backspace binding can still reach `on_delete_artificial_box()`, but that handler has an explicit subtitle-session guard (`misora.py:7499–7507`), so it does not delete an ADV box while a Movie Subtitle session is active. LipSyncOthers structural operations are also blocked by `_reject_unsupported_structural_op()` (`5328–5338`).
- The focused ribbon shortcut tests passed. No confirmed misroute was reproduced for Dialogue, All Script, Quick Edit, Box 0, or Movie Subtitle in the available tests/source paths.

### Workspace drop hit-testing and Opened Files keyboard navigation

- The Win32 drop hook subclasses the same top-level HWND used for drag acceptance, obtains the drop point with `DragQueryPoint()`, translates it with `ClientToScreen(hwnd, ...)`, calls `DragFinish()` in a `finally`, and schedules Tk work with `after(50, ...)` after the native callback (`ui/mixins/shell_integration.py:94–160`). This coordinate pairing is internally consistent on source inspection. Live Explorer/Win32 behavior is not verified here.
- `_is_point_in_editor_workspace()` uses Tk root coordinates and mapped geometry to constrain the accepted workspace region; no definite coordinate-origin mismatch was found in the inspected path. Native scaling remains untested.
- Track 4 live tests cover Opened Files keyboard focus/scroll and drop workflow behavior; the additional S4-03 case is specifically the virtualized bundle All Script / Box 0 path that the ordinary text-view test does not assert.

### Dialog timers, weak references, and teardown

The focused dialog grab-safety and teardown lifecycle suites passed under Xvfb (10 and 9 tests respectively). No additional timer/weakref teardown leak was reproduced in those suites. The nested Options → Setup Wizard grab restoration defect in S4-04 is a separate modal-to-modal transition not covered by those green suites.

## Sandbox experiment log

**Environment:** Linux container, Python 3.13.5, pytest 9.0.2, Tk under `xvfb-run`; inherited `DISPLAY=:0` is not reachable in the container. Test runs below explicitly unset it and launch a fresh Xvfb display. All probes were read-only against the extracted source and used temporary test data/config outside the repository; no source file was edited.

| Experiment | Exact command / action | Result |
|---|---|---|
| Mixin / AST / architecture contracts | `pytest -q tests/test_mod_10_ui_mixins_all_script_view_extract.py tests/test_mod_06_ui_mixins_chrome_extract.py tests/test_mod_07_ui_mixins_panels_extract.py tests/test_mod_11_ui_mixins_shell_integration_extract.py tests/test_pa01_layout_contract.py tests/test_pa01_layout_helpers.py` | **43 passed, 138 subtests passed** (7.06s). Includes the relevant mixin extraction and callable/variable contract checks. |
| Track 5 live Tk | `env -u DISPLAY xvfb-run -a pytest -q tests/test_v15_track5_live_tk.py` | **5 passed, 2 subtests passed** (23.24s). Exercises range walk, pool recycling, selection visual states, scrollbar style switching, DWM dispatch seam, and title updates. |
| Track 4 live Tk | `env -u DISPLAY xvfb-run -a pytest -q tests/test_v15_track4_live_tk.py` | **6 passed, 5 subtests passed** (8.40s). |
| Shortcut routing | `env -u DISPLAY xvfb-run -a pytest -q tests/test_p3_s13_ribbon_shortcuts.py` | **4 passed** (5.77s). |
| Dialog grab safety | `env -u DISPLAY xvfb-run -a pytest -q tests/test_s8a_dialog_grab_safety.py` | **10 passed** (12.08s). |
| Teardown lifecycle | `env -u DISPLAY xvfb-run -a pytest -q tests/test_stab_w0_02_teardown_lifecycle.py` | **9 passed** (17.54s). |
| Shift-click → Shift+Arrow probe | `PYTHONPATH=tests:$PWD env -u DISPLAY xvfb-run -a python /tmp/seg4_shift_probe.py` | **Reproduced S4-01:** pointer stayed at 0 after checkbox Shift-click selected `[0,1,2]`; Shift+Down changed it to `[0,1]`. |
| Cut → Shift+Arrow probe | `PYTHONPATH=tests:$PWD env -u DISPLAY xvfb-run -a python /tmp/seg4_cut_anchor_probe.py` | **Reproduced S4-02:** cut cleared selection but left anchor 2/range `[2,3,4]`; Shift+Down selected `[1,2]` from stale anchor. |
| Opened Files focus probe | `PYTHONPATH=tests:$PWD env -u DISPLAY xvfb-run -a python /tmp/seg4_opened_probe.py` | **Reproduced S4-03:** Enter left focus on Opened Files while visible virtual card body was mapped and legacy `txt_continuous` was unmapped. Box 0 attribute mismatch separately verified against widget construction. |
| Setup Wizard nested grab probe | `PYTHONPATH=tests:$PWD env -u DISPLAY xvfb-run -a python /tmp/seg4_grab_probe.py` | **Reproduced S4-04:** Options owned grab → wizard owned grab → wizard closed and `grab_current() == None` while Options still existed. |
| WCAG contrast helper calculation | `python - <<'PY'` importing `best_contrast_fg` and `wcag_contrast_ratio` from `ui.theme_utils`, for `#888888`, `#777777`, `#9a9a9a` backgrounds and same preferred foreground | **Reproduced S4-05:** selected white foreground ratios were 3.5449:1, 4.4781:1, and 2.8139:1. |
| Classic scrollbar source scan | Python `Path.rglob('*.py')` scan over repository Python files | **40 ttk call sites; 0 classic tk/tkinter Scrollbar call sites** across 235 Python files. |

An initial test invocation inherited the unusable `DISPLAY=:0`: 50 tests passed, 1 skipped, and GUI setup cases reported Tk display connection errors. Those display setup errors are **not** counted as product failures. The successful GUI runs listed above were repeated under Xvfb. Two broader combined Xvfb attempts were stopped by the command timeout before completion; they are not represented as passing full-suite runs.

## Platform limitations and remaining verification

1. **Native Windows DWM and HWND lifecycle:** not runnable on this Linux host. Source guards and the live Tk dispatch seam were reviewed, but real `DwmSetWindowAttribute` return codes, HWND replacement during teardown, and title-bar composition need Windows validation.
2. **Windows 125% / 150% DPI and multi-monitor geometry:** not tested. The project state marks native 125% DPI QA pending. Recheck Options, Setup Wizard, Inject, tooltips, and popups at 100/125/150% and with negative monitor origins. No fixed-size clipping is promoted to a finding without that run.
3. **Explorer drag-and-drop:** `DragQueryPoint`/`ClientToScreen` pairing is source-consistent, but the real Shell path and Windows scaling behavior require manual testing on Windows.
4. **LipSyncOthers real-bundle GUI:** the sandbox lacks `UnityPy` (`ModuleNotFoundError: No module named 'UnityPy'`), so `lipsyncothers_lipsync_gacha_1810.unity3d` could not be loaded through the host. The generic selection helper was source-checked against the LSO model contract, but no live LSO selection reproduction is claimed. Install the project’s declared runtime dependency in the supported Windows environment and repeat the All Script selection path on both gacha and love samples.
5. **Movie Subtitle real bundle:** source-level shortcut and workspace dispatch reviewed; the same UnityPy availability issue prevents full sample-backed native bundle testing in this sandbox.

## Architectural locks and audit boundaries

- No source modifications were made.
- The `DEC-04` icon freeze was not changed or proposed for change.
- Existing `test_mod_*` mixin callable/variable contracts were run and passed in the focused batch; suggested fixes are state-handling changes within the current owners, not mixin extraction or MRO changes.
- No Rule 22/version or project architecture boundary was altered.
- No claim is made that the full test suite, native Windows visual QA, or live game-client gates passed.

## Recommended triage order

1. Fix S4-02 first because stale positional selection after a structural operation can send later multi-box actions to the wrong boxes.
2. Fix S4-01 and add a single end-to-end Shift-click → Shift+Arrow test for the independent cursor/endpoint state.
3. Fix S4-03 so Opened Files navigation always returns to a mapped editor.
4. Fix S4-04 by restoring nested modal grabs.
5. Fix S4-05 by enforcing a 4.5:1 floor for normal-size editable/read-only text under custom themes.

---

*End of Segment 4 audit. Findings are pinned to `ImaterialC/Misora-Editor@bc064248a3daf9fddd31206830be6dfd473ef36f`; this report itself is a documentation-only review artifact.*