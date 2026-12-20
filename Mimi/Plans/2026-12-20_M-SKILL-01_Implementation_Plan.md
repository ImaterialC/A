# M-SKILL-01 skill effect implementation plan

Give Mimi maintainers a way to turn dynamic Princess Connect! Re:Dive effects into working XUnity.AutoTranslator (XUAT) rules. Reviewers should be able to check the English and trace each added number to MasterDB before deployment.

## In scope

- Read `skill_data`, `skill_action` and related records from a read-only MasterDB. Keep effect work separate from ordinary skill names and descriptions.
- Translate effect wording and compile XUAT `r:` rules that preserve values supplied by the game. Derive cast time, duration and area or range from verified data. AI must never guess these numbers.
- Follow the post-revamp examples in KururuX, DaringTact, AlmondEye and GoldenShip. Preserve arrow indicators and two line breaks between conditional sections.
- Validate every rule offline against sample inputs and existing translations. Require representative in-game checks before deployment. Export dedicated files such as `Akari(Angel)Skill_113701.txt`.
- Offer optional merge and split tools for Mimi-generated files. Split only reverses a merge recorded by Mimi. Preserve unrelated character lines.
- Keep existing translations intact while Mimi produces a full export for manual audit. The owner retires old translations manually in stages after that audit.

## Shared wording when metadata conflicts

**Keep the common translation.** When the same complete input has the same meaning but different annotations, omit only the conflicting fields. Keep every agreed, verified detail and flag the omission for review. A per-character filename cannot tell XUAT which unit is on screen.

For example, Akari (Angel) skills `1137001` and `1137003` each link to one action in the native extract. Their action descriptions match, but cast times are 0 and 0.59 seconds. If the complete popup inputs also match, omit the cast header on the shared rule. This is a database example, pending live confirmation.

**Proposed safeguard.** Compare whole inputs across units, even on a single-unit export. Register each shared rule once and list all owners, affected IDs and omitted values in a private audit record. If meanings or capture bindings differ, hold the rule for review. Dropping a number cannot resolve a translation conflict.

## First dependency — expand Kyouka’s native extraction

**Expand Kyouka before building the Mimi compiler.** Kyouka will supply the missing links and numeric values from the native CDB. Mimi will read the expanded derived database. The older `master.db` helps identify columns during research only. It will not supply live values.

### What the native file contains

A read-only comparison used the cached `0003.cdb` for version `10071810` and both physical copies of each table. For each candidate, the entire column in primary-key order matched one physical column per copy, except for the 13 all-zero unit slots. The comparison establishes feasibility for this snapshot. It does not establish what each number means in combat.

| Table | Proposed additions with unique matches | Count |
| --- | --- | ---: |
| `skill_data` | `action_6…20` and `depend_action_3…20` | 33 |
| `skill_action` | `action_value_4…7` | 4 |
| `unit_skill_data` | `main_skill_5…10`, `main_skill_evolution_2`, `sp_skill_3`, `sp_skill_revolution_1` | 9 |
| `unit_skill_data_rf` | All five columns already present | 0 |

Keep the 13 indistinguishable unit slots unmapped. If any become populated in a later snapshot, flag the change for mapping review. Extra ownership links do not make every unit playable.

The source matched the 30,387,860-byte manifest, MD5 and recorded source and decoded SHA-256 values. SQLite `quick_check` returned `ok`. The existing Kyouka configuration authenticated the payload and skipped signature verification, so the inspector reported `partial`. The temporary inspection produced no persistent database or mapping changes.

### Proposed handoff to Mimi

