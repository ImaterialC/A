# T2 | XUAT migration hazards

- Timestamp 2026-12-13T23:16:01+07:00 (Bangkok) | Codex / GPT-6 | Architecture Recovery Phase 1, T2
- Delivery branch `ImaterialC/Kyouka-Reference@codex/t2-legacy-census` | base `d8b372e9845b88b03128e135be9f46b809031097` | PR/issue none | report-only CI N/A
- PriconneRe-TL `master` | pinned base = audited HEAD `5ec159e2c37ce1f2b887054f58f98de4b5bff32b` | push run 49022323787 failed (Drive backup, unrelated to validation)
- Leave-it-to-Mimi `main` | pinned base = audited HEAD `7393a2f8099c5e0ff36628ba15a94ae41280c68f` | CI 49050096154 success on Ubuntu and Windows (pre-existing)
- Reference only: PriconneRe-TL PR #59 at `6b82f69a0346981699ae3730232297a0046f687b`, `src/XUATDummyHarness/README.md`. No checkout or merge.
- Checks: 1,832 tracked paths verified, 245,525/245,525 global lines classified, 1,827/1,827 file pair digests agree, 45,254 distinct DB probes. No game session or production writes.
- Legacy contributor, origin and translation date: `unknown`.

**Evidence convention.** Each row inherits the status and confidence of its section unless labeled otherwise. `file_path` is the first column or the path/symbol in the finding. Text paths are relative to `PriconneRe-TL/src/BepInEx/Translation/en/Text/` (T). M means `Leave-it-to-Mimi/src/mimi/`. DLL symbols refer to `PriconneRe-TL/src/BepInEx/plugins/XUnity.AutoTranslator/XUnity.AutoTranslator.Plugin.Core.dll` (X). Config C is `PriconneRe-TL/src/BepInEx/config/AutoTranslatorConfig.ini`. D is `D:/Kyouka-Asset-Explorer-Beta/master_cdb_derived.db`, SHA-256 `5cbca3615a9be857b37b37be6c427c3e1a19023ff98cb491c688d8e957c2536c`. VERIFIED describes observed artifacts or reproducible offline measurements only. PROPOSED describes interpretation or future controls.

## Hold blanket moves | PROPOSED HIGH

Keep the current tree intact. A path change alone can change the visible translation. A single-file example in T is `Home Screen/3_Location.txt:11` competing with `Event/_02. Event Name.txt:181`. The [census](2026-12-13_report_t2-legacy-translation-census.md) lists every stream, its physical line classes, field evidence and overlap counts. The [mapping contract](2026-12-13_schema_t2-legacy-mapping-contract.json) is a schema with synthetic examples only.

## Path tests | VERIFIED HIGH offline

For each independent trial, prefix only the specified pinned global text path(s) with `Datamine/`, retaining all remaining path components, line numbers and contents. No writes. Compare ordered source references by original identity after relocation. Recompute exact last writes, first registrations and reverse scans against D. Uppercased Windows path ordering was checked against .NET OrdinalIgnoreCase for every original global file. An ID rename, different category spelling or line split is a different trial.

| T path prefixed | Literal source changes | Literal value changes | Repeated-pattern registration changes | r fallback winner changes | sr candidate winner changes |
| --- | --- | --- | --- | --- | --- |
| `Character/` | 0 | 0 | 0 | 0 | 0 |
| `Home Screen/` | 1 | 1 | 0 | 0 | 0 |
| Character/ and Home Screen/ | 1 | 1 | 0 | 0 | 0 |
| `Character/2_Voice Actress.txt` | 17 | 13 | 0 | 0 | 0 |
| `Home Screen/3_Location.txt` | 1 | 1 | 0 | 0 | 0 |
| `World names.txt` | 0 | 0 | 0 | 0 | 404 |
| `Story/Story.txt` | 0 | 0 | 0 | 0 | 0 |

- `Home Screen/3_Location.txt:11` becomes the final writer instead of `Event/_02. Event Name.txt:181`. The values differ. The same change occurs for the folder and joint trials.
- `Character/2_Voice Actress.txt:109` loses to `Character/Wurm.txt:3`, L108 to `Character/Wakana.txt:3` and L118 to `Character/Vampy.txt:4`. Moving this shared file alone changes 13 values and four additional source references.
- `World names.txt` changes 404 winning splitter identities by reordering distinct patterns. A different winner is not proof of a different rendered result.
- Zero means no observed change in these metrics. The trials do not assert alias value equality, reverse lookup equivalence, new nested capture results, UI behavior or coverage of all live text.

