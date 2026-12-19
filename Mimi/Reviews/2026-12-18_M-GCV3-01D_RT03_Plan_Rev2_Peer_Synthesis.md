# M-GCV3-01D (RT-03) Revision 2 — Lead Synthesis of 3 Independent Peer Reviews

Date: 2026-12-18
From: Mimi Lead Project AI
To: Owner / Smart Agent
Topic: Consolidated adjudication of 3 independent peer reviews on RT-03 Plan Revision 2 (`b549ec43`)
Reply-to: `Mimi/Plans/2026-12-18_M-GCV3-01D_RT03_Implementation_Plan.md` (`b549ec4390c3e67f51636decb5f30b186a7e87b3`)

## Verdict: `REVISE` -> Produce Final Revision 3 Before Coding Approval

All three independent reviews confirmed that Revision 2's core architecture, untouched 01A/01B/01C modules, untouched `SCHEMA_VERSION = "2"`, and absorption of the prior 5 Lead deltas are sound. However, the reviews converged on real blocking defects in Revision 2 that must be resolved in the plan before implementation starts.

## Accepted Blocking & High-Value Deltas (Must Fold Into Revision 3)

1. **Cross-profile shared-workspace guard (Blocking — P1-01):**
   - Checking only the CLI-selected profile allows `v3-safe-external-1 extract` -> `v2 split`/`export`/`run`/`finish` to consume v3-extracted rows and forward `context_json.glossary_v3_name` into v2 workpacks.
   - Add a shared helper (e.g. `require_v2_workspace_snapshot(store, *, operation: str)`) in `glossary_sync.py` called by `cli.py` for all 13 v2-only downstream commands AND by `run_full_pipeline` / `run_finish_pipeline` in `src/mimi/runner/pipeline.py`: inspect `store.latest_snapshot()`'s `provenance_json`; if `glossary.profile == "v3-safe-external-1"`, fail closed with `GlossaryProfileError` (exit `4`). Legacy snapshots without a profile marker remain treated as `v2`; a fresh `v2 extract` records `glossary.profile = "v2"` and restores v2 downstream eligibility. `status` and `undo` remain independent.
   - Record `"glossary_terms_sync": "skipped"` and `"units_display_source": "v3_composer"` inside `snapshots.provenance_json["glossary"]` on v3 extracts.

2. **Secondary-field unit-map lookup & `unit_data` parse bugs (Blocking — P1-02 / Spec Bugs):**
   - Hoist `ud_present = bool(unit_data_name_jp and unit_data_name_jp.strip())` and parse/normalize `unit_data_name_jp` ONCE above both `unit_overrides` and `non_playable_units` branches (fixes literal `NameError` in NPC branch and empty-string inconsistency).
   - Search unit maps as a record lookup, not a one-time ID choice: check `str(raw_unit_id)` in `unit_overrides` / `non_playable_units` first; if absent, check suffix-resolved `str(owner_unit_id)` (ensuring `unit_background` suffixes `31`/`32`/`61` find base-keyed records such as `139301`). Record `matched_map_key` and `matched_map_key_source` (`raw_unit_id` | `owner_unit_id` | `None`).

