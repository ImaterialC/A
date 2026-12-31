# T1 | Identity crosswalk and master-v1 proposal

| VERIFIED - audit metadata | Value |
| --- | --- |
| Timestamp | 2026-12-13T23:11:24+07:00 (Bangkok) |
| Agent / model | Codex / GPT-6 |
| Scope | Phase 1 T1 research only, Issue #11 context, no T1 PR |
| Mimi branch | `main` |
| Mimi base SHA | `7393a2f8099c5e0ff36628ba15a94ae41280c68f` |
| Mimi exact head SHA | `7393a2f8099c5e0ff36628ba15a94ae41280c68f` (unchanged) |
| CI on Mimi head | Push run `49050096154` SUCCESS, Validate (ubuntu-latest) and Validate (windows-latest) both SUCCESS. Private data measurements were verified locally. |
| Explorer head | `feat/explorer-ux-stage3-1.0.115` at `8f4fdce8da260341c0b401a6a17a7ca6e6bf257c`, same commit as local `main` |
| Reference delivery base | `main` at `378ea093093230fc41ad6a621a96723207be3968` |
| Verification | 3/3 source hashes stable, 2/2 isolated DBs integrity OK, 34/34 named-key sets equal, 76,954/76,954 projected IDs and raw/decoded pairs agree |
| Evidence boundary | VERIFIED covers measured data, code or manifest contents. HYPOTHESIS covers proposed rules. UNRESOLVED marks missing evidence. Labels apply to the entire paragraph, table or named section until superseded. |

## VERIFIED | Result for version 10071800

**All 76,954 eligible source entries can retain the current derived identity and exact source text.** A naive same-column pass yields 9,993 different IDs and 4,686 different source strings. These are disjoint effects. The [census](2026-12-13_report_t1-global-metadata-census.md) documents the input hashes, manifests, sidecars, full PK and column comparison and join evidence. The [schema counts](2026-12-13_report_t1-schema-counts.json) contain no row values.

**HYPOTHESIS** Preserve the derived locator for the verified intersection. Add a versioned, snapshot-scoped record of how each native locator resolves to it. Keep the wider metadata as separate evidence. Defer automatic folder changes until the owner and policy checks pass.

## VERIFIED | Denominators and ambiguity

M means the identical base files at Reference and Explorer. D means Explorer's derived file. M SHA-256 `63e814c87a842bfd940687f965fc962f0a018e867113c8a410978d039f3c288e`, D SHA-256 `5cbca3615a9be857b37b37be6c427c3e1a19023ff98cb491c688d8e957c2536c`. The 34-table profile covers 31 tables with 67 text fields and three relationship-only tables. Eligibility requires a string with nonempty `strip()` for testing only. The actual value stays intact.

| Universe and test | M total | D total | Exact 1:1 | 1:N / N:1 / N:M | M only | D only |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Application rows, table + complete named key, same-table scope | 513,479 | 78,516 | 78,516 (15.291% of M) | 0 / 0 / 0 | 434,963 | 0 |
| Contract rows only, same named-key test | 78,516 | 78,516 | 78,516 (100%) | 0 / 0 / 0 | 0 | 0 |
| Contract rows using native PK serialization | 78,516 | 78,516 | 68,523 (87.273%) | 0 / 0 / 0 | 9,993 | 9,993 |
| Eligible entries, same-name fields with native ID | 76,954 | 76,954 | 66,961 (87.014%) | 0 / 0 / 0 | 9,993 | 9,993 |
| Eligible entries, JP source fields with native ID | 76,954 | 76,954 | 60,313 (78.375%) | 0 / 0 / 0 | 16,641 | 16,641 |
| Eligible entries, canonical order and source roles | 76,954 | 76,954 | 76,954 (100%) | 0 / 0 / 0 | 0 | 0 |

**VERIFIED** M-only application rows span 964 tables absent from D. There is no same-table destination under this rule. No attempt was made to infer renamed tables. M contains 724,070 nonblank declared TEXT cells. Of these 590,902 sit outside the 34 tables and 56,214 more inside them fall outside the projected source selection. The 76,954 covered cells represent 10.628% of that broad inventory. D has 465 nonblank cells outside the selection, all `kana`. This broad count includes metadata and cannot measure translation completion.