## What the shipped loader does | VERIFIED HIGH

`PriconneRe-TL/README.md:72-75` identifies the Kevga fork. X is assembly 5.6.1.0, informational version `5.6.1+588e7516ad782f238131da32202d5a6b49e0fb4c`, SHA-256 `f64f0d2d1708faa2426201d1c7e894f484922ea0ede61d10a88441fb06d7dcb6`. C SHA-256 is `a226297159bcea94eb9c3c9552ab8b85286c0b60b65e2185ef76315b1ae0ce13`. Evidence comes from these local files and static ILSpy 11.3 inspection. Method names identify the decompiled code. PR #59 documents an offline workload simulator, not an in-game trace.

| file_path / symbol | Evidence and failure mechanism |
|---|---|
| C `[Files]`, X `TextTranslationCache.GetTranslationFiles / LoadTranslationFiles` | Language en from ja. Configured output loads first in the global cache. Then recursive ZIPs precede loose TXT. Within each class, full paths descend by ordinal case-insensitive comparison. Equal configured output, substitution and processor paths are removed from ordinary discovery. The global plugins prefix also skips `Plugins.txt`. Stream packages, then key/value packages, can load later. |
| X `TextTranslationCache.LoadTranslationsInFile` | ZIP file members descend by ordinal case-insensitive member name. Only TXT excluding suffix `resizer.txt`. A new context starts per member. Ordinary loose files therefore overwrite ZIP literals, while a repeated ZIP pattern can preempt a loose pattern. An archive outside Git can still load. File exceptions can leave a partial set. |
| X `LoadTranslationsInStream / AddTranslation` | Stream order is top to bottom. Nonempty sides required. Literal assignments overwrite both forward and reverse dictionaries. The reverse assignment does not purge the old value. Removing an identical-looking duplicate or old loser can alter reverse lookup, source attribution or generated aliases. |
| X `UntranslatedText / UntranslatedTextCache / TextTranslationCache.TryGetTranslation` | After loading literals, missing external and full aliases are added with correspondingly trimmed values. Ordinary lookup tests original, external, internal, full. External whitespace can be restored around the result. Internal merging uses LF neighborhoods, preserves ordinary horizontal runs and uses no word separator for ja. Competing generated aliases require a replay of actual insertion and enumeration order. |
| X `RegexTranslation / Parsing.RegexTranslationSplitter` | Case-sensitive decoded prefixes. Strip the corresponding prefix and unwrap between first and last quote when present. Single unmatched quote fails. Splitters add missing initial ^ and final $ textually. Registration keys use the resulting pattern, independent of replacement, separately for each kind and scope. |
| X `AddTranslationRegex / AddTranslationSplitterRegex / TryGetTranslation / TryGetTranslationSplitter` | First registration of the same pattern survives. Distinct patterns are probed in reverse registration order. A lower path or later line can win among distinct overlapping rules. A regular match uses .NET Match.Result on templated original text. Matching or replacement exceptions can remove rules. Literal lookup precedes this fallback. |
| X `AutoTranslationPlugin / Parsing.RegexSplittingTextParser / Parsing.ParserResult` | On an eligible miss, a splitter can feed numbered and named captures into translation, with names ending in `_i` bypassing translation. Reassembly depends on captures, recursion and call site. Spamming components may template numbers, suppress internal trimming, disable regular lookup and skip splitting. |
| C `[Behaviour]`, X `AddTranslationToCache / TranslationEndpointManager` | `IgnoreWhitespaceInDialogue=True` and `MinDialogueChars=0` affect endpoint text selection. Regular cache construction has its own trim path. `CacheRegexLookups`, `CacheRegexPatternResults`, `CacheWhitespaceDifferences` and `CacheParsedTranslations` are false. Full matches can still populate memory. Failed regex lookups are memoized. Reload-on-change is false. |
| C and X `TranslationFileDirective / TranslationFileLoadingContext` | #set and #unset recognize level, exe and required-resolution. Directives are parsed before ordinary lines except in the output stream. Scoping is disabled, so those guards do not restrict the global lines here. When enabled, levels and executables accumulate or remove listed values, resolution predicates replace/reset and applicability can filter subsequent lines. #enable records tags and fallback can latch on at stream end. Splits reset context. T contains zero recognized directives. |
| C and X `SettingsTranslationsInitializer / UIResize.UIResizeCache` | Substitutions and pre/postprocessors have separate dictionaries and different empty-value semantics. Resize commands use reverse filesystem enumeration and sequential archive traversal, independent of sorted text precedence. Both EnableUIResizing and ForceUIResizing are true. No deterministic resize winner follows from text order. |
| C `[Service] / [TextFrameworks] / [Behaviour]` | Endpoint and fallback are empty. NGUI and TextMesh enabled, UGUI and TextMeshPro disabled. MaxCharactersPerTranslation 2000, MaxTextParserRecursion 6, HandleRichText false, TemplateAllNumberAway false, static and partial translations off. Ignore prefix U+180E and redirected-resource handling can prevent ordinary lookups. A DB string is only a probe. |

