# M-GCV3-01D (RT-03) Implementation Plan — Revision 2 Technical Review

Date: 2026-12-18
From: Technical review (code-backed)
To: Mimi Lead Project AI / Owner / Smart Agent
Topic: Critique of RT-03 Implementation Plan Revision 2 against `Leave-it-to-Mimi` `main@8fddf2dec9794a7882fab08e02d0ba953b0dfaeb` and upstream `PriconneRe-TL@03b6abce` `docs/glossary/CONTRACT.md` revision 1
Reply-to: `Mimi/Plans/2026-12-18_M-GCV3-01D_RT03_Implementation_Plan.md` (`b549ec4390c3e67f51636decb5f30b186a7e87b3`)
Prior delta: `Mimi/Reviews/2026-12-18_M-GCV3-01D_RT03_Plan_Review.md` (`f91c1e87fc7132805c654c7e3ddff667f4479176`)
Baseline inspected: source, schema, tests, and contract as of the pins above. The native MasterDB at `D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db` was **not** re-probed; census figures below are the plan's, checked only for internal consistency with the extractor.

## Verdict: `REVISE` (narrow; do not start coding yet)

Revision 2 correctly absorbs the previous lead delta (corpus `JOIN`, stop-after-coding handoff, `README.md`, `MIMI_REPORTS_DIR`, optional `base_en`/`variant_en`, pre-hash `isinstance` guard, `existing_status`, git boundaries). The module split and the v2/v3 fail-closed wall match the code that is actually on `main`.

What is not yet safe to implement as written:

1. Secondary-field override applicability does **not** match the plan's own rule that "positive lexical evidence is required," and it can treat an ambiguous or distinct-EN alias as authority to substitute `unit_overrides` / `non_playable_units`. That can change candidate English and, in the multi-id case, manufacture the first `candidate_key_en_conflict` against a census that claims zero.
2. `reserved_from_llm_workpack` is specified as a boolean the future splitter will use to drop "deterministic" rows, but today's splitter dedups by `key_collapsed_sha` **before** any such flag exists, and the importer writes one English string onto every linked id. Without an explicit per-entry consumption rule, the natural reading silently drops or auto-fills the 6,468 exposed non-name rows.
3. Shared-key classification is a single priority enum that hides exposure behind `UNRESOLVED`, and `requires_manual_review` is never defined. The native 363 / 6,468 check is therefore not implementable unambiguously.

None of these require schema changes, edits to 01A/01B/01C, or unlocking M-GCV3-02. They are plan-text and test-oracle fixes.

---

## What Revision 2 already got right

Verified against the baseline, not just the plan narrative.

