# Misora CAT controls for ADV dialogue and the ruler

Help translators see why a line may shrink and which script command they would change. **Ship the ruler and inspection together, then enable edits to existing commands in a separate change.** The main product choice is how to handle a box with no command of its own.

## In scope

- Show native `36 TEXT_SIZE` and `85 CHANGE_WINDOW` in story Dialogue. Make editing opt-in through config. Show the lock, source, affected text and unsaved changes.
- Keep horizontal and vertical warnings independent. Show when the Normal sizing estimate applies.
- Give translators a clear path from the existing inline Size control to native layout.

## Open questions

**Should the first editor also create one-box overrides?** The [93-bundle study](https://github.com/ImaterialC/A/blob/8fbd32fe78d5429fa698b7fb70eaaa2da31f4d9d/Misora/Research/2026-12-26_ADV_Commands_And_Resize_Formula_Research.md) found no 36 in 33 of 36 matched episode pairs. Editing existing commands alone leaves many stories inspect-only. Inserting a command can change box grouping or detach a pending voice cue. An assumed size of 23 cannot safely restore an unknown previous value.

| Example • Box 13 selected | Edit existing source first (recommended) | Include local overrides |
|---|---|---|
| Boxes 12–14 share size 23 | Show all three before changing the source. | Set size before 13 and restore 23 before 14, only where both placements are proven safe. |
| No earlier size command | Show `~23 · assumed · no source`. | Still blocked until the prior state or a safe reset is proven. |

## Proposed translator experience

Place one compact row immediately above the clean target ruler, outside its canvas. Keep Prev/Next, the overflow counter and Select Box stationary. These are illustrative states of the same control.

```text
Dialogue   #13                                    [Prev] [Next]
Native     Size 23    Window Normal    Locked        [Details]
           57d     60    67    72 …                    3 lines

Unlocked   Size 23    Window Normal                  [Edit…]
Editing    Size [38 ▾]  Source row 42 · Boxes 12–14 · 3 boxes
           23 → 38 · Normal reference only    [Cancel] [Apply]
Applied    Size 38*   Window Normal   * Unsaved · Reference only
```

- **Locked.** Use readable slate text and a lock label. Details works by click and keyboard. Show each field’s own row, raw value, projected range and reason for any restriction. Narrow layouts shorten the row to `S23 · Normal · Locked` with Details still reachable.
- **Unlocked.** A blue outlined Edit button opens an inline editor on click or Enter. Keep values as labels until then. This avoids a hidden double-click gesture and accidental wheel edits. Choose one field at a time. Show the old and new values, earlier and later affected boxes and forecast confidence before Apply. Escape, Cancel or navigation discards the draft. Restore focus on close. No confirmation dialog.
- **Changed.** Use an asterisk and amber “Unsaved” on the changed field wherever inherited. Details shows the saved value and source. Keep this separate from ruler warnings and from a story’s original non-default values. Recompute after Undo/Redo. Clear on return to baseline or successful primary save. A failed save keeps the marker.
- **Inline size.** Rename the NGUI action “Inline size” and lead its menu with “Inspect native size”. Keep legacy formatting under a separate heading and relabel Reset as “Close size tag”. [The current handler](https://github.com/ImaterialC/Misora-Editor/blob/13038ba3ebdb009d03dd098677d65d59857742c8/misora.py#L8584-L8628) inserts a closing tag. Percent spans cannot be converted reliably into a native size for several lines. Preserve both tag syntaxes, editing, preview and round trips. Flag inline sizing as reference-only. Keep editor font preferences independent.

## Proposed architecture and delivery

### 1. Keep the read-only foundation intact

Adopt [66c7ebb1, phases 1–2](https://github.com/ImaterialC/A/blob/66c7ebb1631c610dddc25c7049a3ad8c7e4bc847/Misora/Plans/2026-12-26_V153_Ruler_Formula_And_ADV_Command_Foundation_Final_Plan.md) with the visible locked row and inline-size caveat above. Keep its DEC-08 review, compatibility guards and verification gates. Target v1.5.3 only if [main at 13038ba3, v1.5.2](https://github.com/ImaterialC/Misora-Editor/blob/13038ba3ebdb009d03dd098677d65d59857742c8/__init__.py) remains the base. No new write path or preference in this merge. Build the row in [PanelsMixin](https://github.com/ImaterialC/Misora-Editor/blob/13038ba3ebdb009d03dd098677d65d59857742c8/ui/mixins/panels.py#L1377-L1410) with a small UI helper. Keep the existing root and mixin order. Hide it in Box 0, continuous and non-story views.

- **One projection.** Pure `core/adv_commands.py` walks active records in file order. Snapshot source UID, raw arguments and uncertainty per PRINT. Index consumers of each setter until the next setter of that ID. This is a script estimate of reach. [36 breaks boxes, 85 and 123 can occur mid-box](https://github.com/ImaterialC/Misora-Editor/blob/13038ba3ebdb009d03dd098677d65d59857742c8/core/story_ast.py#L349-L405). Preserve mixed segments. Cache per document and revision, invalidate on command or structural changes including Raw Apply, undo and reload. Append official labels only to disabled Raw rows. Preserve aliases and the editable v2 dialect.
- **One estimate.** In `core/ruler_tiers.py` choose the first [fitted Normal step](https://github.com/ImaterialC/A/blob/fca16da990b8b18873bb0b5477c085b7806dc761/Misora/Research/2026-12-26_Dialogue_Resize_Formula_And_Command_Design.md) fitting both measured width and line count. The steps in digit widths × lines are 57×3, 60×3, 67×4, 72×4, 96×5, 115×5 and 144×6. Use `~23` and `~Normal` only for unset fields. Never treat those assumptions as records. Outside the table show no cap. Keep 54d wrap, optional 59d tolerance and fixed views unchanged.
- **Confidence.** Explicit 23 and Normal qualify absent other concerns. Any other size, Feeling, Emphasis, active 123 including zero, inline size, malformed state, branches, mixed or unresolved provenance means “Normal reference only”. Give all reasons. Track 41 as visibility only, without inferring resets. Keep actual line counts and reference marks. Suppress predicted size, capacity and active bar. Changing 38 to 23 while still in Emphasis cannot restore confidence.
- **Paint.** In `MisoraApp` measure visible units with the active font and map back to raw indices. Amber starts past 57d and red past 60d on every line. Underline lines 4+ independently and mark blank lines in the gutter. Paint the safe band explicitly. Clip the extension to a separate bottom lane starting at 57d. Preserve search, selection and NGUI priority.

### 2. Add editing behind a separate gate

Propose `"adv_command_editing": true` in `misora_config.json` at startup. Only JSON true enables the new controls. Default missing or invalid values to locked. Round-trip through both preference load and save. Existing whole-file Raw Edit retains its separate safeguards. This is a CAT control lock.

1. Offer only proven single-argument replacements. Window candidates are 1 Normal, 2 Feeling and 3 Emphasis. Size candidates observed were 23, 28, 30, 32, 38, 40, 45, 50 and 60. Verify ordering, lifetime and acceptable values in client fixtures before enabling each case. Calibration and writability are independent. For episode 2102099, changing row 858 from 50 to 23 must leave row 857’s Emphasis and the later restores intact. The ruler stays reference-only.
2. Have the host flush pending text and recheck permission, document revision, source UID, ID, original arguments and full impact at Apply. Block stale drafts, Raw editing, protected boxes anywhere in the range, ambiguous paths and unverified continuation groups. Give the reason inline. No-op edits create no history.
3. Change only argument zero in one host transaction. Reuse [DocumentRecordsDelta](https://github.com/ImaterialC/Misora-Editor/blob/13038ba3ebdb009d03dd098677d65d59857742c8/core/undo_journal.py#L102-L119) with identities, locks and JP keys intact. Leave optional modified-text snapshots unset. Roll back failures. Use normal dirty/save paths. Attach per-source comparisons to [saved checkpoints](https://github.com/ImaterialC/Misora-Editor/blob/13038ba3ebdb009d03dd098677d65d59857742c8/misora.py#L7138-L7160). If Raw replaces identities, show comparison unavailable until rebased. Refresh the projection, row, Raw display and ruler together.
4. **Guard command-only saves.** [Active Save falls back to syncing the current box](https://github.com/ImaterialC/Misora-Editor/blob/13038ba3ebdb009d03dd098677d65d59857742c8/misora.py#L11595-L11628) even with no modified text. Before advancing the checkpoint, determine whether only native arguments changed. Skip that fallback for those saves in both bundle and v2 paths. Preserve pending text retries, mixed edits, ordinary saves, inactive documents and Inject.

### 3. Prove local overrides separately

Require known prior values, verified insertion and restoration order, branch and voice safety, and intact PA-04 continuation groups through save/reopen. Restore after the last linked PRINT. Treat insertion and restoration as one undoable operation. Keeping this gate separate lets translators use the ruler while those questions remain open.

## Review checks and rollback

- Exercise 3→4→5→3 lines with a 60d first line, a long fourth and a blank fourth. Verify tag ranges, clipped labels, dark/light themes, keyboard access and narrow 125% DPI layouts. Retain legacy preview and wrap assertions.
- Check locked inspection against unchanged exports and history. For edits, compare with an unchanged serialization, require only the chosen argument to differ, then reopen. Test separate 36/85 ranges, failed save, stale Apply and text edit → command edit → save → undo command with no new XUAT work.
- Disable editing to retain inspection. Restore the legacy ruler independently. Neither action undoes saved story edits. This 26 December 2026 proposal is based on source review and the linked studies. No fresh Tk, game or suite results are claimed.