### Repeated patterns | VERIFIED HIGH

T has 2,337 regular rules, of which 35 later registrations are suppressed. Fifteen repeated regular pattern groups agree on replacement and 15 differ. Of 344 splitters, 13 are suppressed. Twelve repeated splitter groups agree and one differs. The following are all later rows differing from the first registered replacement. A group can contribute multiple rows.

| Kind | First registered T path:line | Suppressed T path:line |
| --- | --- | --- |
| r | `Status.txt:103` | `Status.txt:151` |
| sr | `Profile.txt:15` | `Jewel Shop.txt:196` |
| r | `Event/77/Bewitching Fairy - The Shadow dancing in the Midsummer Garden.txt:2` | `Event/77/77_Event.txt:1` |
| r | `DawnLabyrinth/LabyrinthRelics.txt:153` | `DawnLabyrinth/LabyrinthRelics.txt:156` |
| r | `DawnLabyrinth/LabyrinthRelics.txt:153` | `DawnLabyrinth/LabyrinthRelics.txt:159` |
| r | `Character/TamakiS.txt:25` | `Character/TamakiS.txt:42` |
| r | `Character/Suzume.txt:27` | `Character/Suzume.txt:32` |
| r | `Character/SuzumeS.txt:24` | `Character/Rin.txt:14` |
| r | `Character/Ruka.txt:36` | `Character/ReiNY.txt:12` |
| r | `Character/NeaS.txt:20` | `Character/NeaS.txt:22` |
| r | `Character/RanphaS.txt:7` | `Character/NanakaS.txt:11` |
| r | `Character/Rei.txt:44` | `Character/MuimiNY.txt:12` |
| r | `Character/MisogiMimiKyouka.txt:11` | `Character/MisogiMimiKyouka.txt:16` |
| r | `Character/LyraelP.txt:7` | `Character/LyraelP.txt:22` |
| r | `Character/Kanon.txt:14` | `Character/Kanon.txt:39` |
| r | `Character/Rei.txt:44` | `Character/Christina.txt:25` |
| r | `Character/Tsumugi.txt:10` | `Character/Ayane.txt:21` |
| r | `Character/Aoi.txt:31` | `Character/Aoi.txt:47` |

## Where Mimi differs | VERIFIED HIGH for code and counts

No `docs/CODEC_SPEC.md` exists in the pinned Mimi tree. `docs/RFC-0001-mimi-architecture.md` section 4, `docs/CLI_CONTRACT.md` and ADR-0006/0007/0008 supply the policy. X and C supply the loader evidence. The config, shipped loader and active streams were all accessible. These observations cover the requested modules at the pinned versions.

