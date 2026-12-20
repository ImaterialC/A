# Peer Review — M-SKILL-01 Skill-Effect Extraction

- **Date:** 2026-12-20
- **Review mode:** Read-only review of pinned plans, repositories, tests and four reference files
- **Verdict:** **READY TO BEGIN SLICE 0 ONLY, WITH GATES; NOT YET READY FOR END-TO-END IMPLEMENTATION**
- **Changes made during review:** None to project repositories or code

## Executive assessment

The M-SKILL-01 direction is sound. The implementation plan identifies the five-slot / three-value derived database as an upstream blocker, treats the complete runtime lookup text (not an isolated `skill_action` row) as the XUAT key, reserves numeric annotations for deterministic MasterDB lookups, and preserves legacy translations for manual staged retirement. I verified that the four pinned post-revamp character files each contain three anchored `r:` rules (12 total).

The Lead Review's four-slice dependency order is sensible, but its **READY** verdict is too broad. Slice 0 is a bounded adapter expansion, subject to an unresolved Kyouka/M-09 sequencing decision. Slice 1 needs a precise ordered-occurrence model and a verified CDB-to-UI lookup contract before coding. Slice 2 should extend the current worker pipeline with a skill job discriminator, not create a parallel job framework. Slice 3 should initially stop at dedicated files and combined staging; Merge/Split/Undo should be deferred until a pilot proves that dedicated files are insufficient.

The most important Mimi blind spot is concrete: the existing relation graph stores action ownership / associations as sets, not the ordered list of action occurrences required to compile a popup. The second is that plugin IL establishes normalization behavior, but the exact mapping from CDB rows to the actual UI lookup string and Harmony re-entry behavior remain unverified.

This review is based on static inspection of pinned source and test files. I did not execute test suites, rebuild the CDB, or run the live game. Runtime and native-fixture acceptance below remains required.

## Findings (ranked)

### F-01 — P1: Existing Mimi relations do not preserve ordered action occurrences

**Evidence:** `src/mimi/extract/relations.py` defines `action_owners` and `action_skills` as `dict[int, set[int]]`. `_ingest_skill_actions()` walks `action_N` / `depend_action_N` columns and adds IDs to these sets. `extractor.py` emits `skill_ids` from a sorted set. This is suitable for owner lookup, not popup ordering; repeated links and slot provenance are lost.

**Failure mode:** The same `action_id` can occur in multiple slots, and two distinct actions can both use `{0}`. A set cannot distinguish the two occurrences. Sorting by action ID is not a valid substitute for source order. Automatically merging `depend_action_N` with visible `action_N` entries is also unsafe without runtime evidence.

**Required change:** Keep the relation graph for ownership, but build a separate ordered occurrence stream directly from each `skill_data` row. Preserve unit/owner, skill ID, slot kind, numeric slot ordinal, action ID, stable occurrence ID, RF parent/level-range provenance and source DB identity. Read explicit logical columns in numeric order (`action_2` before `action_10`). Keep `depend_action_N` as dependency edges, not display clauses, until proven visible. Preserve duplicate action IDs as separate occurrences.

**Tests:** duplicate action ID in two slots; numeric ordering; reordered physical columns; dependency exclusion; RF min/max level provenance.

### F-02 — P1: “Whole popup” must equal the exact runtime XUAT lookup input

**Evidence:** `PLUGINS_AND_SKILL_HOOKS.md` records that `PriconneTLFixup` concatenates later detail fragments without delimiters; the popup rebuild removes U+3000 but does not strip CR/LF; `PriconneSkillTLFixup` retries lookup after removing LF (`\n`) while preserving CR. The ledger explicitly leaves CDB-to-UI mapping unresolved: `skill_data.description`, `skill_action.description`, `level_up_disp`, tuple ordering, conditional rows and the skill-effect header boundary are not proven to map one-to-one to the actual label. Harmony re-entry has not been confirmed with a live trace.