| Claim | Code |
|---|---|
| `SCHEMA_VERSION = "2"`; RT-03 must not touch `schema.sql` / `store.py` | [src/mimi/db/store.py](src/mimi/db/store.py) line 15 |
| Corpus `rel_path` lives on `tl_corpus_files`, not `tl_corpus_entries` | [src/mimi/db/schema.sql](src/mimi/db/schema.sql) lines 101–126. The revised `JOIN` plus `scope_json IS NULL OR TRIM(scope_json) = ''` matches how the indexer stores "no scope": [src/mimi/xuat/indexer.py](src/mimi/xuat/indexer.py) line 201 sets `scope_json` to `None` when `active_scopes` is empty |
| Name-key hash and corpus hash are the same function | Extractor sets `key_collapsed_sha = compute_four_forms(decoded).trimmed_collapsed_sha` ([extractor.py](src/mimi/extract/extractor.py) line 237). Indexer stores `forms.trimmed_collapsed_sha` ([indexer.py](src/mimi/xuat/indexer.py) lines 203–216). [lookup_forms.py](src/mimi/xuat/lookup_forms.py) lines 86–99. Comparing those two columns is correct |
| v3 loader is uncached and fail-closed | `load_glossary_v3` docstring and body ([glossary_v3.py](src/mimi/extract/glossary_v3.py) lines 623–650). A missing file is `GlossaryV3Error`, exit 4 via [cli.py](src/mimi/cli.py) lines 636–645, not `FileNotFoundError` exit 3. The revised tests that expect `GLOSSARY_V3_ERROR` for missing / malformed / v2-schema under `v3-safe-external-1` match the loader |
| Command partition is 8 + 5 = 13, plus pipelines | Today `extract` sits inside `_GLOSSARY_SYNC_COMMANDS` ([cli.py](src/mimi/cli.py) lines 49–70). Moving only `extract` out, leaving the eight sync commands and five held commands, matches the plan. `run_full_pipeline` / `run_finish_pipeline` already call `require_v2_runtime_profile` before `load_and_sync_glossary` ([pipeline.py](src/mimi/runner/pipeline.py) lines 47–64). Leaving `pipeline.py` untouched is correct |
| Blocked-command tests do not freeze the RT-02 error prose | [tests/test_glossary_profile_and_readonly.py](tests/test_glossary_profile_and_readonly.py) lines 811–856 assert `rc == 4`, `error == "GLOSSARY_PROFILE_ERROR"`, and that the workspace path is not created. Rewording `require_v2_runtime_profile` will not break that test. `README.md` line 65 is exactly the RT-02 sentence the plan quotes |
| `voice_summary` is a single `GlossaryBundle.voices_by_jp` write | [extractor.py](src/mimi/extract/extractor.py) lines 247–254. `GlossarySnapshot` has no `voices_by_jp` ([glossary_v3.py](src/mimi/extract/glossary_v3.py) lines 76–84). The `if not is_v3` gate is necessary, not cosmetic. Do not also strip MasterDB `context_columns` such as `event_navi_comment.description`'s `voice_id`, and do not skip extracting `unit_profile.voice` (seiyuu string). Those are source columns, not glossary speaker projection |
| Authoritative unit display already ignores profile text | [glossary_v3_display.py](src/mimi/extract/glossary_v3_display.py) lines 7–11 and 334–378: `unit_overrides` then `non_playable_units`, and only then lexical. `resolve_lexical_display` never reads those maps (lines 321–330). Using `graph.units[id].display_resolution` for `unit_data.unit_name` only, and a separate function for the two secondary fields, is the right cut |
| Override targets cannot themselves be aliases | `_canonical_ref` rejects any target that has `entity_id` ([glossary_v3.py](src/mimi/extract/glossary_v3.py) lines 428–435). `unit_overrides.entry_id` is a canonical character id; `variant_entry_id` is a canonical variant. The alias problem below is on the **lookup** side, not the override record |
| v2 NPC labels append a resolved variant; v3 must not | [glossary_sync.py](src/mimi/extract/glossary_sync.py) lines 157–165 versus display composer lines 365–377. The plan's "NPC exact label, no suffix append" matches 01B and must not be "fixed" by calling `GlossaryBundle.resolve_unit_name` |
| Empty `display_en` cannot reach the composer | `_literal` rejects blank strings ([glossary_v3.py](src/mimi/extract/glossary_v3.py) lines 178–185). `resolution.display_en or ""` in the v3 graph branch is safe |
| Reports directory plumbing already exists | `MIMI_REPORTS_DIR` maps to `reports_dir` ([config.py](src/mimi/config.py) lines 128 and 168). Default is `reports` ([config/default_config.json](config/default_config.json) line 11). Current `extract` already passes `reports_dir=cfg.reports_dir` ([cli.py](src/mimi/cli.py) line 328) |
| Delta "unchanged" ignores context | [extractor.py](src/mimi/extract/extractor.py) lines 363–370 compare `source_sha256` only. A repeat extract can report `unchanged_entries == total_extracted` while rewriting `context_json`. The plan's separate byte-compare of the candidate payload is the right extra oracle; the entry counts alone do not prove it |

`01A` / `01B` / `01C` staying untouched is justified. Secondary applicability is a consumer policy on top of `resolve_lexical_display` and `resolve_unit`, not a composer bug.

---

## Findings

### B1. Secondary override applicability contradicts the stated evidence rule

**Where:** Plan Component 3.2, especially Branch B (`applied_surface_match`), the NPC `applied_npc_surface_match` arm, and `_matches_canonical_entry`. Goal bullet 2 says unit ownership never authorizes substitution and that positive **lexical** evidence is required.

**What the code will actually do if implemented as specified:**

1. **Surface copy is not lexical evidence, but it applies the override anyway.** Branch B sets `base_ok = base_matched or (norm_field_base == norm_ud_base)` and then, if the parenthetical shape matches `unit_data`, returns the override `display_en` even when `lexical.matched_base_entry_ids` does not contain the override's `entry_id`. The NPC arm does the same with `applied_npc_surface_match`. That may be a reasonable *second* kind of evidence (this secondary cell is a copy of this unit's `unit_data` string, so it should follow the authoritative label). It is not what the goal paragraph says. An implementer can "correct" either side and still claim to follow the plan. Pick one in the goal text: lexical-id evidence **or** exact normalized `unit_data` surface copy. Do not call the surface path lexical.