| file_path under M | Evidence and consequence |
|---|---|
| `xuat/indexer.py:207-245,309-375,509-586` | Sorted Python directory walks and ascending member name/header offset differ from X. Mimi skips dot components and names containing .txt.bak, imposes path, link, size and ZIP caps and refuses duplicate normalized members. X's text filter is suffix based with no equivalent dot exclusion. Do not use hidden folders or backup-like names ending in TXT as quarantine. |
| `xuat/indexer.py:_parse_text_source / index_tl_root` | No configured-output-first pass, settings partition or plugin-prefix separation. The ignored local output has 30 literals and `1_temp.txt` adds 208. Three empty settings files happen to add no pairs. `Plugins.txt` adds a spurious rule in Mimi. Managed header or `Mimi/` path detection changes Mimi ownership only. All parsed sources checked were unmanaged. No last-writer, reverse-cache or package model is stored. |
| `xuat/codec.py:46-280` and `xuat/indexer.py:781-855` | Per-file SHA-256 of ordered (decimal line, decoded key, decoded value) triples, each part UTF-8 then NUL, agreed with the reconstructed X reader on 1,827 files and 223,228 pairs including the prefix exclusion. This proves agreement on these pairs, not on every input. Mimi rejects lone surrogate escapes and requires four hex digits. X appends a UTF-16 code unit using HexNumber parsing. The .NET StreamReader may also detect UTF-32 BOMs which Mimi's UTF-8/16 branch does not model. None present. |
| `xuat/codec.py:178-360` and `xuat/indexer.py:588-739` | Mimi's directive prefix test can consume unsupported hash commands that X would pass to pair decoding. X retains unknown escapes and drops dangling backslashes. Its writer escapes double slashes in a way the reader can retain literally and does not protect percent tokens. Mimi hard-blocks unsafe new literals and reserved key prefixes, including case/leading-space variants. Reader acceptance is broader. Inline truncation and dangling escapes lack distinct index warnings. Percent flags are emitted for literals after the regex branch. |
| `xuat/regex_rules.py:122-217` | ScopeTracker records restrictions independently of C, tracks enable tags as scope and clears all levels/exes for argument-free unset. X removes only listed levels/exes, and fallback is a separate flag. A resolution string is stored without evaluating screen predicates. No live directive example validates future splits. |
| `xuat/regex_rules.py:226-295,417-506,598-746,747+` | Python pattern translation, search of four forms, nested-repeat rejection and deadlines (2 s per rule, 20 s total) are conservative checks. No first-registration deduplication, winner order, .NET result expansion, token recursion or automatic splitter anchors. Prefix stripping on values accepts either rule kind. All global rules passed Mimi compilation here. That is not an evaluation-time guarantee. At `Item/Memory Shard.txt:5` and `Event/Event.txt:207` missing splitter anchors matter structurally. Raw-key match counts happened to agree at 75 and 0 respectively. |
| `xuat/lookup_forms.py` and `xuat/collision.py:277-300,350-521` | Whitespace functions model ordinary Japanese lookup forms. The gate groups by fully trimmed keys around Mimi candidates. It does not inventory external-only collisions or simulate alias insertion and cache lifetime. Class B checks internal value conflicts, C differing normalized keys, D exact external or potential rule overlap and A internal consolidation. A rule hit on any form can block even when a literal would win. Unverifiable rules fail closed. |
| `xuat/indexer.py:1151-1234,1277+,1403-1429,1478-1538` | Seeding starts from exact unmanaged candidates and requires an unscoped choice. It checks all candidate values for ambiguity, encoding and percent hazards. Regex preflight is limited to exact-candidate keys. Whitespace-only and rule-only coverage cannot be inferred from seed status. No seed was run. Stage 3 drafting and Stage 4 review checks are distinct from mapping, runtime coverage and maintainer approval. |
| `xuat/tags.py:49-153`, `extract/db_text.py` | Placeholder multisets, target tag balance, Unity name counts and NGUI token checks cannot establish rendered fidelity, attributes, layout, mechanical meaning or split capture safety. C disables ordinary rich-text handling but X also has token-building paths. No automatic rewriting of the 1,030 flagged rows. |

## Files to hold | PROPOSED HIGH