**Failure mode:** Concatenating all non-empty `skill_action.description` values can include text never submitted by the UI, omit retained tuples, or create wrong boundaries. A synthetic string may match while the real lookup does not. CRLF handling can also be wrong if only LF is considered.

**Required change:** Define explicit raw, assembled and lookup-key forms, with the transformations in runtime order. Keep CR behavior explicit. Continue to treat `level_up_disp` separately until verified. For every reference, trace source skill → ordered actions → UI fragments → assembled label → exact XUAT lookup. References are golden expected rules, not proof of CDB-to-UI completeness.

**Tests:** all 12 reference keys; LF, CRLF and U+3000; one captured/live trace confirming the initial / LF-stripped requests and Harmony re-entry behavior. Any unproven popup should be HELD, not synthesized.

### F-03 — P1: Capture identity must be occurrence-scoped end to end

The plan's key `(action_occurrence, local_token_index)` is correct. Current `build_skill_action_regex()` is explicitly a single-row builder: it maps `{0}` to one group within one template. In a popup, identical placeholder labels in two separate action occurrences must create distinct captures; only repetitions of the same source variable within one occurrence should backreference.

**Required change:** Assign opaque immutable token IDs before dispatch, for example `(occurrence_id, placeholder_index)`. Preserve token-to-source-clause binding through AI translation and Mimi rendering. A group-wide token multiset check is insufficient: attack and defense values can still be swapped while the multiset remains intact.

**Tests:** Akari (Angel) `1137002` with unequal values for its two `{0}` occurrences; repeated token within one occurrence; duplicate action ID in multiple slots; static digits adjacent to captures; 10+ groups; missing, extra and swapped tokens; `${1}` adjacent to literal digits.

### F-04 — P1: Mapping 46 columns is not the same as proving their numeric semantics

Kyouka already anchors `action_type`, `class_id`, detail/value fields 1–3 and target fields such as `target_area`, `target_range`, `target_type`, `target_number` and `target_count`. New `action_value_4..7` mappings provide data, not a universal meaning.

**Failure mode:** `action_value_N` is positional; its meaning can vary by action type/subtype and `class_id` / detail. It may encode duration, distance, field radius, count or something else. `skill_area_width`, `target_range` and field radius are not interchangeable. AlmondEye's radius-300 example is a warning against simplistic fallbacks.

**Required change:** Keep a deliberately small reviewed mapping table. Each enabled row must define action type and required subtype/class/detail conditions, field, unit, conversion, label, applicability and evidence. Distinguish skill-level cast time from action-level duration / area. Unknown combinations must omit the annotation with a reason; never coerce unknown, NULL and verified zero into one state.

**Tests:** positive and negative cases for each enabled mapping, sparse/zero/null values, at least one action type where the same value slot has a different meaning, and proof of seconds / range conversions against current native data and references.

### F-05 — P1: .NET validation must exercise actual match and replacement

**Evidence:** `codec.py::verify_dotnet_regex()` compiles a pattern through PowerShell; it does not perform a match/replacement. The current builder also uses Python `re` compilation and a Python synthetic fullmatch. Neither proves .NET behavior for a serialized XUAT rule.

**Failure mode:** A regex may compile yet capture the wrong values or render the wrong `$`, `${N}`, arrow, newline or literal digits. Python and .NET semantics are not interchangeable in every escaping / character / replacement case. Testing before codec serialization also misses XUAT-line escaping errors.

**Required change:** Add a bounded offline harness using the .NET runtime / regex behavior compatible with the shipped XUAT version. Serialize the exact rule, read it back through the Mimi codec, then exercise the same match and replacement path XUAT uses. Compare the entire output string against expected fixtures. Python tests remain preflight only. Missing .NET runtime means **UNVERIFIED / HOLD**, never PASS.