2. **`entity_id` following collapses distinct-EN aliases.** `_matches_canonical_entry` is true when `snapshot.entries_by_id[eid].get("entity_id") == target_entry_id`. Display indexing puts a separate active `character` alias in `characters_by_jp` under its **own** id and its **own** `en` ([glossary_v3.py](src/mimi/extract/glossary_v3.py) lines 541–574). Contract section 2: alias entries inherit canonical identity attributes, but "Equal display values imply no identity equivalence," and spelling is not referent. Contract section 2 also says a non-authoritative spelling-only hint is allowed only when the spelling agrees and does not imply identity. Branch A, once `base_matched` is true via `entity_id`, replaces the lexical `display_en` with `ov["display_en"]`. A profile/background cell whose surface is a distinct-EN alias (`en` "Peco", `entity_id` = Pecorine) becomes the unit override's English. That is identity substitution, not an independent lexical resolution. `aliases_jp` on the canonical entry itself are fine: they are indexed under the canonical id and the canonical EN, which is why the three `ぺコリーヌ` rows can stay `jp_diff_en_agree`. The bug is the **separate** alias entry with a different `en`.

3. **Multi-id bases are treated as a hit.** `characters_by_jp` stores every active id that shares a normalized key when the English spellings agree (conflict is rejected only when spellings differ; same function, lines 572–573). `DisplayResolution.has_multi_id_base` exists specifically for this ([glossary_v3_display.py](src/mimi/extract/glossary_v3_display.py) lines 76–79). `_matches_canonical_entry` returns true on any intersection. Two different people with the same normalized base and the same EN (explicitly not identity under contract section 2) let **one** unit's override win. If the other unit does not take the same override, the shared `key_collapsed_sha` gets two `candidate_en` values and the native oracle `0 candidate EN conflicts` fails. If both stay on the lexical EN, there is no conflict but the applicability label is still a false authority.

4. **Branch A never looks at `unit_data` surface; Branch B's variant test is string equality, not the variant index.** A catalogued override (`variant_entry_id` present) applies from lexical ids alone, even when the secondary JP is not the unit's `unit_data` string. A custom override (no `variant_entry_id`) withholds when `norm_field_var != norm_ud_var` even if `lexical.matched_variant_entry_ids` contains that variant through an alias spelling. Variant aliases are therefore applied in Branch A and withheld in Branch B. Same evidence, opposite results.

5. **NPC `not_needed_lexical_agrees` ignores identity.** The arm fires on `lexical.resolved and lexical.display_en == npc["display_en"]` with no `entry_id` check. Contract section 2 again: equal display is not identity. Keeping the lexical `DisplayResolution` happens to preserve the right **spelling**, but the applicability label says the NPC record was confirmed. The plan never says whether `override_kind` is `non_playable_unit` or `None` on this arm, or on Branch B's `not_needed_lexical_agrees`. Those two fields will drift.

6. **`None == None` footgun, even though the prose says "both resolved".** `jp_diff_en_agree` is defined as both sides resolved to the same `candidate_en`. An implementation that compares `candidate_en == other` without a resolved check treats two unresolved rows as agreement. `en_mismatch_with_unit_data` is the dual: if unit_data is unresolved (`None`) and the secondary field resolved, `None != "Maho"` is true and a mismatch is emitted for a row that has no authoritative EN. Require both `candidate_en is not None` for both diagnostics.

**Cleaner rule**, still outside 01B, still stdlib, still no schema change:

```text
evidence =
  exact_surface  if normalize(split(field_jp)) == normalize(split(unit_data_jp))
                  and field_has_parens == ud_has_parens
  lexical_unique if (not lexical.has_multi_id_base and not lexical.has_multi_id_variant)
                  and every matched id is the override/NPC target
                  or an active alias whose entity_id is that target
                  AND (alias.en == override.display_en or the alias id is the target itself)
  else none

exact_surface  -> applied_surface_match / applied_npc_surface_match
                 (copy 01B components; never invent base_en/variant_en)
lexical_unique + catalogued variant ids match -> applied_lexical_match
lexical_unique + display_en already equals the record -> not_needed_lexical_agrees
                 with override_kind = None (do not copy display_ref_*)
else           -> the existing withheld_* reason, return lexical unchanged
```

Do not let `norm_field_base == norm_ud_base` succeed when the variant shape differs. That part of Branch B is already right; keep it, and stop describing it as lexical.