- Extend [Kyouka’s master adapter specifications](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/9a9b0fa4bf1dfa36667e97c8932089c72fbb4373/src/cdb_anchor_map.py#L3177-L3195). Leave the standalone text export alone. Use distinguishing rows, including zeros where sparse slots agree on their nonzero rows. Preserve the [unique-match requirement](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/9a9b0fa4bf1dfa36667e97c8932089c72fbb4373/src/cdb_anchor_map.py#L1722-L1779).
- Reuse the [adapter fingerprint](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/9a9b0fa4bf1dfa36667e97c8932089c72fbb4373/src/cdb_master_adapter.py#L157-L225) to invalidate stale output. Verify a fresh native build against both copies and independent rows. Preserve existing keys, values and row counts on the pinned fixture. An unresolved required mapping must leave the previous database intact.
- Have Mimi check the actual columns and matching provenance before skill work. A stale five-slot database should produce an actionable rebuild message. Keep ordinary translation available. Recheck all 12 reference inputs from native links alone and check duration and radius by action type before enabling those annotations.

## Evidence from the current extracts

The native database has 8,192 skills and 24,925 actions. Its sidecar and Kyouka provenance both identify version `10071810`, correcting the handover’s version label. The adjacent reference database is older. Both were inspected read-only.

| Source | Action slots | Value fields | SHA-256 |
| --- | ---: | ---: | --- |
| `master_cdb_derived.db` · 10071810 | 5 | 3 | `5cbca3615a9be857b37b37be6c427c3e1a19023ff98cb491c688d8e957c2536c` |
| `master.db` · 10071800 | 20 | 7 | `63e814c87a842bfd940687f965fc962f0a018e867113c8a410978d039f3c288e` |

All shared fields match across the four skill tables when comparing native skill names and descriptions with the reference’s `name_jp` and `description_jp`. This comparison cannot verify the extra slots or values. In the older snapshot, 1,058 skills have a sixth action.

- **Popup completeness.** With the matching native slot order, 10 of 12 reference rules appear to need visible text beyond slot five. DaringTact `1413003` has 19 linked slots in that snapshot. Never infer ownership or order from an action ID prefix.
- **Duration.** DaringTact actions `141300103` and `141300202` share type 10 and the same first three values. The older named database and the matching native column show `action_value_4` of 18 and 12, consistent with the reference durations in seconds.
- **Area.** AlmondEye `1411002` shows a radius of 300 despite zero skill width. The older database and matching native columns put 300 in value 7 for type 36 and value 5 for type 38. Treat these as leads for type-specific checks. A target distance, field radius and skill width have different meanings.
- **Formatting.** The four files contain 12 anchored rules. All use `►`, eight include a total of 14 double breaks, and six show cast time. Use these confirmed examples to check the new compiler’s handling of fixed and variable numbers.

## Proposed workflow

1. **Read the complete effect.** Reuse Mimi’s [unit and RF relations](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/4af4b5257686c7dbc168a7cbd7e2c23489efbfab/src/mimi/extract/relations.py#L342-L414). Keep the unit slot, RF level range, skill ID and each numbered action occurrence in order. Track dependencies separately. Treat `level_up_disp` as a separate display until verified. Keep a private record of the source hashes, slots, values and wording used.
2. **Check the lookup text.** The [plugin ledger](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/4af4b5257686c7dbc168a7cbd7e2c23489efbfab/docs/ledger/PLUGINS_AND_SKILL_HOOKS.md#L22-L50) shows concatenation without a separator, removal of U+3000, and a conditional retry without LF. Preserve CR. Confirm which clauses actually appear. Hold incomplete inputs rather than guessing the missing suffix.
3. **Translate the wording.** Give AI the complete popup to group and translate. Mimi owns the numbers, regex and formatting. Keep each XUAT rule on one physical line.
4. **Compile the whole popup.** Extend the [single-row builder](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/4af4b5257686c7dbc168a7cbd7e2c23489efbfab/src/mimi/xuat/patterns.py#L186-L268). Akari (Angel) `1137002` is a useful pilot. Two distinct actions each use `{0}`, so they need independent captures, followed by a fixed clause. Only repeated tokens within the same occurrence share a capture. Keep ordinary extraction and the existing opt-in switch unchanged.
5. **Validate before deployment.** Require both offline validation and live evidence for the relevant popup behavior. Neither live game behavior nor generated .NET replacements have been verified in this planning pass.
6. **Export and recover.** Use a separate managed skill run and the existing [export journal](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/4af4b5257686c7dbc168a7cbd7e2c23489efbfab/src/mimi/xuat/exporter.py#L776). Ordinary and skill exports must preserve each other’s files. For an optional merged deployment, keep one active copy, record the exact inserted block and file hashes, and refuse to overwrite later edits. Verify split and undo restore the original bytes.

### Proposed compiler boundary

Keep the existing [literal fields and single-action settings](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/4af4b5257686c7dbc168a7cbd7e2c23489efbfab/config/extraction_schema.json#L219-L270). Add an explicit skill command that reads the extra columns directly. Leave `default_config.json` defaults and the static [story and tower rules](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/4af4b5257686c7dbc168a7cbd7e2c23489efbfab/config/pattern_rules.json) unchanged. Generate each pattern from the current popup. Keep a small reviewed table of metadata mappings by action type and subtype, with field, units, applicability and evidence. Omit unknown annotations and report why.

Escape literal spans for .NET and anchor both ends. Key each capture by action occurrence and local token index. Use a backreference for repeated tokens in that occurrence. Accept only verified numeric formats. Escape literal dollar signs in English and emit `${1}` style references. Reject unbound tokens and patterns made entirely of numbers or wildcards.

For example, two independent `{0}` values and a fixed suffix could produce this synthetic rule before file encoding. Test unequal values so accidental reuse is visible.

```text
r:"^A([0-9]+)B([0-9]+)C$"=► Raise attack by ${1} and defense by ${2}.
```

## AI groups effects within Mimi’s rules

**AI writes English and groups clauses for the whole popup.** It can combine related effects and mark where a condition starts. DaringTact `1413003` has 19 linked slots and 13 nonempty descriptions. The community translation uses nine arrows and three double breaks. These counts illustrate one translation, not a fixed layout.

**Mimi controls the values and rendering.** Keep the original lookup order independent of English grouping. Protect each dynamic value, fixed number and game tag before dispatch. Resolve cast time at skill level and duration or area at the relevant effect. Never attach a single duration to a group with different timers. Render `►` for effects, one line break between ordinary lines and exactly two at a conditional boundary.

### Proposed worker exchange

Send a complete popup as one job, with ordered clause IDs, protected tokens, relevant glossary entries and approved phrasing where available. Keep raw sources private. Return ordered groups with source IDs, English and an optional condition boundary. This example uses invented values.

| Step | Example |
| --- | --- |
| Mimi sends | Clause A raises attack by `{A0}`. Clause B raises defense by `{B0}`. |
| AI groups A and B | Raise attack by `{A0}` and defense by `{B0}`. |
| Mimi renders with sample captures | ► Raise attack by 120 and defense by 75. |

Reject stale jobs, missing or duplicate clauses, crossed condition boundaries, altered tokens, invented numbers and worker-supplied XUAT syntax. Check token use within each group so swapping values between groups fails even if the totals match. Send unclear groupings to review. Structural checks alone cannot prove that the English preserves meaning.

Use a distinct skill response format. The [ordinary response checker](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/4af4b5257686c7dbc168a7cbd7e2c23489efbfab/src/mimi/ops/protocol.py#L162-L190) expects one English string per entry and can require the original newline count. The [dispatch manifest](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/4af4b5257686c7dbc168a7cbd7e2c23489efbfab/src/mimi/ops/manifest.py#L90-L98) rejects the existing single-row skill flag. Reuse the job delivery and binding checks with an explicit skill job type. Bind responses to the source snapshot, ordered clauses, protected tokens and glossary. Leave ordinary jobs unchanged.

## Deployment requires offline validation and representative live checks

Keep preview and test files outside the live translation tree. Allow a controlled pilot on an isolated game setup to collect evidence. Release a rule only when its wording is reviewed, its offline checks pass and its behavior has a passing live example. Show the reason for each hold. A missing check leaves the affected rule unverified.

**Check every staged rule offline.** Read the exact file back through the [XUAT codec](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/4af4b5257686c7dbc168a7cbd7e2c23489efbfab/src/mimi/xuat/codec.py#L394-L451). The existing optional .NET check compiles patterns only. Batch the decoded rules through .NET with a timeout. Match two distinct sets of values and compare captures and the entire replacement with expected English, including arrows and line breaks. Reject malformed numbers and nearby unrelated inputs.

**Check the projected deployment.** Look for competing literals, `r:` and `sr:` rules before and after export or merge. The [load simulator](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/4af4b5257686c7dbc168a7cbd7e2c23489efbfab/src/mimi/xuat/simulator.py#L54-L142) registers patterns and skips ZIPs and scoped entries. It does not run substitutions. Flag unresolved matches, unsupported scopes or archives and unavailable .NET checks as unverified. Preserve hand-authored rules. Overlap with an existing active rule can block activation while the separate full export remains available for audit.

**Sample live behavior.** Verify at least one real popup for each distinct way the game assembles text, formats numbers and displays conditions. Check two levels where a dynamic value changes. Record the game build, [plugin versions](https://github.com/ImaterialC/PriconneRe-TL/blob/4f1d8d28af8d4ba8d7d55f84dccb7e1e22cdf8f5/src/BepInEx/plugins/README_PLUGINS_RUNTIME.md), configuration and compiler version. Link each rule to a sample ID and label the evidence as observed directly or covered by that sample. A plain integer popup cannot establish coverage for grouped numbers or a conditional split. Hold new or affected patterns for another live check after a mismatch or relevant change. The confirmed reference files establish expected behavior. Live checks verify that the newly generated rules reproduce it in the target setup.

## Dedicated files, merge and split

**Keep a dedicated file as the default.** Proposed path under the XUAT Text root is `0_MasterDB/SkillEffects/Akari(Angel)Skill_113701.txt`. Use a stable unit ID and a sanitized variant name. Check filename collisions on Windows. Route rules with several owners to one shared skill file. Keep the private audit copy, job data, backups and manifests outside the loaded tree.

**Separate file ownership.** The current [orphan check](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/4af4b5257686c7dbc168a7cbd7e2c23489efbfab/src/mimi/xuat/exporter.py#L503-L531) can retire any managed path under `0_MasterDB/` missing from a plan. Restrict cleanup to the current export’s owned paths. Limit unit filters to previews and staging. Keep shared rules while any owner needs them. Block a refresh that would duplicate or overwrite a merged deployment.

### Proposed companion commands

Use thin `.bat` wrappers over the same Python operations. Preview the affected paths, rule counts, collisions and hashes before applying. Keep the game closed during changes to the live tree.

| Operation | Result |
| --- | --- |
| Merge | Select the corresponding Mimi-generated character file. Reject legacy destinations. Record the original bytes of both files, exact inserted bytes and before/after hashes. Insert the skill block and retire the dedicated copy from the loaded tree in one journaled operation. Leave shared rules in place. |
| Split | Verify both paths against the merge record. Restore the original character file and dedicated file byte for byte, including BOM, spacing, newline style and final newline. Record split as a new reversible operation. |
| Undo | Reverse the latest operation as a whole. Extend [Mimi’s existing undo checks](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/4af4b5257686c7dbc168a7cbd7e2c23489efbfab/src/mimi/xuat/archiver.py#L967-L1078) to cover both paths. Refuse a one-sided restore. |

Validate root containment, backups and destination hashes before writing. Stage both changes and journal each replacement. On interruption, require recovery before another operation. On later manual edits, preserve both paths and show a diff. Never infer permission to delete a line from its arrow or regex prefix.

## Full export, manual audit and gradual retirement

**The four reference files are confirmed examples.** The owner confirmed that KururuX, [DaringTact](https://github.com/ImaterialC/PriconneRe-TL/blob/4f1d8d28af8d4ba8d7d55f84dccb7e1e22cdf8f5/src/BepInEx/Translation/en/Text/Character/DaringTact.txt#L4-L19), AlmondEye and GoldenShip match the current skill effect data. Use their 12 rules to compare complete inputs, number placement, annotations and layout. Investigate differences in generated output. Leave the originals intact.

1. **Produce the full Mimi export separately.** Build ordinary translations and skill files from the same snapshot in a fresh workspace outside the active Text tree. The current [staging step](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/4af4b5257686c7dbc168a7cbd7e2c23489efbfab/src/mimi/xuat/exporter.py#L633-L655) clears its output directory. Combine both plans before writing so a second pass cannot erase the first. Reconcile expected units and popups against exported, shared, held and missing entries. Flag incomplete coverage even when the command exits successfully.
2. **Audit the full export manually.** Give the reviewer a comparison by unit with file paths, rendered examples, metadata sources, omissions, uncovered entries and possible overlaps with active translations. AI may assist with the new output. The owner decides which translations are ready to replace. Keep the existing translations in use throughout the audit.
3. **Retire old translations manually in stages.** After successful full export and manual review, the owner chooses each batch and retires the corresponding old translations by hand. Preview the proposed mix of remaining old files and new files in isolation. Check for duplicate matches and coverage gaps before activating each batch. Hold affected replacements until conflicts are resolved. Keep the [full-apply restriction](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/4af4b5257686c7dbc168a7cbd7e2c23489efbfab/src/mimi/xuat/exporter.py#L546-L568) intact. Never enable automatic duplicate retirement for this workflow.

For example, Mimi can export new DaringTact effects for review while the existing `DaringTact.txt` remains active. The reviewer can inspect the new file without running split. Mimi never extracts, moves or deletes the original lines. Undo covers Mimi operations only. The owner keeps a separate backup or Git history for manual retirements.

## Starting points

The [handover](../Handovers/2026-12-20_M-OPS-01_Pending_Publish_And_M-SKILL-01_Next_Handover.md) and [owner wishlist](./2026-12-20_M-OPS-01_Worker_Ecosystem_And_SkillEffect_Wishlist.md) set the constraints. Keep Python 3.12, the standard library, schema version 2, the default glossary profile and glossary-independent undo. Keep raw game text and workpacks private.

The review used [Mimi at 4af4b525](https://github.com/ImaterialC/Leave-it-to-Mimi/tree/4af4b5257686c7dbc168a7cbd7e2c23489efbfab), the native database and the [four character references at 4f1d8d28](https://github.com/ImaterialC/PriconneRe-TL/tree/4f1d8d28af8d4ba8d7d55f84dccb7e1e22cdf8f5/src/BepInEx/Translation/en/Text/Character).