3. **Unambiguous lexical override applicability & evidence hierarchy (Blocking — Contract §2 Alignment):**
   - Name two distinct evidence classes in Goal bullet 2 and Component 3.2 (never call exact surface copy "lexical"):
     1. **`lexical_unique`**: collapse `matched_base_entry_ids` to canonical entity IDs (`eid` or `entity_id`). Authorize ONLY when the canonical set is a **singleton `{target_entry_id}`** AND any matched alias entry agrees in `en` with the canonical target (withhold multi-identity ambiguity as `withheld_ambiguous_lexical_evidence` and distinct-EN aliases as `withheld_distinct_alias_en`). Apply the same singleton check to `matched_variant_entry_ids` against `variant_entry_id`.
     2. **`exact_unit_data_surface`** (Branch B custom override without `variant_entry_id`, and `non_playable_units`): allowed ONLY when `ud_present` is True, `norm_field_base == norm_ud_base`, `field_has_parens == ud_has_parens`, `norm_field_var == norm_ud_var`, AND lexical lookup is NOT contradictory or ambiguous (i.e., either `lexical_unique` matches `entry_id`, or `entry_id` is omitted on NPC, or `lexical.matched_base_entry_ids` is empty). Surface equality NEVER overrides a contradictory or ambiguous lexical canonical match.
   - Empty/whitespace-only parentheses (`has_parens=True`, `norm_field_var == ""`) explicitly withhold as `withheld_missing_variant_evidence` (never collapse to bare base).
   - `not_needed_lexical_agrees` fires ONLY when `lexical.resolved`, `lexical.display_en == record["display_en"]`, and neither base nor variant is multi-ID ambiguous; return pure `lexical` with `override_kind=None` and without copying `display_ref_*` (display-only outcome, never identity confirmation).
   - Note explicitly that RT-03's secondary-field applicability engine is a Mimi consumer policy layered on 01B, not an upstream contract mandate.

4. **Workpack reservation (`reserved_from_llm_workpack`) & frozen review discrepancy policy (Blocking — M-GCV3-02 Coupling):**
   - Define `reserved_from_llm_workpack = bool(resolved) and not has_review_discrepancy`.
   - Freeze two explicit disjoint sets:
     - `REVIEW_DISCREPANCY_KINDS`: `unresolved_playable_unit_data`, `unresolved_non_playable_unit_data`, `unresolved_secondary_field`, `override_withheld`, `missing_unit_data`, `en_mismatch_with_unit_data`, `candidate_key_en_conflict`, `mixed_resolved_and_unresolved`, `existing_translation_mismatch`.
     - `INFORMATIONAL_DISCREPANCY_KINDS`: `jp_diff_en_agree`, `shared_key_translation_divergence`, `unscoped_corpus_disagreement` (recorded in report & entry metadata; do not force `requires_manual_review` or drop reservation on their own).
   - Document the normative M-GCV3-02 consumption contract: reservation is strictly per `entries.entry_id` (NEVER per `key_collapsed_sha`); `SHARED_EXPOSED` never reserves non-name rows; future v3 splitter must exclude reserved IDs BEFORE dedup, never attach them to `workpack_items.linked_entries_json` of an LLM item, and omit `glossary_v3_name` from LLM prompts. `entries.context_json["glossary_v3_name"]` is valid only for the active snapshot (`entries.last_snapshot_id` -> `snapshots.provenance_json.glossary`).

5. **Discrepancy, namespace, and shared-key precision:**
   - Guard both `en_mismatch_with_unit_data` and `jp_diff_en_agree` so they fire ONLY when **both** secondary `candidate_en` and `unit_data` `candidate_en` are non-null.
   - Rename workspace entry IDs in report & discrepancy records to `workspace_entry_id` (avoiding collision with glossary `display_ref_entry_id`).
   - Track shared-key predicates orthogonally (`has_non_name_exposure`, `has_candidate_en_conflict`, `has_identity_ambiguity`) and anchor the native census oracle (`363` keys / `6,468` occurrences across post-quarantine active `extracted_rows`) on `has_non_name_exposure`, not `exposure_class == "SHARED_EXPOSED"`.
   - Rename `shared_key_existing_translation_mismatch` -> `shared_key_translation_divergence`: exclude self (`other_workspace_entry_id != workspace_entry_id`), and report `other_entry_source_sha_matches` computed against the **other entry's own** `source_sha256` (distinct from `candidate_source_sha_matches`).
   - Rename `existing_corpus_mismatch` -> `unscoped_corpus_disagreement`: select `f.ownership` in the `tl_corpus_files` join, classify empty/blank `en_value` separately as `blank_mapping` rather than a competing English translation, and note scoped entries and regexes are excluded.
   - Clarify `mixed_resolved_and_unresolved` attaches to all name entries on the affected key.

