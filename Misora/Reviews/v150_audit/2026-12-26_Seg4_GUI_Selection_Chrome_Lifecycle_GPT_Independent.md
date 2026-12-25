# Misora Editor v1.5.0 — Segment 4 Independent Adversarial GUI Audit

**Segment:** GUI Host Wiring, All Script Excel-Like Selection, Dark Native Chrome/Scrollbars, Dialogs, Shortcuts & Lifecycle Safety  
**Audit date:** 2026-12-26  
**Audited repository:** `ImaterialC/Misora-Editor`  
**Audited baseline:** tag `v1.5.0`, commit `bc064248a3daf9fddd31206830be6dfd473ef36f`  
**Report:** `ImaterialC/A` → `Misora/Reviews/v150_audit/2026-12-26_Seg4_GUI_Selection_Chrome_Lifecycle_GPT_Independent.md`  
**Method:** pinned-source review, Python AST checks, pure-Python helper tests, live Tk tests under Xvfb, and focused interactive reproductions. No project source or tests were modified.

> **Evidence legend:** `[SANDBOX-REPRODUCED]` = executed against the uploaded source in this sandbox with the observed result recorded below; `[CODE-VERIFIED]` = concrete trigger and effect confirmed from the pinned source; `[HYPOTHESIS]` = not reproduced and requires platform-specific validation. Severity follows the audit charter: P0 data corruption/crash/silent loss; P1 functional/security/contract break; P2 edge-case or UX defect; P3 minor hygiene.

## Executive summary

**Five P2 defects were independently reproduced or measured.** They affect All Script selection continuity, selection-state cleanup after structural mutation, Opened Files keyboard handoff, nested modal grabs, and custom-theme text contrast.

| ID | Severity / evidence | Finding | User-visible effect |
|---|---|---|---|
| S4-I01 | **P2** `[SANDBOX-REPRODUCED]` | Shift-click range endpoint is not used by the next Shift+Arrow | Continuing a mouse-created range with the keyboard can shrink/reverse the selected range. |
| S4-I02 | **P2** `[SANDBOX-REPRODUCED]` | Cut/insert/structural undo-redo leave All Script range indices stale | The next Shift+Arrow can select different surviving boxes than the prior logical range. |
| S4-I03 | **P2** `[SANDBOX-REPRODUCED]` | Opened Files Enter targets hidden or nonexistent editor widgets | Focus remains on the file list, or is requested for a widget that is not the active editor. |
| S4-I04 | **P2** `[SANDBOX-REPRODUCED]` | Setup Wizard does not restore a previously active Options modal grab | After closing the wizard, the still-open Options window is no longer modal. |
| S4-I05 | **P2** `[SANDBOX-REPRODUCED]` | Custom theme text foreground fallback can remain below WCAG AA | Valid custom colors can produce normal text contrast below 4.5:1 in All Script, Quick Edit, and Movie Subtitle. |

No additional confirmed defect was found in the sustained Shift+Arrow pool-recycling path, Box 0 `-1` keyboard boundary, Shift-click text-selection isolation, the four preset card states, standard shortcut dispatch, the reviewed Win32 workspace hit test, the `ttk.Scrollbar` migration/theme-switch path, or the reviewed timer/weakref teardown paths. Native Windows HWND behavior and 125% DPI/Explorer drag-and-drop remain unverified in this Linux/Xvfb environment.

## Scope, provenance, and constraints

Reviewed the requested files and their adjacent event/lifecycle implementations, with focused attention to:

- `misora.py`
- `core/win_chrome.py`
- `ui/pa01_layout.py`, `ui/theme_utils.py`, `ui/dual_view.py`, `ui/subtitle_editor.py`
- `ui/mixins/all_script_view.py`, `chrome.py`, `shell_integration.py`, `panels.py`, `bottom_dock.py`, plus related mixin helpers
- `ui/dialogs/inject_dialog.py`, `setup_wizard.py`, `options_modal.py`, `common.py`
- focused tests under `tests/`, including the Track 4/5 live-Tk tests and mixin extraction lock tests

The uploaded archive was extracted and compared against GitHub at the supplied baseline. Local blob hashes matched the fetched pinned files:

| File | Blob SHA |
|---|---|
| `misora.py` | `083e714e7d2ada2d0dddf4b0ebbb49f50a7d96fb` |
| `ui/mixins/all_script_view.py` | `62a857dc3309126f06396acab8fe3da031556744` |
| `ui/dialogs/setup_wizard.py` | `361238c09c86ccd14cc22a07d672d27828eb0eab` |
| `ui/theme_utils.py` | `bbd2ac6a0992c33d53b99ce56ff1c5fc77d99f13` |
| `ui/mixins/panels.py` | `255d041f0ed207e537471a17f65f5db8d8440e8c` |
| `core/win_chrome.py` | `7bba34c4cf5dba341e66b87f479e37d47d941ef2` |

**Platform limits:** this run used Linux, Python 3.13.5, Tk 8.6, and Xvfb. `UnityPy` is not installed, so the supplied `.unity3d` samples could not be opened as Unity bundles. All Script gesture and structural-edit reproductions therefore used the repository's `StoryDocument`/v2 fixture path; LipSyncOthers behavior was source-checked, not live-tested against a bundle. DWM HWND calls, Explorer's real `DragQueryPoint` delivery, and native 125% Windows DPI rendering were not executable here.

## Findings

### S4-I01 — Shift-click endpoint diverges from the next keyboard range cursor

**Severity:** P2  
**Evidence:** `[SANDBOX-REPRODUCED]`  
**Affected:** `ui/mixins/all_script_view.py:_on_as_card_sel_click` (1568–1574); `misora.py:_as_apply_shift_range` (6938–6972), `_on_as_shift_arrow` (6974–6994).

**Trigger and observed reproduction**

1. Open a multi-box `StoryDocument` in All Script.
2. Put the active pointer and keyboard focus on Box 1 (index `0`); set the anchor to `0`.
3. Shift-click the selection checkbox on Box 3 (index `2`), without moving keyboard focus.
4. Press Shift+Down from the still-focused Box 1 body editor.

Observed live Tk state:

```text
after Shift-click: pointer=0, selected=[0, 1, 2], anchor=0
after Shift-Down:  pointer=1, selected=[0, 1],    anchor=0
```

The next keyboard gesture shrinks the range. Continuing the range from the last clicked endpoint should advance to Box 4 and select `[0,1,2,3]`.

**Root cause**

`_on_as_card_sel_click()` calls `_as_apply_shift_range(box_idx, move_pointer=False)` for Shift-click. This correctly avoids moving the active pointer, but it stores no distinct keyboard continuation cursor. `_on_as_shift_arrow()` then computes its next target from `current_box_idx` (or Box 0) rather than the last Shift-click endpoint. The selection range and the keyboard cursor therefore diverge.

**Impact**

A natural mouse-to-keyboard workflow produces a surprising reverse/shrink operation. The selection displayed immediately after Shift-click is correct, so the state mismatch is easy to miss until the next keypress or subsequent multi-box action.

**Fix direction**

Track the range endpoint independently from `current_box_idx` (for example, `_as_shift_cursor`). Update it after both Shift-click and Shift+Arrow; calculate subsequent arrow targets from that cursor. Keep `move_pointer=False` behavior for checkbox selection. Clear or remap the cursor with the range reset/structural-mutation path. Add a live-Tk regression for Shift-click on a non-active checkbox followed by Shift+Up/Down.

### S4-I02 — Structural edits leave All Script anchor/range indices bound to the old document

**Severity:** P2  
**Evidence:** `[SANDBOX-REPRODUCED]` for cut; `[CODE-VERIFIED]` for insert and `BoxStructuralDelta` undo/redo  
**Affected:** `misora.py:on_box_cut` (7792–7857); `on_box_paste(mode="insert")` (8137–8190); `BoxStructuralDelta` history application (13501–13568).

**Trigger and observed reproduction**

1. Load a 35-box ADV-style `StoryDocument` in All Script.
2. Set pointer `0`, anchor `2`, range `{2,3,4}`, and selected boxes `{2,3,4}`.
3. Cut the selection and then press Shift+Down.

Observed live Tk state:

```text
before cut: pointer=0, selected=[2,3,4], anchor=2, range=[2,3,4], box_count=35
after cut:  pointer=0, selected=[],      anchor=2, range=[2,3,4], box_count=32
after key:  pointer=1, selected=[1,2],   anchor=2
```

The cut removes three boxes and clears `_selected_boxes`, but the range and anchor remain at old positional indices. The next keypress creates a range from a now-unrelated index.