Add one synthetic case the current list does not have: a distinct-EN `surface_role=alias` character whose `entity_id` is the override target, on `unit_profile.unit_name`. Expected: lexical English kept, `withheld_no_lexical_evidence` or a new `withheld_distinct_alias`, and **not** `applied_lexical_match`. Add a second case with two active character ids on the same normalized base and the same EN: expected withhold, not apply. Add the `None == None` case for `jp_diff_en_agree`.

### B2. `reserved_from_llm_workpack` will be read per key, but the pipeline dedups per key and then fans out

**Where:** Plan hard-boundary item 6 and the `glossary_v3_name` payload. Consumer that already exists and that M-GCV3-02 will not rewrite by accident:

- Splitter loads active rows `ORDER BY category, primary_unit_id, record_group_key, field_order, entry_id` ([splitter.py](src/mimi/workpack/splitter.py) lines 182–206).
- It dedups on `("literal", key_collapsed_sha)` and appends every later row to `_linked_entries` (lines 230–252).
- `unit_data` / `unit_profile` / `unit_background` name fields are category `Character` with `field_order` 10010 / 20010 / 30010 ([extraction_schema.json](config/extraction_schema.json)). `Character` sorts before `Emblems`, `Enemies`, `Events`, and `StoryTitles`. The representative for a shared name key is therefore the **unit name entry**, and the 5,946 `event_navi_comment.character_name` rows become links.
- The prompt renderer copies `context` through unchanged ([splitter.py](src/mimi/workpack/splitter.py) lines 109–119). `candidate_en` inside `context_json.glossary_v3_name` becomes model-visible text.
- Importer comment and loop: "Propagate validated translation across all deduplicated linked entry_ids" (workpack importer, the `linked_entries_json` walk). One submitted `en` is written onto every linked workspace id.

The plan's own rationale — unresolved rows must set `reserved_from_llm_workpack: false` "so future M-GCV3-02 workpack splitting does not silently drop them as deterministic" — only makes sense if the future splitter **drops** rows where the flag is true. It never says whether the drop is per workspace entry or per `key_collapsed_sha`.

| Future reading | Effect on the 6,468 exposed rows |
|---|---|
| Drop the whole key if any name entry is reserved | Event / emblem / enemy / story rows never enter a workpack. Silent data loss. This is the reading the flag name suggests |
| Drop reserved entries after dedup, representative was the name row | Same loss: the links were already hanging off the dropped representative |
| Remove reserved entries first, then dedup the rest, and never link a reserved id to an LLM item | Name cells stay out of the LLM pack; shared cells are still translated as one XUAT key; candidate EN is not written onto them. This is the only reading that matches both "no candidate propagation" and "do not silently drop unresolved names" |

That third reading is a **consumption contract**, not an RT-03 code change to `splitter.py` (which must remain v2-held). Put it in the plan next to the flag, in normative language:

- Reservation is per `entries.entry_id`, never per `key_collapsed_sha`.
- `SHARED_EXPOSED` does not reserve the non-name rows and does not reserve the key.
- A reserved id must not appear in `workpack_items.linked_entries_json` of an LLM item. Otherwise import writes the human/LLM string onto the reserved name, or a name-field answer onto the shared rows.
- Prompt rendering must omit `glossary_v3_name` (and must not copy `candidate_en` into `en` or `prior_en`). The report file is the review surface.
- `reserved_from_llm_workpack: true` means "do not ask an LLM to invent this cell." It does not mean "this English is approved" and it does not mean "seed `translations`."

Also set the flag more tightly than `bool(resolved)`:

```text
reserved_from_llm_workpack =
    resolved
    and not has_review_discrepancy
```

A resolved name that already disagrees with an `APPROVED` translation, a withheld override, or a same-key EN conflict is not safe to drop from human review. See B3 for which kinds count as review.

**Coupling to keep explicit so M-GCV3-02 does not "simplify" it:** `split_workpacks` still type-hints `GlossaryBundle` and calls `glossary.resolve_voice` ([splitter.py](src/mimi/workpack/splitter.py) lines 368–379). A `GlossarySnapshot` passed into that function will throw. RT-03 correctly does not unlock `split`. The plan should say the new context key is inert until a v3 splitter exists, and that the v3 splitter must not reuse `resolve_voice` or `match_relevant_terms`.

### B3. Exposure class, review bit, and the 363 / 6,468 oracle disagree

**Where:** Plan Component 3.3 step 4 and the native verification census.

Priority as written:

```text
len(candidate_ens) > 1 -> CONFLICT
len(candidate_ens) == 0 -> UNRESOLVED
len(other_entries) > 0  -> SHARED_EXPOSED
len(name_entries) > 1   -> NAME_FIELDS_ONLY_SHARED
else                    -> UNIQUE
```

An unresolved `unit_data` / `unit_background` string that also occurs on `event_navi_comment.character_name` is classified `UNRESOLVED` only. `is_shared_outside_name_fields` can still be true, but nothing in the verification section says which one the "363 shared keys" count uses. Counting `exposure_class == "SHARED_EXPOSED"` undercounts. Counting keys with `other_occurrence_count > 0` matches the census wording ("363 keys are shared with 6,468 non-name active field occurrences") and is stable even when every name entry on that key is unresolved.

`requires_manual_review: not bool(resolved) or has_review_discrepancy` references `has_review_discrepancy`, which is never defined. If shared exposure is **not** a review kind, a resolved `SHARED_EXPOSED` name is `reserved_from_llm_workpack: true` and `requires_manual_review: false`. That is the "safe to drop" signal from B2, applied to the representative of thousands of other rows.

**Define the bits orthogonally** instead of hoping the enum carries them:

| Field | Rule |
|---|---|
| `has_candidate_en_conflict` | `len(unique non-null name candidate_ens) > 1` |
| `has_non_name_exposure` | `len(other_entries) > 0` |
| `name_field_count` | `len(name_entries)` |
| `mixed_resolved_and_unresolved` | both states present among name entries |
| `exposure_class` | keep the enum for the markdown table, but document the priority, and **do not** use it as the census predicate |

Native oracle, write this literally into the verification section:

- resolved name rows = 1113 (447 + 362 + 304)
- unresolved name rows = 70 (18 non-playable `unit_data` + 52 `unit_background`)
- keys with `has_non_name_exposure` = 363
- sum of `other_occurrence_count` over those keys = 6468
- keys with `has_candidate_en_conflict` = 0

Review-forcing discrepancy kinds: `unresolved_playable_unit_data`, `unresolved_non_playable_unit_data`, `unresolved_secondary_field`, `override_withheld`, `missing_unit_data`, `en_mismatch_with_unit_data`, `existing_translation_mismatch`, `shared_key_existing_translation_mismatch`, `existing_corpus_mismatch`, `candidate_key_en_conflict`, `mixed_resolved_and_unresolved`.

Not review-forcing: `jp_diff_en_agree`. Record it, do not set `requires_manual_review`, do not withhold a reservation by itself.

`SHARED_EXPOSED` / `has_non_name_exposure` should be visible on the name entry and in the report. It should not, by itself, flip `reserved_from_llm_workpack` off, **provided** B2's per-entry consumption rule is in the plan. If that rule is rejected, then shared exposure **must** force `requires_manual_review` and must force `reserved_from_llm_workpack` false, or the drop-the-key reading will delete event lines.

### M1. v3 `extract` call site drops `reports_dir` on the page that verification depends on

Component 5 says the v3 branch calls `extract_derived_db(..., glossary=preloaded_v3, glossary_path=cfg.resolved_glossary_path)`. It does not mention `reports_dir`, `ref_master_db_path`, or `copy_snapshot`. Component 4 only writes reports when `reports_dir is not None`. The chores procedure sets `MIMI_REPORTS_DIR` and expects `<tmp_reports_dir>\v3_naming_candidates.json`.

`MIMI_REPORTS_DIR` does nothing unless the call still passes `reports_dir=cfg.reports_dir`. The v2 call already does. State the full v3 call explicitly, including `ref_master_db_path=cfg.ref_master_db_path` and `copy_snapshot=args.copy_snapshot`, so a rewrite of the `extract` branch cannot "clean up" the extra arguments.

Related ordering footgun in Component 4: the snapshot row is inserted **before** rows are built today, with `json.dumps(provenance)` at insert time ([extractor.py](src/mimi/extract/extractor.py) lines 303–317). Merging `provenance["glossary"]` and `provenance["naming_candidates"]` into a dict after that insert does nothing unless the code `UPDATE`s the row or builds the dict before the single `INSERT`. Specify "one insert, provenance complete, then entries." Do not add a second snapshot.

### M2. Non-playable `unit_data` names have `primary_unit_id is None`