**VERIFIED** For every table the observed PK name sets were compared and each side independently indexed by the ordered tuple of named integer values in D order. Every key part was a non-null integer. There were no duplicate tuples, missing keys or excess keys. All 821,209 shared-column cell pairs were compared for Python type and value. Only four columns differed, on 4,686 pairs. Native and projected ID sets were counted and checked for duplicates in both directions. A separate run of Mimi's `extract_derived_v1` on D returned 31 table summaries, 465 units, 76,954 unique entries and zero warnings. An independent M projection consumed every D ID exactly once and verified raw and decoded equality on each match. No product ingest, State DB write or corpus lookup was involved.

### VERIFIED | Root causes and counterexamples

1. **PK order changes the serialized locator.** `room_unit_comments` has M `(voice_id, time, trigger, unit_id)` versus D `(unit_id, trigger, voice_id, time)` on 9,373 entries. `room_item_detail` has M `(level, room_item_id)` versus D `(room_item_id, level)` on 620. Both project exactly by named key. The current schema probe correctly rejects M as derived-v1.
2. **A stable ID can point to the wrong language role.** Same-name comparison after key alignment gives only 72,268/76,954 (93.911%) equal source values. Of the 66,961 same-name native ID hits, 4,686 disagree and 62,275 agree on text. Selecting the four physical JP fields changes 6,648 native field paths even where the display value is identical. The other 63 fields retain their names.
3. **Conflating display and source gives a measurable N:1 problem.** Treating both nonblank physical roles as source candidates gives 83,602 candidates for 76,954 destinations. M to D has 70,306 singletons and 6,648 groups of 2:1. Reverse direction has 6,648 groups of 1:2. Of the pairs, 1,962 have equal display and JP values. Selecting by explicit field role removes every such ambiguity.
4. **Text-only and partial-key joins lose identity.** The projected entries have 45,254 distinct decoded strings. Only 41,096 are singletons. The other 4,158 values span 35,858 entries per side and yield N:M groups. Using `room_item_id` alone collapses 620 rows to 464 keys with four repeated groups. `unit_name` collapses 465 units to 392 values, with 127 rows in 54 repeated groups. Dropping the last two digits collapses 465 IDs to 453 groups, ten of which contain 22 units.

| M physical source | D logical field | Eligible pairs | Display differs | JP raw / decoded exact |
| --- | --- | ---: | ---: | ---: |
| unit_data.unit_name_jp | unit_data.unit_name | 465 | 422 | 465 / 465 |
| unit_profile.unit_name_jp | unit_profile.unit_name | 362 | 358 | 362 / 362 |
| skill_data.name_jp | skill_data.name | 2,886 | 1,887 | 2,886 / 2,886 |
| skill_data.description_jp | skill_data.description | 2,935 | 2,019 | 2,935 / 2,935 |

### VERIFIED | Per-table reconciliation

Native columns count exact ID matches before remapping. Same-name raw counts compare by named PK even when native IDs differ. Final counts require projected ID, raw and decoded equality. A zero-entry table contributes only structural rows.