**Root cause**

`on_box_cut()` deletes the selected boxes and clears `_selected_boxes`, but does not call `_reset_as_selection_anchor()` or remap the range by stable box identity. The insert branch of `on_box_paste()` inserts into `current_doc.boxes` and updates the current pointer without resetting/remapping the anchor/range. The `BoxStructuralDelta` undo/redo branch also mutates the box list and resynchronizes UID indices without resetting/remapping the All Script range. This differs from the `DocumentRecordsDelta` history path, which does reset the All Script anchor/range after document changes.

**Impact**

After cut, insert, undo, or redo, the next Shift+Arrow may select a different set of boxes than the user's previous logical selection. This is more than a highlight artifact: subsequent box-level operations consume `_selected_boxes`.

**Document-kind qualification**

The cut reproduction was performed on an ADV-style `StoryDocument`. `LipSyncOthersDocument` declares structural edits unsupported and the cut/insert path is guarded; this finding is not claimed as a LipSyncOthers structural-cut defect. `LipSyncOthers` has no metadata Box 0 sentinel (`has_metadata() == False`), while metadata-backed ADV documents include Box 0 (`-1`) in the selectable order. Real Unity bundle behavior could not be exercised because `UnityPy` is unavailable.

**Fix direction**

Treat every successful structural mutation as one state transaction: remap pointer, selected indices, anchor, and range from stable box UIDs, or clear the range and establish a fresh anchor after mutation. Apply consistently to cut, insert, and `BoxStructuralDelta` undo/redo. Preserve selection state for non-structural text edits. Add cut/insert/undo/redo followed by Shift+Arrow regression cases.

### S4-I03 — Opened Files Enter activation focuses hidden or nonexistent editor widgets

**Severity:** P2  
**Evidence:** `[SANDBOX-REPRODUCED]`  
**Affected:** `misora.py:_on_opened_files_activate` (13849–13867); `ui/mixins/panels.py` Box 0 widgets (1578–1593, 1656–1677); `ui/mixins/all_script_view.py` virtualized card widgets.

**Trigger and observed reproduction**

1. Open a story document in virtualized All Script mode.
2. Switch focus to Opened Files and press Enter on the active document.

Observed live Tk state:

```text
focus after activation: Opened Files Text widget
focus is still Opened Files: True
legacy txt_continuous mapped: False
visible editor: _as_visible_cards[current_box_idx].txt_body
```

The activation handler requests focus for `txt_continuous`, which exists but is unmapped in the virtualized All Script path. Tk leaves focus on the Opened Files list.

A second source-verified branch is wrong for Box 0: it looks up `ent_box0_title`, but the actual widgets are `entry_box0_title` and `txt_box0_summary`; `ent_box0_title` is not created in the repository. It then falls back to `txt_dialogue`, which is not the Box 0 summary editor and may itself be hidden in the active view.

**Root cause**

`_on_opened_files_activate()` uses a small set of legacy widget names chosen from coarse flags. It checks `winfo_exists()` but not `winfo_ismapped()` and does not resolve the current virtualized card or All Script Box 0 text widget. The Movie Subtitle branch correctly points to `_subtitle_workspace.text`; the All Script and Box 0 branches are stale/incomplete.

**Impact**

Enter appears to accept the Opened Files selection but does not hand the keyboard back to the visible editor. Subsequent typing can remain directed at the file list. The existing Opened Files regression tests exercise ordinary Dialogue activation and arrow navigation, not virtualized All Script or Box 0 activation.

**Fix direction**

Use a single view-aware focus resolver that handles Movie Subtitle workspace text, the active virtualized All Script card body, All Script Box 0 summary, Dialogue Box 0 summary, and ordinary Dialogue. Require a live, mapped widget before calling `focus_set()`; if the active editor is not available, focus the visible editor container deliberately. Do not reuse a legacy fallback that returns hidden `txt_continuous` for the virtualized path. Add regressions for All Script Box N, All Script Box 0, Dialogue Box 0, and Movie Subtitle.

### S4-I04 — Setup Wizard closes without restoring the Options modal's previous grab

**Severity:** P2  
**Evidence:** `[SANDBOX-REPRODUCED]`  
**Affected:** `ui/dialogs/options_modal.py:OptionsSettingsModal.__init__` (327–330), `_on_run_setup_wizard` (1458–1471); `ui/dialogs/setup_wizard.py:FirstRunSetupWizard.__init__` (160–169), `_close` (619–640).

