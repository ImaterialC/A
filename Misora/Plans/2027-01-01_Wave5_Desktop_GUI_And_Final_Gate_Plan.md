# Wave 5 · Desktop GUI and consolidated release gate

[Marathon rules](2027-01-01_V169_Master_Implementation_Roadmap_6Waves.md) · [Previous wave](2027-01-01_Wave4_Desktop_Core_Kernels_Plan.md) · [Final gate](#final-gate) · [Ledger](../Reviews/v169_audit/2027-01-01_V169_Master_Ledger_A_GUI_Seg01_to_Seg06.md)

2027-01-01 · Rev 5 · Misora v1.6.9 at `8ced16c5a67a` · Enter on the accepted Wave 4 checkpoint. Apply the roadmap's scope and stop rules. Cases below belong to the single final gate. This plan grants no execution authority.

## Scope and order

Use W4 owner, flush, stale and rollback contracts. Keep one `MisoraApp` root, existing MRO, late-bound host seams, `OptionsSettingsModal.CATEGORIES` and Rule 22. No Tk in `ui/ruby_layout.py` or core. Worker results carry immutable inputs, document lifetime and request identity. Only the live UI thread may publish them. Paths in the tables are relative to `ui/` except root `misora.py` and `assets/icon.py`.

### W5a · Shortcut and focus ownership

| Ledger IDs | Owners | Required behavior and negative case |
|---|---|---|
| S01-B01, S01-B03, S01-B09, S01-B10, S01-B11 | `misora.py` | Apply viewer, modal and auxiliary checks to both `_on_misora_shortcut` and `_guard_root_shortcut`. Ctrl+Shift+V in results or Raw viewer must leave AST, clipboard and journal untouched. Permit local copy and Entry/TEntry selection. ADJ-04 fixes only the lookup of `_ai_prompt_panel`. Route CSIF only to verified editable Text. Distinguish CapsLock S/Q/T from Shift commands and AltGr. |
| S01-B02, S01-B12, S01-B13 | `live_preview.py`, `kernels/box_edit_kernel.py` | Locked dialogue remains disabled through every preview transition. Reject stale and negative indices before edit. Correct exception formatting. Accumulate signed high-resolution wheel deltas, preserve residuals and honor multiple notches without negative rounding drift. |
| S01-B04 | `live_preview.py` | DESIGN under ADJ-03 and D3. Keep Split editable while typing line four. Re-evaluate on confirmed blur or explicit toggle only for the same live document and box. No focus theft, dropped text or spurious undo. |
| S01-B05, S01-B06, S01-B07 | `mixins/speaker_autocomplete.py`, `dark_menubar.py` | Never steal focus from an active workspace or auxiliary editor. Avoid nested update. Capture original focus before dismissing a previous header. On outside click preserve a new focusable target, otherwise restore the original live widget. |
| S01-B08 | `misora.py` | Apply the edited ruby base even when text was preselected. Cancel leaves selection and bytes intact. One Undo restores the selection content. |

### W5b · Two preview renderers

| Ledger IDs | Owners | Required behavior and negative case |
|---|---|---|
| S02-B01, S02-B02, S02-B11, S02-B15, S02-B16, S02-B17 | `preview_ruby.py`, `kernels/theme_style_kernel.py`, `ruby_view.py` | Compare canvas and compiled Text for [color=…], [/color], [c]hex[/c], [-] and full [/] reset. Clear both style and color stack. Keep search and selection above dynamic styles. Format mirror as base(reading), degrade nested ruby without leaking closing tags, measure bold nameplate with rendered font. Preserve underlying raw text. |
| S02-B03, S02-B04, S02-B05, S02-B06, S02-B08, S02-B09, S02-B10, S02-B18 | `theme_utils.py`, `pa01_layout.py`, theme kernel | Measure foreground against its actual surface for box clusters, card rails, compiled ruby/player, semantic labels, NGUI tags and primary hover. Include black and white fallback, 4.5 to 1 for normal text, adversarial #888888 and #7a7a7a. Use per-surface colors if no common candidate works. Bound collision search. Use one agreed panel surface for mode classification. |
| S02-B07, S02-B12, S02-B19, S02-B20 | `pa01_layout.py`, theme kernel, `assets/icon.py` | Preserve whitespace-only paragraphs and edge spaces in Box 0 metrics. Check active/inactive selection on title, subtitle, speaker and list viewers. Bind reflow once per live owner without deleting unrelated bindings. Scale fallback glyph at 16, 32 and 64 px. |
| S02-B13, S02-B14 | `ruby_view.py`, `ruby_layout.py`, `dialogue_ruler.py` | Make an oversized ruby token fully reachable without breaking graphemes. Confirm horizontal scroll origin, ruler and rendered content agree where horizontal movement exists. Avoid introducing a second scroll owner. |
| S02-B21, S02-B22 | `ruby_layout.py`, `preview_ruby.py` | Compatibility check. Retain trailing newline as an empty Text row. Preserve {0} and {playername} substitution and leave {1} literal pending a documented definition. Record the decision before changing either behavior. |

### W5c · Workspace and console

| Ledger IDs | Owners | Required behavior and negative case |
|---|---|---|
| S03-B01, S03-B10, S03-B11, S03-B12, S03-B13, S03-B14, S03-B15 | `dialogs/debug_console.py` | A transient render exception does not detach a live view. Stop prevents popout. Materialize generators once, handle empty input, recover attach failure, expose pause overflow and deduplicate initial entries by stable identity. Preserve scrolled position, follow only the tail and append incrementally where filters permit. |
| S03-B02, S03-B04, S03-B08, S03-B16, S03-B17, S03-B18 | `dual_view.py`, `mixins/all_script_view.py` | Eliminate per-card whole-document tuple construction. Prefer a stable snapshot with a reliable revision and lifetime. Prove invalidate-on-edit, structural change, Undo, Redo, reload and close before caching. If revision ownership requires core edits, hold that extension. Compare repeated ten-card scroll on the same corpus before and after, including fresh source after an edit. Use bisect lower bound without slicing. Avoid inactive population, reset requested state on split failure, clear ghost selections and restore the active caret across mode changes. |
| S03-B03, S03-B06 | `mixins/side_drawer.py`, `pa01_layout.py` | HOLD D2. If pin is retained, initial icon and state agree. Narrow then wide must preserve the chosen tab and respect manual close, pinned versus unpinned and minimum usable editor width. A cosmetic icon change alone cannot close the P1. |
| S03-B05, S03-B09 | `mixins/panels.py`, `mixins/side_drawer.py`, `mixins/bottom_dock.py`, `dual_view.py`, `subtitle_editor.py`, debug console | Keep independent selections in Box 0, source, filter, find, timing and debug entries. Disabled glossary, results and opened-files click lists ignore Shift-click without breaking normal navigation. |
| S03-B07 | Quarantine | ADJ-08. Positional Tk variable masters are valid. No cosmetic sweep. |
| S03-B19, S03-B20 | `subtitle_editor.py` | A missing original UID makes restore unavailable. Unknown filter safely falls back to all. Never substitute an unrelated row. |

### W5d · Dialogs and shutdown

| Ledger IDs | Owners | Required behavior and negative case |
|---|---|---|
| S05-B01, S05-B02, S05-B08, S05-B09, S05-B11 | `dialogs/options_tabs/ai_log_tab.py`, `dialogs/options_modal.py`, `kernels/lifecycle_prefs_kernel.py` | Failed preference save including False restores the applied state and retains a recoverable draft. Preserve drafts across all category switches. Confirm exit synchronously on save failure. Mark destruction complete only after success. Corrupt preferences cannot leave a partially applied mix of values. Preserve D5. |
| S05-B03, S05-B05, S05-B06, S05-B12 | `dialogs/continuation_warning.py`, `tier2_restore_dialog.py`, `dialogs/common.py` | Fit to monitor work area. Preserve and restore an existing live grab, including nested dialogs. Fail closed on acquisition failure, disable commit callbacks and destroy the orphan. ADJ-07 confirms AutoWordWrapDialog already builds and idles before grabbing. Address silent failure only. Disable zero-box Apply and persist tolerance and auto-insert only after success. |
| S05-B04, S05-B07, S05-B10 | `kernels/bundle_tools_kernel.py`, `dialogs/bundle_audit_common.py` | Preserve original reservation error if a tab fails to reopen. Report skipped tabs without stealing focus. Keep mutation exclusion until the writer acknowledges shutdown. Bound UI waits and prevent late callbacks or a second writer after close. |

### W5e · Translation, cache and glossary

| Ledger IDs | Owners | Required behavior and negative case |
|---|---|---|
| S06-B01, S06-B18 | `dialogs/mtl_batch_dialog.py` | Validate spinbox and construct engine before running state. Setup or start failure restores idle state. Close without a poll or cancel handle releases grab and destroys safely. A second start cannot duplicate work. Cache counts include eligible targets only. |
| S06-B02, S06-B03, S06-B08, S06-B14 | `mixins/mtl_drawer.py`, `mtl_drawer_helpers.py` | Key drafts by lifetime, stable target, context and engine. Preserve edits including deliberate clear through navigation, mode switches, transient XUAT loading and late manual responses. Show pending result separately. Reject before changing request state. Reserve and roll back pending count, revision and cancel handle safely if start fails or completion is immediate. |
| S06-B04, S06-B17 | `kernels/mtl_host_kernel.py` | Use W4 transaction rules for single Apply, selected/all and F8. Journal failure must roll back all affected state. Honor the same explicit manual override policy, preserving lock, identity and glossary gates. |
| S06-B05, S06-B06, S06-B07, S06-B15, S06-B16 | `kernels/xuat_host_kernel.py`, `xuat_cache.py` | Settle every joined callback once, including supersession. Direct kernel failure must leave loading and use a defined unavailable state. Lift an existing Import dialog before rebuilding. Preserve stale state across invalidation. Keep editable XUAT drafts until explicit discard or successful Apply. Never substitute a refreshed value silently. |
| S06-B09, S06-B10, S06-B11 | `dialogs/mtl_assistant_dialog.py` | Journal old/new segment text with resolved UID. Confirm paid engines before Fetch All. Keep engine selection local until agreed configuration commit. Cancel or failed commit cannot change global settings. |
| S06-B12, S06-B13 | `kernels/glossary_host_kernel.py` | Invalid paste index warns and returns false. Restore modified indices, UIDs, current selection and AST on failure. Reject merged LipSync mutation without a valid preimage. |

**XU003 decision.** S06-OP07 stays on HOLD under the armed-only contract. A change requires Lead approval covering save, paste, replace, replay and every caller that gates on arming, including `kernels/undo_kernel.py`. Verify generated nonce ownership, source literals, malformed and foreign markers, disarmed documents and legacy content. Do not block arbitrary bracketed text.

**Cross-checks for final QA.** Exercise Box 0 double-click, expired MeCab dispatch epoch in Dual View and bottom dock, canonical open-document aliases, clipboard after aborted copy, F8 with zero or absent UID, cancelled Assistant, missing card and failed glossary-preview grab. Track findings against the roadmap OP references separately. Use existing helper tests such as `tests/test_pa01_layout_helpers.py`, `tests/test_sub02_subtitle_workspace_ui.py`, `tests/test_glossary_desktop.py` and `tests/test_glossary_desktop_preferences.py`. Keep real Tk outside unit suites.

**Coding ends here.** Hand over the six checkpoints, residual decisions and regression cases. The following section belongs to independently authorized Chores and delivery work.

## Final gate

**One campaign after W5.** [Track 0 evidence](../Reviews/v169_audit/2027-01-01_V169_Master_Ledger_C_AutoStory_CI_Seg12_to_Seg15_Track0.md) predates the audit base. At `6ec7f0ab5e1e` Tier 2 recorded 617 passes and 6 skips, live Tk Phase 1 recorded 34/34, and one ADV sample passed. None certify this candidate. Repeat Phase 1 and close the deferred Phase 2 queue.

For every step record command or manual actions, environment, exact SHA, expected and actual result, counts and skips with reasons, evidence location and responsible verifier. Stop at the first failed required gate. Preserve evidence and mark later gates UNVERIFIED. Missing hardware or samples remain UNVERIFIED. Route failures to the owning package. A changed input invalidates dependent checks. Repeat affected gates on the new candidate, including full Tier 2 for a changed release build.

### G0 · Freeze and evidence

Reconcile all 214 dispositions, open decisions, regression case ownership and checkpoint ancestry. No unreviewed P0/P1, unknown file ownership, unexplained scope expansion or unapproved release risk. Capture status including ignored artifacts, version, input hashes, Python, dependency versions and baseline bytecode. Preserve pre-existing files. Use an isolated clean environment if necessary.

Reconcile the candidate version once under DEC-31 in root `__init__.py`. Confirm derived `core/mtl_engine.py` APP_VERSION, workflow reader and intended tag agree. Complete W0f, changelog with actual date, affected technical contracts and canonical ledger transitions. Keep pending QA explicit. Review and commit the final source and metadata delta once if needed. Record the candidate SHA. No second W5 commit for identical content.

### G1 · Local build and headless checks

Use Windows Python 3.12 with `PYTHONDONTWRITEBYTECODE=1` and `PYTHONUTF8=1`. Confirm zero repository .pyc and __pycache__ before and after. Compile all tracked Python from `git ls-files -z` in memory with BOM-aware decoding and SyntaxWarning as error, including root, tests and .github/scripts. Validate default config JSON, assets, actual doc sizes, both workflow entry points and W0 tier matrix.

```text
py -3.12 -B -W error::SyntaxWarning -m tests.run_tier --tier 2 -v
```

Confirm all 37 registered suites and expected regression cases were loaded. Count passed, skipped, failed and errored tests separately. Require zero failures/errors, investigate unexpected omissions or changed skips and document approved exceptions. Discovery alone proves no case passed. No added fixture-dependent suite.

### G2 · Windows and runtime matrix

Use disposable profiles, inputs and outputs, Windows 11 at 125% DPI and real Tk. Record display scaling, Tk build and each case individually. Run Phase 1 shortcuts from Track 0 and these Phase 2 cases.

| Area | Required observation |
|---|---|
| Keyboard and ownership | NumLock, ScrollLock, CapsLock, AltGr, Ctrl+Alt and Shift variants dispatch exactly once. Native edit and formatting shortcuts remain local. Test viewer paste denial, Entry/TEntry, AI prompt, MTL, Debug, Source, Raw, Quick Edit and Box 0 summary cut/paste. |
| Preview and selection | Locked boxes stay locked. Split line four, blur, Legacy exit and focus recovery preserve text. Check both renderers, search and Replace Next highlight, ruby dimming, selection priority, Shift+Up/Down bounds, horizontal ruler and wheel, drag lists, typing without scroll yank, theme and DPI. |
| Workspace and lifecycle | Verify Dual View borders, source freshness and scroll timings, All Script ghost selections, pin decision, menu header hops, outside click, transient console errors, modal Ctrl+F and Ctrl+wheel blocking, nested grabs and failed preferences. |
| Writes and workers | Bad delay and close before poll, late engine callback after navigation, stale cache, paid-engine cancellation, failed Apply and journal rollback, external file edits, subtitle restore and partial bulk compensation. Check AST, exact bytes, dirty state, focus, history and retry behavior. |
| Other runtime evidence | Verify W3 dashboard in a real browser and disposable reset/collect fixtures. For changed native paths include Windows MeCab and licensed ATLAS as applicable. Separate client rendering, approved real-DB checks and independent live-service evidence from local simulations. Never use live data for destructive exercises. |

### G3 · Real UnityPy copies

Hash read-only originals before and after. Use independent disposable copies with separate input, output, backup and Audit state roots under %TEMP%. Record UnityPy version, selected object identity, hash of each output and reloaded fields. Preserve all non-target objects and prove targeted recovery. Do not assert whole-container byte equality when legitimate repacking changes it.

1. ADV round-trip on `D:\CDN\shortcut\Storydata\storydata_0000012.unity3d`. Check command IDs, voices and text after reopen.
2. Movie Subtitle `D:\CDN\a\storydata\assetbundle\storydata_movie_180100301.unity3d`. Compare rows, order, timing and subtitle session restoration.
3. Non-dummy LipSync from love, shiori or gacha. Verify actual populated entries, disabled values and unrelated fields. Reject a dummy album as evidence.
4. Integrity and revert on a verified multi-segment ADV case. Reproduce the W0 sequence, check detection, repair, reopen and an idempotent second pass. A synthetic equivalent proves only the local logic. Record real game-client rendering separately. Missing fixture cannot be converted to PASS.

### G4 · Index and delivery

1. Require clean indexed Python paths. Record the generator's latest commit touching indexed sources via its actual Git pathspec. That SHA may precede HEAD. Run the commands below once the source commit exists. Inspect the diff and commit only `docs/architecture/MISORA_SYMBOL_INDEX.md` if changed. Never edit it by hand.

```text
py -3.12 -B tools/generate_symbol_index.py
py -3.12 -B tools/generate_symbol_index.py --check
```

2. Verify clean status, final diff and source equivalence through the index commit. With delivery authorization, push the single accepted Misora branch and use one PR. Record head, tested merge ref and base. Inspect Ubuntu and Windows logs for A compile, B hygiene, C actual N-4 outcome, D effective Tier 2 and E bytecode. Step C permits a PR warning. Require actual parity before merge. Resolve base movement or squash/rebase effects on indexed history before proceeding.
3. **Require release authorization before merge.** A successful headless push on main can start `.github/workflows/release.yml` automatically against its head SHA. After merge immediately clean only task-created worktrees, local branches, build outputs and temporary environments, and verify preservation of unrelated work. Confirm main SHA, strict hosted checks, workflow revision, tag target, release notes, executable asset and announcement outcome. Existing tag or skipped step is not proof of publication. Do not trigger a duplicate release or repeat an uncertain announcement.
4. Publish the dated evidence report in ImaterialC/A main with actual SHA links, results, accepted residuals, skipped checks and cleanup. Preserve useful evidence before deleting owned scratch material. If post-merge delivery fails, stop further publication, retain run IDs, reconcile tag and delivery state, and use a separately authorized corrective commit or revert. Never move a published tag.