[relations.py](src/mimi/extract/relations.py) `resolve_entry_owners` for `unit_data` / `unit_profile` / `unit_background` calls `resolve_unit_id(..., playable_only=True)` (lines 109–112). Non-playable ids are not in `playable_unit_ids`. The link list is empty, `owner_scope` becomes `SHARED`, and [extractor.py](src/mimi/extract/extractor.py) line 206 sets `primary_unit_id = None`. The graph still contains the unit: `graph.units` is every `unit_data` row (lines 261–297), and `is_playable` is evidence-based, not `uid < 200000` (lines 209–215, 271–276).

The census's 69 resolved non-playable `unit_data` names exist only if candidate analysis keys off the **raw** `unit_id` column (`playable_only=False` for secondary owner lookup), not `primary_unit_id`. The plan says this once. It is load-bearing and easy to "simplify."

Consequences the tests do not currently pin:

- A non-playable `unit_data.unit_name` row must still get `context_json.glossary_v3_name` and an authoritative `display_resolution`, with **no** `entry_unit_links` row and `primary_unit_id` NULL.
- A `unit_background` row whose `unit_id` ends in 31/32/61 must suffix-resolve through `resolve_unit_id` (default `allow_suffix_02=False` is correct; suffix 02 is room-comment only, lines 73–76). Lookup order "raw id, else suffix owner" is right **only** when the raw id is absent from `unit_overrides` / `non_playable_units`. If the raw skin id is itself a key, it wins and the base unit's override is ignored. Say that explicitly so nobody "fixes" it to always use the playable owner.
- `ctx["unit_name_en"]` is still gated on `primary_unit_id in graph.units` (extractor lines 247–251). Non-playable name rows will have `glossary_v3_name` and will **not** have `unit_name_en`. That split is fine; document it so a test does not require both.

The synthetic suite in Component 6 never constructs a non-playable unit (no profile, no dialogue, no skill-with-comment) and then asserts a candidate. Add that row. The 18 unresolved non-playable names are the same shape with a failing lexical lookup and no NPC record; applicability must be `not_applicable`, not `authoritative_non_playable_unit`.

### M3. The hard boundary understates what v3 `extract` writes

Locked items 3–4 forbid `glossary_terms`, `translations`, `translation_history`, shared-key **candidate** copies, and `voice_summary`. They do not mention the writes the current extractor already performs and that the v3 branch will keep performing:

- `units.unit_name_en` and `units.file_stem` are upserted for **every** `graph.units` row ([extractor.py](src/mimi/extract/extractor.py) lines 319–347), including non-playable units. v3 values come from `GlossaryV3DisplayComposer`, so a re-extract over a v2 workspace replaces v2 guessed forms (`"{base_en} ({unit_id})"` from [glossary_sync.py](src/mimi/extract/glossary_sync.py) line 191) with `""` / `Unit_<id>`, and replaces v2 NPC `"{label} ({variant})"` with the exact NPC label. That is intended profile divergence. It is still an English-name write.
- For playable `SINGLE_UNIT` rows, `ctx["unit_name_en"]` copies that same authoritative English onto **non-name** fields (skills, profile `self_text`, comments). This is not a `translations` insert. It is still an English string riding along in `context_json`, which the splitter will show to a model once `split` is unlocked.
- `glossary_terms` from a previous v2 sync stay in place while `snapshots.provenance_json` says v3 and `units` says v3. `status` will show both. Downstream M-GCV3-02 must not treat `glossary_terms` as the glossary that produced the snapshot.

Add one allowed-write line to the hard boundary, and one provenance marker so the split-brain is detectable:

```text
provenance["glossary"]["glossary_terms_sync"] = "skipped"
provenance["glossary"]["units_display_source"] = "v3_composer"
```

Do not delete or rewrite `glossary_terms` to "fix" the split-brain. That would violate 01C.

Stem trap, same function: v3 `file_stem` from `build_unit_file_stem` already ends in `_{unit_id}` and is already sanitized ([glossary_v3_display.py](src/mimi/extract/glossary_v3_display.py) lines 165–214). The v2 loop then runs `sanitize_filename` again and, on casefold collision, appends `_{uid}` a second time ([relations.py](src/mimi/extract/relations.py) lines 279–284). A collision produces `Name(Variant)_139301_139301`, which breaks the `Name_ID` / `Name(Variant)_ID` / `Unit_ID` rule the plan says it preserves. v2 stems also embed the id, so the guard almost never fires today; do not "help" it by stripping the id before the check. On the v3 branch, pass the composer stem through, and only apply the collision suffix when the stem does not already end with `_{uid}`.

### M4. Report identifiers mix three namespaces

