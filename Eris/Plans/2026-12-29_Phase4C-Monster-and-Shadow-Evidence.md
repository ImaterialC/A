# Monster Detail and Shadow evidence for Eris Phase 4C

[Return to the plan](./2026-12-29_Phase4C-Monster-and-Shadow-Descriptions.md)

## What this investigation establishes

The Android game has a usable translation point before it splits text. The native dialog still needs layout work after translation. The PC plugin provides useful evidence for the presentation contract, while the Android binary determines which hooks can see the text.

This is read-only research. The counts below describe an offline replay of compiler lookup and validation. The ARM64 addresses are static evidence, supported by an existing runtime log. No newly instrumented dialog, device rendering, live scrollbar or complete pack built from these pins has been verified.

## Inputs and method

- [Eris main at 10d86af7](https://github.com/ImaterialC/Eris/tree/10d86af722663c1aa5c00c1478a0e700976f022c), read by Git object. The working checkout is on another branch.
- [PriconneRe-TL master at b8de1bd1](https://github.com/ImaterialC/PriconneRe-TL/tree/b8de1bd1784a531ba7f7151ce1aa774cea5cc9f6/src/BepInEx/Translation/en/Text), tracked files only. Exclude ignored local translations and the default excluded OLD_MasterDB. The [Rev 4 contract](https://github.com/ImaterialC/PriconneRe-TL/blob/b8de1bd1784a531ba7f7151ce1aa774cea5cc9f6/src/BepInEx/plugins/2026-12-24_PriconneBossDescFixup_Rev4_Investigation_And_Contract.md) last changed at a9bd4998.
- Expugn `7e7640cb.db`, SHA-256 `af8f202d54d02014fc7bd914cf40fdb8e2799b12f0a99a28461106d5dcece709`. Cross-check by ID against Kyouka’s `master_cdb_derived.db` (10071920), SHA-256 `de49cfe1d653523e60823024d3144c3f51925cc0258a42734b86aad13be5310d`. The derived DB rearranges columns. Its ordinals cannot be used for client lookups.
- JP 330 `libil2cpp.so` from `Eris-FullQA-10d86af7/installed-arm64.apk`, 214,053,912 bytes, SHA-256 `aac70da9ab369c9bdf621f93d82c2bcd39fd2fb9d43dfcd419c8a54999f246d9`, Build ID `ffab832de070e0b9ccf8bbf0e8dc7c8a71ce9703`. The [tutorial crash analysis](https://github.com/ImaterialC/A/blob/84e4d530d864a3dccde7a2afbd046ea9a39db7ee/Eris/Reports/2026-12-29_Tutorial-Story-Crash-Fix-Handoff.md) covers this binary.

## MasterDB coverage

[master_queries.json](https://github.com/ImaterialC/Eris/blob/10d86af722663c1aa5c00c1478a0e700976f022c/compiler/data/master_queries.json) defines the client projection. [master_deobfuscator.extract](https://github.com/ImaterialC/Eris/blob/10d86af722663c1aa5c00c1478a0e700976f022c/compiler/eris_compiler/master_deobfuscator.py) resolves aliases, projects physical columns, merges equal cells and suppresses conflicts. Both physical tables resolved for each target with zero conflicting target cells. The denominator below counts JP-bearing cells after merging, excluding empty descriptions.

| Client table and field | Key | GetText index | Accepted | Missing |
| --- | --- | ---: | ---: | ---: |
| unit_enemy_data.comment | unit_id | 12 | 1,952 / 2,185 | 233 |
| enemy_comment_override.comment | enemy_id | 1 | 0 / 262 | 262 |
| skill_data.description | skill_id | 46 | 2,878 / 2,916 | 38 |
| unit_enemy_data.unit_name | unit_id | 1 | 2,333 / 2,484 | 151 |

**Lookup order matters.** [xunity_parser.py](https://github.com/ImaterialC/Eris/blob/10d86af722663c1aa5c00c1478a0e700976f022c/compiler/eris_compiler/xunity_parser.py) routes `Enemy/` into the primary master map. The numbered `0_MasterDB/` and `2_MasterDB/` directories also contribute via the global map, whose first value wins. The primary map takes priority. Normalization includes player names and newlines, with trimmed candidates, stripped tags and then regex fallback. A file named Units or Skills_Shared does not by itself establish which English value wins.

[build_master](https://github.com/ImaterialC/Eris/blob/10d86af722663c1aa5c00c1478a0e700976f022c/compiler/eris_compiler/builders/master.py) skips empty, unchanged, unresolved backreference and placeholder-mismatched results. It writes `master.json[table][rowKey][index]` and, when needed, hash deltas in `master_tables.json`. Acceptance alone does not prove good English, preserved layout or use on a particular screen.

[db_hook.cpp](https://github.com/ImaterialC/Eris/blob/10d86af722663c1aa5c00c1478a0e700976f022c/runtime/src/hooks/db_hook.cpp) registers SQL table hashes against built-ins plus overlays, tracks query and row state, uses projected integer IDs with bound-ID fallback, and substitutes a managed string in `Query.GetText` when master translation is enabled. It records the translated output. A miss keeps the original and can queue a dump. This happens when the game loads a row. A warm cached object can avoid a new query. Changing a pack need not invalidate it.

### Enemy comment precedence

**One legacy comment wins on these pins.** For unit 314807 the same JP key appears in [Enemy/ChadYuuki.txt line 1](https://github.com/ImaterialC/PriconneRe-TL/blob/b8de1bd1784a531ba7f7151ce1aa774cea5cc9f6/src/BepInEx/Translation/en/Text/Enemy/ChadYuuki.txt#L1) and [0_MasterDB/Enemies.txt line 1381](https://github.com/ImaterialC/PriconneRe-TL/blob/b8de1bd1784a531ba7f7151ce1aa774cea5cc9f6/src/BepInEx/Translation/en/Text/0_MasterDB/Enemies.txt#L1381). The master map wins today. After decoding, the JP has 66 LF characters, the current English 69 and the preferred English 70. Both translations retain multiline text and use ASCII headings. The preferred version adds a blank line after `[All Phases]`, spaces all 42 `►` markers (currently none have a following space), changes a divider and revises prose. Neither English value contains `【】` or `・`. This is a real wording and spacing difference. It does **not** establish widespread newline loss or a rendering defect on Android.

| Projected comment column | JP cells | Accepted today | Same preferred value | Different preferred value | Current fallback only | Still missing |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| unit_enemy_data[12] | 2,185 | 1,952 | 1,947 | 1 | 4 | 233 |
| enemy_comment_override[1] | 262 | 0 | 0 | 0 | 0 | 262 |

**How to reproduce.** Extract the pinned DB with the pinned deobfuscator. Replay the tracked corpus through `parse_translation_corpus`, keeping source paths and line numbers at pair registration. For each JP comment compare the usual primary/global/stripped/regex lookup and [builder guards](https://github.com/ImaterialC/Eris/blob/10d86af722663c1aa5c00c1478a0e700976f022c/compiler/eris_compiler/builders/master.py) with a separate index of normalized `0_MasterDB/` literals. Try the normalized key first, then its trimmed form. All 1,948 preferred hits came from `0_MasterDB/Enemies.txt` (1,926 direct, 22 trimmed). No preferred comment conflicted or failed validation. The four fallback-only comments come from [2_MasterDB/Enemies.txt lines 2533–2545](https://github.com/ImaterialC/PriconneRe-TL/blob/b8de1bd1784a531ba7f7151ce1aa774cea5cc9f6/src/BepInEx/Translation/en/Text/2_MasterDB/Enemies.txt#L2533-L2545) for 680701, 680901, 681001 and 681101. Exclude local edits when reproducing this baseline.

**Local sensitivity check, separate from the pin.** Replacing only the tracked `0_MasterDB/Enemies.txt` input in the replay with the modified local copy (SHA-256 `c34b9a6fbdb8705766f1f0acee33db18881027a525c1470b53237dd46da5e6d1`) yielded 2,144/2,185 unit comments and 253/262 overrides. The sole competing winner was still 314807. The additional hits come from content changes. Recompute the backlog against the actual release corpus.

**Decision.** Apply the same priority to both comment columns as to skill descriptions. This adds no coverage on the pinned input. It makes the maintained wording predictable as new translations arrive. Recheck 314807 in the actual pack and on screen, including its authored bullets. An override lookup must stay on the selected override text. Missing content and NGUI layout remain separate issues.

### Case checks

- **Sagittarius 301803.** Comment and UB 3018031 hit. Skills 3018032–35 miss. The DB has `【スキル{0}】` but [2_MasterDB/Enemies.txt line 3800](https://github.com/ImaterialC/PriconneRe-TL/blob/b8de1bd1784a531ba7f7151ce1aa774cea5cc9f6/src/BepInEx/Translation/en/Text/2_MasterDB/Enemies.txt#L3800) has the rendered `【スキル１】` and `[Skill 1]`. Rows 6 and 7 are empty. Across all 38 misses, reversing only paired, anchored headings with matching digits and identical JP bodies yielded 17 distinct unambiguous template candidates. This is a feasibility result. No entries have been added. Preserve `{0}` until the game supplies its slot and check sort order, heading digits and line breaks on device.
- **Dark Gargoyle 303306.** The comment matches. The first three skill descriptions are empty. Do not add artificial rows to compensate. This case also tests scrolling past two headers and tags.
- **Override 105790401.** The override has its own detailed mechanics. The derived DB contains 140 distinct override strings in 262 rows. All 262 contain literal backslash-n and no real LF in storage. The compiler normalizes them for lookup. Simply unfolding hard breaks did not recover these translations. A unit default could give players different instructions.
- **Yui’s Shadow 600201.** Its playable counterpart is 100201. The comment and name match, as do 1002001/2/3, evolved UB 1002011 and skill+ 1002012. Four of these five descriptions resolve through the primary map ahead of the numbered folders. A single fight draws at most the three selected slots. The game must choose them.
- **Mifuyu (Work Clothes) 616901.** Playable 116901 has second evolution 1169013 absent from the Shadow skill row. Looking up the Shadow ID by itself can lose the enhanced skill. Use the game's playable selection. A static comment such as 216501 can already contain skill bullets, so a Shadow name is insufficient evidence to add markers.

### Translation priority and skill coverage

For Yui’s base first skill 1002002, [Character/Akari.txt line 21](https://github.com/ImaterialC/PriconneRe-TL/blob/b8de1bd1784a531ba7f7151ce1aa774cea5cc9f6/src/BepInEx/Translation/en/Text/Character/Akari.txt#L21) wins with “Deals moderate M.DMG to an enemy directly in front.” [0_MasterDB/Skills_Shared.txt line 27](https://github.com/ImaterialC/PriconneRe-TL/blob/b8de1bd1784a531ba7f7151ce1aa774cea5cc9f6/src/BepInEx/Translation/en/Text/0_MasterDB/Skills_Shared.txt#L27) has “Deals medium magic damage to 1 enemy directly ahead.” The lookup key is shared Japanese text. The source file name need not match the character.

A separate lookup with just tracked `0_MasterDB` hit 2,450 descriptions. Of these, 1,621 differed from the current selection and 829 agreed. Another 428 existing hits needed sources outside `0_MasterDB`. These are offline lookup counts. A compiler replay must establish how many preferred entries pass validation and resolve uniquely.

The [proposed column policy](./2026-12-29_Phase4C-Monster-and-Shadow-Descriptions.md#compiler-and-content) gives `0_MasterDB` first choice for skill descriptions and keeps the existing lookup as fallback. The compiler emits one shared value per cell. For 1002002, the preferred source is `Skills_Shared.txt` for both playable and Shadow use.

Of 425 enemy names ending in のシャドウ, 421 join a skill row through the prefab and 321 through their own unit ID. The following counts are **distinct JP-bearing skill IDs** per slot, all accepted. They overlap and are not a census of actual battle selections.

| Join | UB | 6★ UB | Skill 1 | Skill 2 | Skill 1+ | Skill 2+ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Prefab | 359 | 72 | 359 | 360 | 306 | 72 |
| Own ID | 262 | 72 | 262 | 263 | 231 | 36 |

None of the accepted comments or descriptions retained JP under the Eris guard. One accepted enemy name outside the Shadow set (309602) retained Japanese. Audit mixed outputs separately from missing entries.

## JP 330 ARM64 evidence

Function lengths below are bytes from 635,476 frame description entries in the ELF unwind tables. Method names are high-confidence static assignments using Assembly-CSharp code registration, invoker shape, PC interop order and native call sites. Confirm the typed Android metadata and actual calls before enabling changes. Addresses are hexadecimal relative virtual addresses for this build only. A function body alone does not prove that the call survives optimization.

### Cache misses reach the existing DB hook

The archived `failure-eris.log` lines 86 and 224 anchor GetText at `40002c2ed5d8 − 400023200000 = 90ed5d8`. Following the native loaders yields these direct calls. Verify the table hash, row ID and hit at runtime as well.

| Loader chain | Instruction calling Query.GetText | Index |
| --- | --- | --- |
| 6467598 → 6466348 → 6466a08 | 6466ad4 / 6466bb0 | name 1 / comment 12 |
| 5730e34 → 5730ef4 → 5731334 | 57313d0 | override 1 |
| 6216044 → 6216104 → 6218cec | 6218db4 / 621913c | skill name 1 / description 46 |

### Candidate targets

| Class and method | RVA | Bytes | What the code shows |
| --- | --- | ---: | --- |
| PartsDialogMonsterDetail.InitializeParam | 42dd878 | 1508 | Outer path. Also inspect the trial path. |
| createDetailStringList | 42e19d4 | 648 | Selects the comment and skill branch. |
| createGuestDetailStringList | 42e58fc | 256 | Independent guest route. |
| createShadowSkillDescription | 42e2f24 | 1528 | Called from both builders. |
| createBossSkillDescription | 42e399c | 1772 | Orchestrates Boss list. |
| createBossSkillLevelDictionary | 42e4088 | 816 | Keep native level logic. |
| addBossSkillDescription | 42e4440 | 496 | Calls getter, splits LF, passes lines on. |
| getBossSkillDescription | 42e4a64 | 340 | Direct BL at 42e44e8, unlike the PC observation. |
| commentToLineStringList | 42e4bc4 | 140 | Tail branches at 42e4c34 / 42e4c4c to color / plain. |
| noColorStringToLineStringList | 42e351c | 1152 | Three Shadow calls, Boss call and plain comment branch. |
| colorStringToLineStringList | 42e4c50 | 2552 | Separate rich text handling. |
| buildColoredLine | 42e565c | 672 | Reached via helper 42e63d8. |
| FinishShow | 42e5ffc | **8** | **Blocked.** |
| OnDestroy (dialog) | 42e6004 | 176 | Lifecycle candidate, verify actual dispatch. |
| PartsMonsterDetailTextController.Initialize | 43b712c | 1612 | Nine direct calls. |
| callbackContentSetData | 43b77f4 | 508 | Dispatches by plate kind. Verify indirect entry on device. |
| PartsMonsterDetailTextPlate.SetText | 43b79f0 | 224 | Direct call from callback. |
| SetEnemyTags | 43b7ad0 | 532 | Restore any old marker and geometry. |
| SetHeader | 43b7ce4 | 208 | Same reuse hazard. |
| setAllPartsDisable | 43b7dec | 76 | Common reset path. |
| OnDestroy (plate) | 43b7e38 | 16 | Fits exactly. Avoid relying on this field reset. |
| Controller and plate constructors | 43b7db4 / 43b7e48 | **8 each** | **Blocked.** |

Other dialog entries with their spans in bytes include InitOnAwake 42dd748/304, InitializeRoboLlama 42dde5c/1788, initializeRageLegion 42de558/1928, initializeTrialBattle 42dece0/1976, initializeStoryRaidEvent 42df498/2144, initializeMiroku 42dfcf8/1656, initializeArachneBattle 42e0370/1952, initializeEmpress 42e0b10/1996 and InitializeGuest 42e12dc/1784. Trial calls the standard builder at 42def2c. SetDepth 42e5fe0/28, setUniqueEquipFrame 42e2d94/400 and the dialog constructor 42e60b4/96 are unnecessary for wrapping.

PlateInfo construction at 43b7778/124 has four direct calls in Initialize. Its six accessors at 43b7dbc through 43b7de4 are 8 bytes each. BossSkillDescription and ColoredCharacter constructors at 42e4bb8 and 42e5650 are 12 bytes each. Exclude these short routines.

The controller calls are at `42ddc84, 42de0ac, 42de7c4, 42defa0, 42df764, 42dff54, 42e05c8, 42e0d7c, 42e1588`. Absence of a direct call to a virtual callback or Unity lifecycle method is inconclusive. The critical paths above retain calls, even though field access and some argument handling are optimized.

**ARM64 calling convention hazard.** Shadow BL sites `42e3238, 42e3388, 42e34d4` have the formatted string in x1 and true in w2. At the first, x0 also contains the string. In the Boss sequence ending at `42e4584`, x0 holds a boolean result. Do not dereference the wrapper’s unused receiver or interpret a stale trailing MethodInfo as identity. Forward original arguments unchanged. Use a nested synchronous outer scope and proven live arguments. Neither indentation nor a leading dot alone proves a Shadow.

**Hook length policy.** [eh_frame.cpp](https://github.com/ImaterialC/Eris/blob/10d86af722663c1aa5c00c1478a0e700976f022c/runtime/src/hook/eh_frame.cpp) measures remaining span. [eh_frame.h](https://github.com/ImaterialC/Eris/blob/10d86af722663c1aa5c00c1478a0e700976f022c/runtime/src/hook/eh_frame.h) accepts zero as unknown. The [Android Dobby engine](https://github.com/ImaterialC/Eris/blob/10d86af722663c1aa5c00c1478a0e700976f022c/runtime/src/platform/android/hook_engine_dobby.cpp) rejects known spans below 16 for ARM64 because an absolute jump may occupy 16 bytes. For this module require a known span of at least 16, a unique method start and a verified signature. Leave the global policy intact.

### Game semantics to preserve

1. At `42e1a94` a non-null override field at +0x20 wins, including an empty value. Otherwise use the unit comment at +0xb8. The game runs its conversion helper and TextUtil.ReplaceNewLine (`7487668`) before the plain or colored path. The exact two recognized escape tokens remain unverified.
2. The Boss getter reads the description at +0x298, parses curly tags, derives the sort key, formats the slot and handles newlines. The caller splits real LF at `42e4520–2c` and merges line lists in game order. Preserve metadata and blank separators. Do not hook the getter just because it is reachable.
3. Shadow code tests three slots separately. Rarity 6 selects union_burst_evolution over union_burst. Equipment flag 1 greater than zero selects main_skill_evolution_1 over main_skill_1, and greater than one selects main_skill_evolution_2 over main_skill_2. Keep native zero-ID checks. The lookup at `6216044` feeds an inline description field load. UB alone splits the support section. All three use ConstText.Format and the plain wrapper, which otherwise chops at 22 units and prefixes continuations.
4. In the installed PC ConstText bundle (SHA-256 `d8cd4084f7c6bc4acbc05d46a5671fd83c6b0ddb3a690fed3da7780f308061e1`), 1674999028 is `【サポート使用時】`, 1575005372 is `・{0}` and 1861916527 is `　{0}`. The delimiter occurs in zero 10071920 skill descriptions. Verify the Android values. If a future translation removes a structural delimiter before the game splits the UB, suppress that unsafe replacement or preserve the token. The marker template is also loaded at 42882d4 outside this builder.
5. The controller builds a 34-unit header, 40 per row of three tags and a second 34-unit header when tags exist, then a 24-unit TEXT item per line. It passes these to scroll initialization at 7310534. Rebinding indexes by startIndex + i and disables out-of-range plates. A fully measured list can therefore keep native scrolling and recycling.

## Installed PC behavior versus the XUAT pin

The installed `PriconneBossDescFixup.dll` is 91,648 bytes, SHA-256 `1F6695639F848EF1CB2067DF48A790F36770E5CA1EE68D89C0751256DA464378`. It matches the local Release DLL. PE CodeView and portable PDB GUID `97795e69-de7b-423f-b3ff-ce2bc7cc90e3` agree, and all eight project C# documents match the PDB checksums. Against [16354275](https://github.com/ImaterialC/XUAT-for-Priconne/tree/163542757407c6fd13424123bd0817fe006b9125/src/PriconneBossDescFixup), the local changes are Plugin.cs, Bindings.cs, Layout.cs and a new ScrollBar.cs. The installed config uses TakeOverVerified, trace enabled and `ShadowBulletSymbol = ►`.

**Already present at the pin.** The PC implementation captures upstream entries for XUAT, preserves ownership against legacy fixups and passes just the comment to the original controller for verified bindings. It stacks labels on one terminal TEXT item, disables culling, uses ResizeHeight and reserves a separate ignored 24-unit marker. The old marker was fixed to `・`. Do not attribute the entire clone system to the later build.

**Changes and resulting behavior.**

- Plugin.cs reads and trims the General setting once. Blank input falls back to ►. Only a direct Shadow skill wrapper can lose its single synthetic leading `・`. Ordinary body bullets remain part of the translation.
- Bindings.cs and Layout.cs validate the big dialog, captured list and controller for ordinary/trial calls. Allow preceding HEADER and ENEMY_TAG plates. Require the last item to be TEXT. Verify string ID empty/null or NONE and numeric ID zero or resolved NONE (1672466659 on PC) before and during reuse, after binding, and on staged and activated clones. Zero alone rejects the stock prefab.
- The PC baseline is TextPlate/DetailLabel, 520 × 28, center pivot, x = −10, y = 0, font 20, vertical spacing 3, ShrinkContent, no anchors or children. Stage sibling clones inactive. Keep one original body, disable added drag and collider behavior, and avoid a second body write after activation. The existing 566 × 304 drag area owns input. These are PC observations. Measure Android separately.
- Process multiline, unlimited ResizeHeight labels at current font metrics. Reserve 24 units for ShadowBullet and 496 for its body. Align both tops, advance by the greater height, leave one line after a comment, ¼ line between Shadow skills and ¾ otherwise. Include a half-line bottom allowance and round the extent up. Two settling passes precede dirty reflow, at most once per frame. A very wide user marker can wrap in this fixed gutter.
- Keep the scroll view enabled. Update the variable TEXT size, compensate clip movement after initial layout, invalidate bounds and refresh bars on size or visibility changes. Restrict to bounds initially or on shrink when safe to do so. On loss of ownership retire the stack, restore view/culling/layout and permit one guarded native replay after callbacks unwind.
- ScrollBar.cs checks `shouldMoveVertically` or total extent including preceding plate sizes greater than positive clip height. The visible sibling `curUIScrollBar` differs from the inner clipped `curUIScrollBarWidget`. Require a matching or absent vertical bar, no horizontal bar, same parent and descendant thumb and track. Reconnect only a missing link, set Always, activate and enable control and sprites, and restore sprite alpha to 1. Preserve native thumb sizing. Restore saved visibility, alpha, mode and connection on fit or retirement. Wiring failure disables this fix alone. The quick hidden check only watches the bar object's activity and enabled state.
- The [PC contract](https://github.com/ImaterialC/PriconneRe-TL/blob/b8de1bd1784a531ba7f7151ce1aa774cea5cc9f6/src/BepInEx/plugins/2026-12-24_PriconneBossDescFixup_Rev4_Investigation_And_Contract.md) credits Dakari for the original layout concept and Cornelia for the Rev 4 redesign. Six PC examples cover the prior core build. The [PC scrollbar handoff](../../XUAT-for-Priconne/Reports/2026-12-24_PriconneBossDescFixup_Rev4_ShadowBullet_ScrollBar.md) records Yui growing from 302 to 440 units against a 304-unit viewport. The latest marker glyph and blue bar still lack live confirmation there.

## Shadow text beyond the dialog

**Names in data.** The adapted DB contains 425 unit_enemy_data rows with 358 distinct suffix names. [0_MasterDB/Enemies.txt](https://github.com/ImaterialC/PriconneRe-TL/blob/b8de1bd1784a531ba7f7151ce1aa774cea5cc9f6/src/BepInEx/Translation/en/Text/0_MasterDB/Enemies.txt) has 353 exact names. [2_MasterDB/Enemies.txt](https://github.com/ImaterialC/PriconneRe-TL/blob/b8de1bd1784a531ba7f7151ce1aa774cea5cc9f6/src/BepInEx/Translation/en/Text/2_MasterDB/Enemies.txt) has all 358 including Eris and four duo names. All 425 name cells match. Only 396 of their comments match. Forty-five rows fall outside the 6xxxxx range. Four prefab joins, 207400–403, are absent. Do not classify by numeric range.

Other name fields containing the phrase include enemy_parameter (1,697), tower (2,046), talent quest (999), labyrinth (480), abyss (133), seven (57) and zodiac (42). Five mode variants need the trimmed lookup. Related prose appears in tdf_battle_effect (109), hatsune_special_mission_data (62), seven_unique_mission_data (1) and two music fields (one each). Row counts do not prove which labels are reached or dynamically composed.

**Other native code.** The suffix constant 1892282307 is `のシャドウ` in the PC bundle. A likely BattleTLUtility.getUnitNameWithoutVersion at 6c95f74 uses the constant at 6c960c4 → 6c960d0. Test suffix removal on both JP and already-translated names. SHADOW_USER_NAME 1468539091 is `{0}？`, used at 4c7af00 → 4c7af10 in the inferred dungeon detail method at 4c7a784. This adds punctuation and does not establish a producer of the suffix. The extra use of 1575005372 appears in an event archive teaser constructor. Confirm names and behavior with Android metadata and observed examples.

**Lookup boundary.** [ui_and_const.py](https://github.com/ImaterialC/Eris/blob/10d86af722663c1aa5c00c1478a0e700976f022c/compiler/eris_compiler/builders/ui_and_const.py#L123) emits eligible exact wildcard entries. [TranslateUIPath](https://github.com/ImaterialC/Eris/blob/10d86af722663c1aa5c00c1478a0e700976f022c/runtime/src/data/translation_store.cpp#L720) checks those after the path. [ui_hook.cpp](https://github.com/ImaterialC/Eris/blob/10d86af722663c1aa5c00c1478a0e700976f022c/runtime/src/hooks/ui_hook.cpp#L529-L556) recognizes translated outputs before path, ConstText and guarded story fallback. There is no generic live regex stage here. Verify actual exported entries and residual labels first.

[ShadowRegex.txt](https://github.com/ImaterialC/PriconneRe-TL/blob/b8de1bd1784a531ba7f7151ce1aa774cea5cc9f6/src/BepInEx/Translation/en/Text/Enemy/ShadowRegex.txt) line 1 is a name rule. Line 3 splits combined descriptions. [MobsRegex.txt](https://github.com/ImaterialC/PriconneRe-TL/blob/b8de1bd1784a531ba7f7151ce1aa774cea5cc9f6/src/BepInEx/Translation/en/Text/Enemy/MobsRegex.txt) contains a splitter at 53, a literal bullet pair at 56, TP regex at 134 and independent mappings. The offline `sr:` substitution does not translate captured names recursively. Keep the files intact. Retire individual rules only after verifying all affected surfaces.

### Exact lookup and regex checks

All 358 distinct suffix names passed wildcard UI guards with the same English in UI and Master lookup. Offline lookup resolved all 1,697 enemy_parameter names, 109 effects, the single seven mission and both music fields. Four of 62 hatsune mission rows missed (81040001, 81067001, 81102004, 81129004). They contain two multi-name strings. Prefer exact sentence translations. These checks establish lookup eligibility, not final pack emission.

The existing name `sr:` rule can leave optional `$2` unresolved on a bare name because expansion uses the last matched capture. The unresolved reference guard then rejects it. A versioned synthetic probe retained JP inside the English possessive. Do not import this rule unchanged.

## Module and QA boundaries

The [4C kickoff](../Handovers/2026-12-29_Phase4A-4B-Complete_Phase4C-Kickoff_Handover.md#L76) groups Unit Skill Detail and Monster Detail under `mod_skill_boss_layout`. The [4B settings spec](./2026-12-29_Phase4B-Interconnected-UX-and-Reset-Defaults-Spec.md#L81) calls for isolated module resets. At `10d86af7` neither this ID nor `mod_monster_detail` occurs in runtime, compiler or patcher sources. Only Story is registered in the [registry](https://github.com/ImaterialC/Eris/blob/10d86af722663c1aa5c00c1478a0e700976f022c/runtime/src/modules/registry.cpp). A dedicated Monster Detail key can be chosen before shipping, with no existing key to migrate on this baseline.

[Runtime CI](https://github.com/ImaterialC/Eris/blob/10d86af722663c1aa5c00c1478a0e700976f022c/.github/workflows/runtime-ci.yml) builds Android with NDK r27c and Release CMake flags. [Patcher CI](https://github.com/ImaterialC/Eris/blob/10d86af722663c1aa5c00c1478a0e700976f022c/.github/workflows/patcher-ci.yml#L1-L18) includes `runtime/**` on main pushes but omits it from pull request paths. Compiler and runtime changes alone therefore need a separate dispatch on the reviewed branch for the patcher APK. The debug APK packages a Release native build. A C++ debug-only probe could disappear from QA.

## Prefab and font constraints

PC prefab reads through manifest `4acc7b19ebf41508fdb9e0198cc488efb3cc9fa3` distinguish three targets.

- Plate bundle `054343d55dd039e7cedd8f202429ab7116ae41bb` has the 520 × 28 TextPlate/DetailLabel described above.
- Dialog bundle `a269ddb3c0cf9742f2c5ac93391099fc08dd4f8f` has a different embedded 520 × 24 DetailLabel, overflow 1. It also has the 566 × 304 clip, culling enabled and a sibling ScrollBar linked to the view. Never select a label by name alone.
- Monster list bundle `3f8c119f5c961a07af4491317b5bf320871ac6aa` has MonsterNameLabel 450 × 24 at font 22 and ModeNameLabel 170 × 22 at font 16. Include these in name fit checks. Android prefab parity is unverified.

The [compiler profile](https://github.com/ImaterialC/Eris/blob/10d86af722663c1aa5c00c1478a0e700976f022c/compiler/profiles/priconne-retl-en.json) selects font_base.unity3d (SHA-256 `4c539a3d915879dc18131f08a199005cf3e72e7ca89885ea40b897ff0f6e4d84`). The format 4 Unicode and Windows character maps in the three pinned Nunito font bundles lack ►, ▶, ・ and →. They include • (glyph 836), › (868) and * (833). System fallback may change actual rendering. [font_manager.cpp](https://github.com/ImaterialC/Eris/blob/10d86af722663c1aa5c00c1478a0e700976f022c/runtime/src/unity/font_manager.cpp#L318-L324) resolves Font.HasCharacter but its existing probe checks あ on the default font. Verify the bound font, measured glyph and visible result on Android. Existing Boss body bullets can have the same missing glyph issue.

**Why a cold stock run matters.** [Label styling](https://github.com/ImaterialC/Eris/blob/10d86af722663c1aa5c00c1478a0e700976f022c/runtime/src/hooks/ui_hook.cpp#L215-L322) can replace fonts and materials. The [hooked UIFont getter](https://github.com/ImaterialC/Eris/blob/10d86af722663c1aa5c00c1478a0e700976f022c/runtime/src/hooks/ui_hook.cpp#L596-L612) can also mutate a shared font before the plate binds. A pre-bind read with replacement enabled cannot establish the original JP font. Compare separate cold runs and inspect the [resolved font fields](https://github.com/ImaterialC/Eris/blob/10d86af722663c1aa5c00c1478a0e700976f022c/runtime/src/il2cpp/metadata_resolver.cpp#L124-L133) without calling that getter. The [IL2CPP invocation API](https://github.com/ImaterialC/Eris/blob/10d86af722663c1aa5c00c1478a0e700976f022c/runtime/src/il2cpp/il2cpp_api.h#L82-L87) allows a checked call without patching a font method. Stock U+25BA coverage, continued access during font replacement and actual marker rendering are all **unverified**.