**Minimum matrix:** 12 references; two distinct value sets; Akari 1137001/2/3; near misses; LF/CR/U+3000; ASCII/fullwidth/grouped numbers and malformed commas; literal `$`; `${1}` adjacent to digits; group 1/9/10+; arrow and conditional double breaks.

### F-06 — P1: Kyouka's adapter contract hash already changes when anchors change

**Evidence:** `cdb_master_adapter.py` computes `adapter_contract_sha256` from `ADAPTER_SCHEMA_VERSION` and the full `MASTER_ADAPTER_ANCHOR_SPECS`, including `value_column_anchors`. `_can_reuse_existing()` checks it. Existing tests include `test_adapter_contract_fingerprint_invalidates_cache_on_spec_change_and_legacy_missing`, plus updater drift / rollback checks.

**Correction:** The Lead Review's “bump adapter fingerprint” wording implies a manual bump. Adding the 46 anchor mappings changes the computed contract hash automatically. Do not bump `ADAPTER_SCHEMA_VERSION` solely because anchor specs changed; bump it only if the adapter output/interpretation changes in a way not represented by the specs.

**Required tests:** same source + same specs reuses; old five-slot/three-value contract no longer reuses after expansion; unresolved required mapping leaves the prior healthy DB and provenance intact.

### F-07 — P1: Unique-match is fail-closed, but three anchor rows are not a future-proof identity

**Evidence:** Kyouka's value-column resolver requires all configured anchor keys to match and rejects zero or multiple winners. That is a good fail-closed design. The proposed anchors are currently based on one native CDB snapshot (10071810) plus its twin physical copies.

**Failure mode:** Snapshot drift can cause a safe miss, which is acceptable. But anchor rows that are sparse / all zero / unchanged across candidates may cease to discriminate columns in a later snapshot. Three rows do not guarantee long-term identity. The 13 indistinguishable all-zero unit slots must remain unmapped.

**Required change:** Choose discriminating anchors for each new logical column, spanning nonzero values and meaningful sparse zero / NULL rows where they distinguish. Verify both physical copies and independent non-anchor rows. Add a later-snapshot negative fixture in which a formerly all-zero slot becomes populated; it must trigger review-required failure, never an inferred mapping.

**Tests:** all 46 logical→physical mappings on both twins, full anchor-hit sets, distinct physical columns, independent rows, drift / ambiguity failure and preservation of the previous DB on failure.

### F-08 — P1: Slice 0 conflicts with Kyouka's active M-09 decomposition priority

**Evidence:** Kyouka `ROADMAP.md` lists M-09 as first active work and explicitly includes splitting declarative anchor specs out of `src/cdb_anchor_map.py`. The Lead Review recommends landing Slice 0 before M-09 to avoid churn, but the roadmap makes the refactor an active priority.

**Failure mode:** Slice 0 may land in the monolith and immediately be moved by M-09, or an active M-09 branch may already be editing the same code. This is a coordination decision, not a trivial housekeeping detail.

**Required change:** Before coding, ask the Kyouka owner to select one path: (a) land the small additive adapter change first, then immediately carry it through M-09; or (b) if the split has started, complete the anchor-spec extraction first and add the 46 mappings in the new spec module. Do not run parallel edits against the same file. Pin the actual parent commit and M-09 branch/PR in the Slice 0 task.

**Reference mismatch:** The Implementation Plan links Kyouka source at `9a9b0fa4...`, while the reviewed / execution baseline is `266ad448...`. Update those links or label them as a later reference snapshot.

### F-09 — P2: Shared-pattern detection must be global, even for filtered exports

The plan correctly says a per-unit filename cannot disambiguate an XUAT rule. Make it explicit that `--unit` filtering may limit output, but not the collision census. A one-unit preview must still inspect all relevant playable-unit popups (or a snapshot-bound global index) to find another owner with the same normalized input but different capture bindings / meaning.

