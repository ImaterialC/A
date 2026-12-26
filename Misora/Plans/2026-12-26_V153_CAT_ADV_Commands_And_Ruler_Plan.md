# Misora CAT controls for ADV dialogue and the ruler

Help translators see why a line may shrink and which script command they would change. **Agreed direction.** Design shared command edits and local overrides together. Ship them independently so that the evidence needed for safe insertion does not hold up editing an existing record.

## In scope

- Show native `36 TEXT_SIZE` and `85 CHANGE_WINDOW` in story Dialogue. Keep editing locked by default. Let translators inspect either field directly. Step 2 proposes a Settings checkbox backed by the same config key. Show the lock, source, affected text and unsaved changes.
- Keep horizontal and vertical warnings independent. Show when the Normal sizing estimate applies.
- Make native size the primary choice. Keep NGUI size tags available under “Inline size (Legacy)” for formatting part of a line.
- Design a common editor with two scopes. A shared edit changes a source command. A local override changes one verified dialogue unit and restores the previous setting.

## What the translator sees

The [93-bundle study](https://github.com/ImaterialC/A/blob/8fbd32fe78d5429fa698b7fb70eaaa2da31f4d9d/Misora/Research/2026-12-26_ADV_Commands_And_Resize_Formula_Research.md) found no `TEXT_SIZE` in either version of 33 of 36 matched JP/Global episodes. Every observed 36 had one argument. Usually the command was absent from the story altogether. The count is per episode, not per box. Scripts sometimes explicitly restore 23. The client’s initial value and how long overrides last remain unverified.

**Show the origin beside the value.** Use readable gray for default assumptions, regular text for script values, and a separate lock label for edit permission. Keep this distinction even when editing is locked. The following are proposed English labels.

| At the selected box | Size shown | What Details explains |
|---|---|---|
| No earlier 36 on a clear path | `Default (~23)` in gray | No size command found before this box. The ruler assumes 23. The game’s starting size is unverified. |
| A 36 explicitly sets 23 for this box | `23 · Script` | Show the command row and its projected reach. Even a written 23 counts as explicit. |
| An earlier 36 sets 38 and no later 36 replaces it | `38 · Inherited` | Show the earlier row and projected range. Use the Normal reference scale only. |
| A 36 exists with an empty or invalid argument | `Invalid` | Show the raw arguments and row. Do not substitute 23. |
| Different segments or uncertain control flow | `Mixed` or `Unknown` | List affected segments or uncertainty. Suppress the fit prediction. |

Use the same rule independently for window type. Show `Default (~Normal)` in gray when unset. Retain “Default” in compact layouts. Never insert a command when inspecting, opening the editor or saving unrelated text. An assumed 23 cannot restore an unknown previous value.

## Editing scope

**Default to “This box only” when safe.** This describes editing intent. The game script can use one command for multiple boxes. Use an existing command in place if it affects only this box. Otherwise offer a verified local override. When only shared editing is available, require a deliberate choice of the named range. Never preselect a multi-box change, including linked continuations.

| Example • Box 13 selected | Change shared command | Override this box |
|---|---|---|
| Boxes 12–14 share size 23 | Change the existing 36 once. Preview Boxes 12–14, including earlier Box 12. | Set size before 13 and restore 23 before 14, only where both placements are proven safe. |
| Boxes 12–14 share Normal | Change the existing 85 once. Recalculate the range independently of 36. | Switch to Feeling for 13, then restore Normal. Suppress the fit prediction for 13. |
| No earlier size command | Show `Default (~23)` with no source to edit. | Show “Previous size unknown”. Revisit after proof of the prior state or a safe reset. |

## Proposed translator experience

Place Size and Window immediately above the clean target ruler, outside its canvas. Keep Prev/Next, the overflow counter and Select Box in their existing controls. These sketches show the proposed interaction. Widths are illustrative.

```text
Dialogue   #13                                      [Prev] [Next]
Size Default (~23)    Window Default (~Normal)     [ADV locked ▾]
           57d     60    67    72 …                     3 lines

Narrow Dual View, Step 2
Size 23 · Inherited      [ADV unlocked ▾]
Window Default (~Normal) · View only

Double-click Size in Step 2
Size [38 ▾]   23 → 38 · Normal reference only
Source row 42 · Includes earlier box 12
( ) Shared #12–14                    [Cancel] [Change 3 boxes]
```

**Make the fields the direct targets.** A single click focuses the whole field, including its label and origin. Double-click the same field or press Enter or Space while focused to open it once. Keep both fields in the Tab order with a visible focus ring, even in Step 1. A locked field still supports inspection.

| Effective state of the chosen field | What opens |
|---|---|
| Step 1, or editing off in Step 2+ | Details for that field, with the value, source row, raw arguments, projected range and reason for read-only access. Step 1 offers no unlock. |
| Editing on, but no safe operation | Details explaining the specific block, such as “No size command before this box” or “Box 12 is protected”. The other field may still be editable. |
| Editing on and a safe operation exists | The inline editor focused on that field’s current value. Keep the source and reach visible. No other field changes. |

**Keep one visible way in.** Drop the separate Details and Edit buttons. A lock shows permission but does little to teach double-click, and the Size ribbon leaves Window without a single-click route. Use one compact, text-labelled menu button as the status cue. Slate “ADV locked” and blue “ADV unlocked” describe the app preference. The arrow opens a menu, never toggles permission.

**Show exceptions beside the field.** With editing unlocked, append “View only” to a field that cannot be edited. In the narrow example, Size has a source but Window has none. Opening Window explains why. Keep the origin visible and let the label wrap.

- Offer “Size details…” and “Window details…” in that menu, plus “Edit size…” or “Edit window…” where eligible. In Step 2 add “ADV editing settings…” to focus the checkbox in Options & Settings. Keep the menu usable with one click or the keyboard for people who cannot double-click reliably.
- On hover **and keyboard focus**, show the actual action, e.g. “Double-click or press Enter/Space for Window details”. Give each field a readable name including its value, origin, change state and action. Keep the action available without hover, color or an icon font. Use a normal keyboard-operable menu button as the fallback if assistive technology cannot announce a custom field.

**Prevent unintended edits.** Dispatch all routes through the same field and eligibility check. Ignore a second click aimed at another field, box or revision. Consume the activation event so it cannot select a value, apply a draft or insert text. Leave text-widget key bindings alone. Route wheel input over the row or a closed picker to [Game Display scrolling](https://github.com/ImaterialC/Misora-Editor/blob/13038ba3ebdb009d03dd098677d65d59857742c8/misora.py#L4451-L4471). In an open list, scrolling alone never commits.

**Keep the draft local.** Choose one field at a time. Show old and new values, forecast confidence and all affected boxes before Apply. Escape or Cancel discards the draft and returns focus to the invoker. Navigation discards it and keeps focus at the destination. Preserve the translation selection and caret. No confirmation dialog.

- **Scope.** In the Step 2 example “Change 3 boxes” stays disabled until the translator selects the named range and a different value. If the source covers only this box, offer “Apply to box 13” directly. Step 3 adds “This box only #13 · Restore 23 before #14” as the default where safe. Switching fields or sources clears stale choices. Never promote a failed local edit to a shared change.
- **Availability.** Omit unreleased actions. Once both scopes ship, show an unavailable scope with its reason when the other works. Preview changes without touching live records. An inherited value can have a source earlier in the file. An assumed default has none.
- **Changed.** Use an asterisk and amber “Unsaved” on the changed field wherever inherited. Details shows the saved value and source. Keep this separate from ruler warnings and from a story’s original non-default values. Recompute after Undo/Redo. Clear on return to baseline or successful primary save. A failed save keeps the marker. When an override restores 23 before Box 14, mark 13 as changed and list the restoration in Details. Do not mark 14 as resized just because its source UID changed.

### Native size first, inline formatting under Legacy

**Decision.** Keep inline size insertion as a secondary action. The proposed menu reuses the existing [Size / Sz ribbon button](https://github.com/ImaterialC/Misora-Editor/blob/13038ba3ebdb009d03dd098677d65d59857742c8/ui/mixins/panels.py#L934-L965) to preserve space in narrow layouts. Its tooltip should explain the two scopes. The native row above the ruler remains the direct route to both ADV fields.

```text
Size ▾
  Inspect native size…         Default (~23) · Locked
  ───────────────────────────────────────────────────
  Inline size (Legacy)      ▸  Small (80%)
                               Large (130%)
                               Extra Large / Roar (160%)
                               Huge (200%)
                               Close size tag
```

- **Native.** Use the same action as double-clicking Size. Show “Edit native size…” only when editing is available. Never change text, wrap a selection or insert a command simply by opening the menu. Outside eligible Dialogue views, preserve existing text tools without offering a native action for a different box.
- **Legacy.** Preserve [the existing insertion handler](https://github.com/ImaterialC/Misora-Editor/blob/13038ba3ebdb009d03dd098677d65d59857742c8/misora.py#L8581-L8627). A percentage wraps selected text or inserts paired tags with the caret inside. “Close size tag” inserts `</size>`. The old “Normal (100% / Reset)” label could imply a native reset. Preserve box locks and normal text undo. The native edit lock alone does not disable Legacy.
- **Feedback.** For `Please <size=130%>wait</size> here.`, only “wait” carries the tag. Keep the native size reading and show “Inline size · Normal reference only”. Treat this as a text edit. Never set the native change marker, convert a percentage to a command, or offer Legacy as an automatic fallback. Preserve both `<size>` and `[size]` syntax families, preview and round trips. Re-evaluate confidence when tags are removed. Editor font preferences stay independent.

## Proposed architecture and delivery

### 1. Keep the read-only foundation intact

Adopt [66c7ebb1, phases 1–2](https://github.com/ImaterialC/A/blob/66c7ebb1631c610dddc25c7049a3ad8c7e4bc847/Misora/Plans/2026-12-26_V153_Ruler_Formula_And_ADV_Command_Foundation_Final_Plan.md) with the visible locked row, native-first Size menu and inline-size caveat above. Keep its DEC-08 review, compatibility guards and verification gates. Target v1.5.3 only if [main at 13038ba3, v1.5.2](https://github.com/ImaterialC/Misora-Editor/blob/13038ba3ebdb009d03dd098677d65d59857742c8/__init__.py) remains the base. No new write path or preference in this merge. Build the row in [PanelsMixin](https://github.com/ImaterialC/Misora-Editor/blob/13038ba3ebdb009d03dd098677d65d59857742c8/ui/mixins/panels.py#L1377-L1410) with a small UI helper. Keep the existing root and mixin order. Hide it in Box 0, continuous and non-story views.

- **Layout.** Keep the row visible with the ruler off. Hide it with the clean editor in compiled preview and restore it once on return. Use measured target width and theme fonts. At narrow widths drop decorative spacing, then stack the two fields as shown. If necessary, give the menu its own line. Preserve field names, origins, lock text and unsaved markers. Allow the draft controls to wrap without covering the translation.
- **Dual View.** Today [the source spacer](https://github.com/ImaterialC/Misora-Editor/blob/13038ba3ebdb009d03dd098677d65d59857742c8/ui/dual_view.py#L296-L337) measures the ruler or [Select Box fallback](https://github.com/ImaterialC/Misora-Editor/blob/13038ba3ebdb009d03dd098677d65d59857742c8/ui/pa01_layout.py#L369-L404). A new target row alone would push the translation below the source. Extend the existing geometry sync to measure the full visible header including padding, the expanded editor or Details, and any visible strips exactly once. Recompute on show, hide, resize, theme and DPI changes. Keep the focused control in view.
- **One projection.** Pure `core/adv_commands.py` walks active records in file order. Snapshot source UID, raw arguments and uncertainty per PRINT. Index consumers of each setter until the next setter of that ID. This is a script estimate of reach. [36 breaks boxes, 85 and 123 can occur mid-box](https://github.com/ImaterialC/Misora-Editor/blob/13038ba3ebdb009d03dd098677d65d59857742c8/core/story_ast.py#L349-L405). Preserve mixed segments. Cache per document and revision, invalidate on command or structural changes including Raw Apply, undo and reload. Append official labels only to disabled Raw rows. Preserve aliases and the editable v2 dialect.
- **One estimate.** In `core/ruler_tiers.py` choose the first [fitted Normal step](https://github.com/ImaterialC/A/blob/fca16da990b8b18873bb0b5477c085b7806dc761/Misora/Research/2026-12-26_Dialogue_Resize_Formula_And_Command_Design.md) fitting both measured width and line count. The steps in digit widths × lines are 57×3, 60×3, 67×4, 72×4, 96×5, 115×5 and 144×6. Use `~23` and `~Normal` only for unset fields. Never treat those assumptions as records. Outside the table show no cap. Keep 54d wrap, optional 59d tolerance and fixed views unchanged.
- **Confidence.** Explicit 23 and Normal qualify absent other concerns. With an unset field, keep the same estimate visibly marked as assumed if all other conditions qualify. Any other size, Feeling, Emphasis, active 123 including zero, inline size, malformed state, branches, mixed or unresolved provenance means “Normal reference only”. Give all reasons. Track 41 as visibility only, without inferring resets. Keep actual line counts and reference marks. Suppress predicted size, capacity and active bar. Changing 38 to 23 while still in Emphasis cannot restore confidence.
- **Paint.** In `MisoraApp` measure visible units with the active font and map back to raw indices. Amber starts past 57d and red past 60d on every line. Underline lines 4+ independently and mark blank lines in the gutter. Paint the safe band explicitly. Clip the extension to a separate bottom lane starting at 57d. Preserve search, selection and NGUI priority.

### Shared design for both edits

A pure planner in `core/adv_edits.py` accepts the active record snapshot, selected segment UIDs, field, value and scope. It returns an immutable proposal or a specific reason why the action is unavailable. Include the document revision, expected old arguments, affected segments, ordered replacements or insertions, anchor UIDs and predicted state after the operation. Display row numbers only as navigation aids.

Let the host validate the proposal again at Apply against the live document and current locks. If text flushing or any other change invalidates the reviewed impact, refresh the draft and require a fresh Apply. Use the same resolver for the draft and committed view. Keep all mutation, journaling and saving in the existing host and core owners.

### 2. Ship existing command edits independently

#### One editing preference

**Proposed location.** Add a separate “Native ADV commands” group in Options & Settings → Appearance & Customize. This keeps the [five existing categories](https://github.com/ImaterialC/Misora-Editor/blob/13038ba3ebdb009d03dd098677d65d59857742c8/tests/test_pa02b_headless_contract.py#L397-L410). Put it outside the typography and Live Preview controls. The ADV menu shortcut makes it findable even for translators who would not look under Appearance. Reuse the [existing modal](https://github.com/ImaterialC/Misora-Editor/blob/13038ba3ebdb009d03dd098677d65d59857742c8/ui/mixins/side_drawer.py#L349-L374). Keep the footer reachable at 125% scaling by allowing the settings body to scroll if needed.

```text
Native ADV commands
[ ] Allow editing Size and Window in story dialogue
    Applies to all open stories. A command can affect several boxes.
    Box locks still apply.
                                      [Cancel] [Apply & Save]
```

- **One value.** Initialize the host flag to false. Load the top-level `adv_command_editing` key in `misora_config.json` at startup. Only JSON `true` unlocks. Missing, invalid, numeric or string values stay locked. The checkbox edits the same preference. Preserve it on unrelated saves. Raw Edit, story box locks, Legacy and ruler confidence stay independent.
- **Stage the checkbox.** Keep it outside the appearance traces. The current [Live Preview updates app preferences](https://github.com/ImaterialC/Misora-Editor/blob/13038ba3ebdb009d03dd098677d65d59857742c8/ui/dialogs/options_modal.py#L865-L914), so saving on toggle could persist a preview. Preview, theme presets and appearance Reset Defaults leave permission unchanged. Cancel, closing the window or leaving the page discards the pending checkbox change.
- **Save once.** The current [theme save path](https://github.com/ImaterialC/Misora-Editor/blob/13038ba3ebdb009d03dd098677d65d59857742c8/misora.py#L2823-L2824) drops the success result. On Apply & Save, pass the candidate flag with the appearance changes to one [atomic host preference save](https://github.com/ImaterialC/Misora-Editor/blob/13038ba3ebdb009d03dd098677d65d59857742c8/misora.py#L2055-L2182). Publish the flag, report success and close only on success. On failure keep the prior permission, leave the dialog open with an inline error and allow retry or Cancel. A failed relock must clearly say editing remains enabled.
- **Refresh immediately.** Update both fields and all menus without restart. Recheck current permission when opening or applying an edit. Relocking invalidates outstanding native drafts. Preserve applied changes, unsaved badges, Undo/Redo and normal Save. Changing permission alone creates no story edit, undo entry or XUAT work.

#### Apply an existing command edit

1. Offer only proven single-argument replacements. Window candidates are 1 Normal, 2 Feeling and 3 Emphasis. Size candidates observed were 23, 28, 30, 32, 38, 40, 45, 50 and 60. Verify ordering, lifetime and acceptable values in client fixtures before enabling each case. Calibration and writability are independent. For episode 2102099, changing row 858 from 50 to 23 must leave row 857’s Emphasis and the later restores intact. The ruler stays reference-only.
2. Have the host flush pending text and recheck permission, document revision, source UID, ID, original arguments and full impact at Apply. Block stale drafts, Raw editing, protected boxes anywhere in the range, ambiguous paths and unverified continuation groups. Give the reason inline. No-op edits create no history.
3. Change only argument zero in one host transaction. Reuse [DocumentRecordsDelta](https://github.com/ImaterialC/Misora-Editor/blob/13038ba3ebdb009d03dd098677d65d59857742c8/core/undo_journal.py#L102-L119) with identities, locks and JP keys intact. Leave optional modified-text snapshots unset. Roll back failures. Use normal dirty/save paths. Attach per-source comparisons to [saved checkpoints](https://github.com/ImaterialC/Misora-Editor/blob/13038ba3ebdb009d03dd098677d65d59857742c8/misora.py#L7138-L7160). If Raw replaces identities, show comparison unavailable until rebased. Refresh the projection, row, Raw display and ruler together.
4. **Guard command-only saves.** [Active Save falls back to syncing the current box](https://github.com/ImaterialC/Misora-Editor/blob/13038ba3ebdb009d03dd098677d65d59857742c8/misora.py#L11595-L11628) even with no modified text. Before advancing the checkpoint, determine whether only native arguments changed. Skip that fallback for those saves in both bundle and v2 paths. Preserve pending text retries, mixed edits, ordinary saves, inactive documents and Inject.

### 3. Ship local overrides when proven safe

Treat local placement as a separate capability for each command. The config unlock cannot enable an unverified operation. This example shows intended effects only. Actual placement relative to voice, visibility and staging commands needs client evidence.

```text
Before    36(23)   Box 12            Box 13            Box 14
Shared    36(38)   Box 12            Box 13            Box 14
Local     36(23)   Box 12   36(38)   Box 13   36(23)   Box 14
```

1. **Find the unit.** Require an unambiguous prior value and two verified boundaries for the chosen field. Include all segments of the target. Block mixed states, unresolved branches, missing anchors, unsafe staging and unproven end-of-file behavior. Never add a redundant restore if a proven existing command already does the job. Leave unrelated commands in place.
2. **Protect continuations.** Run [the PA-04 hazard scan](https://github.com/ImaterialC/Misora-Editor/blob/13038ba3ebdb009d03dd098677d65d59857742c8/core/continuation_box.py#L59-L97) alongside the official command analysis. Its legacy IDs and local scan alone cannot establish reach. [Stored descriptors](https://github.com/ImaterialC/Misora-Editor/blob/13038ba3ebdb009d03dd098677d65d59857742c8/core/continuation_box.py#L382-L437) track artificial boxes and their synthetic breakers. Do not infer the original parent from adjacency. Block a group until its full extent can be verified through reopen. Then label it “Linked boxes 13–15” and restore only after the last linked segment.
3. **Simulate before committing.** On a detached copy, place the setter and restoration using approved anchors. Rebuild and compare segment membership, voice ownership, ordering, continuation descriptors and effective values outside the unit. Reject any unintended difference. A restored value may legitimately have a new source. Recompute future shared ranges from the new projection.
4. **Commit once.** Reuse the host transaction, save guard and checkpoint rules above. Give inserted records fresh identities and verified serialization fields. Failure of either placement leaves both absent. Undo and redo cover the entire pair. Subsequent edits reuse a dedicated setter when its scope matches. After reopen, never delete a presumed pair based only on matching values.
5. **Qualify each operation.** Capture the same preceding, target and following lines in the client before and after the edit. Check 36 and 85 separately, including visibility transitions, voice playback and explicit resets. Proving that state is restored does not calibrate the new layout.

## Review checks and rollback

- **Activation.** For each field, try single click, double-click, Tab/Shift+Tab, Enter, Space and the menu with the mouse and keyboard. Test a locked story box and a writable Size beside an unavailable Window. Confirm one opening, correct focus and no changes on wheel, key repeat, rapid field switch, Escape or navigation. Check focus return, caret, screen reader output and accessible menu names on Windows.
- **Layout.** At 768p and native 125% scaling, narrow the Dual View target with long origins and unsaved values. Open Details and the draft, toggle ruler and line numbers independently, then enter and leave preview. Verify matching text tops, stable navigation, one Select Box control, no clipping and a reachable settings footer.
- **Permission.** Step 1 ignores even a true flag. In Step 2 exercise missing, false, true, 1 and `"true"`, then test both toggle directions, Cancel, preview, reset, category change, save failure, retry, unrelated preference writes and restart. Relock with an open draft and an earlier unsaved command. Verify stale Apply fails and the earlier change remains undoable and savable.

- Exercise the Size menu with keyboard and mouse. Check open/cancel preserves selection, Legacy wraps only selected text or inserts at the caret, Close inserts one closing tag, and Undo restores the text. Verify no ADV record changes and no automatic conversion on paste, import or reopen. Retain [locked-box protection](https://github.com/ImaterialC/Misora-Editor/blob/13038ba3ebdb009d03dd098677d65d59857742c8/tests/test_p3_s13_ribbon_shortcuts.py#L171-L195) and [AI prompt isolation](https://github.com/ImaterialC/Misora-Editor/blob/13038ba3ebdb009d03dd098677d65d59857742c8/tests/test_pa03_live_tk.py#L286-L290).
- Step through unset → explicit 23 → inherited 38 → invalid → undo. Check the wording in both lock states, contrast of gray text in every theme and no silent switch to a shared edit. Verify no synthetic 36 or 85 appears on an unrelated save.
- Exercise 3→4→5→3 lines with a 60d first line, a long fourth and a blank fourth. Verify tag ranges, clipped labels, dark/light themes, keyboard access and narrow 125% DPI layouts. Retain legacy preview and wrap assertions.
- Check locked inspection against unchanged exports and history. For shared edits, compare with an unchanged serialization, require only the chosen argument to differ, then reopen. Test separate 36/85 ranges, failed save, stale Apply and text edit → command edit → save → undo command with no new XUAT work.
- For overrides, verify only the planned records were inserted in v2 and bundle round trips. Exercise nested continuations, protected neighbors, a failed second insertion, an existing reset, undo/redo and reload. Confirm neither outer box changes appearance or acquires a false change badge.
- Withdraw local insertion independently if its checks fail. Disable editing to retain inspection. Restore the legacy ruler independently. Neither action undoes saved story edits. This 26 December 2026 proposal is based on source review and the linked studies. No fresh Tk, game or suite results are claimed.