- **Global and configuration-sensitive.** Pin `_01.font.txt`, `Plugins.txt`, all configured output and settings paths, `1_temp.txt`, `_01.resizer.txt`, `_02.resizer.txt`, `Character/_01Intro.resizer.txt` and `Event/_01MedalLabel.resizer.txt`. A renamed exclusion can become active. Keep backups, RARs and `Story/Seasonal/202608 5th Raid/Scanner_v1.2.zip` outside the migration. Never unpack into T.
- **Shared rules.** Hold all 524 rule-bearing files pending ordered replay. Prioritize `World names.txt`, `Story/Story.txt`, `Item/Equipment.txt`, `Enemy/MobsRegex.txt`, `Item/Memory Shard.txt`, `Enemy/ShadowRegex.txt` and `Title.txt`. The latter five win 1,549, 1,374, 862, 733 and 642 splitter candidates respectively. Include every repeated pattern listed above.
- **Mixed ownership.** Hold numbered Character files, Home Screen shared and birthday files, `Character/AnneGrea.txt`, `Character/MisogiMimiKyouka.txt`, `Character/KurumiX .txt`, `Character/VioltetI.txt` and both home filename cases. Keep `Menu.txt` and short UI strings at their current anchors. The census distinguishes profile, skill, equipment, background, comment and title links.
- **Conflicts and malformed records.** Hold the 530 files with exact conflict occurrences and 57 with conflicting full-trim occurrences, including `Story/Seasonal/202608 5th Raid/Raid5th.txt` (348 exact conflict rows) and `Story/3_/Arc_3_Chapter_4.txt` (317). Retain `Event/98/98_GnPEvent.txt:33`, `Event/Event.txt:2`, `Home Screen/RemS_HS.txt:6` and the two dangling-escape lines in the census byte-for-byte. Protect all rejected lines and surrounding notes from cleanup by omission.

## Atomic migration contract | PROPOSED HIGH

1. **Freeze identity.** Pin TL commit, D digest and adapter version, X and C hashes, complete tracked and deployed inventories, archive/member order and cache boundaries. Use a stopped test installation. Refuse drift, replacement bytes, unreadable sources, reparse points, traversal, Windows device names, case-only or normalized path aliases and duplicate ZIP member names. Back up through immutable TL Git objects and verified local recovery media outside T. Never put text payloads in Mimi or this ledger.
2. **Account for each line.** Validate the schema and bind each unique (commit, old path, member, physical line) to its outer file, stream and line hashes. Hash the original line bytes excluding the delimiter, retaining any BOM on line one. Hash the exact decoded key without normalization. Recheck line number and hashes together. A changed line requires a fresh review. Preserve order, surrounding whitespace, line endings, notes and directive boundaries for untouched lines. Leave old origins `unknown`.
3. **Resolve conservatively.** Require a unique verified D entry and relational ownership with T1 corroboration. Validate `src:` plus the SHA-256 of the UTF-8 entry ID against that snapshot. Keep shared, invalid, rule, ambiguous and outside-profile records anchored or held. Quality review is separate. A linked key does not authorize rewriting. Check the category against the second destination component, verify the ID/name independently, and require an actual path change. The schema alone cannot enforce cross-row uniqueness, path identity, hashes or deployment state.
4. **Prove one active owner.** For a future pilot select a unique direct literal with no rule, scope, collision, encoding, formatting or ownership question. Reject any moved key with more than one current physical occurrence across TXT, ZIP, output, plugins and deployed overrides. Existing unrelated duplicates stay frozen. Stage removal and insertion of unchanged bytes together in one TL commit. A partially split file can remain only for untouched lines. Require exactly zero occurrences at the old anchor or any other active location and exactly one at the approved destination per moved key. Reject any new exact, four-form, regex or ownership collision and any unmatched deletion. Never ship both trees or use a TXT backup.
5. **Replay before deployment.** Compare the complete before/after multiset and sorted loader traces, forward and reverse results, first rule registrations, aliases, effective scope, fallback, captures and eligible package/plugin caches. Permit only reviewed source-reference changes. Repeat D probes plus golden cases for boundaries, whitespace, competing rules and negative matches. Cold-launch and warm-cache checks must cover names, skill effects, birthday and home triggers, line breaks, location, sizing and fonts. Unknown or changed outcomes stop the release.
6. **Cut over and roll back.** Use a Draft TL PR only after separate authorization. Require independent APPROVED_FOR_MERGE and maintainer GO before readiness or merge. Build the replacement tree away from all scanned roots. Stop the game and synchronizers. Replace the complete version via one active-root switch or an offline journaled swap with exclusive startup lock. Verify old-absent/new-once on the installed tree, including ignored files, before startup. Reject additive overlay installers without explicit stale-path removal. On failure keep startup blocked, restore the complete prior tree and ignored-file snapshot outside the scan until the switch, verify hashes, original counts and winners, cold-start for QA and revert the single TL commit. Never overlay the rollback. No pilot, release, migration or Stage 4B implementation was performed.

**Verification | VERIFIED HIGH.** The companion schema passed Draft 2020-12 schema validation, a six-record synthetic ledger and 17 rejection tests including unsafe paths, duplicate records, raw fields and unauthorized move states. The synthetic records are illustrative only.