**Trigger and observed reproduction**

1. Open Options → Paths & Folders. Options owns the Tk grab.
2. Open the Setup Wizard from Options. The wizard takes the grab.
3. Skip/close the wizard while leaving Options open.

Observed live Tk state:

```text
before wizard: Options owns grab = True
wizard open:   Wizard owns grab = True
wizard closed: Options still exists = True; current grab = None
Options grab restored = False
```

**Root cause**

Options calls `grab_set()` on its Toplevel. The wizard unconditionally calls `grab_set()` as well, then `_close()` calls `safe_grab_release(self)` and destroys itself without capturing/restoring the previous grab. The still-open Options modal is left non-modal. `InjectDialog` already implements a previous-grab capture/restore pattern that can be followed.

**Impact**

After closing the wizard, clicks and keyboard events may reach the main window behind the still-open Options window. Users can continue editing while believing Options still owns modal focus.

**Fix direction**

Capture `grab_current()` before taking the wizard grab. On every exit path, release the wizard and restore the captured widget if it still exists and remains viewable. Add a regression for Options → Wizard → Skip/WM_DELETE_WINDOW/Finish, confirming Options retakes the grab.

### S4-I05 — Custom theme colors can produce sub-4.5:1 editor text contrast

**Severity:** P2  
**Evidence:** `[SANDBOX-REPRODUCED]` (pure helper calculation and source path)  
**Affected:** `ui/dialogs/options_modal.py:APPEARANCE_COLORS` (61), `_normalize_color` (742–757); `ui/theme_utils.py:best_contrast_fg` (115–129); `ui/mixins/all_script_view.py` (1235–1254); `ui/mixins/bottom_dock.py` (113–124); `ui/subtitle_editor.py` (150–161).

**Trigger and observed calculation**

The custom theme editor accepts any syntactically valid `#RRGGBB` for `bg_editor` and `fg_text`; it does not enforce a contrast ratio. The editor foreground resolver compares the user-selected foreground with white, not with a guaranteed dark fallback. For a valid custom theme with both values set to medium gray:

```text
bg_editor = #808080
fg_text   = #808080
resolved foreground = #ffffff
contrast = 3.9494:1 (fails 4.5:1)
#14141a on #808080 = 4.6450:1 (passes 4.5:1)
```

All Script card body and Quick Edit use this foreground resolver. Movie Subtitle's `apply_theme()` applies `fg_text` directly to its editor, so the same custom pair can have even lower contrast there.

**Root cause**

The color picker validates only hex syntax. `best_contrast_fg(bg, preferred_fg, "#ffffff")` may choose the higher of two insufficient candidates; it does not guarantee 4.5:1. In the reproduced gray case, white is the better of the two passed candidates, but it still fails. Other UI elements use `_ensure_wcag_fg` or equivalent helpers, but the editor text path does not enforce a minimum contrast floor.

**Impact**

A user can save a valid custom palette and render normal-size editor text below WCAG AA contrast. The issue affects primary editing surfaces, not merely decorative borders.

**Fix direction**

Validate or normalize custom foreground/background pairs at theme commit time, or make editor text resolution guarantee a foreground with at least 4.5:1 against the actual background. Include dark and light fallback candidates and ensure the chosen candidate itself meets the floor. Apply the same check to Movie Subtitle's `text` and `original` panes. Add a custom-theme regression with equal/near-equal mid-luminance colors and assert the rendered widget foreground has contrast ≥4.5:1.

## Areas checked with no additional confirmed defect

### All Script pool, selection, and document-kind behavior

- The sustained Shift+Up/Down walk survives virtualized card recycling in the existing 35-box live test. The pool remains smaller than the document, active focus follows the newly active card, and Escape clears selection.
- Box 0 `-1` participates in the tested metadata-backed selectable order; Shift+Up reaches it and Shift+Down returns to Box 1. No off-by-one failure was found in that tested path.
- Shift-click on the text body and selection checkbox does not leak a text selection into the body widget in the existing regression. The newly found issue is specifically continuation from a checkbox Shift-click to a subsequent Shift+Arrow.
- The four rendered card states (normal, active-only, selected-only, active+selected) match the palette helper for the tested light and dark presets. This does not cover arbitrary custom-theme text contrast, which is S4-I05.
- Source review confirms LipSyncOthers has no metadata sentinel and disallows structural cut/insert/delete operations. Actual `.unity3d` LipSyncOthers mode was not run without UnityPy.

