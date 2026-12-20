# M-SKILL-01 skill effect implementation plan

Mimi will translate one complete skill effect popup at a time. The game supplies changing values, MasterDB supplies verified annotations, and AI groups the English clauses. Reviewers get per-character XUnity.AutoTranslator (XUAT) files and a way to trace every number before deployment.

## Decisions and scope

- Expand Kyouka’s native extraction first. Mimi reads the derived database in read-only mode. Keep ordinary skill names and descriptions on their existing path.
- Give AI the whole popup. Mimi controls captures, fixed numbers, metadata, tags, arrows and exactly two line breaks between conditional sections.
- When indistinguishable inputs have the same meaning, export the common wording once. Omit only conflicting or unverified annotations. Hold conflicting meanings or incompatible value bindings for review.
- Check every rule offline. Require representative live evidence for each distinct popup behavior before release.
- Export new translations separately. Merge and split apply only to Mimi outputs. The owner audits the full export and retires old translations manually in stages.

## Delivery order

Follow the four slices in the [Lead review](../Reviews/2026-12-20_M-SKILL-01_Plan_Review.md). The [peer review](../Reviews/2026-12-20_M-SKILL-01_Peer_Review.md) adds checks for slot order, runtime lookup, metadata and file ownership. Start with Slice 0 only. Each later slice depends on the preceding evidence. The steps below are proposed implementation and acceptance criteria. No expanded build, generated rules or in-game results are claimed here.

| Slice | Requires | Deliverable and decision to advance |
| --- | --- | --- |
| 0 · Kyouka | Native source and pinned baseline | A verified derived database with 46 additional columns. Stop here if mapping or provenance fails. |
| 1 · Mimi compiler | Slice 0 database | Reconstruct all 12 reference inputs and prove .NET substitutions with reviewed English before connecting AI. |
| 2 · Mimi workers | Slice 1 popup and token format | Dispatch, collect, review and recompile a real pilot. Ordinary jobs still work unchanged. |
| 3 · Mimi export | Reviewed Slice 2 results | Stage ordinary and skill files together and reconcile coverage. Pilot optional reversible operations separately. |
| Release · owner | Full export, offline results, representative live evidence and manual audit | Activate only reviewed batches with no unresolved conflicts or gaps. Keep old translations active until the owner replaces them. |

