# PriconneBossDescFixup Rev 4 — MasterDB 1:1 capture and a single scrollable description

Players should be able to read a whole boss description, switch languages and reload translations without losing their place. Give XUAT one complete source entry per label so a missing skill can use live MTL independently and a later Mimi export can replace it without editing keys.

## Decisions confirmed on 2026-12-24

- **Option 2B.** Capture entries on `Elements.PartsDialogMonsterDetail` before line wrapping. Keep one native `PartsMonsterDetailTextPlate` for text. Stack sibling `CustomUILabel` components named `DetailLabel` inside its `TextPlate`. Delete `Bridge.cs` in the Active redesign. XUAT owns translation, caching, MTL, `Alt+T` and `Alt+R`.
- **Decision 1 · Option A.** Build a passive observer first. Collect live evidence separately. Define Active behavior only for paths supported by that evidence. Changing a config value must never enable takeover in the Step 1 binary.
- **Decision 2 · Replace Rev 3.1 in place.** Work directly on [priconne/sandbox at 9bc34f33](https://github.com/ImaterialC/XUAT-for-Priconne/tree/9bc34f339a8111babf8703d12d83ee6415f754d3). The uncommitted changes to `Bridge.cs`, `Layout.cs`, `Ownership.cs`, `ProofTests.cs` and the Rev 3 plan are superseded. Preserve unrelated work and Dakari/Cornelia attribution. Record the durable design at `docs/plans/2026-12-24_PriconneBossDescFixup_Rev4.md` in that repository during the documentation handoff.
- **Decision 3 · Section spacing.** Leave about one line between the comment and first skill, half to one line between boss skills and a quarter line between consecutive Shadow bullets. Use layout space. Preserve all line breaks within entries. Strip only a proven game-added Shadow bullet and draw it separately.

**The next coding assignment ends after the Step 1 Release build.** The safeguards below are design recommendations for review. No live Rev 4 results are claimed.

| Phase | Deliverable | Stop condition |
|---|---|---|
| Step 1 · Observe only | Passive hooks, bounded tracing and one plugin Release build | Report build outcome and stop. No installation, client run, tests, Active code or source documentation in this slice. |
| Live observation | Owner or tester captures representative panels with the Observe DLL | Review evidence per path. Resolve gaps with focused observation or leave that path native. |
| Step 2 · Active | Implement the observed capture, handoff, label lifecycle and scrolling contract | Require a separate go-ahead after the trace review. Never infer readiness from a successful build. |
| Verification and documentation | Pure tests, live Active checks and durable Rev 4 spec | Record actual coverage, unresolved cases and exact build identity. |

## Why this design fits

The [MasterDB boundary report](../../PriconneRe-TL/Reports/2026-12-24_PriconneRe-TL_BossDetail_MasterDB_Boundary.md) shows that Sagittarius `301803` has one comment and five separate skill descriptions. Wild Gryphon `302002` already includes skill headings and a mid-word break followed by U+3000 in **one** comment. Splitting on headings or joining controller lines cannot reliably recover both.

| Example | Input to native XUAT | Visible result |
|---|---|---|
| Sagittarius, all five skills displayed | Six complete keys, including the formatted slot in `3018032` | One stack. A missing translation affects only its entry. |
| Wild Gryphon | One whole key with original breaks, spaces and bullets | One label. No added section gaps inside that comment. |
| Dynamic Shadow | Comment and one key per displayed playable skill | A synthetic marker sits beside the skill. Wrapped lines align under its text. |

One plate per entry would put every changing height into the native recycling system. Composing one label with `TranslateAsync` would make the plugin responsible for merging late results and tracking toggles and reloads. Option 2B keeps native translation per entry and limits native layout integration to one text slot. That slot can still be recycled.

### Evidence and limits

- The [Rev 3 live trace](2026-12-24_PriconneBossDescFixup_Rev3_1_LiveObserve_Fix_Plan.md) showed 17 controller rows and a joined `SetText` in one frame. With Dakari installed, `SkillDescriptionPatch` can change the list, `MonsterDetailOverflowPatch` changes overflow and starts a coroutine, and the scroll patch enables the view. Label every sample by phase and patch order. A later snapshot can include those changes.
- Interop confirms signatures and fields, including `callbackContentSetData`, `dragAreaCollider` and `CustomUIScrollContent.SetVariableItemSize(int, float)`. It cannot prove native call order, wrapping, receiver identity, geometry, side effects or special dialog coverage.
- The deployed XUAT Core `5.6.1.0` SHA-256 is `f64f0d2d1708faa2426201d1c7e894f484922ea0ede61d10a88441fb06d7dcb6`. Its IL registers `UILabel.text` and `UIRect.OnEnable` hooks. `TextTranslationInfo.ResizeUI` uses `IsAssignableFrom` and path lookup. The sandbox source differs here. The deployed config enables NGUI, UI resizing and forced resizing, disables number templating and sets the translation limit to 2,000 characters.
- `_02.resizer.txt:43` targets the big dialog ending in `PartsMonsterDetailTextPlate(Clone)/TextPlate/DetailLabel` at size 20. `_01.resizer.txt:195` has a different middle-dialog path and size 14. Keep the exact parent and name. Verify the effective font on each supported path.

## Step 1 · Passive observer and build

Keep the single `PriconneBossDescFixup.dll`, GUID `PriconneBossDescFixup` and existing dependencies. Use a small Observe installer in `Plugin.cs` and a focused tracing file if useful. Leave the existing Active machinery unreachable. Superseding Rev 3.1 does not require a cleanup pass or a new Active implementation in Step 1.

1. **Gate startup before the old installer.** Keep `Disabled` as default. Only `Observe` may install diagnostics. Reject stale `Standalone`, `TakeOverVerified` and unknown values without installing patches. Identify the Observe build and mode in the log. Use `TraceMonsterDetails = true` for collection.
2. **Bypass the Rev 3 path.** [Plugin.Install](https://github.com/ImaterialC/XUAT-for-Priconne/blob/9bc34f339a8111babf8703d12d83ee6415f754d3/src/PriconneBossDescFixup/Plugin.cs) currently binds layout, constructs the bridge and registers a callback even in Observe. Skip all three, the old `Begin` list writeback and the layout tick. Install only read-only probes. Resolve exact overloads including non-void results and the by-ref display order. The old `Exact` helper accepts only `void`.
3. **Keep the probes passive.** Never skip originals, write arguments or results, suppress exceptions, unpatch Dakari, register XUAT callbacks, clone objects, change UI state, force text processing, recalculate bounds or simulate presses. Read existing fields or cached values where getters can trigger layout. Log missing probes and unavailable values explicitly. Keep diagnostic failures out of game control flow.
4. **Bound the work.** Use frame, event sequence, nesting, dialog/controller identity and an initialization counter. Close scopes on exceptional exits. Trace callbacks when they happen, including well after the [old ten-frame deadline](https://github.com/ImaterialC/XUAT-for-Priconne/blob/9bc34f339a8111babf8703d12d83ee6415f754d3/src/PriconneBossDescFixup/Layout.cs). The uncommitted Rev 3.1 change removes passive panel state at that deadline. Use the observed panel lifetime instead. Cap repetitive detail, retain counts and first/changed samples, and clear state on reinitialization, destruction or invalid references. Avoid per-frame hierarchy walks and global input or label hooks.

### Minimum trace for the evidence review

| Observation point | Capture only what determines the Active contract |
|---|---|
| `createDetailStringList`, `createGuestDetailStringList` and dialog entry points | Caller, IDs, session nesting, returned list identity and the dialog's controller. Identify guest, Robo Llama or event paths when exercised. |
| `commentToLineStringList`, `noColorStringToLineStringList`, `colorStringToLineStringList` | Record inputs and output boundaries in context. Distinguish actual LF, literal backslash-n, blank separators, U+3000 and native bullets. Use escaped previews, lengths and SHA-256 over the complete UTF-8 input for comparison. |
| `createBossSkillDescription`, `addBossSkillDescription`, `getBossSkillDescription`, `createShadowSkillDescription` | Record skill IDs where available, slot argument, returned text, final display order, emitted sequence and where a marker first appears. Include ties, omissions and repeated text. Never count nested wrapping calls as separate skills. |
| Controller `Initialize` and `callbackContentSetData` | Snapshot list identity and rows before Dakari's prefix, then record the effective list, `plateInfos`, `plateSizeList`, data index, physical plate and timing relative to `Initialize` return. Check whether any plate follows TEXT. |
| `SetText` before and after, `setAllPartsDisable`, header/tag binds and destruction | Record plate and label identities, input fingerprint, role, active state, parent path, local position/scale, pivot, anchors, width, height, line metrics, font, spacing, overflow and line limit. Compare first use, same-slot refresh, reuse and close. Distinguish transient resets inside a bind from real release. |
| Scroll and input hierarchy at first bind and changed binds | Record view, clip region, wrap type, culling, drag-if-fits, scrollbar, cached bounds and offset. Map `dragArea`, `dragAreaCollider`, other colliders and `UIDragScrollView` on the label, plate and ancestors to their target view. Include enabled state, layer, centers and extents in a common viewport space, plus any label collider auto-resize. |

Keep this event-driven. Resolve game and collider members through the existing runtime interop approach. Do not add a physics dependency, a drag simulator or a second translation observer.

Build once from the XUAT repository root.

```powershell
dotnet build src/PriconneBossDescFixup/PriconneBossDescFixup.csproj -c Release
```

Record the command, result, warnings, errors and output path or first blocker. Expect one deployable plugin at `src/PriconneBossDescFixup/bin/Release/net6.0/PriconneBossDescFixup.dll`, no extra Core DLL and no compile-time `Assembly-CSharp` reference. **Stop here even on success.** Mark live observations and Active behavior UNVERIFIED.

## Separate live observation gate

Run the observer alongside untouched `PriconneTLFixup.dll` 1.7.0. Capture a modern multi-skill boss such as `301803`, a legacy comment such as `302002` and a dynamic Shadow such as `600101` or `212001`. Add a no-tag mob if those panels all have tags. Record client and plugin versions, translation state and the actions associated with each log.

On a long panel, pause beyond ten frames, drag from different areas of the visible text, scroll down and back, then close and reopen another monster. Compare callback counts, data indices, physical plate IDs and metrics. Static collider bounds identify likely input owners. Only a live drag on the **Active stack** can prove coverage after expansion.

For each path, require evidence of entry provenance and order, exact representation, a reliable controller handoff, plate order and reuse, a trustworthy starting geometry and the input owner. Mark missing evidence UNVERIFIED. An unobserved guest or raid path stays native. If a required case lacks a safe handoff or baseline, report that gap before enabling it.

## Step 2 · Active design for review

### Capture complete entries and hand them off once

Prefer observing the game's existing generators and leaving wrapping and sorting intact. Replace only the controller input once evidence shows the whole list belongs to this capture. Short-circuiting the wrappers or rewriting `BossSkillDescription.Lines` adds mutation points before their native side effects are known.

1. In `UpstreamCapture.cs`, scope capture to the observed dialog invocation. Pair the completed result with its controller and list identity when preserved. If the game copies the list, require a trace-backed association. Never use the last global capture, matching text alone or the frame alone. Consume once, expire stale sessions and clean up nested calls and exceptions.
2. Build ordered entries with source kind, exact text, source identity where known and a synthetic marker flag. Preserve native order including ties. Compare runtime input to the decoded [Mimi export](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/0de27ef04738080c22924a1f0a53756a9f253c3f/src/mimi/xuat/exporter.py) for the same row and slot. Keep leading and trailing whitespace, internal breaks, tags and U+3000. Decode literal backslash-n only at a proven representation boundary. Never trim, rewrap or normalize all strings.
3. Use `unit_enemy_data.comment` or the selected `enemy_comment_override.comment` intact. Use each displayed boss `skill_data.description` with the observed full-width slot substitution, such as `【スキル１】`. Keep original bullets. Prefer the playable Shadow description before decoration. Otherwise remove one prefix only when comparison with the underlying row proves the game added it. Shadow kind and a leading `・` alone are insufficient.
4. In `Initialize` Prefix, retire the previous generation. Publish the complete new binding **before** calling native code, since callbacks may run inside `Initialize`. Keep the original arguments for recovery and pass a fresh one-element IL2CPP list containing `E[0]`. Native `SetText` owns `L[0]`. Confirm the observed text slot, header and tag arrangement when initialization completes.
5. **Incomplete or ambiguous capture.** Leave the original list and layout alone, log the reason and clear pending state. Drop the proposed joined `FallbackRaw`. It would generate a false key. Under takeover the legacy monster patches are absent, so this fallback is the game's own behavior. Check it explicitly.
6. **Failure after substitution.** Never leave a panel showing only its first entry. Before enabling a path, establish a safe way to preflight or stage the full stack, or verify a single guarded native rebuild from the original arguments after the current call unwinds. Retire partial objects and bypass capture during recovery. If neither is safe, keep that path native from the outset. Exercise a forced failure in Active verification.

Delete `Bridge.cs`, retire the joined `Description.cs` resolver and remove callback-only ownership helpers. No private cache reflection, translation override callbacks, manual MTL, new text parser or hotkey interception. Keep `MobsRegex.txt`, `ShadowRegex.txt`, resizers and Mimi exports unchanged.

### Create labels without exposing copied content

An active clone can be enabled before the caller renames it or replaces the source label's text. The concern is early discovery of the wrong text or path. There is no evidence that Unity copies XUAT's per-component `TextTranslationInfo`. The setter can enter XUAT even on an inactive object. Treat every text assignment as observable.

1. Prefer a clean label template if the trace identifies one. Otherwise instantiate the verified label subtree **directly under an already inactive staging parent**. Deactivating an active clone after `Instantiate` is too late. Keep the native label and panel active. [Unity 6 cloning lifecycle](https://docs.unity3d.com/6000.0/Documentation/ScriptReference/Object.Instantiate.html).
2. Set the clone's own active flag to false before moving it. While inactive, disable copied colliders, drag handlers and auto-resize of clone colliders. Do not depend on deferred component destruction. Reject a template with unsafe child scripts or serialized text IDs that can overwrite the entry during initialization.
3. Set the name to `DetailLabel`, move to the original parent with local coordinates preserved, and apply baseline styling, width, multiline, `ResizeHeight` (3) and `maxLineCount = 0`. Keep direct references because sibling names are identical. With the final path in place, assign only `E[i]` while inactive and enable once. Verify that the first active observation has the right source and the resizer applies. Avoid a blind second write or global hook suppression.
4. For a proven synthetic marker, use a separate non-interactive hanging bullet. If it is a label, call the public `AutoTranslator.Default.IgnoreTextComponent` before any marker text write or activation. Check reload as well as initial display. Prefer a non-text decoration if the marker cannot remain isolated.

### Separate physical geometry from the current binding

| State | Lifetime | Rule |
|---|---|---|
| Baseline | One verified physical plate and label in a stable parent/layout | Snapshot once at a proven clean point before any plugin mutation. Preserve local position, width, height, pivot, reference line height and every property the plugin changes. A `SetText` Prefix alone is no proof of pristine state. |
| Binding | Controller generation, TEXT index, physical plate/label and ordered entry identities | Own label and bullet references, pending refreshes and scroll state here. Never infer identity from displayed text, which XUAT can change. |
| Measurements | Current rendered stack | Recompute from actual widths, font metrics, heights and pivots. Never promote a measured or indented label to the baseline. |

On true release restore owned properties before returning the object to the pool. Retain a valid baseline across ordinary reuse. Discard it on destruction, replacement, reparenting or a real native layout change. Recapture only after restoration and a verified native reset. Check live object identity as well as IDs. Never restore an old width onto a newly sized viewport.

| Event | Active response |
|---|---|
| Same slot, same generation and entries | Let native `SetText` run. Reuse the stack. Repair changed geometry and mark it dirty once. Do not rewrite translated siblings, recreate clones, reset offset or synthesize a press. |
| `setAllPartsDisable` inside a refresh | Suspend the binding while the callback resolves. Reuse it if the same TEXT slot returns. Retire it on a confirmed role change, release or unmatched end of the observed bind cycle. |
| Re-entry during layout or bounds refresh | Guard per binding. Coalesce changes into a later bounded pass, skip unchanged size writes and ignore stale generations. A recursive callback must not schedule an endless refresh loop. |
| New contents, different plate, header/tag reuse or close | Cancel pending work, deactivate owned objects immediately, destroy them once, restore owned state and bind afresh only for a verified TEXT slot. Check late MTL on recycled `L[0]` separately. A generation guard protects only plugin work. [Unity defers destruction](https://docs.unity3d.com/6000.0/Documentation/ScriptReference/Object.Destroy.html). |

### Stack and scroll without stealing input

Use `Layout.cs` for Unity access and `LayoutState.cs` for pure layout decisions. In the original label's parent space, for unscaled aligned widgets, compute the following from the saved baseline and current measurements. Convert corners to a shared space first if transforms differ.

```text
top       = baseY + baseHeight * (1 - basePivotY)
left      = baseX - baseWidth * basePivotX
indent    = syntheticBullet ? bulletIndent : 0
width     = baseWidth - indent
localX    = left + indent + width * pivotX
cursorY   = top initially, then previous bottom minus the section gap
localY    = cursorY - measuredHeight * (1 - pivotY)
bottom    = cursorY - measuredHeight
```

Use the larger of the text and marker extents for each row. Round the total height up and include bottom padding. Derive fractional gaps from the effective line height. Recheck overflow, line limit, widths, effective font, spacing, pivots and actual heights after activation, MTL and hotkeys. Coalesce changes into one reflow per frame with a bounded follow-up after NGUI settles.

- **Content bounds.** Preserve the native slot below any headers and tags. Verify that the scroll extent includes the last line and padding. Refresh `InvalidateBounds()` and `UpdateScrollbars(true)` on changed extents. If variable item sizes drive placement or culling, update the observed item size through `CustomUIScrollContent.SetVariableItemSize` only when needed. Verify trailing plates and avoid shifting them twice.
- **Input bounds.** Prefer an existing viewport-wide `dragAreaCollider` wired to the correct `UIScrollView`. A viewport target need not grow with the content. If the only receiver moves with the text, adjust the verified dedicated target to cover the stack in its own coordinates. Keep controls and the scrollbar reachable. Never add a collider per clone or enlarge an unrelated parent.
- **Scroll state.** Check that the view is enabled on each supported path after takeover. Enable it when required. Retain native culling and drag settings unless an observed failure requires a scoped override. Save and restore any changed flags or collider geometry. Clamp on initial layout or when shrink leaves an invalid offset, deferring correction during a drag. Preserve valid offsets across growth and repeated binds. Avoid forced `CallOnPress`, unconditional scroll resets and per-frame scrollbar writes.

### Coexistence and ownership

Retain `Disabled`, passive `Observe`, `Standalone` only with Dakari absent, and `TakeOverVerified` only with the verified installation. Keep the hard XUAT and soft `PriconneTLFixup` dependencies. Preflight all required targets before any removal. Check GUID `PriconneTLFixup`, version `1.7.0`, SHA-256 `81935febcf3682ac580504cbf95a96319a1420723c684f626115c1b3b53ff1c6`, owner `com.github.kevga.priconnetlfixup`, patch counts, kinds and exact signatures.

| Target | Only patch eligible for selective removal |
|---|---|
| `PartsMonsterDetailTextController.Initialize` | `SkillDescriptionPatch.Prefix` |
| `PartsMonsterDetailTextPlate.SetText` | `MonsterDetailOverflowPatch.Postfix` |
| `PartsDialogMonsterDetail.InitializeParam` | `MonsterDetailScrollContainerPatch.Postfix` |
| `PartsDialogMonsterDetail.OnDestroy` | `MonsterDetailScrollContainerPatch2.Postfix` |

Use exact-method unpatching only. Preserve all unrelated hooks and the original DLL. On preflight mismatch log `CONFLICT` without mutation. Log `BEGIN` and `OK` per operation. After a partial install failure report `PATCH_FAILED`, identify the last operation and require restart with the plugin removed. Never claim that a partial takeover left the original state intact.

## Verification and durable handoff after Step 2

These checks belong to a separate verification assignment. Update the linked-source test project when retiring `Description.cs`. Keep the pure entry and layout models independent of Unity and Harmony. Replace obsolete bridge tests in `test/Priconne.BossDesc.Tests/ProofTests.cs` and retain the strict ownership checks.

```powershell
dotnet build src/PriconneBossDescFixup/PriconneBossDescFixup.csproj -c Release
dotnet test PriconneBossDescFixup.sln -c Release
```

Expect a clean Release build, one deployable plugin and passing tests. Cover exact decoded keys, native versus synthetic bullets, display ties, missing captures, pivot and gap math, one and six entries, repeated indentation, refresh recursion and stale generations. Growing the third row by 80 should move only the following rows down by 80.

| Active live check | Evidence needed to pass |
|---|---|
| Startup and fallback | Four exact removals under takeover, unrelated font, popup, bubble and atlas patches intact. Verify safe conflict handling, uncaptured native panels and complete recovery after a staged failure. |
| First activation | With `L[0]` already translated and again with a cold cache, correlate each clone with its first source, path and displayed result. No copied comment, translated source, marker key or duplicate MTL work. A deduplicated output file alone cannot establish this. |
| MasterDB and Mimi | Compare displayed sources with decoded export keys. Check modern, override, legacy and Shadow cases. Use a known miss and mixed coverage. Separate literal, alias and regex hits from actual MTL requests. Confirm matching `0_MasterDB/Enemies.txt`, `Units/*.txt` or `Skills_Shared.txt` wins after reload without key edits. |
| Reading and dragging | Verify headers, tags and no-tag layouts, effective size 20 on the matching big-dialog path, hanging bullets and no clipping or overlap. At top, middle and bottom, start drags on text, gaps, bullets and the final lines. Check thumb travel, last-line padding, surrounding controls and short descriptions. |
| In-place changes | During mid-scroll refresh, staggered MTL, repeated `Alt+T` and changed `Alt+R` while open, check every label, marker, font, height and offset. Record reopen behavior separately. A reopen cannot establish an in-place pass. |
| Pooling and cleanup | Cycle boss → mob → Shadow → supported special dialog → boss. Verify real physical reuse, stable baseline, no cumulative indent, no stale translations or orphan objects and bounded refresh counts. Report any case where reuse or re-entry was never exercised. |

Publish the durable Rev 4 plan with the observed paths, decisions, build identity and remaining limitations. Keep this coordination plan linked to the evidence. No corpus cleanup, binary edits to Dakari's plugin or changes to XUAT core are part of Rev 4.