Emit identical shared rules once, with all owners recorded. Omit a conflicting annotation only when the complete normalized input, meaning and capture bindings agree and *only* that annotation differs. Hold semantic / binding conflicts. The simulator catches identical regex registrations and order effects, but does not prove overlap for different regex patterns; use a bounded test matrix of actual positives and nearby negatives rather than building a generic regex-intersection engine.

### F-10 — P2: Exporter needs skill-scope ownership, not just `0_MasterDB/`

Mimi's `compute_managed_orphans()` scans managed paths under `0_MasterDB/`; the staging implementation clears/recreates its staging root; and `--apply` deliberately rejects filtered category / unit exports. Separate ordinary and skill staging passes can erase each other's output or interpret the other scope's files as orphans.

**Required change:** Build one combined ordinary+skill plan from the same snapshot before writing, or use isolated staging roots and a final composition step. Add an explicit managed-file owner/scope (`ordinary`, `skill_effects`, `shared_skill_effects`) and restrict orphan reconciliation to the scope being refreshed. Preserve the full-apply rule and all unmanaged/manual files.

**Tests:** staging order independence; skill-only preview cannot prune ordinary files; ordinary refresh cannot prune skill files; shared rules remain while an owner still needs them; Windows case-fold collisions and root containment fail closed.

### F-11 — P2: Merge/Split/Undo should not block the first release

Current archive / undo machinery is centered on export-run manifests, managed-file hashes, backups and LIFO restore; it is not already a generic two-destination merge transaction. A second WAL/journal system for a feature whose dedicated files have not yet been piloted is avoidable scope.

**Recommendation:** First ship dedicated skill files, combined staging, explicit ownership and an audit report; leave legacy files untouched. Defer Merge/Split/Undo to a follow-up after the pilot demonstrates a real need. If approved later, reuse or generalize existing transaction/WAL primitives; require byte-for-byte restoration, both-path hash checks, crash recovery and refusal on manual drift.

## AI grouping and deterministic Mimi rendering

The boundary is right: AI may translate and group clauses; Mimi owns source provenance, token identity, numbers, annotations, regex syntax, escaping, arrows, breaks and XUAT serialization. Keep the protocol narrower than a new worker subsystem:

- Reuse the existing immutable assignment/workpack/response plumbing with a `job_type` discriminator and a skill-specific schema. Do not weaken or change the ordinary response contract.
- Bind each job to the DB snapshot, glossary digest/profile, popup/skill ID, ordered clause IDs and opaque occurrence-scoped token IDs.
- Have the worker return data only: groups, source clause IDs per group, English text with protected token IDs intact, and a constrained condition-boundary marker. No regex, numeric annotations, arrows, line breaks or file paths from AI.
- Validate every clause exactly once; reject stale/unknown/duplicate/missing IDs, altered or swapped tokens, inserted numbers, unsupported condition boundaries and worker-supplied XUAT syntax.
- Check tokens per source clause, not just per group. Two tokens can remain present while being assigned to the wrong effect.
- Mimi renders deterministically: `►` per effect group, normal line breaks, exactly two line breaks at approved conditional boundaries, and numeric annotations exclusively from the reviewed metadata table.

Structural checks cannot prove semantic translation. Manually review the 12 references and Akari pilot. Build the deterministic assembler/compiler first; add AI dispatch only after the representation and renderer are proven. Keep raw game text/workpacks out of public PR artifacts unless approved under the owner's data policy.

## Revised slice order and exit criteria

### Slice 0 — Kyouka adapter expansion (only immediate coding candidate)

Add the 46 logical mappings, preserve the 13 all-zero unmapped slots, and rely on automatic adapter-contract invalidation. Resolve M-09 sequencing first.

**Exit:** all 46 map uniquely in both physical copies; independent non-anchor rows match; sparse/nonzero anchors discriminate; no physical-column reuse; newly populated formerly unmapped slots fail closed; identical specs reuse cache; old 5/3 contract rebuilds; any required mapping failure preserves the prior DB; output has 20 action slots / 7 value fields with existing table/row parity and honest provenance.