| Table | Rows each | Eligible each | Native same name | Native JP role | Same-name raw | Final 1:1 |
| --- | --- | --- | --- | --- | --- | --- |
| `unit_data` | 465 | 826 | 826 | 361 | 404 | 826 |
| `unit_profile` | 362 | 4,502 | 4,502 | 4,140 | 4,144 | 4,502 |
| `unit_comments` | 4,659 | 4,659 | 4,659 | 4,659 | 4,659 | 4,659 |
| `room_unit_comments` | 9,373 | 9,373 | 0 | 0 | 9,373 | 9,373 |
| `unit_skill_data` | 2,782 | 0 | 0 | 0 | 0 | 0 |
| `skill_data` | 8,192 | 5,821 | 5,821 | 0 | 1,915 | 5,821 |
| `skill_action` | 24,925 | 13,382 | 13,382 | 13,382 | 13,382 | 13,382 |
| `unit_skill_data_rf` | 72 | 0 | 0 | 0 | 0 | 0 |
| `caravan_dish` | 47 | 235 | 235 | 235 | 235 | 235 |
| `caravan_navi_comment` | 57 | 114 | 114 | 114 | 114 | 114 |
| `chara_story_status` | 1,629 | 1,629 | 1,629 | 1,629 | 1,629 | 1,629 |
| `daily_mission_data` | 164 | 164 | 164 | 164 | 164 | 164 |
| `dear_story_detail` | 591 | 1,182 | 1,182 | 1,182 | 1,182 | 1,182 |
| `emblem_data` | 1,657 | 1,657 | 1,657 | 1,657 | 1,657 | 1,657 |
| `enemy_comment_override` | 261 | 261 | 261 | 261 | 261 | 261 |
| `equipment_data` | 1,485 | 2,970 | 2,970 | 2,970 | 2,970 | 2,970 |
| `event_navi_comment` | 6,313 | 8,232 | 8,232 | 8,232 | 8,232 | 8,232 |
| `event_story_detail` | 712 | 1,417 | 1,417 | 1,417 | 1,417 | 1,417 |
| `ex_equipment_category` | 19 | 57 | 57 | 57 | 57 | 57 |
| `ex_equipment_data` | 300 | 600 | 600 | 600 | 600 | 600 |
| `item_data` | 1,817 | 3,634 | 3,634 | 3,634 | 3,634 | 3,634 |
| `quest_area_data` | 187 | 374 | 374 | 374 | 374 | 374 |
| `quest_data` | 1,385 | 1,385 | 1,385 | 1,385 | 1,385 | 1,385 |
| `room_item` | 464 | 464 | 464 | 464 | 464 | 464 |
| `room_item_detail` | 620 | 620 | 0 | 0 | 620 | 620 |
| `seven_navi_comment` | 87 | 174 | 174 | 174 | 174 | 174 |
| `seven_story_data` | 355 | 710 | 710 | 710 | 710 | 710 |
| `still` | 2,905 | 0 | 0 | 0 | 0 | 0 |
| `story_detail` | 3,051 | 5,840 | 5,840 | 5,840 | 5,840 | 5,840 |
| `tips` | 191 | 191 | 191 | 191 | 191 | 191 |
| `tower_story_detail` | 179 | 358 | 358 | 358 | 358 | 358 |
| `unique_equipment_data` | 372 | 744 | 744 | 744 | 744 | 744 |
| `unit_background` | 356 | 712 | 712 | 712 | 712 | 712 |
| `unit_enemy_data` | 2,482 | 4,667 | 4,667 | 4,667 | 4,667 | 4,667 |
| Total | 78,516 | 76,954 | 66,961 | 60,313 | 72,268 | 76,954 |

## VERIFIED | Handoff risk beyond identity

Mimi's existing relation graph was evaluated independently on the two copies with the same code and default context inputs. The M graph was evaluated as a standalone diagnostic after its derived-v1 probe failed. Skill slots lead to skills, RF closure propagates ownership and action plus dependency slots lead to action owners. The 2,372 enemy-only skill rows are outside the unit-owner seed set.

| RelationGraph result | M | D |
| --- | ---: | ---: |
| Skills with zero / one / multiple unit owners | 5,660 / 2,462 / 70 | 5,745 / 2,379 / 68 |
| Actions with zero / one / multiple unit owners | 15,472 / 9,292 / 161 | 17,858 / 6,914 / 153 |
| RF edges reached through unit ownership | 72 | 68 |

| Change when switching M to D | Rows losing all owners | Entries losing all owners | Rows with changed context hash | Entries with changed context hash |
| --- | ---: | ---: | ---: | ---: |
| skill_data | 85 | 161 | 85 | 161 |
| skill_action | 2,386 | 1,979 | 3,084 | 2,835 |
| Total | 2,471 | 2,140 | 3,169 | 2,996 |

**VERIFIED** Of 76,954 eligible entries, 2,140 (2.781%) lose their unit owners under a D-only rebuild. A further 856 action entries change context without changing owner sets. In total 2,996 (3.893%) change context. D alone routes 30,546 entries as `SINGLE_UNIT`, 8,729 as `SHARED` and 37,679 as `GLOBAL`. Its shared bucket includes 2,509 unit comments, 1,041 room comments and 13 profile fields with zero direct owners. `GLOBAL` describes routing scope only.

**VERIFIED** Kyouka `src/cdb_master_adapter.py::_copy_resolved_tables_to_derived` maps physical columns to logical names, orders logical PKs by mapped physical PKs, creates a new table with normalized affinities and copies the selected values. The M file is not identified as that export's source. D has 14 versus 36 physical skill slots and 7 versus 40 action/dependency slots. Of 87 extra positive unit-owned skill occurrences in M, 69 are `main_skill_evolution_2` and two are in `sp_skill_revolution_1`, outside the current regex. Shared structural values compare equal. Additional M graph edges therefore matter even for this same-version handoff.

