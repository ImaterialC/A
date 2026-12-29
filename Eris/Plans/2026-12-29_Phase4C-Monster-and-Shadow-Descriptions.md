# Eris Phase 4C Monster and Shadow descriptions

Players should be able to read a Boss’s full mechanics or a Shadow’s actual skills in English, at a legible size, down to the last line. Keep the game’s selection of comments, overrides, levels and skill variants. Reuse the English text already available to other screens.

[Implementation phases](#proposed-implementation-phases) · [Acceptance checks](#independent-acceptance-checks) · [Binary, DB and PC evidence](./2026-12-29_Phase4C-Monster-and-Shadow-Evidence.md)

**Agreed delivery boundary.** Design both tracks together and release them independently. Monster Detail may ship first. Shared Phase 4C work owns residual names outside the dialog. A missing dynamic name rule cannot block Monster Detail.

**Agreed translation priority.** Prefer `0_MasterDB` for `skill_data.description` and keep existing translations as fallback. Playable units and Shadows that read the same skill get the same English wording. This applies to base, skill+ and 6-star rows, as well as enemy skills in that column.

**Agreed release rule.** Track missing comments and encounter overrides in a separate translation backlog. Monster Detail can ship with gaps if the dialog keeps the correct Japanese text readable alongside translated blocks. Losing a previously available translation or showing the wrong mechanics still blocks release.

**Agreed marker default and controls.** Ship the Android patcher field and runtime configuration together. Both default to `►` (U+25BA). A fresh install, an older config without this setting and a reset must all show `►` in the editor and beside each dynamic Shadow skill.

## In scope

- Boss comments, encounter overrides, prewritten enemy descriptions and numbered Boss skills.
- Dynamic Shadows that reuse playable base, skill+ and 6-star descriptions. Show one configurable marker per skill and align wrapped lines with the first word.
- Word wrapping, readable font size, headers and tags, drag scrolling, visible overflow feedback, plate reuse and safe fallback on JP 330 ARM64.
- A separate design for Shadow names and related text outside Monster Detail, aligned with the [Phase 4C roadmap](https://github.com/ImaterialC/A/blob/cc8f377e7958b0a96587286c3531f068e076295f/Eris/Plans/2026-12-28_Phase4-Master-Roadmap-and-Wishlist.md) and [kickoff handover](../Handovers/2026-12-29_Phase4A-4B-Complete_Phase4C-Kickoff_Handover.md).

## What changes the design

[Investigation evidence](./2026-12-29_Phase4C-Monster-and-Shadow-Evidence.md) includes binary identity, method spans and calls, PC source deltas, DB coverage and the outside-dialog inventory. These are static and offline results. Android visual and call traces remain open.

- All three client loaders reach the existing `Query.GetText` hook. All nonblank JP skill IDs found through the Shadow and playable prefab joins matched English. Rebuilding a Shadow skill list from IDs would risk changing the game’s selection.
- The compiler misses 38 numbered skill rows, 233 unit comments and all 262 overrides. Seventeen exact template pairs can address the numbered rows. Missing comments need separate content work. Never replace an encounter override with a different unit description.
- All 425 Shadow name rows matched. Some other uses remove a suffix or add punctuation. Verify their output before adding a dynamic rule.
- Android still splits English at 22 units. Translating a row early fixes dictionary matching but leaves the layout problem. The PC getter observation does not transfer to Android, where the Boss getter has a direct caller.

## Proposed design for Monster Detail

### One skill from DB to screen

Consider Yui’s Shadow 600201. On a 6-star selection, the game can read playable UB 1002011 instead of 1002001. Equipment controls the two main skill slots independently. Let it read `skill_data[1002011][46]`, choose the support section and format the skill. Capture the result immediately before chopping. Draw the marker outside the body, so continuation lines align with the first word.

```text
MasterDB cell → eris-compile → master.json → Query.GetText → game cache
                                                              ↓
                                      game selects, formats and sorts
                                                              ↓
                          measure uncut text → native TEXT rows → scroll
```

### Compiler and content

**Keep the current pack contract.** Continue using the projected table, row and column. Keep translation in the DB path. Avoid a second runtime dictionary, XUAT callback emulation, Harmony takeover and reconstruction from chopped text.

**Select wording once at compile time.** Keep the source path when parsing `0_MasterDB/` literals, before the maps merge. For `skill_data.description` only (projected column 46), try a unique normalized match first. If absent, conflicting or invalid, run the existing master, global and regex lookup. Check both results for blank or unchanged text, unresolved backreferences and placeholder parity. Keep the current order for names, comments, overrides and UI text.

**Audit the change by cell.** Yui’s first skill 1002002 should now read “Deals medium magic damage to 1 enemy directly ahead.” The [offline comparison](./2026-12-29_Phase4C-Monster-and-Shadow-Evidence.md#translation-priority-and-skill-coverage) found 1,621 differences and 428 matches that rely on fallback. Record the selected source, alternatives, rejection reasons and misses. Confirm the actual change count with a pack comparison.

**Repair numbered headings narrowly.** Prefer explicit `【スキル{0}】` → `[Skill {0}]` full-description pairs in the translation corpus. If working only in Eris, derive candidates offline only on a missed skill description. Require matching JP and EN heading numbers, exact body identity on the JP side, one unique English template and intact placeholders, tags and line breaks. Reject disagreement. Preserve the game’s sort metadata, native slot expansion and support delimiter. No broad numeral replacement or pack schema change.

**Keep the right mechanics on a miss.** Respect the game's selection even when the override is untranslated. An empty override stays empty. A null override allows the unit comment. Distinguish stored backslash-n from real LF, preserve intentional breaks and avoid converting either twice. Do not use a translated base skill for a missing evolved one.

**Produce a separate comment backlog.** Group missing source text within each table and retain every affected `unit_id` or `enemy_id`. Keep the original text and escape sequences for translators. Report distinct texts and affected rows separately. For example, the 262 missing overrides contain 140 distinct texts. Reconcile the list on each compiler replay and distinguish offline misses from encounters observed on device.

### Native layout

**Prove the path first.** Add a capability-gated Monster Detail path under `mod_skill_boss_layout` using the existing registry, typed resolver and platform services. Start with read-only traces on ordinary and trial dialogs. Correlate row hits with builder inputs, before/after line counts and binding events. Distinguish cold loads from warm cache reuse. Log identifiers and counts rather than complete text. Treat guest and special modes as separate cases until their bindings are verified.

**Use the fewest proven interception points.** Start with an outer detail builder scope and a nested Shadow builder scope. Capture plain wrapper input before splitting. The wrapper’s x0 can hold a string or a boolean, so never use it as a dialog pointer. Validate the actual plate and controller references. A second embedded label shares the same name. Keep state per thread, scoped and re-entry safe. Preserve the original arguments and return value as fallback. Add comment handling only for colored paths that need it. Avoid hooking the Boss getter, individual skills or generic Unity text setters for translation.

**Prefer measured native rows.** On the Unity thread, use actual label bounds, effective font and spacing after Eris styling. Probe with a verified inactive, noninteractive label if necessary. Measure words with the game’s font metrics. Preserve hard breaks, tags, color spans, spacing and existing body bullets. Split only overlong tokens at safe text boundaries. Reject unsupported markup, missing glyph metrics or line heights exceeding native pitch. Do not silently shrink text.

- Where measurements are available in the wrapper, retain the stock result and return a fresh managed line list only for a fully valid block. Let native AddRange, sorting, spacers and controller initialization build the scroll model.
- If final metrics first exist at controller initialization, keep unwrapped blocks associated with their actual native output identities. Stage a replacement list there only on a complete, ordered match. Never infer block boundaries by joining chopped strings. Preserve a usable stock list for recovery.
- Mark Shadow rows only when the proven builder and expected format agree. Remove one synthetic marker, reserve a measured gutter on all its lines and draw one marker on the first. Preserve independently translated ► in Boss or prewritten comments. Key decoration by session and line identity, never text alone. Reset before every rebind, including header, tag and hidden items.
- Retain native 24-unit row pitch and recycling only if device measurements prove they fit. If they fail, evaluate one terminal variable-height TEXT with inactive sibling clones and measured stacking, following the [PC layout evidence](./2026-12-29_Phase4C-Monster-and-Shadow-Evidence.md#installed-pc-behavior-versus-the-xuat-pin). Avoid shipping two competing layout engines.

**Coordinate with UI translation.** A formatted or wrapped substring may no longer match the DB output hash. Pass scoped translation provenance to the existing label styling path for owned rows. Prevent a second lookup, restore styles on reuse and avoid global output registration for fragments. Preserve stock behavior when translation is disabled.

**Preserve scrolling.** Count the entire content including every header and tag row. Check fit, drag bounds and the last line before adding any scrollbar intervention. If needed, validate the sibling vertical bar and its sprites, update bounds and thumb through native methods, and restore the saved state on fit or retirement. A missing cosmetic bar must not disable drag. Never add a collider, force a clamp while dragging or replace the global marker template.

**Handle lifecycle and failure.** Resolve typed methods, exact fields and known ARM64 spans ≥16 bytes before enabling changes. Keep partially installed detours inert. Reject missing or ambiguous identities and unknown spans locally. Use managed calls with exception checks, rooted temporary lists and strings, weak ownership for long-lived UI references and write barriers for managed field writes. Release state at close, rebind, invalidation or module reset. Restore owned geometry and retire clones. If substitution has occurred, replay the retained native model once after callbacks unwind. No retry loop.

### Shadow marker settings and rendering

**Use one setting.** The proposed Eris equivalent of PC `ShadowBulletSymbol = ►` is `modules.mod_skill_boss_layout.shadow_bullet_symbol` in `config.json`. Extend the [native config reader and writer](https://github.com/ImaterialC/Eris/blob/10d86af722663c1aa5c00c1478a0e700976f022c/runtime/src/core/config.cpp) and [Android config store](https://github.com/ImaterialC/Eris/blob/10d86af722663c1aa5c00c1478a0e700976f022c/patcher/app/src/main/kotlin/dev/imaterial/cornelia/eris/data/RuntimeConfigStore.kt) with the same UTF-8 default and validation. Preserve valid custom values on upgrade.

**Edit in the patcher.** Add a single-line “Shadow bullet symbol” field under Monster Detail on the [settings screen](https://github.com/ImaterialC/Eris/blob/10d86af722663c1aa5c00c1478a0e700976f022c/patcher/app/src/main/kotlin/dev/imaterial/cornelia/eris/ui/screens/HomeScreen.kt#L63). Follow existing save, restart, reset and undo behavior. Trim surrounding spaces. Reject blanks, markup, controls and multiline values. Keep invalid edits out of the file. For invalid manual values use `►` in memory and preserve unrelated settings.

**Verify the visible default.** The [bundled fonts lack ►](./2026-12-29_Phase4C-Monster-and-Shadow-Evidence.md#prefab-and-font-constraints). Check the actual font, glyph and measured width on the marker label. If the active font cannot render U+25BA, use a verified font on that label alone. If necessary, ship a compatible font asset containing U+25BA. Keep the body font and translation keys unchanged. Check bullets inside authored comments separately.

**Handle unsupported custom symbols.** If a symbol is missing or too wide for a single marker line, render `►` without overwriting the saved preference. If the default asset also fails, keep the skill readable with a supported emergency marker and log the failure. A substitute does not pass the default rendering check.

## Proposed design for names outside Monster Detail

1. Verify exact DB, path, wildcard and ConstText results on enemy lists, battle timelines and dungeon details. Check already-English names before any suffix removal. Treat authored missions, music and effect descriptions as complete entries.
2. Keep the existing UI priority and guarded story behavior. Only if a full name still misses on an observed label, use `mod_ui_regex` with a bounded, anchored whole-name rule, literal suffix filter and known English names or variant aliases. Use the shared bounded cache keyed by context and pack generation. Leave unknown names intact. Preserve punctuation and do not process sentences, descriptions or translated outputs again.
3. Check whether the exact path already covers every observed surface. If so, ship verification and any needed exact entries without a new rule. Keep independent TP, literal and description rules until their own replacements are proven.

## Proposed implementation phases

Start by tracing one Boss and one Shadow on JP 330. Use the [pinned investigation](./2026-12-29_Phase4C-Monster-and-Shadow-Evidence.md#inputs-and-method) as the baseline. Compiler work and the independent name checks can run alongside the device trace.

| Work | Prerequisite | What it delivers |
| --- | --- | --- |
| 1 · Android call trace | Identify the installed binary and pack | Verified interception points and a choice of where to measure text |
| 2 · Compiler | Identify the DB and corpus | Shared skill translations, numbered Boss skills and a separate comment backlog |
| 3 · Native layout | Phase 1 confirms the path | Measured, scrollable rows with safe plate reuse |
| 4 · Marker and settings | Settings work can start immediately. Visual checks need phase 3. | One visible hanging marker and matching patcher and runtime controls |
| 5 · Monster Detail release | Phases 2, 3 and 4 pass together | Device evidence and a tested way to disable the change |
| Outside names · Independent | Identify the pack and affected labels | Verified name coverage and only the extra rules proven necessary |

### 1 · Prove the Android path before changing text

**Trace the smallest useful case.** Under Phase 4C-1, use the [registry](https://github.com/ImaterialC/Eris/blob/10d86af722663c1aa5c00c1478a0e700976f022c/runtime/src/modules/registry.cpp), existing DB diagnostics and a diagnostic mode that returns original results. Compare Sagittarius 301803 and Yui 600201 from a cold start and on reopen. Include the trial route. Record the build ID, pack version, selected skill IDs, projected columns, hit status and line counts. Allow a cached object to bypass the DB on reopen.

**Decide where to intervene.** Check [typed candidates and surviving calls](./2026-12-29_Phase4C-Monster-and-Shadow-Evidence.md#candidate-targets) on the installed build. Follow `createDetailStringList` through `createShadowSkillDescription` or the Boss branch to `noColorStringToLineStringList`, then through controller `Initialize` and `callbackContentSetData` to the live plate. Record where final font metrics, tags and clipping bounds become reliable. Check the Android marker template, support delimiter and newline conversion.

**Pass or stop.** Require the expected text before splitting, a proven link to the final rows and unchanged stock behavior. If a known DB hit disappears before formatting, diagnose the query, cache or formatter first. If the wrapper is bypassed, require another verified source of uncut text before proceeding on that route. Leave unproven routes stock. Never compensate with a short detour, hard-coded RVA or inferred receiver.

### 2 · Deliver the compiler changes independently

**Compare two builds from the same inputs.** Replay the pinned compiler first. Then change source selection in `xunity_parser.py` and `builders/master.py` using the [column-specific rules](#compiler-and-content). Compare emitted cells, including alternatives and rejection reasons. Keep the projected schema and DB hook stable. Check Yui 1002002 on both surfaces and Mifuyu 1169013 through the playable join.

**Verify the separate heading repair.** Check the 17 candidate templates against all 38 numbered misses, including Sagittarius 3018032–35. The target on these pins is 2,916 accepted descriptions with all 2,878 earlier hits retained. Check the actual `{0}` placeholder, sort tags and line breaks. The full build still needs to confirm these targets.

**Pass or isolate.** Require an explained diff for every changed cell and no unrelated priority changes. Keep ambiguous templates in JP and report the affected IDs for exact corrections before accepting the heading repair. Reject any loss of prior coverage. Publish the comment backlog separately. A baseline mismatch calls for reconciling inputs before comparing counts.

### 3 · Wrap and scroll using the game’s rows

**Start with plain text.** Add the builder scopes and measured word wrapping under `mod_skill_boss_layout`. Keep layout and lifecycle code in platform-neutral C++17. Use the existing Android hook service. First demonstrate a Boss paragraph and a Shadow skill with the stock marker. Add the colored path once its span handling is proven. Keep UI styling scoped to owned rows in `ui_hook.cpp`.

**Choose one layout path from the trace.**

| Observation | Action |
| --- | --- |
| Final metrics are stable at the wrapper | Return validated lines before native list assembly. |
| Metrics arrive at controller initialization | Replace only a complete list whose captured blocks match the native rows in order. |
| Text or marker height exceeds the 24-unit pitch | Stop the fixed-row rollout. Evaluate the [terminal TEXT approach](./2026-12-29_Phase4C-Monster-and-Shadow-Evidence.md#installed-pc-behavior-versus-the-xuat-pin) against Android recycling and scrolling before selecting it. |
| Row identity or fit remains uncertain | Keep or restore the stock list and report the failed capability. |

**Pass or restore.** Compare exact fit and one-line overflow with zero, one and multiple tag rows. Verify the last line remains visible after drag release. Add the scoped scrollbar repair only if native refresh fails. Recycle a TEXT plate into a header, tags and a hidden item. Require clean geometry, no stale decoration and a single safe return to stock after a simulated binding loss.

### 4 · Ship the marker and editor together

**Connect the settings.** Under Phase 4C-3, implement the [shared marker setting](#shadow-marker-settings-and-rendering) in the native module config and Kotlin store, view model and settings field. Check old configurations, invalid manual input, reset, undo and unrelated settings before integrating with the dialog. Coordinate any extra font asset with Phase 4C-2.

**Verify the rendering.** Use phase 3 measurements to reserve the gutter and bind the marker only on the first line. Compare a dynamic Yui skill with prewritten 216501 and a Boss body bullet. After changing the symbol and restarting, only generated markers should change. Confirm alignment after scrolling offscreen and back.

**Pass or correct.** Require a screenshot showing the actual default `►` with the release font setup, plus a supported custom symbol and an unsupported one. If the default fails, fix marker font coverage before release. Keep the saved value intact during fallback.

### 5 · Verify and release Monster Detail

**Integrate on the same build.** Run the [shared skill and Monster Detail checks](#independent-acceptance-checks) on MuMu Android 15 and a physical non-root ARM64 phone under Phase 4C-4. Record the APK, runtime, pack and game build identities, active hooks and spans, cold and warm traces, screenshots and drag results. Repeat Tutorial Story 21/22 to catch adjacent-method damage. Mark any unobserved path as unverified.

**Check recovery independently.** With the new pack installed, disable layout and restart. Expect stock layout with the translated DB content intact. With layout enabled and the outside-name rule off, repeat the Boss and Shadow cases. If wording regresses, restore the previous pack and restart to clear cached rows. If layout regresses, disable the module independently. Missing comment translations stay on the backlog.

### Independent Phase 4C track · Shadow names

**Verify first.** Compare actual pack output against the [358 distinct names and 425 rows](./2026-12-29_Phase4C-Monster-and-Shadow-Evidence.md#shadow-text-beyond-the-dialog). Capture the input and displayed result at the enemy list, battle timeline and dungeon label with Monster Detail disabled. Test a variant, a duo, suffix removal and the dungeon question mark. Keep the four missed mission rows as two complete source sentences for translation.

**Release on its own evidence.** If exact entries cover every observed label, close the track with those results. For a confirmed dynamic miss, use the [bounded name rule](#proposed-design-for-names-outside-monster-detail) after the shared Phase 4C-1 matcher is available. Compare enabled and disabled output for each affected label. Reject a rule that rewrites prose, unknown units or already-English text. Remove only that rule on regression. This track has no dependency on phases 1–5.

## Independent acceptance checks

| Track | Cases | Required result |
| --- | --- | --- |
| Shared skills | Yui 1002002, identical entries, missing, conflicting and invalid preferred entries, no valid translation | Prefer valid `0_MasterDB` wording on both surfaces. Preserve all 2,878 baseline hits, including the 428 fallback cases. Keep JP on unresolved misses. Other columns retain their priority. |
| Monster Detail | Sagittarius, Wild Griffon, Dark Gargoyle, Goblin Guard, an override hit and a miss | Correct selection, skill numbers and order, preserved headings, no synthetic duplicates or lost lines. |
| Monster Detail | Missing override 105790401, empty and null overrides, JP comment with translated skills | Show the selected text in full and keep the English skills. Reconcile missing cells with the backlog. Use a supplied translation fixture to exercise an override hit while the pinned corpus has none. |
| Monster Detail | Yui base and 6-star, Mifuyu enhanced second skill, static 216501, zero and empty slots | Correct IDs and shared wording. One marker per dynamic skill, none on blank entries. |
| Monster Detail | Fresh install, older config, editor and manual changes, restart, reset and undo | Confirm visible `►` on Android with the shipped fonts. A supported custom symbol survives restart, reset restores `►` and undo restores the prior value. Other modules remain intact. |
| Monster Detail | Long words, rich text, custom and unavailable glyphs, changed font, exact fit, one-line overflow, multiple tag rows | No mid-word breaks where a word fits, clipping or overlap. Thumb tracks drag. Last line reachable and still visible at rest. |
| Monster Detail | Trial, close/reopen, fast rebind, warm cache, missing binding, bad span, module disabled | No stale marker or damage to HP, weakness, tags, native input or adjacent methods. Stock fallback works. |
| Shared names | Base, variant, duo, unknown, already English, suffix removal, dungeon punctuation and mission prose | One correct transformation per verified surface. No JP stem plus English suffix or accidental sentence rewrite. Works with the layout module off. |

For implementation, compare compiler output against the pinned replay, verify the selected methods on the installed build, and capture before/after screenshots and drag traces on Android 15 and physical ARM64. Each track must work with the other disabled. Keep device checks separate from host tests and binary inspection.
