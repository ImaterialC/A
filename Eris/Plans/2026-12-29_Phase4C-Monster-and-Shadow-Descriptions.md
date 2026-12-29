# Eris Phase 4C Monster and Shadow descriptions

Players should be able to read a Boss’s full mechanics or a Shadow’s actual skills in English, at a legible size, down to the last line. Keep the game’s selection of comments, overrides, levels and skill variants. Reuse the English text already available to other screens.

[First coding handoff](#first-coding-handoff) · [Implementation phases](#proposed-implementation-phases) · [Acceptance checks](#independent-acceptance-checks) · [Binary, DB and PC evidence](./2026-12-29_Phase4C-Monster-and-Shadow-Evidence.md)

**Agreed delivery boundary.** Design both tracks together and release them independently. Monster Detail may ship first. Shared Phase 4C work owns residual names outside the dialog. A missing dynamic name rule cannot block Monster Detail.

**Agreed translation priority.** Prefer `0_MasterDB` with existing translations as fallback. The revised plan applies this to `skill_data.description` and, following the [comment audit](./2026-12-29_Phase4C-Monster-and-Shadow-Evidence.md#enemy-comment-precedence), to `unit_enemy_data.comment` and `enemy_comment_override.comment`. Playable units and Shadows that read the same skill get the same English wording. This applies to base, skill+ and 6-star rows, as well as enemy skills in that column.

**Agreed release rule.** Track missing comments and encounter overrides in a separate translation backlog. Monster Detail can ship with gaps if the dialog keeps the correct Japanese text readable alongside translated blocks. Losing a previously available translation or showing the wrong mechanics still blocks release.

**Agreed marker default and controls.** Ship the Android patcher field and runtime configuration together. Both default to `►` (U+25BA). A fresh install, an older config without this setting and a reset must all show `►` in the editor and beside each dynamic Shadow skill.

## First coding handoff

**Proceed authorizes PR-1 only.** The phases below describe the whole project. The first coding pass delivers two separable changes in Eris, with one handoff.

| PR-1 work | Stop at |
| --- | --- |
| Phase 2, source priority only | In `xunity_parser.py` and `builders/master.py`, retain preferred literals and select validated values for the three specified columns. Preserve current fallback and the pack format. |
| Phase 1, observation only | Add the opt-in JP 330 trace described [below](#1--prove-the-android-path-before-changing-text) and bounded return diagnostics in the existing DB hook. Include the stock glyph probe. Forward every game call unchanged. |

Defer numbered heading repair, translation edits, backlog publication, new test code, layout changes, scrollbar work, marker drawing, assets, persistent settings, Kotlin UI, Unit Skill Detail and outside names. No general telemetry framework. The compiler can be evaluated independently if a device route fails.

**Coding stops here.** Follow the workspace coding rule. At most one syntax or type check, no retries, tests, builds, mass formatting, source documentation or source delivery. Push one concise Markdown handoff to `ImaterialC/A` covering changes, test focus, remaining chores and unverified items. End with `[HANDOFF: READY FOR TESTING & CHORES]` and the report URL. No automatic continuation into QA or phase 3.

**Testing and Chores own verification.** Use the pinned inputs for a before/after pack diff and a few targeted cases in the existing suite. Exercise 314807, one trimmed key, the four fallback IDs, Yui, an invalid or conflicting preference, and a missing override. Check unrelated columns by diff. Use GitHub Actions for the NDK and JDK builds. [Patcher CI needs a manual dispatch](./2026-12-29_Phase4C-Monster-and-Shadow-Evidence.md#module-and-qa-boundaries) on the reviewed branch for this change set. Match its run SHA to Runtime CI and the compiler revision before using its APK to patch JP 330 for MuMu. Record the game Build ID, runtime, APK and pack hashes, settings and traces. A green build alone cannot select a layout path.

**Next decision.** Return the pack diff and [MuMu observations](#1--prove-the-android-path-before-changing-text) for review. If a route lacks uncut text, row identity or trustworthy metrics, narrow the next pass to that missing evidence. Only a separately authorized phase 3 uses the verified route. Heading repair and missing translations can proceed independently in later work.

## In scope

- Boss comments, encounter overrides, prewritten enemy descriptions and numbered Boss skills.
- Dynamic Shadows that reuse playable base, skill+ and 6-star descriptions. Show one configurable marker per skill and align wrapped lines with the first word.
- Word wrapping, readable font size, headers and tags, drag scrolling, visible overflow feedback, plate reuse and safe fallback on JP 330 ARM64.
- A separate design for Shadow names and related text outside Monster Detail, aligned with the [Phase 4C roadmap](https://github.com/ImaterialC/A/blob/cc8f377e7958b0a96587286c3531f068e076295f/Eris/Plans/2026-12-28_Phase4-Master-Roadmap-and-Wishlist.md) and [kickoff handover](../Handovers/2026-12-29_Phase4A-4B-Complete_Phase4C-Kickoff_Handover.md).

## What changes the design

[Investigation evidence](./2026-12-29_Phase4C-Monster-and-Shadow-Evidence.md) includes binary identity, method spans and calls, PC source deltas, DB coverage and the outside-dialog inventory. These are static and offline results. Android visual and call traces remain open.

- All three client loaders reach the existing `Query.GetText` hook. All nonblank JP skill IDs found through the Shadow and playable prefab joins matched English. Rebuilding a Shadow skill list from IDs would risk changing the game’s selection.
- On the pinned corpus the compiler misses 38 numbered skill rows, 233 unit comments and all 262 overrides. Seventeen exact template pairs can address the numbered rows. Missing comments need separate content work. Never replace an encounter override with a different unit description.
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

**Select wording once at compile time.** Preserve a separate index of active `0_MasterDB/` literals before the maps merge. Consult it only for `skill_data.description` (46), `unit_enemy_data.comment` (12) and `enemy_comment_override.comment` (1). Match the table and projected column together. Use the parser’s player-name and newline normalization. Try the exact normalized key, then its trimmed form only if absent. Accept a single distinct valid value. For an absent, conflicting or rejected preference, run the unchanged master/global, stripped and regex lookup. Apply the builder checks to both paths for blank or unchanged values, unresolved backreferences and placeholder parity. Leave names, UI lookup and all other columns untouched.

**Audit the change by cell.** Yui’s first skill 1002002 should now read “Deals medium magic damage to 1 enemy directly ahead.” The [offline comparison](./2026-12-29_Phase4C-Monster-and-Shadow-Evidence.md#translation-priority-and-skill-coverage) found 1,621 differences and 428 matches that rely on fallback. Record the selected source, alternatives, rejection reasons and misses. Confirm the actual change count with a pack comparison. For [comments](./2026-12-29_Phase4C-Monster-and-Shadow-Evidence.md#enemy-comment-precedence), expect only unit 314807 to change. Preserve all 1,952 hits, including the four supplied by `2_MasterDB`. Expect zero new overrides on these pins. Use the QA comparison for provenance and counts without adding a runtime dictionary or shipping an audit file.

**Repair numbered headings narrowly.** Prefer explicit `【スキル{0}】` → `[Skill {0}]` full-description pairs in the translation corpus. If working only in Eris, derive candidates offline only on a missed skill description. Require matching JP and EN heading numbers, exact body identity on the JP side, one unique English template and intact placeholders, tags and line breaks. Reject disagreement. Preserve the game’s sort metadata, native slot expansion and support delimiter. No broad numeral replacement or pack schema change.

**Keep the right mechanics on a miss.** Respect the game's selection even when the override is untranslated. An empty override stays empty. A null override allows the unit comment. Distinguish stored backslash-n from real LF, preserve intentional breaks and avoid converting either twice. Do not use a translated base skill for a missing evolved one.

**Produce a separate comment backlog.** Group missing source text within each table and retain every affected `unit_id` or `enemy_id`. Keep the original text and escape sequences for translators. Report distinct texts and affected rows separately. For example, the 262 missing overrides contain 140 distinct texts. Reconcile the list on each compiler replay and distinguish offline misses from encounters observed on device.

### Native layout

**Give Monster Detail its own switch.** Use `mod_monster_detail` in the registry, config and Android section. Treat `mod_skill_boss_layout` as the [roadmap grouping](./2026-12-29_Phase4C-Monster-and-Shadow-Evidence.md#module-and-qa-boundaries) for two dialogs. No shipped key at the pin requires an alias or migration. A single switch would couple independent hooks, failures and resets. Give `PartsDialogUnitSkillDetail` its own lifecycle when scoped. Share pure measurement helpers and compiled skill wording. Turning off Monster Detail leaves both intact. PR-1 introduces no public settings.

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

**Keep reset local.** Use `modules.mod_monster_detail.enabled` for the independent layout switch. Reset only this module’s fields. The proposed Eris equivalent of PC `ShadowBulletSymbol = ►` is `modules.mod_monster_detail.shadow_bullet_symbol` in `config.json`. Extend the [native config reader and writer](https://github.com/ImaterialC/Eris/blob/10d86af722663c1aa5c00c1478a0e700976f022c/runtime/src/core/config.cpp) and [Android config store](https://github.com/ImaterialC/Eris/blob/10d86af722663c1aa5c00c1478a0e700976f022c/patcher/app/src/main/kotlin/dev/imaterial/cornelia/eris/data/RuntimeConfigStore.kt) with the same UTF-8 default and validation. Preserve valid custom values on upgrade.

**Edit in the patcher.** Add a single-line “Shadow bullet symbol” field under Monster Detail on the [settings screen](https://github.com/ImaterialC/Eris/blob/10d86af722663c1aa5c00c1478a0e700976f022c/patcher/app/src/main/kotlin/dev/imaterial/cornelia/eris/ui/screens/HomeScreen.kt#L63). Follow existing save, restart, reset and undo behavior. Trim surrounding spaces. Reject blanks, markup, controls and multiline values. Keep invalid edits out of the file. For invalid manual values use `►` in memory and preserve unrelated settings.

**Try existing fonts first.** The [bundled Nunito fonts lack ►](./2026-12-29_Phase4C-Monster-and-Shadow-Evidence.md#prefab-and-font-constraints). Use the phase 1 comparison to shortlist the active font or the stock JP font for the marker alone. If stock works, verify that the original font remains obtainable with replacement enabled, keep its compatible material on this label and exclude only that marker from restyling. Confirm a visible glyph, width, baseline and reuse under the release settings. Keep the body font unchanged. Coordinate an extra asset with Phase 4C-2 only if existing options fail. Test authored bullets separately, including 314807.

**Handle unsupported custom symbols.** If a symbol is missing or too wide for a single marker line, render `►` without overwriting the saved preference. If the default asset also fails, keep the skill readable with a supported emergency marker and log the failure. A substitute does not pass the default rendering check.

## Proposed design for names outside Monster Detail

1. Verify exact DB, path, wildcard and ConstText results on enemy lists, battle timelines and dungeon details. Check already-English names before any suffix removal. Treat authored missions, music and effect descriptions as complete entries.
2. Keep the existing UI priority and guarded story behavior. Only if a full name still misses on an observed label, use `mod_ui_regex` with a bounded, anchored whole-name rule, literal suffix filter and known English names or variant aliases. Use the shared bounded cache keyed by context and pack generation. Leave unknown names intact. Preserve punctuation and do not process sentences, descriptions or translated outputs again.
3. Check whether the exact path already covers every observed surface. If so, ship verification and any needed exact entries without a new rule. Keep independent TP, literal and description rules until their own replacements are proven.

## Proposed implementation phases

Use the [pinned investigation](./2026-12-29_Phase4C-Monster-and-Shadow-Evidence.md#inputs-and-method) as the baseline. Phase numbers describe dependencies. The [first coding handoff](#first-coding-handoff) covers the probe and compiler priority only.

| Work | Prerequisite | What it delivers |
| --- | --- | --- |
| 1 · Android call trace | PR-1 probe, CI artifacts and JP 330 MuMu | QA identifies surviving calls and when measurements become reliable. |
| 2 · Compiler | Pinned DB and corpus | PR-1 sets priority. Later work repairs numbered headings and tracks missing content separately. |
| 3 · Native layout | Phase 1 confirms the path | Measured, scrollable rows with safe plate reuse |
| 4 · Marker and settings | Phase 1 font findings and phase 3 measurements | One visible hanging marker and matching patcher and runtime controls |
| 5 · Monster Detail release | Phases 2, 3 and 4 pass together | Device evidence and a tested way to disable the change |
| Outside names · Independent | Identify the pack and affected labels | Verified name coverage and only the extra rules proven necessary |

### 1 · Prove the Android path before changing text

**Opt in only on the QA install.** Verify the installed ARM64 Build ID against the [pinned binary](./2026-12-29_Phase4C-Monster-and-Shadow-Evidence.md#inputs-and-method) before enabling the probe. Use a temporary `monster_detail.trace` file beside `config.json` and `log_level=debug` at launch. Both are required. Default runs install no additional detours. Remove the file and restart for a control run. Keep this diagnostic out of the public settings and retire it after evidence collection. Use the existing resolver and hook service. Reject unknown or sub-16-byte spans locally, verify typed signatures and leave incomplete installs inert.

**Trace only what changes the decision.** Watch Sagittarius 301803 (comment and UB 3018031) and Yui 600201 (comment and playable 1002001, 1002002, 1002003, 1002011 and 1002012). Compare cold open, reopen and trial. Limit detailed events to the first two opens per watched case per run, with a fixed event cap and a truncation flag. Run trial separately. Log counts and fingerprints, never full text. Keep unobserved routes marked unverified.

| Point | Minimum observations |
| --- | --- |
| Existing `Hook_Query_GetText` | For watched cells, record table, projected column, ID and actual translated return vs original, including a failed string allocation. A DB hit alone cannot identify a selected skill. A warm cache can skip the hook. |
| `createDetailStringList` and nested `createShadowSkillDescription` | Scope events per thread and call. Distinguish a standard builder from a Shadow block. Record selected IDs only where directly observable. |
| `noColorStringToLineStringList` | Record uncut input length, breaks, prefix, a local comparison fingerprint and resulting line count. Forward x0 untouched even if it resembles a receiver. Never use it for identity. |
| Controller `Initialize` and plate `SetText` | Associate the returned list with its consumer after the builder returns. Match rows in order through verified managed identities, never text alone. Sample actual plate bounds, font, spacing, pitch and clipping when available. Clear short-lived handles at expiry. |

These are five candidate detours plus the existing DB hook. Check the [typed candidates and surviving calls](./2026-12-29_Phase4C-Monster-and-Shadow-Evidence.md#candidate-targets) on the installed build. Observe the effect of `callbackContentSetData` through `SetText`. Defer a callback or colored-wrapper detour until a specific gap requires it. Avoid guest, accessor and per-skill hooks. Compare the uncut input to the expected pack wording after native formatting. Record unknowns where the Android marker, support delimiter or newline conversion cannot be established.

**Check the original JP font before adding assets.** Use the same pack and case in two cold launches, first `enable_custom_font=false`, then `true`. On the verified plate’s DetailLabel, inspect live `mTrueTypeFont` or `mFont → mDynamicFont` before and after binding, bypassing the [mutating getter](./2026-12-29_Phase4C-Monster-and-Shadow-Evidence.md#prefab-and-font-constraints). On the Unity thread outside tracking locks, resolve the exact instance `UnityEngine.Font.HasCharacter(System.Char)` returning Boolean. Use checked invocation for U+25BA and a known visible comparison glyph such as `A` on each distinct live font. Record font identity and yes/no/unknown. Bitmap-only, ambiguous binding, failed control, missing overload or invocation error means unknown. Retain no raw font pointer. A positive result qualifies a candidate for phase 4. It cannot prove that the stock font survives replacement or that the glyph draws correctly.

**Pass or stop.** Require the expected text before splitting, a proven link to the final rows and unchanged stock behavior. If a known DB hit disappears before formatting, diagnose the query, cache or formatter first. If the wrapper is bypassed, require another verified source of uncut text before proceeding on that route. Leave unproven routes stock. Never compensate with a short detour, hard-coded RVA or inferred receiver.

### 2 · Deliver the compiler changes independently

**PR-1 verification.** Run the pinned compiler and PR-1 build on identical inputs using the [column-specific rules](#compiler-and-content). Compare emitted cells, including alternatives and rejection reasons. Keep the projected schema and DB return behavior stable. Check Yui 1002002 on both surfaces and Mifuyu 1169013 through the playable join.

**Later heading repair.** Check the 17 candidate templates against all 38 numbered misses, including Sagittarius 3018032–35. The target on these pins is 2,916 accepted descriptions with all 2,878 earlier hits retained. Check the actual `{0}` placeholder, sort tags and line breaks. The full build still needs to confirm these targets. PR-1 should retain the baseline 2,878 skill hits and may still have all 38 numbered misses.

**Pass or isolate.** Require an explained diff for every changed cell and no unrelated priority changes. Keep ambiguous templates in JP and report the affected IDs for exact corrections before accepting the heading repair. Reject any loss of prior coverage. Publish the comment backlog separately against the intended release corpus. The [local sensitivity check](./2026-12-29_Phase4C-Monster-and-Shadow-Evidence.md#enemy-comment-precedence) shows why the tracked input matters. A baseline mismatch calls for reconciling inputs before comparing counts.

### 3 · Wrap and scroll using the game’s rows

**Start with plain text.** Promote only proven probe bindings to production scopes and implement measured word wrapping under `mod_monster_detail`. Keep layout and lifecycle code in platform-neutral C++17. Use the existing Android hook service. First demonstrate a Boss paragraph and a Shadow skill with the stock marker. Add the colored path once its span handling is proven. Keep UI styling scoped to owned rows in `ui_hook.cpp`.

**Choose one layout path from the trace.**

| Observation | Action |
| --- | --- |
| Final metrics are stable at the wrapper | Return validated lines before native list assembly. |
| Metrics arrive at controller initialization | Replace only a complete list whose captured blocks match the native rows in order. |
| Text or marker height exceeds the 24-unit pitch | Stop the fixed-row rollout. Evaluate the [terminal TEXT approach](./2026-12-29_Phase4C-Monster-and-Shadow-Evidence.md#installed-pc-behavior-versus-the-xuat-pin) against Android recycling and scrolling before selecting it. |
| Row identity or fit remains uncertain | Keep or restore the stock list and report the failed capability. |

**Pass or restore.** Compare exact fit and one-line overflow with zero, one and multiple tag rows. Verify the last line remains visible after drag release. Add the scoped scrollbar repair only if native refresh fails. Recycle a TEXT plate into a header, tags and a hidden item. Require clean geometry, no stale decoration and a single safe return to stock after a simulated binding loss.

### 4 · Ship the marker and editor together

**Connect the settings.** Under Phase 4C-3, implement the [shared marker setting](#shadow-marker-settings-and-rendering) in the native module config and Kotlin store, view model and settings field. Check old configurations, invalid manual input, reset, undo and unrelated settings before integrating with the dialog. Use the phase 1 font results before requesting any Phase 4C-2 asset.

**Verify the rendering.** Use phase 3 measurements to reserve the gutter and bind the marker only on the first line. Compare a dynamic Yui skill with prewritten 216501 and a Boss body bullet. After changing the symbol and restarting, only generated markers should change. Verify the 42 authored bullets in 314807 remain intact and independent of this setting. Confirm alignment after scrolling offscreen and back.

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
| Shared skills | Yui 1002002, identical entries, missing, conflicting and invalid preferred entries, no valid translation | Prefer valid `0_MasterDB` wording on both surfaces. Preserve all 2,878 baseline hits, including the 428 fallback cases. Keep JP on unresolved misses. Only the two comment columns also opt in. |
| Comments | 314807, trimmed 200803, 680701/680901/681001/681101 and all overrides | Only 314807 changes on the pins. Preserve 1,952 unit hits and all authored breaks and bullets of the selected value. Keep 233 unit misses and 262 override misses on the backlog. |
| Monster Detail | Sagittarius, Wild Griffon, Dark Gargoyle, Goblin Guard, an override hit and a miss | Correct selection, skill numbers and order, preserved headings, no synthetic duplicates or lost lines. |
| Monster Detail | Missing override 105790401, empty and null overrides, JP comment with translated skills | Show the selected text in full and keep the English skills. Reconcile missing cells with the backlog. Use a supplied translation fixture to exercise an override hit while the pinned corpus has none. |
| Monster Detail | Yui base and 6-star, Mifuyu enhanced second skill, static 216501, zero and empty slots | Correct IDs and shared wording. One marker per dynamic skill, none on blank entries. |
| Monster Detail | Fresh install, older config, editor and manual changes, restart, reset and undo | Confirm visible `►` on Android with the shipped fonts. A supported custom symbol survives restart, reset restores `►` and undo restores the prior value. Other modules remain intact. |
| Monster Detail | Long words, rich text, custom and unavailable glyphs, changed font, exact fit, one-line overflow, multiple tag rows | No mid-word breaks where a word fits, clipping or overlap. Thumb tracks drag. Last line reachable and still visible at rest. |
| Monster Detail | Trial, close/reopen, fast rebind, warm cache, missing binding, bad span, module disabled | No stale marker or damage to HP, weakness, tags, native input or adjacent methods. Stock fallback works. |
| Shared names | Base, variant, duo, unknown, already English, suffix removal, dungeon punctuation and mission prose | One correct transformation per verified surface. No JP stem plus English suffix or accidental sentence rewrite. Works with the layout module off. |

For implementation, compare compiler output against the pinned replay, verify the selected methods on the installed build, and capture before/after screenshots and drag traces on Android 15 and physical ARM64. Each track must work with the other disabled. Keep device checks separate from host tests and binary inspection.