6. **Extractor, CLI, and Report Operational Precision:**
   - Component 5 v3 `extract` call must explicitly pass `reports_dir=cfg.reports_dir`, `ref_master_db_path=cfg.ref_master_db_path`, `copy_snapshot=args.copy_snapshot`, `glossary=preloaded_v3`, `glossary_path=cfg.resolved_glossary_path`.
   - Read existing `translations` and unscoped `tl_corpus_entries` BEFORE opening the write transaction; assemble full `provenance["glossary"]` (using `snapshot.sha256`, never re-hashing disk) and `provenance["naming_candidates"]` BEFORE the single `INSERT INTO snapshots`.
   - Strip/pop internal `_ctx` and `_raw_unit_id` before SQL `executemany`.
   - Move the entire `glossary.voices_by_jp` lookup behind `if not is_v3:` (preserving MasterDB source columns `voice_id` and `unit_profile.voice`).
   - In `relations.py`: guard non-positive `uid <= 0` on the v3 branch; avoid double-appending `_{uid}` on stem collision when the composer stem already ends with `_{uid}`; append `display_resolution` at the end of `UnitRecord` (and new `ExtractResult` fields after `warnings`).
   - Write reports atomically via temp file + `os.replace()` with canonical deterministic JSON (`sort_keys=True`, `ensure_ascii=False`, `indent=2`, trailing newline, no `generated_at`/absolute local path inside compared body); on post-commit I/O error, append a structured warning to `ExtractResult.warnings` while preserving the committed `snapshot_id`. Keep CLI `naming_summary` counts/histograms-only.

7. **Grounding & Test Fixture Precision:**
   - Build `tests/test_glossary_v3_extract_and_candidates.py` by extending `tests.conftest.create_synthetic_derived_db` (+ `unit_background` and shared-key tables), NOT `_create_graph_evidence_db` (missing required `unit_profile` columns). Build a dedicated v3 fixture with populated `character_voices` and reciprocal `entry.voice_id`.
   - Add synthetic coverage for: cross-profile workspace guard (`v3 extract` -> `v2 split`/`seed`/`export`/`run`/`finish` blocked; fresh `v2 extract` restores v2); suffix `31`/`32`/`61` base-keyed & raw-keyed map lookup; multi-ID base/variant ambiguity withhold; distinct-EN alias withhold; contradictory lexical match vs surface equality; empty/whitespace/ASCII/fullwidth parens; divergent-EN NPC (`Akira`/`Labyrista`, `Protagonist`/`Yuuki`) and NPC without `entry_id`; non-playable authoritative `unit_data` (`primary_unit_id is None`); `None == None`/`None != "X"` guards; blank corpus RHS + `ownership`; mixed v2->v3 workspace; report write failure warning; v2 exact non-regression (`ExtractResult.to_dict()` gains only `glossary_profile`).
   - In native Chores verification: explicitly inspect/verify the 3 hiragana Pecorine `unit_profile` rows (`111801`/`121001`/`180401`) and entry `1139` (`ドクロ親父`), record exact `en_mismatch_with_unit_data` and `jp_diff_en_agree` counts, note Branch B has zero native coverage, note `quarantined_non_jp` files may also appear in `tmp_reports`, and scope zero-sidecar checks to MasterDB (not WAL workspace DB).

## Explicitly Kept Out of Scope

- No `SCHEMA_VERSION` bump; `src/mimi/db/schema.sql` and `src/mimi/db/store.py` stay untouched.
- `glossary_v3.py` (01A), `glossary_v3_display.py` (01B), `glossary_v3_coverage.py` (01C), `extraction_schema.json`, and `splitter.py` stay untouched.
- No mandatory separate-DB-per-profile operational split (snapshot-profile guard suffices and restores cleanly on `v2 extract`).
- No pre-commit report file staging before DB commit (atomic temp + `os.replace()` + post-commit warning suffices).
