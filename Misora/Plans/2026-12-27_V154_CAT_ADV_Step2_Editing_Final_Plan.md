# Misora v1.5.4 · CAT ADV Step 2 implementation plan

27 December 2026 · Final audit of the [Lead proposal](2026-12-27_V154_CAT_ADV_Step2_Editing_Lead_Plan.md) · Plan approved on 27 December 2026

Translators should be able to change an existing story Size or Window once, see exactly which boxes depend on it, undo it as one edit and save without touching an unrelated translation. **Keep editing off by default.** The decisive safety property is that the program can account for every consumer of the original command before offering Apply.

**Approval scope.** The user approved the [final plan at 428bc61](https://github.com/ImaterialC/A/blob/428bc6137fb8f4927be7b9e27967508fcc783bb9/Misora/Plans/2026-12-27_V154_CAT_ADV_Step2_Editing_Final_Plan.md), including the narrow amendment below. The source [DEC-08][dec] still authorizes inspection only. Implementation and release remain separate decisions. The [approved blueprint](2026-12-26_V153_CAT_ADV_Commands_And_Ruler_Plan.md#2-ship-existing-command-edits-independently) requires client qualification before enabling each case. Keep unqualified cases view-only even when the preference is true.

> **DEC-08 addition approved in this plan**
> In clean story Dialogue page view, an explicit, persisted opt-in may enable replacement of argument zero on one existing, qualified, single-argument 36 or 85 source. Require proven full reach, all box locks respected, explicit consent for shared changes and one reversible operation. Preserve the Step 1 measurement model and all other mode restrictions. No native insertion, deletion or automatic restoration is authorized.

## Executive review

| Lead question | Finding and disposition |
|---|---|
| 1. Can we reuse record Undo unchanged? | Reuse one `DocumentRecordsDelta` with an explicit native variant. The generic replay restores snapshots and rebuilds unrelated state. Leave modified-text snapshots unset and preserve **live** retry, lock, JP and selection state. Compute dirty and per-field stars separately. |
| 2. Where can a command cause XUAT writes? | Both active writers converge on one current-box fallback. Decide from the pre-save content difference after widget sync, then suppress that fallback for command-only edits. Inactive Save and separate Inject already select modified boxes. All successful checkpoint routes need the new baseline. |
| 3. Does PA-04 survive a new file hash? | Normal writers attempt to register the new SHA. Registration can fail, deleted rows can shift descriptor offsets, and some reloads bypass tag recovery. Require ownership and serialized-position checks plus a real temporary save/reopen test. |
| 4. Can first and last establish scope? | Ordered, well-formed ownership implies contiguous consumers in a linear interval. Bounds cannot prove full box coverage or branch safety. Check all segments, the prefix and the setter’s entire lifetime, including a branch after the last PRINT. |
| 5. Does the settings patch fit? | Keep five categories. The proposed focus keyword would raise `TypeError`. Reuse the returned modal, scroll the body, stage on the page, and use one checked preference write outside theme preview. |
| 6. Which values? | Keep nine Size presets and three Windows as a ceiling. Show a valid off-list Size as current-only. Generate no arbitrary integers. Filter destinations by client evidence. |
| 7. What proves completion? | Static inspection can establish record identity, order and projected reach. The Lead’s JP `2102099` is a **negative** case. Use `9000003` for the positive case and verify playback separately. No client result is claimed here. |

## In scope

- One application preference and one inline editor in clean story Dialogue, including Dual View. Both direct access and the menus use the same eligibility and host commit path.
- One existing, single-argument `36 TEXT_SIZE` or `85 CHANGE_WINDOW` per Apply. Shared changes require explicit consent. All other native fields stay inspectable.
- Per-source comparison with the saved story, atomic history, PA-04 integrity and protection against unintended current-box XUAT sync on active bundle and v2 saves.
- Target `1.5.4` if the next code merge is still based on `1.5.3`. Reconcile any intervening merge first. Auto Story stays held for Mimi despite the [roadmap][state].

**Deferred.** No Step 3 insertion, deletion, local override, synthetic restore or branch interpreter. No automatic fixes in Raw, wire map or serializer changes, wrap changes, ruler recalibration, Legacy inline changes, CLI, `story.bat`, new settings category, icon work or general save/undo rewrite. The existing Raw workflow remains separate.

## Evidence and reproducible examples

Audited [Misora main][src] at `6581892c9d6a16bc524d518f9e5043fe1b07d3e2`, root `__version__ = "1.5.3"`. Remote `ai-slices` advertised `1dc6cdedb41c356849756f434f4f95d16e23c794`. The local tracking ref was older (`7ab7357f`). All source conclusions refer to main. Verified the supplied A documents against their pinned Git blobs. The Lead draft is `56d7f757179ccc37d4eb3d5f9670516be9fa051a`, the blueprint `38afb439622af3dcfb5d5aa2fc35f35bf24c6df4` and the [Step 1 report](../Reports/2026-12-27_V153_CAT_ADV_Ruler_Step1_Verification_Report.md) `9182bb5ba63549085b29e5fc09896fbefb129ed7`. The [93-bundle study](../Research/2026-12-26_ADV_Commands_And_Resize_Formula_Research.md) supplies observed values and model limits.

**Fresh read-only probe.** Windows, Python 3.12.10, `py -3.12 -B -`, bytecode disabled, UTF-8 output. Read JP `D:\CDN\a\storydata\assetbundle\storydata_<id>.unity3d` with `load_bundle_story`, compute SHA-256 from file bytes, enumerate records and controls, collect every box with a segment whose `get(id).row` matches the setter in `resolve_document_adv_state`, inspect `field(id)`, dispose each Unity environment in `finally`. Ten IDs examined, including 5222411, 9501105, 3022001, 3022003 and 3017003 in addition to those below. UnityPy reported fallback version 6000.0.58f2. No mutation, round-trip, Tk session or client playback. Brackets use zero-based physical record indices as in Details. Box numbers start at one.

| JP fixture | Actual observations | Use in verification |
|---|---|---|
| 2102099 | 1,416 records, 97 boxes. CHOICE [662], TAG [663], Window 3 [856], Size 50 [857], ID 88 [858], PRINT [864] in #58, restores 1 [867] and 23 [868]. Both fields Unknown. | The blueprint’s one-based row 858 is [857]. The sticky branch precedes even these new setters. Refuse both edits. Use an isolated branch-free sequence to test the intended 50 → 23 forecast. |
| 9000003 | Branch-free. Window 3 [6] and Size 50 [7] feed #1, restores [16]/[17] feed #2. [93]/[94] feed #6–15. [497]/[498] have no consumers. | Primary single and shared candidates. For [7] → 23, Emphasis remains and the ruler stays reference-only. Protect the restores. No editor for unused setters. |
| 3012001 | Size 60 [919] feeds #63, Size 23 [930] feeds #64–77. | Large preset and shared restore. Open from the middle and lock the first or last consumer. |
| 3001001 | Window 2 [277] feeds #21–23, Window 1 [315] feeds #24–57. | Feeling and long shared Window. Verify the impact ends before the next setter. |
| 4015001 | Size 28 [23] feeds #2, Size 23 [40] feeds #3–10, CHOICE [196], TAG [197]. | First range closes before control flow. Refuse the second even if the last projected PRINT looks safe. |

<details>
<summary>JP file SHA-256 pins for the main reproduction cases</summary>

```text
2102099  7dd936e03ff3ef3615e55695250d9fd3b1f780a0442bda2c1f8fa54d52b4797f
9000003  a4db1b0cc3991d3b06346ea26c7f0dcca58de77f658084f63e3a587c0bf92bd6
3012001  ce9d298fe44bff354ef4a552c42f4fd23967e0c02f935147e2994010d16d1af6
4015001  70ddc276de3262749bb911d6061cfffcc1a8cda03822b08dbbb44a72c43dbefd
3001001  0bc1fc120d9a5eccbbea9ed6ea5689489678179930d114591cbec9ab830b03bf
```

</details>

## 1 · Prove the command and its reach

### Pure planner

Add `core/adv_edits.py`, export through [core][core] and wire both script and package host imports. Keep Rule 22. Use frozen values with tuples of primitives. No UI, environment, registry I/O, history, writes to the caller’s document or mutable model references. Keep the [Step 1 resolver][resolver] authoritative for field state. Use an explicit two-ID edit allowlist, since `TRACKED` includes several other commands.

| Interface | Required result |
|---|---|
| `assess_existing_adv_edit` | Return `AdvEditAvailability` with a stable reason code, display context such as the offending box, and an optional `AdvEditTarget`. Accept a document snapshot, active index, field, lock set, mode and qualification facts. Cached projection is a display hint only. |
| `AdvEditTarget` | Include active box UID/index, source UID, physical row, ID, original argument tuple and parsed value, next boundary or EOF, ordered box indices/UIDs and ordered segment UIDs per box. Derive first, last, count and shared status. |
| `plan_existing_adv_edit` | Reassess, validate destination, return an immutable proposal or a reason. Bind the target, host context token, value, derived decimal argument and projected post-edit `BoxAdvState`. Keep localized forecast text in the UI. |
| Private simulation | Copy records including dynamic tags and removed UID set, rebuild a detached story with the normal model path and resolve it again. Compare invariants below. Return detached evidence for the host. Replace the Lead’s live-mutating core helper. |

**Values.** Match [Step 1 parsing][parse] for an existing Size, one ASCII decimal string in 1…2147483647, leading zeros allowed. Preserve the original spelling until an actual change. Window must resolve to 1 Normal, 2 Feeling or 3 Emphasis. Malformed, zero, signed, fractional, whitespace, Unicode digits, overflow, missing and multiple arguments are view-only. Display a valid existing 20 or 35 as e.g. `35 (current only)`. Offer a transition from it only when qualified. Undo can restore its exact token. No implicit conversion to the nearest preset.

Generate Size only from `23, 28, 30, 32, 38, 40, 45, 50, 60` and Window only from `1, 2, 3`. Validate exact integer types for IDs, indices and candidates, reject booleans and numeric aliases. Reject numeric equality including `"023" → 23`, derive the decimal string in trusted code, and reject inconsistent proposals even from non-widget callers.

**Qualification policy.** Maintain one reviewed, immutable set of supported transitions in the planner, keyed by field, source and destination values and the lifetime/context cases actually verified. Record the supporting client evidence in the verification report. Apply the same filter to the menu, picker and commit. If the filter leaves no alternative, show the current value in Details and explain that no replacement has been verified. Tests can inject a synthetic policy into the pure planner. A user preference cannot extend the production set.

### Impact algorithm

Use [official numeric semantics][ids] for scope. For example, [legacy AST names][legacy] label 7, 8 and 11 as `bgm`, `se` and `wait`. ID 35 has the opposite problem. Its legacy `tag` can create a box, while the official label is SHAKE_TEXT. Restrict initial positive cases to validated ID 6 PRINT consumers. A legacy-only narration in reach stays view-only until qualified.

1. Require an active story box with owned segments. Verify active record order, unique identity, membership and a valid projected owner for each relevant PRINT in both directions. Check removed rows by UID, stale segment pointers, duplicate UIDs, empty boxes, out-of-order or duplicate owners and orphan PRINTs. Ambiguous identity blocks. Recompute with the authoritative live document on Apply.
2. Require every segment in the active box to identify the **same explicit source** for the chosen field. No default, Unknown, unresolved, mixed, malformed or missing source. Equal values from two setters are mixed. Verify the exact live row, UID, integer ID and raw arguments. Check record role too. The [v2 and box model][ast] can represent conflicting names such as `tag#36` or `voice#85`. Accept established nonstructural forms including `situation` for 36 and unambiguous `cmd_36` and `cmd_85` forms. Reject structural contradictions. Never infer editability from the localized label.
3. Scan active records. Any preceding 7 TAG, 8 GOTO or 11 CHOICE poisons certainty even with a later explicit setter. From the target through the next valid, unambiguous **same-ID** setter, exclusive, or EOF, reject any of those controls, including between setter and first PRINT or after the last PRINT. Reject a malformed or ambiguous overwrite as an uncertain boundary. Visibility, a different field, a box break and PA-04 hazard lists cannot establish a reset. A control after a proven overwrite alone does not taint the closed range. This is a conservative linear model with no proof of arbitrary jumps.
4. Compare consumers obtained by scanning that interval with every projected segment referencing this exact source. On valid monotonically grouped PRINTs their box indices are contiguous. Assert equality, nonempty ordered coverage, no gaps and no partial boxes. [Box construction][boxes] treats 36 as a breaker, while 85 can split a box’s effective setting. A partly covered first or last box blocks the whole change, including from a fully covered middle box. Ambiguous legacy tag 35 segments require evidence of real ownership before inclusion. A separate field’s value can limit the ruler without making the chosen source ambiguous.
5. Evaluate [`is_box_locked`][locks] for **every** consumer, including earlier boxes, taking UID and index protections together. Report the first offending box and count. Apply the PA-04 checks in section 5. Missing trust or qualification produces a specific view-only reason. Do not silently shrink the proposed range.
6. Stage the replacement and verify that only the target’s argument zero changes. Compare record sequence, UID, ID, name, category, all other args, removals, dynamic tags, box identities, segment order, kind, speaker, voices, text, break characters, continuation ownership and scope. Confirm the other field, downstream restores and all unaffected settings survive. Fail closed on exceptions.

## 2 · Give the translator one predictable editor

### Permission and settings

Keep the existing five [Options categories][options] and singleton Toplevel. Initialize `MisoraApp.adv_command_editing` to false, load top-level `misora_config.json` via `raw.get("adv_command_editing") is True` and serialize a real boolean on every [preference save][prefs]. Missing, malformed, null, 1, strings and containers stay locked. Add a keyword-only optional candidate to `_save_user_prefs` alongside existing overrides. `None` means use committed state. Reject invalid overrides.

```text
Appearance & Customize                         [scrolling body]
  Native ADV commands
  [ ] Allow editing Size and Window in story dialogue
      Applies to all open stories. A command can affect several boxes.
      Box locks still apply.
──────────────────────────────────────────────────────────────
  (inline error if needed)             [Cancel] [Apply & Save]
```

- [`_open_options_dialog`][drawer] accepts only a category. Call it with `"appearance"` and use a guarded `focus_adv_editing()` on its returned modal after layout. Reveal and focus the checkbox. If Appearance is already open, refocus it without rebuilding. `show_category` currently recreates even the same Appearance page. Add an idempotent path. A real page departure, Cancel or WM close drops the pending checkbox, traces, callbacks and stale widget references. Re-entry reads committed state.
- Make the group page-local. Exclude it from appearance collection, preset selection, Reset Defaults and Live Preview traces. Reserve the footer before packing a width-tracking scrolling body. Follow the [MTL scroll pattern][scroll], scope wheel handlers, support keyboard reveal and clean up on rebuild. Keep errors and both actions reachable at 768p and 125% scaling.
- [`_apply_appearance`][applyappearance] mutates live prefs/theme and `apply_and_save` currently toasts and closes unconditionally. [Theme application][theme] already redraws UI and ignores save success. Keep its signature and existing callers. At Apply prepare appearance with `save=False`, then call `_save_user_prefs(silent=True, adv_command_editing_override=candidate)` **once**. Guard double submission. Only after durable success publish the flag, invalidate stale permission tokens, refresh inspector and ribbon again, toast and close. A later cosmetic error cannot reverse a successful write.
- On false or exception retain prior permission, restore committed appearance keys and theme even with Preview off, preserve unrelated settings, leave staged controls for retry and keep the modal open. A failed relock says “Could not save. Native ADV editing remains enabled.” Never discard a draft due solely to a failed relock. Ensure unrelated immediate saves from Paths, MTL or other pages cannot serialize preview-only appearance or the draft flag. Restore preview before leaving Appearance or serialize the committed appearance during preview. Check [close handling][closemodal] and other overrides.
- A successful relock invalidates open drafts and posted callbacks across stories. Already applied edits, stars, Save, Undo and Redo remain available. Preference changes create no story dirty state, history or XUAT work.

### Interaction and forecast

Extend [`AdvInspector`][inspector] in its existing slot. Preserve the Step 1 field provenance, inline-size warning, help and Details while exposing a single edit session. Example for a qualified Size change opened from #10 on a shared source, with illustrative values and the existing row convention.

```text
Size 23 · Inherited     Window Normal · Inherited     ADV unlocked ▾
Edit Size   [38 ▾]      23 → 38 · Normal reference only
Source [094] · Boxes #6–15 · Includes earlier boxes #6–9
[ ] Confirm change across boxes #6–15
                                    [Cancel] [Change 10 boxes]
```

1. Single click focuses only. Show the actual action on hover and keyboard focus. Announce the field, value, origin, change state and action. Double-click, Enter or Space consume the event and dispatch through one current-state check. Locked or blocked opens Details with the exact reason and a settings route. Explicit “Size details…” and “Window details…” always inspect. Separate the [existing `open`/`_render` path][open] from activation so a refresh never opens an editor. Guard an old press, menu command or delayed event after navigation.
2. Keep slate `ADV locked ▾` and blue `ADV unlocked ▾` with textual state, tested contrast on each theme and visible focus. Rebuild on post. Include eligible Edit actions, unconditional Details and “ADV editing settings…”. Show “View only” per blocked unlocked field. Mirror the same action, accelerator and tooltip in [ribbon Size][ribbon]. Preserve `Inline size (Legacy)` and `on_insert_font_size`. Keep the Locked, View only and Unlocked vocabulary consistent.
3. One editor replaces Details and vice versa. Use a readonly picker, `exportselection=False`, no free typing, no selection-to-apply. A single consumer gets “Apply to box #N”. Shared sources name the entire interval, earlier boxes and count. Start unchecked. Disable Apply until changed, eligible and explicitly confirmed for this proposal. Reset consent on candidate or context change. Validate consent again in the host. Never reuse it for another value or range. Only the action button commits.
4. Escape closes an open popdown first, then cancels and restores focus to the invoker. Support Tab and Shift+Tab, keyboard button activation and an accessible explanation independent of color/hover. Route row and closed picker wheel to `_on_gd_mousewheel` and break before the class changes selection. Respect the open list’s own scrolling. Ctrl+S saves only applied data. [Global shortcuts][keys] including Alt navigation must neither double-fire nor apply the draft.
5. On document/box change, mode change, Raw entry, relock, history replay or destruction discard the draft. On lock, source or impact drift invalidate confirmation and show why re-review is needed. Repaint or resize alone must preserve an unchanged draft. Keep Box 0, compiled Preview, continuous/All Script, plain and subtitle modes excluded. [`_current_adv_state`][projection] alone misses Raw Edit. Enforce it independently in UI and host.
6. Wrap and stack fields, status, consent and buttons in narrow Dual View. Call `_align()` after layout, opening, closing, wrapping, error changes, hide/show, theme and font changes. Check [Dual View alignment][dual] against actual rendered height. A closed editor must consume no extra space.

**Forecast.** Simulate on the detached document. Use the proposed active box state with current clean text, `SIZE_RE.search`, measured line widths/count and identical tier widths via [the same measurement path][metrics]. Label the forecast for this box only. Changing 50 → 23 with Window 3, other mixed or invalid settings, active 123 (even zero), or inline size must keep the applicable Step 1 reasons. Defaults stay assumptions. Do not write live `_clean_metrics` or schedule ruler redraw from draft simulation. Keep `s23-normal` 57/60/67/72/96/115/144, 54d wrapping with 59d tolerance through three lines, Legacy behavior, capacity ceilings and warning semantics intact. No new geometry or guarantee of fit.

## 3 · Make one reversible host transaction

### Commit boundary in MisoraApp

1. **Stabilize input before planning and again before Apply.** [`_flush_active_widget`][flush] can skip a mismatched owner and ignore failures. [Dialogue commit][dialogue] returns no reliable success signal. [Quick Edit][quick] can replace Dialogue text and finish at idle. Speaker completion can be delayed by [FocusOut][speaker]. Check document, box and session ownership. Resolve a single pending owner synchronously through its normal path and verify widget/model equality. Treat no-op separately from rejection. Block conflicting dirty surfaces, failed flush, pending completion or owner mismatch with an actionable reason. Prevent an old callback from committing into a new box. A real text/speaker change remains a separate undoable edit even if the command fails.
2. **Bind review to current state.** Capture the resolved path, open-document lifetime token, monotonic edit/session generation, document and active box identities, mode, source, whole impact, locks and permission. Invalidate on replacement, navigation away and back, relevant edits, Undo/Redo, Save/rebase, lock or permission changes. Journal revision and `id(doc.boxes)` alone can repeat or remain unchanged. Use a fresh comparison of ordered records, segment ownership and forecast inputs as a backstop. Keep the session authority in the host. Reject stale, forged or replayed proposals and missing shared consent, including direct calls.
3. **Recheck after flush.** Require the same active entry and journal path, committed permission exactly true, clean Dialogue, no Raw session, no active or nested journal batch, no reentrancy. Recompute eligibility, staged result and destination. If a flush changed the reviewed state, refresh and require a new review. No asynchronous yield or event pumping inside commit. Keep expensive simulation off ordinary keystrokes.
4. **Record exactly once.** Extend [`DocumentRecordsDelta`][delta] with a trailing optional native payload (default absent for all existing callers) identifying field, UID, source row, old/new tokens and document lifetime. Keep detached old/new record and removed sets, same box index on both sides, both Box 0 flags false, equal lock and JP snapshots. **Leave `old_modified_uids` and `new_modified_uids` as `None`.** Use a descriptive label with field and range. Validate the payload against the snapshots. Never infer the variant from identical snapshots or absent fields.
5. **Publish one argument.** With topology proven on the staged copy, replace only the validated live record argument. Numeric nonstructural setters need no live box rebuild. Existing segment and selection references therefore survive. Record the delta, mark the resolved entry and active document dirty, and evaluate the normal saved fingerprint for this operation, including manual change back to baseline. Invalidate projection and metrics. Include journal, model and dirty bookkeeping in one rollback boundary.
6. **Rollback to post-flush state.** [Journal push][push] can clear redo, trim at 200 and advance revision before a raised error. Save the affected journal state under its lock including prior existence, both stacks, revision, saved revision and last active key. Preserve original argument, dirty flags, projection/metrics, entry and draft state. Restore exactly on failure, including a failure after push. Use the [existing transaction precedent][rollback]. Never undo a separately committed text flush. After commit, report and retry a failed display refresh without duplicating history or reversing the model.
7. **Refresh in order.** Invalidate `_adv_projection` explicitly because the current cache keys survive an argument edit. Recompute clean metrics, ruler, overflow indicator, inspector, disabled Raw display, ribbon and tab/dirty cues together. Preserve caret, selection, scroll and focus. Avoid [full widget replacement][views] on Apply. `_dirty_state_changed` alone does not refresh the inspector. Keep the active and cached document in agreement without replacing unrelated state.

### Undo and Redo

The [generic records branch][generic] restores locks and JP maps, remaps selection, changes the anchor, registers JP keys, resynchronizes indices and can exit Raw. Equal modified sets are unsafe. For example, edit text A, edit Size, save and successfully sync A, then Undo Size. Replaying the old set queues A again. The reverse sequence can erase a later retained retry.

- Dispatch the explicit native payload **before** generic records restoration. Require the matching open-document lifetime and exact expected source side, UID, role, arguments and structural ownership. Revalidate after any pending independent edit is settled. Replace just the argument in the requested direction. A Raw undo that reliably restores the original identities within the same lifetime can make replay valid again. A disk reload cannot inherit authority from the old lifetime. Check for stale history on replacement and fail safely without clearing unrelated history.
- Preserve live `_modified_boxes`, `_modified_box_uids`, cached retries, JP keys, `sync_manager`, locks including later toggles, current selection, anchor and view position. History replay is allowed after relocking. Protect a pending Raw draft before [Undo/Redo pop][history]. If replay validation or mutation fails, restore stacks and model. Do not consume the operation or claim success. Preserve other deltas’ replay behavior.
- Audit `_after_undo_redo_jump` and the outer refresh, which can move focus or refresh before checkpoint evaluation. Keep the current view for the native operation. Run [`_evaluate_checkpoints_for_op`][cp] and final indicator refresh after replay. Stale disk divergence wins. A valid saved fingerprint decides file dirtiness. Preserve the existing revision fallback for missing checkpoints and never infer file cleanliness just from a missing star.

## 4 · Separate saved content, stars and XUAT obligations

### One checkpoint owner, two comparisons

Extend [`_record_saved_checkpoint`][cp] with a companion immutable story baseline keyed exactly like the resolved saved fingerprint. Keep the existing SHA of `_doc_checkpoint_content` and file dirty rules. Do not keep independently writable copies in widgets or `open_documents`. Use a stable native document lifetime per open entry, rotated on replacement. The glossary token has separate invalidation rules. Neither a revision counter nor a path alone identifies a draft.

| Comparison | Store at a trustworthy checkpoint | Read when needed |
|---|---|---|
| Source star | Unique active `UID → (ID, exact args, saved row)` for 36/85 in this identity lineage | Show `Size 38* · Inherited` and a compact amber “* Unsaved” on every consumer of a changed source. Details shows saved and current values, row and UID, including individual sources in mixed boxes. No star merely for an explicit non-default. |
| Content difference | Ordered active records with ID, name, category, typed argument boundaries and exact values. Can compact to a length-delimited digest masking only valid, safe single 36/85 arguments, plus their indexed ID/token tuples. Include metadata and any other serialized story fields. | Require equal non-target structure, same eligible slots, and **at least one** actual target argument difference. Compare content independently from UID churn. Never use a masked digest alone or a list of dirty boxes as proof. |

Capture on fresh load, deliberate reload, successful primary writes and existing rebase points. Never rebase on tab switch, preview, permission, Undo/Redo, or failed/cancelled primary write. Clear obsolete companions on nonstory transitions, failed capture, [single close and close-all][prune]. Keep stale-disk status independent. A successful disk write followed by a snapshot error must warn, clear stale comparisons and expose “Comparison unavailable”. Avoid falsely reporting the old baseline as current.

[Raw replacement][raw] can change UIDs. Do not guess identity by row or value. Mark affected comparisons unavailable until a trustworthy rebase or verified restoration of the exact prior lineage. A structured content comparison can still prove a pure argument difference after UID replacement. If the comparison is absent or ambiguous, never claim command-only. Retain normal save behavior for unrelated documents. Block new native edits without a trustworthy content baseline. For an outstanding native edit whose proof becomes unavailable, surface the uncertainty and withhold speculative fallback sync while retaining explicit text work. Log this exceptional case and test it independently.

| Sequence starting at saved 23 | Expected star and dirty behavior with no other edits |
|---|---|
| Apply 38 → Undo → Redo | On and dirty → off and clean → on and dirty |
| Apply 38 → Save → Undo → Redo | On → off at saved 38 → on at 23 → off at 38 |
| Apply 38 → Apply 23 | Both edits undoable, off and clean for original exact token. A saved `023` versus new `23` still differs. |
| Apply → failed Save or conflict Cancel | Baseline unchanged, star retained. Conflict Reload replaces the document and invalidates the draft. |
| Apply → primary success → secondary XUAT failure | Star clears and file is saved. Retain failed text tokens. Undoing the command leaves them intact. |
| Edit Size and Window → undo one | Mark only the remaining changed field. A text-only difference can keep the file dirty with both stars off. |

### Active save decision

The Lead’s `_has_unsaved_metadata_change` helper is absent. [Widget sync][sync] can inject a speaker in Preview or continuous mode without populating text tracking. A Box 0 comparison plus empty sets would still miss speaker, Raw and structural changes. At [`on_save`][active] capture the content decision **after** `_sync_active_doc_from_widgets` and **before** either branch replaces the checkpoint (11703 and 11742). Keep it local to this path, document and save invocation. Recompute or abort on reload or replacement. Preserve external conflict handling, XU003, atomic writes, encoding, BOM, newlines, backups, fingerprints, registry and journal saves.

At the [common secondary block][fallback], keep content classification independent from pending text work.

| Situation with sync enabled and roots set | Action after successful primary write |
|---|---|
| Only native arguments changed, no pending work | Bypass JP-map initialization, lookup, fallback and sync entirely. No XUAT writes or backups. Remain inside the enabled branch so the disabled cleanup does not run. |
| Pending indices, UIDs or failed retries, including a command-only content difference | Select genuine pending boxes once. Reconcile active indices and UIDs with this entry’s authoritative tracking. Resolve UID-only work to current indices, deduplicate, never substitute the active box for a missing UID. Retain unresolved retry evidence, report ambiguity and use existing result-based clearing for successful work. |
| Text, speaker, metadata, other command, structure or mixed differences | Preserve normal selection of pending boxes and existing fallback when otherwise appropriate. A changed native field must never hide real text changes. |
| No content difference, including a second Save after success | Keep the ordinary Save contract including eligible current-box fallback. No permanent “last edit was native” flag. |
| Sync disabled or roots missing | Preserve that route’s current no-sync and tracking policy. Never route an enabled command-only skip through it. |
| Primary failure, validation rejection, cancellation or reload instead of save | No secondary sync for the abandoned attempt. Never advance a failed write’s baseline. |

[Active caching][cache] mirrors modified UIDs and can lag live edits. Resolve verified active indices and UID-only retries before selecting the fallback. Reject stale index/UID disagreement after structural changes. Never blindly union an obsolete cached snapshot back into live work. Keep artificial/no-key exclusions, failed-token retention, successful clearing in live and cached sets and secondary-error reporting. Test a retry for box A while B is current and no modified index remains.

### Route inventory

| Entry point | Existing behavior and required integration |
|---|---|
| Active bundle or v2 | One shared secondary decision above. Refresh stars immediately after primary checkpoint even if a later secondary fails. |
| [`_save_document_entry`][inactive] | Active delegates to `on_save`. Inactive bundle and v2 checkpoint the target entry and sync only its modified UIDs. Keep inactive orphan handling and status isolation. Do not add current-box fallback or inspect the active story’s baseline. |
| [Close][prune], [exit][exit], [workspace transition][workspace] | Exercise Save, discard, cancellation and stop-on-failure through actual delegates. Check inactive tabs, active-last order, partial multi-file success and reopening. Never clear another file’s marker or pending text. |
| [Inject and Inject All][inject] | In-place delegates to Save. Separate destination registers the destination SHA and records `last_injected_path`. Existing success marks the **source path’s logical checkpoint** saved while keeping its source fingerprint and stale flag. Clear the logical star consistently, identify the destination in status, preserve modified-only sync and never imply the original bytes changed. Check active and inactive, success, failure and cancellation. |
| [Divergence reload][diverge], [bulk replace][replace], [disk restore][restore] | Follow actual replacement/checkpoint calls at 10868, 10912, 13014, 13444 and 13521. Invalidate old authorizations and inspect PA-04 recovery before JP registration. Rebase only the replaced entry. Reusing an existing dirty tab is not a replacement. |

## 5 · Protect artificial continuations and serialized output

[PA-04 descriptors][descriptors] contain physical record positions, box positions, kind, speaker, canonical text hash and extras. Synthetic empty-tap breakers have record positions and owner box references. [Restoration][tags] checks exact positions. Editing one decimal token does not move records, but a pre-existing tombstone ahead of a continuation can still invalidate its saved index because [serialization][serialize] skips removed records.

1. Audit the **whole document** on detached records before and after simulation. Compare active `_pa04_continuation` flags, `_pa04_owner_uid` links, descriptor and breaker lists in the correct bundle/v2 mode. Verify one-to-one coverage, single segment where required, owner existence, synthetic shape and absence of orphan, duplicate, omitted or mixed markers. Empty descriptor equality alone proves nothing. Rebuild using records because boxes are projections.
2. Check actual serialized active ordinals, canonical text and kind against what exact restore expects. Cover tombstones before either pointer, blank speakers, empty text normalization, extra args, voice and adjacent boxes that could merge. Block unsafe cases. A continuation in reach is eligible only if ownership and full group coverage can be proven and all locks pass. No inference of a parent from adjacency. If provenance is insufficient, display “Continuation group cannot be verified”. Do not redesign PA-04 in this feature.
3. Existing active writers at 11678–11738, inactive writers at 11959/12000 and separate Inject at 11339 attempt registration against new bytes. Keep best-effort registry failure distinct from primary failure. Warn that reopen recovery is unverified on registration failure. Preserve registry isolation and never trust the old SHA for new bytes.
4. [Fresh open][fresh] restores tags before excluding artificial boxes from JP mapping. Inactive divergence and bulk/disk replacement can bypass that sequence. Use the same exact-SHA restoration before mapping on those verified story loads, or leave native editing blocked on an unverified replacement until a trusted reopen. Never assign synthetic dialogue a new JP key to make sync work.
5. Acceptance requires a temporary registry and real disposable bytes. Save an upstream change, compute old and new SHA independently, inspect descriptors and breaker entries, discard the in-memory document and reopen by the new hash. Verify ownership, delete behavior, JP exclusion, locks and zero new XUAT work. Repeat for inactive, separate destination, divergence and disk restore. Exercise tamper, missing registry and write failure. A fake hash test alone cannot establish reopen safety.

For wire comparisons serialize an unchanged control and an edited clone through the **same** binary/v2 path, reopen both and compare ordered canonical commands and argument boundaries. Require only the selected token to differ, including when its length changes. Account for existing normalization such as empty text or blank-speaker PRINT conversion. A normalization that invalidates ownership blocks the edit. In-memory UIDs must survive Apply and replay. Reopening can allocate fresh UIDs. Compare wire identity by order and content, never by whole compressed Unity file equality.

## 6 · Implementation order and acceptance gates

**Recommended order.** Put the reach proof and persistence protections ahead of the switch. A UI-first prototype helps layout review but risks presenting edits that cannot be replayed or saved safely. Keep one release increment. Implementation, verification and documentation chores remain separate work assignments under repository instructions.

| Slice | Owners and exit condition |
|---|---|
| 0. Authority and fixtures | Confirm the current main, reserved version and Project Lead decision. Record the narrow DEC-08 change before enabling writes. Prepare sanitized synthetic stories and disposable copies of the pinned JP examples. Define the evidence-backed transitions allowed in production. |
| 1. Prove reach | `core/adv_edits.py`, `core/__init__.py`, existing `core/adv_commands.py` as read-only policy source. Demonstrate eligibility, simulated forecast, topology and canonical round-trips. Share a parser only if necessary to eliminate divergence. |
| 2. Make saving safe | `misora.py` checkpoint, comparison, registry trust and active fallback selection. Exercise both formats and all delegates, including a pending retry on another box. |
| 3. Make editing reversible | `core/undo_journal.py` trailing payload plus `misora.py` checked flush, session validation, transaction, native replay and refresh. Prove rollback after partial journal mutation and post-Save replay. |
| 4. Expose the action | `ui/adv_inspector.py`, `ui/dialogs/options_modal.py` and `misora.py` permission, menus, inline draft and ribbon. Reuse existing spacer, theme and ruler APIs. Enable only qualified transitions after the preceding gates. |
| 5. Verify and deliver | Separate authorized checks and chores below. Root `__init__.py` is the sole version authority. Apply DEC-31 once for the code merge. Publish evidence for the candidate revision, with any remaining limits explicit. |

### Automated verification assignment

Keep the [workflow][ci] at exactly 43 registered suites. Extend existing modules. Use temporary paths, a temporary registry, isolated prefs, deterministic synthetic fixtures and fault injection. Private game files and a display are unnecessary for hosted tests. A passing mocked writer does not establish Unity repack behavior.

| Existing suite | Required new assertions |
|---|---|
| [`tests.test_stab_w1_05_ast_voice_span`][asttest] | Both fields, explicit/inherited, off-list current, leading zeros, defaults, malformed and forged values, unsupported IDs and aliases. Missing, stale, duplicated, removed and orphaned records. Equal-value mixed sources, partial 85 boxes, order gaps, repeated setter, no consumer, EOF. Exercise each of 7/8/11 before, within, after final PRINT, after overwrite and removed. Preserve unrelated fields, forecast reasons, binary/v2 paired comparison and nonmutation. |
| [`tests.test_bugfix_w1b_replace_undo_save_kernel`][kerneltest] | Bind real host methods, journal, checkpoint and enabled XUAT decision. Its current factory stubs important collaborators. Assert no side effects on blocked, stale, reentrant, unconfirmed and no-op calls. Exercise flush failure, path switch, ABA changes, Raw, nested batch, journal exception before and after push at history cap with redo present in a separate case, replay refusal and postcommit UI exception. Verify record and state isolation in both directions. |
| Same kernel, save table | Parameterize active bundle/v2, inactive, close, exit, workspace switch, both Inject modes and reload. Compare bytes or spies on XUAT and backups, primary counts, checkpoint timing, pending UID-only and index-only retry, partial secondary failure, no roots, Box 0, speaker, Raw, structure, mixed, second Save, stale conflict and Save → Undo → Redo. Assert no current-box fallback for command-only saves, with sync actually enabled. Use two files with overlapping row numbers. |
| [`tests.test_pa04_headless_contract`][patest] | Temporary registry, exact output hash, round-trip restoration, shifted breaker indices, owned taps, unrelated group, upstream shared change, partial group, deleted records, orphaned links, tamper and failure. Verify no synthetic JP registration on replacements. |
| [`tests.test_pa02b_headless_contract`][opttest] | Strict JSON truth table, unrelated and override saves, five categories, one write, false and exception, retry and relock, preview and Reset independence, same-page refocus versus real departure. Preserve existing modal and AST contracts. |

Future focused run on Windows from a clean candidate, then run the **complete** workflow list and gates separately.

```powershell
$env:PYTHONDONTWRITEBYTECODE = '1'
$env:PYTHONIOENCODING = 'utf-8'
py -3.12 -B -W error::SyntaxWarning -m unittest -v tests.test_stab_w1_05_ast_voice_span tests.test_bugfix_w1b_replace_undo_save_kernel tests.test_pa04_headless_contract tests.test_pa02b_headless_contract
py -3.12 -B -W error::SyntaxWarning -m unittest -v tests.test_v15_s02_fonts_ruler_metrics tests.test_pa02b_live_tk tests.test_v15_track4_live_tk tests.test_v15_track5_live_tk tests.test_pa04_live_tk tests.test_p3_s13_ribbon_shortcuts
```

### Live Tk and client evidence

- **Windows Tk.** Extend the existing ruler and PA-02b live suites. Exercise rendered widgets and actual bindings, focused and unfocused, at 100% and 125%, including 1366×768 and narrow Dual View. Check checkbox visibility and scroll, default, toggles, cancel, WM close, page switch, focus shortcut, one modal/grab, preview, failed save/retry, relock during draft, other tabs, color contrast and focus. No stale callbacks on destroy.
- **Interaction.** Exercise both fields by pointer, keyboard, menu and Size ribbon. Test cross-field double-click, Space, Enter, Escape, list wheel, closed wheel, Ctrl+S, Alt navigation, selection retention, shared consent invalidation, locks on earlier/later boxes, Raw transitions, pending speaker and Quick Edit, Apply/Undo/Redo/Save, forced stale proposal and blocked Details. Measure actual source/target alignment with Details, editor, inline error and collapsed states. Preserve Legacy insertion and normal text Undo. Profile a large story to confirm typing does not clone or rescan the document on every event.
- **Real files.** On isolated copies, reproduce section 1 and the route inventory, including registry reopen and verified Unity repack. Report source/output hashes, canonical argument diff, other command order, original assets unchanged, and XUAT file/backup receipts. Use a branch-free synthetic equivalent for mutation of the Lead example. Do not bypass the production branch gate.
- **Client release gate.** For each supported transition class record game build, story and source hashes, command order, before/after values, affected boxes, restore or EOF boundary, voice/tap/visibility context, XUnity and resizer configuration and captures. Compare unmodified and edited disposable copies. Observe the previous box, first and last affected boxes, intermediate inheritance, next setter and subsequent dialogue. Exercise Size and all offered Window modes, shared and single, non-normal combinations and restores. Check playback, voice timing, progression and visible result. No release claim for a case lacking evidence. A safe development build can simulate eligibility in tests. Default-off alone does not qualify it. Leave unsupported transitions unavailable and record gaps in Manual QA. If neither command has a qualified usable path, do not declare Step 2 shipped.
- **Interpretation.** Bundle contents and static model tests establish serialization and projected impact. Client playback establishes observed behavior only for the tested cases. No new claim about pixel geometry, undocumented resets, arbitrary integer acceptance or branch execution follows from either.

### Delivery, regression controls and rollback

- Preserve one Tk root and [nine-mixin order][mro], late binding and existing AST counts. MOD-06 16/16, MOD-07 13 callables and two Tk variables, MOD-08 side drawer intact, MOD-10 55, MOD-11 27/5 and no `after_cancel` there. Keep `assets/icons/**` untouched (DEC-04). Verify fresh `import core` loads neither Tkinter nor UnityPy. No changes to `core/story_ast.py` or `core/word_wrap.py`.
- In the separately authorized verification pass, use a clean worktree of the exact candidate. Record environment, commands, revision, pre/post bytecode inventory and protected file hashes. Run workflow A BOM-safe in-memory compile, B byte caps (`PROJECT_STATE.md` ≤15,360 and `AGENTS.md` ≤6,144) and zero bytecode, C strict N-4, D all 43 suites, E zero bytecode. After the indexed source commit run `py -3.12 -B tools/generate_symbol_index.py` and its `--check` mode. Never hand-edit the index. Verify both hosted OS jobs on the relevant SHA. A deferred PR parity warning is not a strict pass.
- Record passes, skips, failures, errors and unrun gates separately. The Step 1 report’s speaker probe, `map045` count and order-sensitive Track 5/ribbon incidents are historical. Reproduce any recurrence against the same baseline and invocation before assigning cause. Preserve assertion strength.
- In the docs pass update DEC-08, Technical Specification, project state, changelog and Milestones at the appropriate lifecycle stage. Track outstanding manual checks in Manual QA and proven test debt in its own ledger. Keep version unchanged for docs and N-4 commits. Include the decision, change list, exact-head checks and qualification matrix in the verification report.
- **Rollback.** Relock first to stop new changes while retaining history and ordinary Save. Undo unwanted changes before saving or restore a verified backup and its matching registry state. Relocking cannot reverse persisted commands. For a release regression revert the bounded change set with a new commit, honor DEC-31, regenerate the index for restored Python sources and rerun the gates. Preserve user configs, translations, backups and unrelated work.

**Audit boundary.** This publication changes only the final plan in A. Source review and read-only fixture decoding informed the decisions above. All implementation, new tests, save/reopen experiments, UI and client verification, CI and release work are future gates.

[ids]: https://github.com/ImaterialC/Misora-Editor/blob/6581892c9d6a16bc524d518f9e5043fe1b07d3e2/core/adv_commands.py#L17-L160
[legacy]: https://github.com/ImaterialC/Misora-Editor/blob/6581892c9d6a16bc524d518f9e5043fe1b07d3e2/core/story_ast.py#L33-L78
[prefs]: https://github.com/ImaterialC/Misora-Editor/blob/6581892c9d6a16bc524d518f9e5043fe1b07d3e2/misora.py#L2064-L2186
[dec]: https://github.com/ImaterialC/Misora-Editor/blob/6581892c9d6a16bc524d518f9e5043fe1b07d3e2/docs/project/DECISIONS.md#L15-L38
[state]: https://github.com/ImaterialC/Misora-Editor/blob/6581892c9d6a16bc524d518f9e5043fe1b07d3e2/PROJECT_STATE.md#L32
[src]: https://github.com/ImaterialC/Misora-Editor/blob/6581892c9d6a16bc524d518f9e5043fe1b07d3e2/__init__.py
[core]: https://github.com/ImaterialC/Misora-Editor/blob/6581892c9d6a16bc524d518f9e5043fe1b07d3e2/core/__init__.py#L88-L114
[resolver]: https://github.com/ImaterialC/Misora-Editor/blob/6581892c9d6a16bc524d518f9e5043fe1b07d3e2/core/adv_commands.py#L273-L326
[parse]: https://github.com/ImaterialC/Misora-Editor/blob/6581892c9d6a16bc524d518f9e5043fe1b07d3e2/core/adv_commands.py#L224-L270
[ast]: https://github.com/ImaterialC/Misora-Editor/blob/6581892c9d6a16bc524d518f9e5043fe1b07d3e2/core/story_ast.py#L1157-L1186
[boxes]: https://github.com/ImaterialC/Misora-Editor/blob/6581892c9d6a16bc524d518f9e5043fe1b07d3e2/core/story_ast.py#L349-L405
[locks]: https://github.com/ImaterialC/Misora-Editor/blob/6581892c9d6a16bc524d518f9e5043fe1b07d3e2/misora.py#L9820-L9826
[options]: https://github.com/ImaterialC/Misora-Editor/blob/6581892c9d6a16bc524d518f9e5043fe1b07d3e2/ui/dialogs/options_modal.py#L530-L704
[drawer]: https://github.com/ImaterialC/Misora-Editor/blob/6581892c9d6a16bc524d518f9e5043fe1b07d3e2/ui/mixins/side_drawer.py#L349-L374
[scroll]: https://github.com/ImaterialC/Misora-Editor/blob/6581892c9d6a16bc524d518f9e5043fe1b07d3e2/ui/dialogs/options_modal.py#L1491-L1656
[applyappearance]: https://github.com/ImaterialC/Misora-Editor/blob/6581892c9d6a16bc524d518f9e5043fe1b07d3e2/ui/dialogs/options_modal.py#L865-L914
[theme]: https://github.com/ImaterialC/Misora-Editor/blob/6581892c9d6a16bc524d518f9e5043fe1b07d3e2/misora.py#L2427-L2832
[closemodal]: https://github.com/ImaterialC/Misora-Editor/blob/6581892c9d6a16bc524d518f9e5043fe1b07d3e2/ui/dialogs/options_modal.py#L3518-L3532
[inspector]: https://github.com/ImaterialC/Misora-Editor/blob/6581892c9d6a16bc524d518f9e5043fe1b07d3e2/ui/adv_inspector.py#L74-L166
[open]: https://github.com/ImaterialC/Misora-Editor/blob/6581892c9d6a16bc524d518f9e5043fe1b07d3e2/ui/adv_inspector.py#L182-L260
[ribbon]: https://github.com/ImaterialC/Misora-Editor/blob/6581892c9d6a16bc524d518f9e5043fe1b07d3e2/misora.py#L8611-L8667
[keys]: https://github.com/ImaterialC/Misora-Editor/blob/6581892c9d6a16bc524d518f9e5043fe1b07d3e2/misora.py#L4978-L5005
[projection]: https://github.com/ImaterialC/Misora-Editor/blob/6581892c9d6a16bc524d518f9e5043fe1b07d3e2/misora.py#L9933-L9946
[dual]: https://github.com/ImaterialC/Misora-Editor/blob/6581892c9d6a16bc524d518f9e5043fe1b07d3e2/ui/dual_view.py#L296-L337
[metrics]: https://github.com/ImaterialC/Misora-Editor/blob/6581892c9d6a16bc524d518f9e5043fe1b07d3e2/misora.py#L9968-L10073
[flush]: https://github.com/ImaterialC/Misora-Editor/blob/6581892c9d6a16bc524d518f9e5043fe1b07d3e2/misora.py#L5171-L5220
[dialogue]: https://github.com/ImaterialC/Misora-Editor/blob/6581892c9d6a16bc524d518f9e5043fe1b07d3e2/misora.py#L9431-L9582
[quick]: https://github.com/ImaterialC/Misora-Editor/blob/6581892c9d6a16bc524d518f9e5043fe1b07d3e2/misora.py#L8947-L9055
[speaker]: https://github.com/ImaterialC/Misora-Editor/blob/6581892c9d6a16bc524d518f9e5043fe1b07d3e2/ui/mixins/speaker_autocomplete.py#L405-L427
[delta]: https://github.com/ImaterialC/Misora-Editor/blob/6581892c9d6a16bc524d518f9e5043fe1b07d3e2/core/undo_journal.py#L102-L119
[push]: https://github.com/ImaterialC/Misora-Editor/blob/6581892c9d6a16bc524d518f9e5043fe1b07d3e2/core/undo_journal.py#L364-L375
[rollback]: https://github.com/ImaterialC/Misora-Editor/blob/6581892c9d6a16bc524d518f9e5043fe1b07d3e2/misora.py#L16335-L16485
[views]: https://github.com/ImaterialC/Misora-Editor/blob/6581892c9d6a16bc524d518f9e5043fe1b07d3e2/misora.py#L5986-L6050
[generic]: https://github.com/ImaterialC/Misora-Editor/blob/6581892c9d6a16bc524d518f9e5043fe1b07d3e2/misora.py#L13648-L13723
[history]: https://github.com/ImaterialC/Misora-Editor/blob/6581892c9d6a16bc524d518f9e5043fe1b07d3e2/misora.py#L13092-L13329
[cp]: https://github.com/ImaterialC/Misora-Editor/blob/6581892c9d6a16bc524d518f9e5043fe1b07d3e2/misora.py#L7168-L7282
[prune]: https://github.com/ImaterialC/Misora-Editor/blob/6581892c9d6a16bc524d518f9e5043fe1b07d3e2/misora.py#L14361-L14496
[raw]: https://github.com/ImaterialC/Misora-Editor/blob/6581892c9d6a16bc524d518f9e5043fe1b07d3e2/misora.py#L6378-L6477
[sync]: https://github.com/ImaterialC/Misora-Editor/blob/6581892c9d6a16bc524d518f9e5043fe1b07d3e2/misora.py#L11108-L11149
[active]: https://github.com/ImaterialC/Misora-Editor/blob/6581892c9d6a16bc524d518f9e5043fe1b07d3e2/misora.py#L11576-L11747
[fallback]: https://github.com/ImaterialC/Misora-Editor/blob/6581892c9d6a16bc524d518f9e5043fe1b07d3e2/misora.py#L11748-L11805
[cache]: https://github.com/ImaterialC/Misora-Editor/blob/6581892c9d6a16bc524d518f9e5043fe1b07d3e2/misora.py#L11816-L11855
[inactive]: https://github.com/ImaterialC/Misora-Editor/blob/6581892c9d6a16bc524d518f9e5043fe1b07d3e2/misora.py#L11873-L12061
[exit]: https://github.com/ImaterialC/Misora-Editor/blob/6581892c9d6a16bc524d518f9e5043fe1b07d3e2/misora.py#L1290-L1328
[workspace]: https://github.com/ImaterialC/Misora-Editor/blob/6581892c9d6a16bc524d518f9e5043fe1b07d3e2/misora.py#L14647-L14695
[inject]: https://github.com/ImaterialC/Misora-Editor/blob/6581892c9d6a16bc524d518f9e5043fe1b07d3e2/misora.py#L11257-L11575
[diverge]: https://github.com/ImaterialC/Misora-Editor/blob/6581892c9d6a16bc524d518f9e5043fe1b07d3e2/misora.py#L10815-L10924
[replace]: https://github.com/ImaterialC/Misora-Editor/blob/6581892c9d6a16bc524d518f9e5043fe1b07d3e2/misora.py#L12943-L13014
[restore]: https://github.com/ImaterialC/Misora-Editor/blob/6581892c9d6a16bc524d518f9e5043fe1b07d3e2/misora.py#L13387-L13549
[descriptors]: https://github.com/ImaterialC/Misora-Editor/blob/6581892c9d6a16bc524d518f9e5043fe1b07d3e2/core/continuation_box.py#L382-L437
[tags]: https://github.com/ImaterialC/Misora-Editor/blob/6581892c9d6a16bc524d518f9e5043fe1b07d3e2/core/continuation_box.py#L498-L590
[serialize]: https://github.com/ImaterialC/Misora-Editor/blob/6581892c9d6a16bc524d518f9e5043fe1b07d3e2/core/story_ast.py#L1112-L1193
[fresh]: https://github.com/ImaterialC/Misora-Editor/blob/6581892c9d6a16bc524d518f9e5043fe1b07d3e2/misora.py#L5609-L5635
[ci]: https://github.com/ImaterialC/Misora-Editor/blob/6581892c9d6a16bc524d518f9e5043fe1b07d3e2/.github/workflows/ci-headless.yml#L38-L171
[asttest]: https://github.com/ImaterialC/Misora-Editor/blob/6581892c9d6a16bc524d518f9e5043fe1b07d3e2/tests/test_stab_w1_05_ast_voice_span.py
[kerneltest]: https://github.com/ImaterialC/Misora-Editor/blob/6581892c9d6a16bc524d518f9e5043fe1b07d3e2/tests/test_bugfix_w1b_replace_undo_save_kernel.py#L76-L116
[patest]: https://github.com/ImaterialC/Misora-Editor/blob/6581892c9d6a16bc524d518f9e5043fe1b07d3e2/tests/test_pa04_headless_contract.py#L87-L113
[opttest]: https://github.com/ImaterialC/Misora-Editor/blob/6581892c9d6a16bc524d518f9e5043fe1b07d3e2/tests/test_pa02b_headless_contract.py#L365-L475
[mro]: https://github.com/ImaterialC/Misora-Editor/blob/6581892c9d6a16bc524d518f9e5043fe1b07d3e2/misora.py#L599-L620