### Shortcut routing and cross-view synchronization

The central `MisoraShortcuts` bindtag is installed for Dialogue, Box 0, virtualized All Script card editors, Quick Edit, and Subtitle Workspace widgets. The reviewed dispatcher preserves the release mapping:

| Shortcut | Dispatcher action | Mode-specific notes |
|---|---|---|
| `Ctrl+S` | `on_save_project()` | Saves the `.misora` workspace, as documented by the shortcut contract. |
| `Ctrl+Shift+S` | `on_inject()` | Inject/Export action. |
| `Ctrl+Alt+S` | `on_save()` | In-place save; Movie Subtitle routes to its active document save entry. |
| `Ctrl+Alt+Backspace` | `on_delete_artificial_box()` | Returns without deletion in Movie Subtitle; LipSyncOthers structural operations are rejected by the unsupported-operation guard. |
| `Ctrl+A`, `Ctrl+C`, `Ctrl+X` | Native Text/Entry widget handlers | Dispatcher returns `None` for standard native editing shortcuts. |
| `Ctrl+V` | Native paste except CSIF-aware story-editor handling | Movie Subtitle explicitly leaves ordinary paste to the native widget path. |

A focused live dispatcher smoke matrix was run for Dialogue, All Script card body, Quick Edit, Box 0 summary, and Movie Subtitle. The three save/inject accelerators and artificial-box shortcut reached the expected dispatcher method exactly once in the tested widgets; Movie Subtitle's in-place save route was verified. Standard text selection/copy/cut/paste remains native. LipSyncOthers was source-checked only because its Unity bundle could not be loaded. No additional shortcut regression was confirmed.

### Dark native chrome, scrollbars, dialogs, timers, and DPI

- `core/win_chrome.py` validates `IsWindow`, checks the owning process ID, resolves a same-process top-level HWND, sets `DwmSetWindowAttribute` with attribute 20 and fallback 19, and performs a non-activating frame refresh. The Tk wrapper skips destroyed windows and `wm_overrideredirect()` tooltips/popups. No foreign-HWND path was found in source. Native Win32 calls were not run on this host.
- The production Python sources use `ttk.Scrollbar`; no production `tk.Scrollbar` widget creation was found. The Track 5 live test verified vertical/horizontal `TScrollbar` styles and dark↔light trough changes.
- Options modal timer cancellation, trace removal, tooltip destruction, subtitle refresh cancellation, All Script resize debounce replacement, weakref callbacks, app `after` job sweeping, and drag/drop teardown were reviewed. No additional leak or stale-callback defect was confirmed in the examined paths.
- `_is_point_in_editor_workspace()` checks the mapped workspace rectangle, `winfo_containing()` ancestry, and excludes left/right rails and the side drawer. `DragQueryPoint` coordinates are converted to screen coordinates before the delayed handler is scheduled. The workspace drop replacement/undo test passed under Xvfb; real Explorer delivery was not testable here.
- Native Windows 125% DPI clipping and DWM title-bar paint behavior remain manual sign-off items. Xvfb screenshots cannot establish either.

## Sandbox experiment log

All experiments were read-only against the extracted source; no project files were changed.