**VERIFIED** Mimi `src/mimi/extract/entry_id.py`, Kyouka `src/metadata_catalog.py::_record_key` and `src/translation_export.py` use the PK ordinal and field path in the locator. Mimi `relations.py` derives `unit_<id>` and treats `unit_data.unit_name` as JP. `delta/engine.py` inserts NULL for English, refreshes JP and overwrites the slug on conflict. `0002_workflow.sql` has `units(unit_id, unit_name_jp, unit_name_en, folder_slug)`, snapshot context and `entry_unit_links.relation_type`. There is no base-character column in that units definition. A latest-row slug alone cannot reconstruct historical routing.

## HYPOTHESIS | Recommended master-v1 contract

1. **Use separate physical profiles.** Keep derived-v1 and its probe unchanged. Select master-v1 explicitly. Validate a versioned manifest for real tables, physical PK ordinals, declared types, source fields, paired display roles and relationship columns. Treat an absent PK, role, required slot or key type change as schema drift (Exit 4). Census optional families independently. Quarantine unknown tables or slots from automatic routing. Do not accept a view silently. Never infer a profile from filename or table count alone.
2. **Keep both locators.** Build the native tuple from the real table, physical PK parts in declared order and physical field. Store its hash as evidence. For the 34-table intersection bind by exact typed PK names, reorder to D's pinned PK ordinals and map the four physical source fields above to logical names. Use the existing table names and the other 63 fields verbatim. Reject any missing, NULL, noninteger or extra PK part. For the same table and logical field, format `col=value, col2=value` with the exact comma-space separator. Compute the existing SHA-256 over UTF-8 of `source_table|record_key|field_path`. Use this canonical tuple for `entries` and retain the physical tuple separately. Verify tuple equality alongside the digest. Never hash a display label, alias, suffix, folder, text, rowid or inferred owner into entry identity.
3. **Enforce one accepted source per canonical entry per snapshot.** Record one native-to-canonical binding for every source, including unchanged locators. Keep metadata roles separate and non-emitting. No 1:N or N:1 auto-resolution. Persist competing candidates, reason and evidence, block publication for a conflicting required binding and reserve unknown domains for explicit review. Never choose by row order, name similarity or raw-text equality. Missing JP must not fall through to display. A new rule version requires a collision and coverage diff.
4. **Separate source version from identity.** Apply the logical field's pinned newline policy to the selected physical source. Retain raw text privately per snapshot. Use exact decoded key equality with the SHA-256 lookup per ADR-0003, without normalizing Unicode or trimming. Record raw-only drift, require retranslation for changed keys, and trigger context review for changed owners, role, mechanics, routing or RF paths. No approval transfers from display metadata. A changed alias or spelling updates presentation policy, never the locator.
5. **Preserve ownership as a graph.** Evaluate exact joins before arithmetic candidates. Keep zero-owner and multiple-owner states distinct even if both route to SHARED. Preserve slot origin, base and RF endpoints, level windows, action/dependency kind and all owners. Separate player unit and enemy domains. Record positive missing references. Require evidence before activating unrecognized slots. Do not clone an entry into one identity per owner.
6. **Constrain bootstrap and handoff.** Use the 34-table intersection for the comparable translation stream. Capture wider M metadata outside that stream. Treat a missing D capability as unobserved. Retain the last verified M observation with its original snapshot and a freshness flag. Revalidate endpoints, common fields, rule version, release compatibility and ownership before reuse. A later contradictory observation supersedes only the current decision and preserves history. Unknown or stale evidence blocks automatic folder assignment. New D-only forms retain a numeric fallback. Never publish an absent domain as mass deletion. Compare removals inside an explicitly complete common scope, retain the breaker, and stage under the existing lease and PREPARING/COMPLETE transactions. Publish bindings, contexts, link sets and versions atomically. Roll back by selecting/replaying the last verified input and rule set through a new auditable snapshot.
7. **Respect current gates.** ADR-0004 already shipped derived-first. Treat any master-first bootstrap policy as a separately approved DR-01 decision. Keep Python 3.12 stdlib runtime, Kyouka subprocess boundary, review and collision gates. This proposal authorizes no migration, compiler, Stage 4B change, filename move, corpus write or PR.

## HYPOTHESIS | Minimum durable State DB evidence

The following are logical records for design review. Existing tables can supply some fields. If accepted, use a forward-only migration after the current 0005, with upgrade tests from every prior version, integrity and FK checks. Keep evidence private and snapshot-addressable.