### Slice 1 — Mimi deterministic source model, compiler and .NET verifier

No AI dispatch yet. Implement ordered occurrences, exact popup assembly/normalization, reviewed type metadata and the whole-popup compiler. Confirm the runtime input mapping before declaring references complete.

**Exit:** 12 reference popups traced end-to-end from native rows to exact lookup key; Akari 1137001/2/3 tests; occurrence-level token binding; all enabled metadata mappings have positive/negative tests; serialized XUAT lines pass .NET match/replace against two value sets and near misses; global collision census works even for filtered output; no rules deployed.

### Slice 2 — Skill worker contract

Extend current ops with a skill-specific job type and constrained group response; keep ordinary jobs and schema/profile defaults unchanged.

**Exit:** prepare→worker→collect/reject tests; source/glossary/token/clause binding; stale, missing, duplicate, swapped-token and injected-number rejection; accepted output is only input to Mimi's renderer; one semantic-reviewed smoke job.

### Slice 3 — Dedicated export and manual audit

Ship managed dedicated files, explicit scope ownership, combined staging and coverage/audit reconciliation. Preserve all existing files and never auto-retire legacy rules.

**Exit:** exported/shared/held/missing reconciliation; shared rule emitted once with all owners; staging order does not matter; no ordinary/skill orphan cross-pruning; no legacy mutation; simulator plus .NET checks cover staged examples. Merge/Split/Undo remains a separately approved follow-up.

## Cross-cutting guardrails

1. Record source CDB SHA / TruthVersion, derived DB SHA / contract hash, skill/owner/slot provenance, ordered occurrence IDs, relevant action values, compiler version, glossary digest and live sample ID. Keep raw source and worker packets private.
2. More action links do not prove a unit is playable or an action is displayed. Preserve existing playability gating.
3. Distinguish dynamic placeholders, fixed numbers in Japanese, metadata annotations and UI number formatting. A fixed number remains literal; dynamic values are captured; metadata must be sourced.
4. The simulator's exact duplicate-regex reporting is not a general overlap analysis. Prefer an explicit sample/collision matrix over an over-engineered regex language solver.
5. Missing value, NULL, verified zero and unsupported type are distinct states. Report them separately.

## Final recommendation

**Conditionally approve Slice 0.** It is a bounded upstream data-contract change supported by Kyouka's fail-closed unique matcher and automatic contract fingerprint. First settle the M-09 anchor-spec split sequence and correct the “manual fingerprint bump” wording.

**Do not mark the full M-SKILL-01 implementation READY yet.** Make F-01, F-02, F-04 and F-05 explicit Slice 1 gates. Action occurrence order, exact popup reconstruction, metadata semantics and actual .NET replacement are the core correctness risks. Add the AI job only after the deterministic core passes; ship dedicated output before considering merge utilities.

## Sources inspected

### Planning artifacts