| Experiment | Command / method | Result |
|---|---|---|
| Parse all Python sources | `python` script with `ast.parse()` over `Path('.').rglob('*.py')` | **235/235 files parsed.** |
| Track 4/5 live UI regressions | `xvfb-run -a python -m unittest -v tests.test_v15_track4_live_tk tests.test_v15_track5_live_tk` | **11 tests passed.** |
| Mixin extraction/architecture locks | `xvfb-run -a python -m unittest -v tests.test_mod_06_ui_mixins_chrome_extract tests.test_mod_07_ui_mixins_panels_extract tests.test_mod_10_ui_mixins_all_script_view_extract tests.test_mod_11_ui_mixins_shell_integration_extract` | **20 tests passed.** Callable/variable and MRO/teardown lock suites remained intact. |
| Shortcut contract regression | `xvfb-run -a python -m unittest -v tests.test_v15_s11b_scanner_save_preview.TestV15S11bScannerSavePreview.test_probe_2_ctrl_s_saves_project_and_bundle_patch_has_dedicated_shortcut` | **1 test passed.** |
| Shift-click → Shift+Arrow | Live `Track5LiveTk` app under `xvfb-run`; focus Box 1 body, Shift-click Box 3 checkbox, then generate Shift+Down | **Reproduced:** `[0,1,2]` → `[0,1]`; pointer `0` → `1`. |
| Cut → Shift+Arrow | Live `Track5LiveTk` app; set selected `{2,3,4}`, anchor/range `{2,3,4}`, call `on_box_cut()`, then `_on_as_shift_arrow(1)` | **Reproduced:** 35 boxes → 32, but anchor/range remain `[2,3,4]`; next range becomes `[1,2]`. |
| Opened Files activation in virtualized All Script | Live Tk app; focus Opened Files, call `_on_opened_files_activate()` | **Reproduced:** focus remains on Opened Files; legacy `txt_continuous` is unmapped while the active pool card body is visible. |
| Nested Options/Wizard grab | Live Tk; open `OptionsSettingsModal`, open `FirstRunSetupWizard`, close wizard | **Reproduced:** Options grab is not restored; grab becomes `None` while Options remains alive. |
| Custom-theme WCAG fallback | `best_contrast_fg('#808080', '#808080', '#ffffff')` plus `wcag_contrast_ratio()` | **Reproduced:** resolves to white at **3.9494:1**; `#14141a` would be **4.6450:1**. |
| Scrollbar migration/theme switching | `tests.test_v15_track5_live_tk.Track5LiveTk.test_scrollbars_and_native_chrome_lifecycle` | **Passed**; confirms ttk style switching and mocked DWM dispatch only, not native Win32. |
| DnD workspace hit test | `tests.test_v15_track4_live_tk.Track4LiveTk.test_workspace_drop_choices_and_replace_undo` | **Passed under Xvfb** for the test's simulated workspace/rail cases; not a real Explorer drop. |
| Timer/dialog/subtitle lifecycle group | `tests.test_stab_w0_02_teardown_lifecycle`, `tests.test_stab_w0_03_timer_dialog_hygiene`, `tests.test_sub02_subtitle_workspace_ui` | 29 tests executed: **27 passed, 1 skipped, 1 failed**. The failure was `TestMAP004DaemonPoolExit.test_daemon_pool_process_exits_cleanly` because the child-process `WORKER_STARTED` sentinel was not observed. The same test failed when retried in isolation. No GUI defect is attributed to this harness/process-start failure; it remains unresolved. |
| Broader dialog-grab batch | Combined run including `tests.test_s8a_dialog_grab_safety` and other UI suites | **Timed out** while entering `test_04_insert_ruby_dialog_grab_and_wm_delete`; later tests in that command are not counted as passed. The focused wizard-grab reproduction above completed independently. |

## Architectural locks and non-changes

- `DEC-04` icon lock was respected; no icon assets, names, or semantics were changed.
- `test_mod_*` mixin callable/variable/MRO/teardown contracts were not edited; the four focused extraction suites passed 20/20.
- Rule 22 was respected; no new Tkinter/UnityPy import was introduced into pure core modules.
- No source code, tests, assets, or project data were modified. This deliverable is documentation only.

## Recommended fixes, in priority order

1. Make All Script range endpoint state explicit, and reset/remap it atomically on structural document mutations.
2. Replace `_on_opened_files_activate()`'s stale widget-name branches with a mapped, view-aware editor resolver that understands virtualized cards and Box 0.
3. Restore the previous Tk grab after every Setup Wizard exit path.
4. Enforce WCAG AA contrast on custom theme text colors, including Movie Subtitle.
5. Add regressions for the mixed Shift-click/Shift+Arrow path and structural mutation sequence; current tests cover sustained keyboard walks and isolated Shift-click behavior but not their continuation boundary.

## Audit conclusion

The v1.5.0 GUI changes pass their focused Track 4/5 tests and the tested mixin extraction locks, but those suites miss five reproducible edge cases. The highest practical risk is All Script selection state becoming inconsistent after mixed input or structural edits; the focus and nested-grab defects are reproducible keyboard/modal UX failures; and custom palettes can violate the intended WCAG text contrast guarantee. Native Windows sign-off for DWM, Explorer drops, and 125% DPI is still required before treating those surfaces as fully verified.