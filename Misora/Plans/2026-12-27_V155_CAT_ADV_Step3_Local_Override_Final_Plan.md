# v1.5.5 CAT ADV Step 3 — Local 1-box overrides

**Final implementation plan · 2026-12-27 · Ready for implementation.** Give a translator a safe way to change Size or Window for one dialogue box. On a shared source, opening the editor selects **This box only**. Changing the whole range requires a deliberate selection and consent. One Apply creates one undoable operation. The next box keeps its previous effective value.

[Lead Rev 2](./2026-12-27_V155_CAT_ADV_Step3_Local_Override_Lead_Plan.md) (`d8a64727`) governs D1–D10. [Step 2 completion](../Reports/2026-12-27_V154_CAT_ADV_Step2_Policy_Relaxation_Report.md) (`e46243e7`, PR #75) and the [three-step blueprint](./2026-12-26_V153_CAT_ADV_Commands_And_Ruler_Plan.md) (`38afb439`) supply context. All decisions stand. No product question remains open.

## Baseline and evidence

Verified remote `main@3f5568020fb9c7e9c3c7a9e08420068933e6920a`, `v1.5.4` and `ai-slices@720a2bbb0e193d4b576cfecb5194c89dc1aecce2`. The local `main` ref lagged. The working branch `feat/v154-cat-adv-editing@468d813c` and pinned main share Git tree `1d6683159e7ae649b027d5bd27dcf5ed675ea7f8`. Reviewed that tree without switching branches or touching local files in Misora. Start implementation from the pinned main commit in a clean worktree, rechecking drift first.

### What the existing engine demonstrated

Windows, Python 3.12.10, `py -3.12 -B -`. Read the three original JP bundles with `load_bundle_story`, inspected spans and Step 2 assessments, then used detached record lists at the fixed gaps below. Each case used Size 38 and Window 2 in **separate** copies. Compared `_shape`, target and next projections, and all 36/85 signatures (ID, name, args, category) through both binary and v2 serialization and parsing. UnityPy warned of fallback Unity version `6000.0.58f2`. No sample writes. Gaps are physical, zero-based indices **before** insertion. Box numbers are one-based.

| Story | Observed layout and gaps | Result |
|---|---|---|
| 7023000 · 474 records / 33 boxes | #2 Default, `41(true)` at 18, VO at 22, end 28, tap 29, next VO 32. Use 18 and 32. | #3 resolved to 23 / Normal. A separate #3 edit must refuse branch 11 at 44 before #4 even though #3 displays Default. |
| 9000003 · 500 / 30 | #6 starts a shared #6–15 range. Use 103 and 118 around span 106–110 and tap 111. | #7 resolved to 23 / Normal. Separately, #1 already has dedicated 85(3) and 36(50) before visibility and VO. Step 2 returned a single consumer for each. |
| 4015001 · 454 / 21 | #1 Default, lead at 6 before span 10–16. Native 85(3) and 36(28) at 22/23 precede #2. | One insertion sufficed. #2 remained 28 / Emphasis. |
| 4015001 | #4 inherited, lead 70 and restore 89 around span 73–85 and tap 86. | #5 resolved to 23 / Normal. Step 2 returned `branch` for the wider range on both commands. Assess local independently. |

**8/8 detached cases** preserved box and voice shape, produced the expected target and neighbor values, and preserved setter signatures in both formats. This establishes feasibility at those gaps. The new planner, every-box invariant, full bundle write, UI and game runtime remain unverified.

<details>
<summary>Input SHA-256 fingerprints</summary>

Under `D:\CDN\a\storydata\assetbundle\storydata_{id}.unity3d`

- `7023000` — `2b601d303dc5cf6909259d6987fa9fa07bb9301d7de0b4c2d6fda4e36dbfe0f2`
- `9000003` — `a4db1b0cc3991d3b06346ea26c7f0dcca58de77f658084f63e3a587c0bf92bd6`
- `4015001` — `70ddc276de3262749bb911d6061cfffcc1a8cda03822b08dbbb44a72c43dbefd`

</details>

**PA-04 feasibility.** In two disposable three-PRINT stories, inserted a continuation after #2 using the current API. An upstream 36(38) with an existing reset shifted the artificial PRINT and owned tap from (4,3) to (5,4). Adding a 36(23) reset in the other story shifted (3,2) to (5,4). `_ownership` accepted each side. Saved each registry to a temporary path keyed by SHA-256 of the serialized binary, reparsed, restored exactly one tag with the shifted link and deleted that box. Both ended with three boxes and no owned descriptors. This exercises the existing registry primitives. Host Save and Inject still need integration coverage.

## User contract and routing

D1 keeps `adv_command_editing` opt-in and all current structural safeguards. No `QUALIFIED_TRANSITIONS` or client gate. Offer canonical ASCII Size 4–100, retaining live presets `18, 20, 23, 28, 30, 32, 38, 40, 45, 50, 60`, and Window 1 Normal, 2 Feeling, 3 Emphasis. Exclude the parsed current value. An existing valid out-of-picker Size stays current-only.

| Source or condition | What the editor offers |
|---|---|
| Clean Default (D2) | Local only, no radios. Describe insertion and “restore default 23” or “restore default Normal” when a restore is needed. |
| Valid dedicated setter (D4) | Step 2 in-place only, no radios. “Apply to box #N”. A failed replacement check never authorizes stacking. |
| Shared setter (D5) | Show “This box only (#N)” and “Shared (#first–#last)”. Default to local whenever eligible. Shared edits retain Step 2 range proof and explicit consent. |
| One scope blocked | Disable it with its own reason. A locked sibling blocks Shared alone. If only Shared works, require explicit selection before consent. Never silently expand scope. |
| Target locked, artificial or immediately followed by an artificial box (D5–D6) | Refuse editing. Use `continuation` for either PA-04 case. Enforce at routing and revalidation so no alternate action bypasses the refusal. |
| Unknown, invalid, mixed or unsafe | Keep details available with the specific reason. No mutation. |

Derive dedicated vs shared from the unanimously resolved source’s `first_box` and `last_box`. [Step 2 assessment](https://github.com/ImaterialC/Misora-Editor/blob/3f5568020fb9c7e9c3c7a9e08420068933e6920a/core/adv_edits.py#L162-L225) can return no target on a lock, branch or coverage failure. Preserve that assessment for replacement and compute local availability separately for Default and shared sources. Give the menu, field activation, summary and Apply the same scope information.

## 1. Prove the splice in core

Keep `core/adv_edits.py` pure stdlib under Rule 22. Add `assess_local_adv_override(doc, index, command, *, locked=(), clean=True, trusted=True, bundle=True)` and `plan_local_adv_override` with immutable target and proposal data. Keep existing replacement entry points intact. Capture active box index/UID, segment UIDs, command, source identity or Default, prior parsed value and restore token, gap indices, active neighbors and omission reason. Use the same proof for preview, commit and replay.

### Preconditions and placement

1. Require a clean, trusted `StoryDocument`, in-range strict integer index, unlocked target, strict integer command 36 or 85, unique integer UIDs across all records including removed ones, well-typed IDs, names, categories and list of string args. Verify unique segment ownership, active object references and nonempty target made entirely of `6 print` with at least two args. Exclude legacy `35 tag`. Check target and next segments for `_pa04_continuation`.
2. Use [the live resolver](https://github.com/ImaterialC/Misora-Editor/blob/3f5568020fb9c7e9c3c7a9e08420068933e6920a/core/adv_commands.py#L273-L327). Require complete, unbranched, resolved target segments with exactly one common setting for this command, including the all-absent Default case. Check row, UID, ID, args, parsed value and `_valid` against the active source. Restore the exact valid source token, including `050` or `101`. Default alone synthesizes `23` or `1`. Reject unchanged numeric values and malformed or noncanonical new input.
3. Use [`_get_box_record_span`](https://github.com/ImaterialC/Misora-Editor/blob/3f5568020fb9c7e9c3c7a9e08420068933e6920a/core/story_ast.py#L498-L520) for inclusive physical spans. Validate segment and VO membership and ordered, nonoverlapping spans before trusting indices. The helper has a fallback at zero. Scan active rows only, keeping physical coordinates. [Rebuild](https://github.com/ImaterialC/Misora-Editor/blob/3f5568020fb9c7e9c3c7a9e08420068933e6920a/core/story_ast.py#L349-L405) treats 36 as a breaker and can clear pending voice. Place the lead at or before the first owned VO/PRINT. Match numeric IDs since names can be aliases.
4. Reject any active 7/8/11 before target start. From start minus one back through previous end plus one (or zero), stop on 10 TOUCH. Use the nearest 41 with exactly one case-insensitive `true` argument before that stop, otherwise use target start.
5. Scan the **whole** open interval between target end and next start for 7/8/11, even past a setter. Refuse `branch` if present. At EOF check the whole suffix and, if clear, omit the restore (D3), showing “last box — no restore needed”. Otherwise the first same-ID setter in the gap suppresses the restore if valid. Refuse `boundary` if invalid. Describe an existing reset distinctly.
6. If still needed, start just after the first active 10 in the gap or at end plus one. Restore before the first qualifying 41(true) from there, falling back to next start. For each insertion retain the previous/next active UIDs or null at an edge. Never split an owned synthetic tap from its continuation on either side.

### Detached proof and record identity

Use [`Record`](https://github.com/ImaterialC/Misora-Editor/blob/3f5568020fb9c7e9c3c7a9e08420068933e6920a/core/story_ast.py#L227-L246) with `(36, "cmd_36", [token], "Other")` or `(85, "cmd_85", [token], "Other")` (D7). Deep-copy records and removed membership onto a detached document. Splice restore first, then lead using the original gaps. Rebuild once. Keep Step 2’s [strict simulation](https://github.com/ImaterialC/Misora-Editor/blob/3f5568020fb9c7e9c3c7a9e08420068933e6920a/core/adv_edits.py#L115-L160) unchanged.

- Demand exact `_shape` equality across all boxes, including UID, kind, speaker, voice cue, voice record UID and ordered segment UID/text pairs. Apart from the declared insertions, preserve every record and removed membership.
- Run `_ownership` on both sides. Require identical tag UIDs and breaker→owner links, valid leading ownership, active adjacency for every owned tap, intact bundle PRINT roles and no unsafe physical/active offset. Compare [both descriptor lists](https://github.com/ImaterialC/Misora-Editor/blob/3f5568020fb9c7e9c3c7a9e08420068933e6920a/core/continuation_box.py#L382-L437) after adding `count(gap <= old_record_idx)` to each original physical index. Compare every other field exactly, including box indices, kind, speaker, text digest, extras and breaker owner. Allow downstream shifts by one or two. Never infer chains.
- Reproject by box, segment UID and command. Every target segment must see the lead UID and exactly the requested token. A same-ID setter between the chosen 41 and PRINT can shadow the insertion. Refuse that candidate. For every other segment preserve this command’s effective value (Default 23/1), preserving invalid and uncertain states distinctly. Keep branch/unresolved flags and every other `TRACKED` setting’s presence, UID, args and value unchanged everywhere. Compare by command because tuple ordering can change. Ignore physical row and derived consumer range shifts in semantic comparisons.
- [Apply re-plans by equality](https://github.com/ImaterialC/Misora-Editor/blob/3f5568020fb9c7e9c3c7a9e08420068933e6920a/misora.py#L10060-L10081). Fresh UIDs on every assessment would invalidate a correct preview through `projected`. Use deterministic, collision-free temporary IDs supplied explicitly for detached previews. Allocate real unique IDs once after revalidation, repeat the proof with them and journal exactly those IDs. Never serialize preview IDs.

## 2. Make Apply, Undo and Redo atomic

### Host transaction

Keep mutation in `MisoraApp`. Preserve the single Tk root, mixin order, UI import boundaries and [existing facts and flush](https://github.com/ImaterialC/Misora-Editor/blob/3f5568020fb9c7e9c3c7a9e08420068933e6920a/misora.py#L9971-L10036). Require exact opt-in, active story Dialogue page, matching path, entry, document, lifetime, baseline and journal, stable widget owners and no stale/raw-replaced, Box 0, subtitle, continuous, preview, raw or batch context. Maintain the existing trust contract. A zero return from `restore_artificial_box_tags` can also mean no matching entry. It proves no parent chain.

1. Let the UI pass explicit scope to `_adv_propose`. Preserve omitted-scope Step 2 replacement for [existing callers](https://github.com/ImaterialC/Misora-Editor/blob/3f5568020fb9c7e9c3c7a9e08420068933e6920a/tests/test_bugfix_w1b_replace_undo_save_kernel.py#L1124-L1145). Extend the proposal type or explicitly accept both types. Preserve token slots `[3:5]` for document/boxes identity and all current epoch/path/entry/lifetime, locks, snapshot, removed, font and scaling checks. Bind scope, target and gap proof to equality. Keep source sharing distinct from the selected operation.
2. Require identity with `_adv_pending`, prevent reentry via `_adv_busy` and require `_adv_consent is proposal` only for range replacement. Flush Quick Edit, speaker and dialogue. Re-read facts, pending, consent and re-plan the same scope and value. Reject any drift. Never undo legitimate typing committed by the flush.
3. After the flush, capture rollback state and prepare one `DocumentRecordsDelta` with independent pre/post snapshots, unchanged removed sets and the local payload below. Under the existing journal locking discipline preserve both stacks, revision and `_last_active_file`, including redo and a potentially evicted oldest operation. Preserve document/entry dirty flags including key absence, `_adv_outstanding`, records, removed state and original boxes and `break_char`.
4. Splice the proved records into the live list, rebuild and verify against the proved outcome before marking dirty. Call `record_native_adv` once, then `_evaluate_checkpoints_for_op`. Restore model and history together on any failure through checkpoint evaluation. Retain original references for recovery if rebuilding itself throws. Clear stale projections, release busy state in `finally` and refresh inspector/raw/ruler/overflow after success. A refresh error must never republish an operation.

### Journal and replay

D9 selects a separate optional `native_adv_override=None` appended to [`DocumentRecordsDelta`](https://github.com/ImaterialC/Misora-Editor/blob/3f5568020fb9c7e9c3c7a9e08420068933e6920a/core/undo_journal.py#L101-L119). Preserve `native_adv=(lifetime, target, argument)` exactly. [`record_native_adv`](https://github.com/ImaterialC/Misora-Editor/blob/3f5568020fb9c7e9c3c7a9e08420068933e6920a/core/undo_journal.py#L365-L377) accepts exactly one well-formed variant, standalone only. Reject both-set, malformed or empty native payloads before mutation. Both absent still denotes an ordinary records delta outside this API.

`native_adv_override = (lifetime, target, inserted_specs)`. Each immutable spec is `(insert_idx, uid, cmd_id, cmd_name, category, arg_str, prev_active_uid_or_None, next_active_uid_or_None)`. Store in ascending original-gap order. Positions and neighbors refer to the residual document without either inserted record.

- Teach both history handlers’ raw guards and native success paths about both variants. Dispatch local in [`_apply_delta`](https://github.com/ImaterialC/Misora-Editor/blob/3f5568020fb9c7e9c3c7a9e08420068933e6920a/misora.py#L13792-L13836) before tuple unpacking or generic whole-document replacement. Verify path/entry, active document, lifetime **identity**, raw/batch safety, unique IDs, target identity and payload consistency. Applying specs to old must explain new exactly, including unchanged removed membership.
- `replay_local_override_matches` checks ordered active `(uid, cmd_id, cmd_name)` against old on Redo and new on Undo. Verify physical gaps against active neighbors, tombstones and command/control data. Reject structural drift, moved pairs, altered restore tokens, malformed links or an inactive UID collision. Allow unrelated text-only changes that preserve shape and ownership across the replay. Check `old_removed_records == new_removed_records` and the residual structural sequence again after removing the specs. Prove the splice on detached **live** data in the appropriate direction, comparing residual to inserted state.
- **Undo** requires each inserted UID active exactly once at its expected position with exact name, ID, category and single arg. Remove just those records in descending position order. Require the residual sequence to match old. **Redo** requires both proposed IDs (or the lone ID) absent everywhere. Insert clones with the recorded UIDs at verified original gaps, high first. Rebuild and validate. Preserve live `_modified_boxes`, `_modified_box_uids`, locks, original JP, sync manager, selection and unrelated text.
- History pop already moves the operation. [Undo success](https://github.com/ImaterialC/Misora-Editor/blob/3f5568020fb9c7e9c3c7a9e08420068933e6920a/misora.py#L13448-L13461) and the analogous Redo currently evaluate checkpoints after the guarded delta loop. Put local evaluation inside the rollback boundary, once. On failure restore model and dirty state, then use the existing failed-pop restoration exactly once. Verify both stacks and revision. Avoid double-reversing a local delta that has already been rolled back.

## 3. Separate save classification, dirty state and field badges

### XUAT

Generalize [`command_only`](https://github.com/ImaterialC/Misora-Editor/blob/3f5568020fb9c7e9c3c7a9e08420068933e6920a/core/adv_edits.py#L71-L108) on active snapshot tuples. Require nonempty `before` and different ordered sequences of `r[1:]`. Strip from **both** sides only strict integer IDs 36/85 passing `_valid(id, name, args)`. Compare the remaining ordered `(id, name, category, args)` tuples exactly. Keep malformed setters in the comparison. This covers replacement, +1/+2, removal after Undo and valid-only reorder. UID-only churn returns false. This classifier never grants editing permission.

Keep [`on_save`](https://github.com/ImaterialC/Misora-Editor/blob/3f5568020fb9c7e9c3c7a9e08420068933e6920a/misora.py#L11822-L11840) comparison after widget sync and before replacing the baseline. Suppress speculative XUAT sync for native-only change or existing uncertain-baseline fallback only when both modified boxes and pending modified UIDs are empty. Preserve real translation work, retries, sync bindings, backups, atomic writes and stale-file checks. Exercise active Save, inactive `_save_document_entry` and `_inject_document_entry` separately. Re-register PA-04 against actual output SHA-256, including Inject destination. Keep the open document’s checkpoint key and existing source fingerprint/divergence semantics. Surface registry-write failures separately from primary write success.

### Saved comparisons (D8)

Add `saved_box_effective_values(doc)` returning immutable `(first_segment_uid, size, window)` rows. For each field independently resolve clean Default to 23/1, valid unanimous explicit to its integer, and Mixed, Unknown or Invalid to `None`. Treat absent/ambiguous identity as unavailable. Never compare formatted strings or row offsets.

Initialize the third map alongside the existing two in `MisoraApp`. At [`_record_saved_checkpoint`](https://github.com/ImaterialC/Misora-Editor/blob/3f5568020fb9c7e9c3c7a9e08420068933e6920a/misora.py#L7185-L7219), stage `_adv_baselines`, `_adv_saved_sources` and new `_adv_saved_effective` together by resolved path on open, reload and successful saves. Publish all three only after successful capture, invalidate together on capture failure, separate UI refresh failures, and clear together on close and close-all. Preserve checkpoint fingerprints as dirty authority.

In [`AdvInspector`](https://github.com/ImaterialC/Misora-Editor/blob/3f5568020fb9c7e9c3c7a9e08420068933e6920a/ui/adv_inspector.py#L263-L290) mark a field when known effective values differ **or** a current, identified pre-existing source of that command has changed saved args. Keep effective changes separate from the changed-source UID set. [Details](https://github.com/ImaterialC/Misora-Editor/blob/3f5568020fb9c7e9c3c7a9e08420068933e6920a/ui/adv_inspector.py#L492-L511) dereference `originals[uid]` and a new UID has no saved row. A new source alone proves neither a change nor an unavailable effective comparison. Handle Undo back to a setter-free Default too.

Example — overriding #13 from 23 to 38 shows `38* · Script · Unsaved`. The restore can make #14 display `23 · Script` without a star. Save clears the marker. Undo after Save marks #13 against the new checkpoint. Redo clears it. Editing back after reopen updates a dedicated setter in place. Never detect or delete presumed pairs after reopen (D10).

## 4. Fit both scopes in the inspector

Use [the existing inline editor](https://github.com/ImaterialC/Misora-Editor/blob/3f5568020fb9c7e9c3c7a9e08420068933e6920a/ui/adv_inspector.py#L96-L133). Add a mutually exclusive scope group before the picker. Keep the summary, scrollable forecast, confirmation and actions. Present radios vertically when narrow, wrap summaries and disabled reasons to actual available width, and use existing [panel styles](https://github.com/ImaterialC/Misora-Editor/blob/3f5568020fb9c7e9c3c7a9e08420068933e6920a/misora.py#L3172-L3241). Keep consent visible only for selected Shared. Show the affected range in shared forecasts and identify the displayed preview as the active box.

Recompute choices and forecast on scope change. Clear pending consent on any value, scope, target or eligibility change. Cancel stale edits on navigation, relock, reload or document switch. Preserve keyboard activation, Escape, focus travel and wheel behavior. Schedule `_align()` after every visibility or wrapping change, including consent, and invalidate any width-only layout cache that skips height changes. Measure [Dual View spacer](https://github.com/ImaterialC/Misora-Editor/blob/3f5568020fb9c7e9c3c7a9e08420068933e6920a/ui/dual_view.py#L297-L325) against packed inspector, ruler, fallback and padding after idle.

The current Windows probe reported 96 system DPI. New radios do not exist on the pin. Narrow 125% rendering, focus, contrast and clipping require live verification on the implementation.

## 5. Verification and delivery order

Implement core and detached proof first, then journal and host, checkpoint/save handling and UI. Land them together behind the existing option. Extend these existing suites without changing the 43-suite hosted list. Keep the old Step 2 assertions and explicitly choose Shared in UI tests that previously assumed immediate consent.

| Suite under `tests/` | Required evidence |
|---|---|
| `test_stab_w1_05_ast_voice_span.py` | Both commands, all four JP layouts above as portable minimal cases, VO/no VO, multiple PRINTs, visibility true/false, tap stop, removed rows, shadowing, missing spans, invalid boundary, branch after reset and at EOF, valid reset omission, clean EOF, locks, dedicated routing, raw prior tokens, no-op and domain limits. Assert all-box semantics and binary/v2 shape. Cover classifier insertion/removal, aliases, malformed changes, UID-only churn and mixed text. |
| `test_bugfix_w1b_replace_undo_save_kernel.py` | Update manually bound host fixtures. Retain three-value unpack. Exercise stable preview, stale state, consent substitution, +1/+2, exact UID Undo/Redo, unrelated text, structural/tombstone drift, wrong lifetime, tampering and repeated in-place edit. Inject rebuild, publish and checkpoint failures including capped history and nonempty redo. Check all maps, dirty state, neighbor badges, pending XUAT work, save failures, inactive Save and Inject. |
| `test_pa04_headless_contract.py` | Target and next continuation refuse. Verify downstream +1/+2, leading and optional trailing owned taps, unsafe splits, actual temporary output hash, registry save, binary reopen, tag/link restore and deletion. Add wrong SHA and descriptor tamper controls. Preserve existing Step 2 rejection. |
| `test_v154_adv_live_tk.py` | Native Windows, narrow Dual View at 125% and 768p, Dark and Light. Verify default Local, explicit Shared consent/reset, unavailable scopes, locked sibling, dedicated and Default paths, Apply/Undo/Redo/Save, no neighbor star, keyboard and unclipped controls. Measure spacer after idle and enabled text contrast ≥4.5:1. Record DPI and actual dimensions. |

1. Run focused headless modules with `py -3.12 -B -W error::SyntaxWarning -m unittest -v` plus their dotted module names. Run the live Tk module separately on Windows. Repeat the pinned JP cases through the implemented planner on disposable copies. Exercise actual bundle save/reopen and v2, with protected input hashes unchanged.
2. Mirror [ci-headless](https://github.com/ImaterialC/Misora-Editor/blob/3f5568020fb9c7e9c3c7a9e08420068933e6920a/.github/workflows/ci-headless.yml) steps A–E on the delivery head in a clean tree (zero bytecode before and after). Separately check in a fresh process that importing `core.adv_edits` loads neither Tk nor UnityPy under Rule 22. Record exact commands, environment, counts of passed, skipped, failed and errored tests, and pre/post bytecode inventory. Report local, live Tk and hosted results separately. Require exact-head CI evidence. Leave unrun gates explicitly unverified.
3. Set root `__init__.py` to `1.5.5` once for the code change under DEC-31. Keep public release status separate. Update [DEC-08](https://github.com/ImaterialC/Misora-Editor/blob/3f5568020fb9c7e9c3c7a9e08420068933e6920a/docs/project/DECISIONS.md#L15) and [Technical Spec](https://github.com/ImaterialC/Misora-Editor/blob/3f5568020fb9c7e9c3c7a9e08420068933e6920a/docs/specs/TECHNICAL_SPEC.md#L54-L59) in the same delivery to narrow Step 2’s insertion prohibition to this proved exception. Reconcile merged v1.5.4 candidate wording in `PROJECT_STATE.md` (≤15,360 bytes), `docs/project/MILESTONES.md` and the current `CHANGELOG.md` section. Record Step 3 status truthfully and optional game checks in `docs/project/MANUAL_QA.md`. No live-game merge gate.
4. After indexed source stabilizes, run `py -3.12 -B tools/generate_symbol_index.py` and its `--check` mode per N-4. No additional version bump for index or docs. Keep `core/story_ast.py`, `core/word_wrap.py`, icons, ruler steps 57/60/67/72/96/115/144, five Options categories, mixin locks MOD-06/07/10/11, CI suite list and held Story CLI untouched.
5. **Rollback** — disable native editing for immediate containment. Revert the feature delivery and synchronize index and docs if necessary. Session Undo can remove exact inserted records before close. For persisted content use a verified backup, preserving the corresponding registry and unrelated translations. A code revert cannot identify saved pairs.

This publication changes only the plan in `ImaterialC/A`. No Misora implementation, version bump, suite execution, PR or release is part of this planning pass.