Contract section 2: unit ids and glossary ids are different namespaces. Workspace `entries.entry_id` is a third: `sha256(f"{table}|{record_key}|{field}")` ([text_utils.py](src/mimi/extract/text_utils.py) lines 44–46), not a glossary id.

The proposed records use `entry_id` both as that workspace hash (`existing_translation_mismatch`) and, via `display_ref_entry_id`, as a glossary id (`glossary_v3_name`). A later join of the report to `glossary.json` `entries[].id` will silently miss or, worse, hit a numeric coincidence if someone coerces the hash.

Rename workspace ids to `workspace_entry_id` in the report, the discrepancy records, and `naming_summary`. Keep `display_ref_entry_id` / `display_ref_variant_entry_id` as glossary ids. Keep `unit_id` as the six-digit unit id the loader already enforces (`[1-9][0-9]{5}`, [glossary_v3.py](src/mimi/extract/glossary_v3.py) lines 506–507 and 226–227).

`source_sha_matches` is listed and never defined. Define it as `translations.source_sha256 == entries.source_sha256` for that workspace id. Do not compare it to the glossary digest.

### m1. Determinism is narrower than the chores check

The repeat-run check excludes per-run `snapshot_id` and nothing else. Pin the encoding or the second run will fail on something that is not a logic bug:

- Report JSON: `json.dumps(..., ensure_ascii=False, sort_keys=True, separators=(",", ":"), indent=2)` plus one trailing newline. No `generated_at`, no `time.time`, no absolute `glossary_path` inside the compared body (path may stay in `snapshots.provenance_json`, which is **not** the compared body).
- `glossary_sha256` is `GlossarySnapshot.sha256` (hash of the raw file bytes at load, [glossary_v3.py](src/mimi/extract/glossary_v3.py) line 650), not a second `sha256_file` later. Re-reading the path is a TOCTOU hole and can disagree with the snapshot that actually resolved the names.
- CLI `naming_summary` should be counts and class histograms only. Full JP samples belong in the UTF-8 report file. [cli.py](src/mimi/cli.py) lines 84–91 already re-encodes with `ensure_ascii=True` when stdout cannot take the payload; that keeps cp1252 from crashing, but only if `to_dict()` is what gets printed. Do not also print the report body.
- Context payload key order must be the literal in the plan, built in one place, with `discrepancies` sorted. `json.dumps(ctx, ensure_ascii=False)` does not sort keys ([extractor.py](src/mimi/extract/extractor.py) line 285).

`unchanged_entries` will stay high across repeats even if context churns (finding table above). The chores step must hash the candidate/discrepancy/exposure object, and should also hash `entries.context_json` for rows where `json_extract(context_json, '$.glossary_v3_name')` is not null, after stripping nothing — that object has no `snapshot_id`.

### m2. Corpus scan is slightly wider than the existing "known translation" query, and it runs under the write lock

Pattern preflight uses `cf.ownership = 'UNMANAGED' AND ce.scope_json IS NULL` ([splitter.py](src/mimi/workpack/splitter.py) lines 216–219). The plan's scan has no ownership filter and treats `TRIM(scope_json) = ''` as unscoped. Indexer never writes `''`, so the TRIM is harmless today. Including `MANAGED` and `LEGACY_RENAMED` lines means a previous Mimi export of the same string shows up as `existing_corpus_mismatch` even when the workspace `translations` row was already reported. That is acceptable if it is diagnostic and is **not** a seed source. Say so. Do not filter to `UNMANAGED` unless the census of mismatches is part of the native oracle (it currently is not).

Read the corpus and `translations` **before** `BEGIN` of the extract write transaction (or on a second connection). Doing the full corpus scan inside `store.transaction()` holds the write lock for the whole table. Correctness on a single-threaded CLI is fine; the plan should still not teach the next workpack to nest large reads inside the entry upsert.

Scoped corpus rows (`scope_json` a JSON list) are invisible to this check. A name that is translated only under `@set` will not raise `existing_corpus_mismatch`. That matches "unscoped" as specified; mention it so nobody treats the check as full XUAT coverage.

### m3. "Before any status/category/pattern/retirement filtering" will be implemented on the wrong set

The extractor already drops rows in `is_extractable_text` / `is_translatable_field_value` before `extracted_rows` exists ([extractor.py](src/mimi/extract/extractor.py) lines 209–234, rules in [text_utils.py](src/mimi/extract/text_utils.py) lines 64–98). The 1,113 / 6,468 figures are counts of **kept** rows. Pattern-rule coverage and translation-status filters happen later, in `split_workpacks`, which RT-03 does not run.