Start from [Kyouka 266ad448](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/tree/266ad448a62965ab39aa3a31ab85f1730578c20d) and [Mimi 69dbbcf](https://github.com/ImaterialC/Leave-it-to-Mimi/tree/69dbbcf5aaaada0bc4cc6243683baebeef280aba). The [M-OPS-01 merge audit](../Reviews/2026-12-20_M-OPS-01_PR16_Lead_Audit.md) supersedes the original Mimi baseline [4af4b525](https://github.com/ImaterialC/Leave-it-to-Mimi/tree/4af4b5257686c7dbc168a7cbd7e2c23489efbfab). Recheck the target heads before coding. Coordinate the adapter change with [Kyouka M-09](../../Kyouka-Asset-Explorer-Beta/Reports/2026-12-20-m-09-decomposition-plan.md) before editing the anchor registry. Propose landing Slice 0 before M-09 moves that registry in PRs 10–13. If the move is already in progress, let it finish and extend the new adapter module. Record the actual parent and overlapping branch or PR at kickoff. Avoid concurrent edits to the same registry.

Keep Python 3.12, standard-library Python dependencies, Mimi state schema `2`, glossary profile `v2` by default and glossary-independent undo. Use private workspace JSON manifests for skill records and evidence. Keep database contents, raw game text, workpacks and backups out of source control and the loaded Text tree.

## Slice 0 · Expand Kyouka’s native extraction

The read-only native database contains 8,192 skills and 24,925 actions. Its sidecar and provenance identify version `10071810`, correcting the handover label. Five action slots and three value fields leave likely gaps in 10 of the 12 reference popups. The older database has 1,058 skills with a sixth action. Use it for mapping research only.

| Inspected snapshot | Slots / values | SHA-256 |
| --- | --- | --- |
| `master_cdb_derived.db` · 10071810 | 5 / 3 | `5cbca3615a9be857b37b37be6c427c3e1a19023ff98cb491c688d8e957c2536c` |
| `master.db` · 10071800 | 20 / 7 | `63e814c87a842bfd940687f965fc962f0a018e867113c8a410978d039f3c288e` |

The earlier read-only investigation compared complete columns in primary-key order against both physical copies in native `0003.cdb`. Each addition below had a unique match per copy. The 30,387,860-byte source matched its manifest and recorded hashes. SQLite `quick_check` returned `ok`. The inspector reported `partial` because signature verification was skipped. Preserve that distinction in the evidence.

| Table | Add to the master adapter | Count |
| --- | --- | ---: |
| `skill_data` | `action_6…20`, `depend_action_3…20` | 33 |
| `skill_action` | `action_value_4…7` | 4 |
| `unit_skill_data` | `main_skill_5…10`, `main_skill_evolution_2`, `sp_skill_3`, `sp_skill_revolution_1` | 9 |
| `unit_skill_data_rf` | Keep all five existing fields | 0 |

1. Extend the [master adapter specifications](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/266ad448a62965ab39aa3a31ab85f1730578c20d/src/cdb_anchor_map.py#L3177-L3195). Preserve the standalone text export. Use distinguishing rows, including zero values where sparse fields agree on nonzero rows. Preserve [unique matching](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/266ad448a62965ab39aa3a31ab85f1730578c20d/src/cdb_anchor_map.py#L1722-L1779). Leave 13 indistinguishable all-zero unit slots unmapped and exercise a drift fixture where one becomes populated. Stop for review on that change. Require a distinct physical column per mapping in each copy.
2. Confirm the updated specifications change the [computed contract hash](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/266ad448a62965ab39aa3a31ab85f1730578c20d/src/cdb_master_adapter.py#L157-L225) and invalidate the five-slot build. The fingerprint changes automatically. Keep the adapter version stable for a spec-only change. Verify that identical source and specs reuse the cache. Rebuild to a fresh destination with its [provenance](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/266ad448a62965ab39aa3a31ab85f1730578c20d/src/cdb_master_adapter.py#L767-L793). Do not overwrite the inspected input.
3. Verify both copies on independent rows, primary keys, all prior values and unchanged row counts on the pinned snapshot. Exercise missing and ambiguous anchors. A failed build must leave the previous database and provenance intact.

**Exit evidence.** Record the build revision, contract and database hashes, truth version, validation status, table counts and relevant test/CI results. Require all 20 action slots, 20 dependency slots, seven value fields and nine added unit links. Mapping a column alone does not establish its combat meaning.

## Slice 1 · Assemble and compile a whole popup

### 1A · Read and inventory

Propose `mimi skill` with `inventory`, `preview` and `stage` subcommands. Reuse the existing worker commands for dispatch and collection. Let `inventory` write the private records, `preview` explain one rule and `stage` assemble the reviewed export. Keep the [ordinary extraction schema](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/69dbbcf5aaaada0bc4cc6243683baebeef280aba/config/extraction_schema.json#L219-L270), `default_config.json`, [static pattern rules](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/69dbbcf5aaaada0bc4cc6243683baebeef280aba/config/pattern_rules.json) and the legacy single-row opt-in unchanged. Do not enable both skill generators in one output.

- Check actual columns, database hash, source version and adapter contract against the sidecar and Kyouka provenance. A stale five-slot database must produce an actionable rebuild message before any skill job. Ordinary translation remains available.
- Reuse [playable unit and RF ownership](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/69dbbcf5aaaada0bc4cc6243683baebeef280aba/src/mimi/extract/relations.py#L342-L414) with the native connection alone. Preserve each unit, slot, skill and RF level interval (`min_lv`, `max_lv`) along the path. Follow upgrades with cycle protection. Report missing links, cycles and ambiguous owners.
- The ownership graph stores sets. Build a separate ordered stream directly from each `skill_data` row. Read `action_1…20` in numeric order, preserving repeated IDs and gaps. The [ownership matcher](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/69dbbcf5aaaada0bc4cc6243683baebeef280aba/src/mimi/extract/relations.py#L20-L24) also accepts dependency columns. Keep dependencies as links, never extra visible clauses by default. Record why each occurrence is visible, hidden or unresolved. Keep `level_up_disp` separate until verified.
- Construct each lookup from visible clauses using the [plugin behavior](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/69dbbcf5aaaada0bc4cc6243683baebeef280aba/docs/ledger/PLUGINS_AND_SKILL_HOOKS.md#L22-L50). Concatenate without separators, strip U+3000 and preserve CR. Model the original LF form and the conditional LF-stripped retry separately. Respect retry exclusions such as `[` and U+203B. Hold unknown visibility or ordering. Never guess from an action ID prefix.

Check duplicate action IDs, reordered physical columns, slot 2 before 10, excluded dependencies and RF boundaries. Trace each reference from raw fields through UI fragments and header boundaries to assembled labels and exact lookup forms. Before connecting workers, capture at least one real trace of initial lookup, LF retry and plugin re-entry. Hold a popup if a description or conditional fragment cannot be placed reliably.

Store one private popup record per owner path and display variant. Include the source and derived hashes, version, adapter contract, compiler revision, ordered slots, stable occurrence IDs (owner path, slot kind and ordinal), action IDs, dependencies, source spans, local token indices, condition boundaries, display forms and metadata evidence. Separate a stable identity from a content hash so edits invalidate stale results.

### 1B · Resolve values and compile

Use a small reviewed mapping keyed by `action_type`, `class_id`, detail fields and target context. For each mapping require a positive and a negative case, including reuse of the same value slot with a different meaning. Distinguish missing, NULL, verified zero and unsupported type. Record the source row, field, unit, transformation and evidence for each annotation. Omit unsupported metadata with a reason. Keep every required source clause.

| Field | First proof and boundary |
| --- | --- |
| Cast time | Read `skill_data.skill_cast_time` in seconds. Propose a header for verified positive values and omit zero. KururuX has two 1.05s skills without headers in the reference. Flag such additions for review. |
| Duration | DaringTact actions `141300103` and `141300202` share type 10 and the first three values. Check value 4 against 18s and 12s respectively. Preserve fractions such as 12.5s. Never assign a timer across effects with different durations. |
| Radius and range | AlmondEye `1411002` has zero skill width and a radius of 300. Verify type 36 value 7 and type 38 value 5 separately. Keep field radius, skill width and targeting distance distinct. Never display a sentinel as a distance. |

Reuse the escaping and number handling from the [single-row builder](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/69dbbcf5aaaada0bc4cc6243683baebeef280aba/src/mimi/xuat/patterns.py#L186-L268) in a separate popup compiler. Escape literal spans for .NET and anchor the whole key. Allocate captures in source order by (occurrence, local token index). Use a backreference only for repeats in that occurrence. Escape fixed numeric spans as literals. For a fully static popup use a fully escaped anchored rule with zero captures. Restrict number formats to verified variants. Reject unbound tokens, bare numeric patterns and unrestricted wildcards.

**Akari (Angel) pilot.** Unit `113701`, skill `1137002` has two local `{0}` values in actions `113700201` and `113700202`. Bind them independently to M.ATK and M.CRIT. Action `113700203` contributes a fixed 24% clause. Changing one sample value must change only its own English number. For illustration, this simplified rule uses invented source labels and integer captures.

```text
r:"^A([0-9]+)B([0-9]+)C24%$"="►Boosts own M.ATK by ${1}.\n►Boosts own M.CRIT by ${2}.\n►Boosts own M.CRIT DMG by 24%."
```

Escape literal dollars in replacement text and use `${N}` to avoid ambiguity next to digits. Pass logical newlines through [Mimi’s codec](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/69dbbcf5aaaada0bc4cc6243683baebeef280aba/src/mimi/xuat/codec.py#L393-L451) once. Require one physical line per rule and exact decoded pattern and replacement.

**Resolve collisions globally.** Compare normalized complete inputs and capture layouts across all owners, including during a unit preview. For Akari `1137001` and `1137003`, the action descriptions match but cast times are 0 and 0.59s. If their complete inputs and meanings agree, emit one shared rule without cast time. Record both owners and the omitted values. Hold ambiguous overlaps for review. A filename cannot select a rule at runtime.

### 1C · Prove the compiler before AI

Use reviewed fixtures and independently expected output. Compare all three effects per file in the [confirmed corpus](https://github.com/ImaterialC/PriconneRe-TL/tree/4f1d8d28af8d4ba8d7d55f84dccb7e1e22cdf8f5/src/BepInEx/Translation/en/Text/Character). Keep the originals intact. All 12 anchored rules use `►`. They contain 14 double breaks across eight rules and six cast headers. Use these as reference observations, never mandatory totals for new wording.

| Reference | Unit | Lines | Main check |
| --- | ---: | --- | --- |
| KururuX | 141901 | 7, 12, 17 | Fixed values, repeated effects and first activation |
| DaringTact | 141301 | 7, 12, 17 | Skill `1413003` has 19 slots, 13 nonempty descriptions, nine arrows and three double breaks in the reference translation |
| AlmondEye | 141101 | 13, 18, 23 | Field radius, decimal durations and target conditions |
| GoldenShip | 141001 | 10, 15, 20 | Opposite conditions around the 30-second threshold |

Read each serialized file back. The current optional .NET check only compiles patterns. Batch decoded patterns and inputs as data through .NET with a match timeout and process deadline. Assert full match, capture values and complete replacement against expected English. Use a runtime compatible with the target XUAT build and at least two unequal value sets for dynamic inputs. Include ASCII and fullwidth digits, grouped numbers, repeated tokens, malformed commas, literal dollars, groups 1, 9 and 10+, adjacent digits, wrong suffixes, nearby unrelated text, U+3000, LF and CRLF. Compare with the original rules separately and investigate differences.

**Exit evidence.** Require the live lookup trace, a 12/12 reconstruction and an offline match/replace report plus the three Akari cases. Include a stale-database rejection and a conflicting-meaning hold. Stop broad worker dispatch on unexplained differences. Missing .NET support leaves the check unverified.

## Slice 2 · Connect AI grouping and review

Introduce a versioned `job_type` for skill popups in `ops/`. The [ordinary protocol](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/69dbbcf5aaaada0bc4cc6243683baebeef280aba/src/mimi/ops/protocol.py#L162-L190) accepts one English string per entry and can enforce unchanged line counts. The [manifest binding](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/69dbbcf5aaaada0bc4cc6243683baebeef280aba/src/mimi/ops/manifest.py#L131-L141) rejects the old skill flag. Keep those checks intact.

1. **Dispatch one complete popup per item.** Reuse the M-OPS-01 job directory, assignment, checkpoint and collection mechanisms. Begin with a local agent pilot. Bind the job to source and glossary hashes, ordered clause IDs, condition spans, opaque occurrence tokens, tags and contract version. Include relevant glossary terms and approved phrasing. Keep paths and raw database rows private.
2. **Collect structured English.** AI returns ordered groups with a condition marker and clause-bound English fragments. For example, one group can join `A → Boosts own M.ATK by {A0}` and `B → and M.CRIT by {B0}.` Mimi checks each fragment against its clause before joining them, then inserts captures, annotations and layout. Grouping cannot reorder the source lookup.
3. **Validate before review.** Require each clause exactly once and the exact tokens and tags in each clause. Reject `{B0}` in fragment A even if the group contains both tokens. Reject crossed conditions, stale jobs, missing or duplicate clauses, altered tags, invented numbers and worker-supplied regex or layout. Preserve unresolved condition boundaries for human review. A reviewer verifies meaning, including incorrect stat names that token checks may miss.
4. **Render deterministically.** Put an optional cast header such as `Cast time: 1.05s.` first. Prefix effect lines with `►`. Use one LF between ordinary lines and after a heading. Use exactly two LFs between conditional sections or before a new condition after ordinary effects. Never insert a leading blank line. A conditional transition should decode to `►…\n\nUpon first activation:\n►…` with real line breaks. Recompile and rerun Slice 1C on the rendered output.

**Exit evidence.** Demonstrate dispatch, interruption, resume, collect, repeat collection and reviewed export preview on a private real popup. Identical returns are idempotent. Conflicting returns remain unresolved. Show the rejection cases above, no automatic approval and unchanged ordinary jobs. Reuse a reviewed result only while its binding remains valid.

## Slice 3 · Export and recover

### 3A · Build one staged tree

Use [exporter.py](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/69dbbcf5aaaada0bc4cc6243683baebeef280aba/src/mimi/xuat/exporter.py#L534-L665) to combine ordinary and skill plans from the same snapshot before writing. The staging path clears its output directory. Two independent writes there would erase the first result. Use a fresh destination outside the active Text tree. Keep unit filters for preview and staging. Preserve the full-apply guard.

- Write `0_MasterDB/SkillEffects/Akari(Angel)Skill_113701.txt` using the stable unit ID and sanitized name. Check Windows filename collisions. Write multi-owner rules once in `0_MasterDB/SkillEffects/Shared.txt`.
- Scope [orphan cleanup](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/69dbbcf5aaaada0bc4cc6243683baebeef280aba/src/mimi/xuat/exporter.py#L503-L531) and the effective map by manifest scope (`ordinary`, `skill_effects`, `shared_skill_effects`). Verify that reversing the planning order yields the same files. Never remove an ordinary file during skill work or a shared rule still in use. Block refreshes that would duplicate a merged rule.
- Compare each staged input with competing literals, `r:` and `sr:` entries before and after changes. The [load simulator](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/69dbbcf5aaaada0bc4cc6243683baebeef280aba/src/mimi/xuat/simulator.py#L54-L142) registers patterns and skips scopes and ZIPs. It cannot prove substitutions. Exercise competing patterns on the same examples. Mark unresolved scopes, archives or precedence as unverified for affected rules. Preserve the staged result for audit.

### 3B · Produce the full export for manual audit

Run without unit filters. Reconcile every expected playable popup occurrence to exactly one outcome — dedicated rule, shared rule reference, held or missing. Count unique physical rules separately. Report excluded records and reasons. Show ordinary translation coverage alongside skill coverage. Held or missing translations make the export incomplete even if the command exits successfully. An approved omission of disputed metadata still counts as translated.

Give the reviewer a private per-unit index with file paths, source IDs, rendered examples, metadata evidence, omitted fields, review state, check results and possible overlaps. AI may assist with the new output. Keep original translations active. For example, the reviewer can compare the new DaringTact output with `DaringTact.txt` without splitting the original.

**Exit evidence.** Repeat staging with the same approved inputs and compare output hashes. Require complete coverage accounting, one physical copy per shared rule, no cross-scope cleanup, a conflict report and unchanged legacy file hashes. Rerun the offline checks on the exact staged bytes.

### 3C · Pilot optional reversible operations on Mimi outputs

After the dedicated export pilot, verify this workflow separately. It need not delay standalone files. Keep the wrappers unavailable until the recovery checks pass.

Use thin `.bat` wrappers over Python. Preview both paths, counts, conflicts and hashes. Reuse the [export journal](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/69dbbcf5aaaada0bc4cc6243683baebeef280aba/src/mimi/xuat/exporter.py#L770-L845) and [undo guards](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/69dbbcf5aaaada0bc4cc6243683baebeef280aba/src/mimi/xuat/archiver.py#L967-L1078). Verify root containment, file ownership, expected hashes and backups before writing. Keep backups outside Text. Close the game during live file changes.

| Operation | Required result |
| --- | --- |
| Merge | Save both original files, the inserted bytes and before/after hashes. Insert the skill block in the corresponding Mimi character file and remove the separate active copy in one journaled operation. Keep shared rules separate. |
| Split | Require the recorded merge and unchanged paths. Restore both originals byte for byte. Record the split as a new reversible operation. |
| Undo | Reverse the latest operation as a whole without requiring a glossary. Refuse a one-sided restore. Later manual edits stop the operation and produce a diff. |

**Exit evidence.** In a disposable tree, prove one active copy, deterministic repeat export and byte equality after split and undo, including BOM, CRLF and final newline. Interrupt between file replacements and recover before another operation. Reject changed backups, unsafe paths, legacy destinations and dirty files. Compare hashes of all original character files before and after.

## Release checks and manual retirement

1. **Collect representative live evidence.** Use an isolated setup. Observe at least one real example for each distinct combination of text assembly, numeric formatting and conditional layout. Check two levels where values change. Record game build, [plugin versions](https://github.com/ImaterialC/PriconneRe-TL/blob/4f1d8d28af8d4ba8d7d55f84dccb7e1e22cdf8f5/src/BepInEx/plugins/README_PLUGINS_RUNTIME.md), configuration, compiler revision, rule hash and sample ID. Distinguish direct observations from rules covered by the same behavior. Recheck affected groups after changes or a mismatch.
2. **Approve the full export manually.** Require complete accounting and resolve coverage gaps before declaring success. Every rule needs reviewed wording, offline validation and applicable live evidence before activation. A failed or missing check blocks the affected replacement. The confirmed examples establish expected behavior. Live checks test the new Mimi output in its target environment. Never infer runtime success from the four references alone.
3. **Replace translations in owner-selected batches.** After full export and manual audit, preview the proposed mix of remaining old files and new output in isolation. Check for duplicate matches and lost coverage. The owner retires old files manually and keeps their restoration history. Leave automatic duplicate retirement disabled. Mimi never migrates or removes legacy lines. Roll back a failed batch using the owner’s backup for old files and Mimi’s journal for its own changes.

## Project references

The [handover](../Handovers/2026-12-20_M-OPS-01_Pending_Publish_And_M-SKILL-01_Next_Handover.md) and [owner wishlist](./2026-12-20_M-OPS-01_Worker_Ecosystem_And_SkillEffect_Wishlist.md) provide the original scope.