- [Implementation Plan — ImaterialC/A@12663f655ef831b54d267d123358bc1ea669ed3a](https://github.com/ImaterialC/A/blob/12663f655ef831b54d267d123358bc1ea669ed3a/Mimi/Plans/2026-12-20_M-SKILL-01_Implementation_Plan.md)
- [Lead Plan Review — ImaterialC/A@e73f38e388bc0a23bb284e64dd2c40e526fd31db](https://github.com/ImaterialC/A/blob/e73f38e388bc0a23bb284e64dd2c40e526fd31db/Mimi/Reviews/2026-12-20_M-SKILL-01_Plan_Review.md)
- [Owner Wishlist — ImaterialC/A@4b118881dbd12c757237ee367a66d183694e1c76](https://github.com/ImaterialC/A/blob/4b118881dbd12c757237ee367a66d183694e1c76/Mimi/Plans/2026-12-20_M-OPS-01_Worker_Ecosystem_And_SkillEffect_Wishlist.md)

### Mimi baseline — `4af4b5257686c7dbc168a7cbd7e2c23489efbfab`

- [Repository tree](https://github.com/ImaterialC/Leave-it-to-Mimi/tree/4af4b5257686c7dbc168a7cbd7e2c23489efbfab) · [relations.py](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/4af4b5257686c7dbc168a7cbd7e2c23489efbfab/src/mimi/extract/relations.py) · [extractor.py](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/4af4b5257686c7dbc168a7cbd7e2c23489efbfab/src/mimi/extract/extractor.py)
- [patterns.py](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/4af4b5257686c7dbc168a7cbd7e2c23489efbfab/src/mimi/xuat/patterns.py) · [codec.py](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/4af4b5257686c7dbc168a7cbd7e2c23489efbfab/src/mimi/xuat/codec.py)
- [protocol.py](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/4af4b5257686c7dbc168a7cbd7e2c23489efbfab/src/mimi/ops/protocol.py) · [manifest.py](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/4af4b5257686c7dbc168a7cbd7e2c23489efbfab/src/mimi/ops/manifest.py)
- [exporter.py](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/4af4b5257686c7dbc168a7cbd7e2c23489efbfab/src/mimi/xuat/exporter.py) · [simulator.py](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/4af4b5257686c7dbc168a7cbd7e2c23489efbfab/src/mimi/xuat/simulator.py)
- [Plugin/runtime ledger](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/4af4b5257686c7dbc168a7cbd7e2c23489efbfab/docs/ledger/PLUGINS_AND_SKILL_HOOKS.md) · [extraction schema](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/4af4b5257686c7dbc168a7cbd7e2c23489efbfab/config/extraction_schema.json)

### Kyouka baseline — `266ad448a62965ab39aa3a31ab85f1730578c20d` (`v1.0.122`)

- [Repository tree](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/tree/266ad448a62965ab39aa3a31ab85f1730578c20d) · [cdb_anchor_map.py](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/266ad448a62965ab39aa3a31ab85f1730578c20d/src/cdb_anchor_map.py)
- [cdb_master_adapter.py](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/266ad448a62965ab39aa3a31ab85f1730578c20d/src/cdb_master_adapter.py) · [anchor tests](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/266ad448a62965ab39aa3a31ab85f1730578c20d/tests/test_cdb_anchor_map.py)
- [adapter tests](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/266ad448a62965ab39aa3a31ab85f1730578c20d/tests/test_cdb_master_adapter.py) · [ROADMAP / M-09](https://github.com/ImaterialC/Kyouka-Asset-Explorer-Beta/blob/266ad448a62965ab39aa3a31ab85f1730578c20d/ROADMAP.md)

### Post-revamp references — `PriconneRe-TL@4f1d8d28af8d4ba8d7d55f84dccb7e1e22cdf8f5`

- [KururuX.txt](https://github.com/ImaterialC/PriconneRe-TL/blob/4f1d8d28af8d4ba8d7d55f84dccb7e1e22cdf8f5/src/BepInEx/Translation/en/Text/Character/KururuX.txt) · [DaringTact.txt](https://github.com/ImaterialC/PriconneRe-TL/blob/4f1d8d28af8d4ba8d7d55f84dccb7e1e22cdf8f5/src/BepInEx/Translation/en/Text/Character/DaringTact.txt)
- [AlmondEye.txt](https://github.com/ImaterialC/PriconneRe-TL/blob/4f1d8d28af8d4ba8d7d55f84dccb7e1e22cdf8f5/src/BepInEx/Translation/en/Text/Character/AlmondEye.txt) · [GoldenShip.txt](https://github.com/ImaterialC/PriconneRe-TL/blob/4f1d8d28af8d4ba8d7d55f84dccb7e1e22cdf8f5/src/BepInEx/Translation/en/Text/Character/GoldenShip.txt)