Replace the sentence with: group the post-quarantine `extracted_rows` that this extract is about to upsert; do not consult `translations.status`, `pattern_rules`, or category CLI filters; do not put quarantined ASCII rows back in. Otherwise someone will move the analysis above the non-JP filter and the native census will move.

### m4. v2 JSON shape and dataclass append order

`ExtractResult.to_dict` currently returns a fixed set of keys ([extractor.py](src/mimi/extract/extractor.py) lines 49–63). Adding `glossary_profile` on the v2 path is an observable CLI change. It is acceptable. Do not add `naming_summary: null` on v2; the plan's "only when v3" rule is the right one. Keep v2 `extract` stdout identical except the one new `glossary_profile` field, and mention that single additive key in the README sentence so it is not treated as drift.

`UnitRecord` is a slots dataclass constructed by keyword in `build_relation_graph` but tests and callers may use positional order. Append `display_resolution: DisplayResolution | None = None` **after** `is_playable`. Same for `ExtractResult`: new fields with defaults after `warnings`.

`build_relation_graph` should keep the v2 body (`split_unit_variant_jp` + `resolve_unit_name`) byte-identical. Do not switch v2 to `split_display_name_jp`. The v3 pattern allows an empty variant group (`[^)\uff09]*`, [glossary_v3_display.py](src/mimi/extract/glossary_v3_display.py) line 48); the v2 pattern requires one or more (`[^)\uff09]+`, [text_utils.py](src/mimi/extract/text_utils.py) line 40). Empty parentheses are unresolved under 01B on purpose. Using the v3 splitter only on the v3 branch is correct; storing those split parts on `UnitRecord.base_name_jp` / `variant_jp` for v3 is a real divergence from v2 and should be listed next to the stem rule so a test can freeze one empty-paren unit.

---

## Suggested plan delta (edit the artifact, do not code yet)

1. Rewrite goal bullet 2 to name two evidence classes, `lexical_unique` and `exact_unit_data_surface`, and to state that distinct-EN aliases and multi-id bases are withheld.
2. Add the B2 consumption contract under hard-boundary item 6. Change `reserved_from_llm_workpack` to `resolved and not has_review_discrepancy`. List the review kinds.
3. Make shared-key census predicates `has_non_name_exposure` and the sum of `other_occurrence_count`, not `exposure_class == "SHARED_EXPOSED"`.
4. Component 5: full `extract_derived_db` argument list. Component 4: one snapshot insert after provenance is complete; `glossary_sha256` from `snapshot.sha256`; `glossary_terms_sync = "skipped"`.
5. Rename report `entry_id` to `workspace_entry_id`. Define `source_sha_matches`.
6. Canonical report encoding, no `generated_at`, counts-only CLI `naming_summary`.
7. Tests: non-playable authoritative name with `primary_unit_id is None`; distinct-EN alias withhold; multi-id base withhold; `jp_diff` not emitted when both sides are unresolved; v3 `extract` with `MIMI_REPORTS_DIR` does not create `./reports`; v2 `extract` stdout gains only `glossary_profile`.
8. Do not modify `glossary_v3.py`, `glossary_v3_display.py`, `glossary_v3_coverage.py`, `schema.sql`, `store.py`, `pipeline.py`, or `splitter.py` in this workpack.

## What not to change

- Do not auto-insert `translations` when a candidate disagrees with an existing `APPROVED` row. Reporting `existing_translation_mismatch` without flipping status is the right non-mutation. The review bit exists so a human sees it.
- Do not clear `glossary_terms` on v3 extract.
- Do not extend RT-03 to placeholder masking, speaker identity, or `character_voices`. Contract sections 2–3 and 6 keep those independent of display spelling. Gating `voice_summary` is the whole of the voice work in this pack.
- Do not try to make v3 file stems match v2 `resolve_unit_name` for unknown variants or NPC-plus-variant. 01B already forbids the v2 guesses. Tests should freeze 01B stems, not v2 stems.
- Do not include quarantined rows in the shared-key denominator.

## Bottom line

The extraction-graph cut, the pre-`WorkspaceStore` profile gate, the untouched schema, and the "report, don't write translations" rule are sound and match this repository. Revision 2 should not be executed until the applicability predicate, the reservation consumption rule, and the shared-key census predicate are written tightly enough that two careful implementers cannot produce different English candidates or different 363 / 6,468 counts from the same text.