| Record and uniqueness | Persist across the handoff |
| --- | --- |
| Snapshot and capabilities, by snapshot and table | Provider and claimed locale with evidence status, build/version, DB and schema digests, producer manifest digest, verification outcome, capture time, adapter and policy digests, observed table/column/slot inventory, key and row counts, coverage state and originating snapshot. Distinguish absent, empty, stale and conflicting. |
| Source binding, by snapshot + native tuple + role | Native table, ordered typed PK parts, native record key, physical column, native ID, logical tuple and entry ID, rule ID/version, direction, mapping status, reason, evidence source and review history. Unique accepted source per snapshot and logical ID. Store rejected and ambiguous candidates outside accepted bindings. |
| Form observation, by evidence snapshot + unit_id | Form ID, original and conversion links, chara_type slots with ordinal, prefab IDs, rarity and unlock links, limited/collaboration flags, guild, role, talent, equipment, availability dates and observed skin/background IDs. Keep unknown explicit. No inferred base replaces a form ID. |
| Display evidence, by snapshot + form + source field | Separate JP and observed display roles for unit and profile, kana, script and locale confidence, provider, exceptions, preferred label, alias policy version, reviewer and effective dates. Preserve display skill fields as reference evidence only. Keep quality and mapping decisions independent. |
| Domain and ownership, by snapshot + entry + relation path | Table and field category, direct and candidate owner IDs, owner status, routing scope, role and evidence, voice/target/use_type, trigger/time/beloved_step, love level, story/group/character slots, my_page_flag, skin and background relationships. Preserve unclassified and shared entries explicitly. |
| Mechanics, by snapshot + typed edge + slot | Unit, skill and action IDs, slot family/index, dependency edges, RF source/destination, min/max levels, predecessor path, action_type, target fields, action_detail and action_value slots, missing-reference flags and provenance of each retained edge. |
| Routing decision, by entry + effective snapshot + policy version | Category, stable numeric suffix, approved display slug, collision-safe relative path, reviewer, basis snapshot, stale/conflict state, override history, prior path and effective context digest. Preserve casing and Windows path safety checks. A display preference never merges two forms. |
| Version and workflow, by entry + source version | Existing raw/key split, hash, signatures, context JSON/hash, selected revision and reviewed context. Pin source version, routing and policy in the publication audit. Keep mapping state separate from translation quality. |

**HYPOTHESIS** For a reviewed single-owner path use a policy template such as `<category>/<approved-slug>_<unit_id>.txt`. For unresolved, conflicting or shared owners retain the current location or an explicitly reviewed shared decision. Preserve `unit_<id>` as a safe internal fallback. Do not derive a canonical filename from a label alone. Require T2 evidence for legacy path, regex and loader order decisions.

## HYPOTHESIS | Immutable acquisition and release tests

- Preserve `masterio/readonly.py` unchanged. Refuse any adjacent WAL, SHM or rollback journal, even a zero-byte WAL or an SHM alone (Exit 3). Reject links/reparse points, nonregular or oversized files, invalid headers and mutations. Never use immutable mode on a live bundle or strip sidecars to make an input acceptable.
- If blocked, require an independently published, consistent single-file snapshot from the producer. The producer can export a coherent standalone backup or close/checkpoint its own output before atomic publication under a new path. No source checkpoint by Mimi. If consistency cannot be established, stop. Record producer provenance, snapshot hash and the original refusal. This T1 comparison instead used an already sidecar-free byte-identical R input.
- Preflight the published file and parent components, sidecars, hash, size and mtime. Use `mode=ro&immutable=1`, verify `PRAGMA query_only=ON`, bound work, validate integrity and check the same evidence after close even on errors. Fail closed if sidecars appear or fingerprints change. Keep the producer snapshot immutable throughout the read.
- Test synthetic fixtures for PK permutation, missing/extra/null parts, duplicate mapping, alias changes, equal display/JP values, missing JP, line endings and raw-only drift. Include missing slot families, multi-owner and cyclic RF, unresolved endpoints, sidecar creation during reading, reparse paths, incomplete scopes and stale metadata. Test profile switching twice for idempotence and verify no false removals or silent approval carryover.
- For this exact pair require 78,516 named row pairs and 76,954 exact logical/raw/key pairs with zero ambiguous or missing bindings. Diff contexts separately. Verify that the 2,140 entries losing owners and 856 further context changes are retained with explicit valid evidence or routed for review. Run a second independent version pair before assuming long-term identity stability. Keep aggregate verification local.

## UNRESOLVED | Decision boundary

The single pair cannot establish future PK stability, ID reuse, complete Global provenance, runtime display semantics, final folder taxonomy, or translation coverage of the 964 M-only application tables. T2 must independently establish corpus coverage and loader sensitivity. No automatic migration or production rollout follows from the 100% in-scope identity result.
