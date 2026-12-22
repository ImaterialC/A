# Batch 2 and Batch 3 Apply Verification

**Status: VERIFIED**  
**Date:** 2026-12-22  
**Target:** `ImaterialC/PriconneRe-TL`  
**Branch:** `feat/glossary-v3-batch2-3-voices-ballot-i`  
**Base:** `a1fc9c1e7372427a71294793290b7e3b21e4c04d`

## Inputs and preconditions

- Pulled `ImaterialC/A` `main` with `git pull --ff-only origin main`; resulting HEAD was `bace941e7e7d00d12a3011deec6631597a8de287`.
- Confirmed both `PriconneRe-TL/Plans/2026-12-22_Batch2_Spec.json` and `2026-12-22_Batch3_Spec.json` exist and contain `"spec_version": 2`.
- Ran `git fetch origin master` in PriconneRe-TL. `origin/master` resolved to the exact requested base.
- Created an external temporary worktree at `C:\Users\Cornelia\.codex\worktrees\feat-glossary-v3-batch2-3-voices-ballot-i\PriconneRe-TL`. Applied both batches only there. Removed the worktree and temporary scripts after pushing.
- The initial source main worktree status was clean and one commit behind. Later, after the batch work, it showed four deleted KururuX storydata assets and untracked `src/BepInEx/Translation/en/Font/Manual/`. These were not touched; their appearance was not investigated.

## Batch 2 results

- `self_ref_style`: **125 applied, 0 skipped**.
- Wave 2 voice profiles: **15 added**; all canonical entries received matching `voice_id` values.
- `meta.updated_at` set to `2026-12-22`.
- Commit 1: `560844e5cb69cff19dd795c73c367aef57d1f36e` — `feat(glossary): backfill verified self_ref_style and add Wave 2 character voices (Batch 2)`.

## Batch 3 results

- Ballot I characters: **14 added**, IDs **1177–1190**. In spec order: Octo 1177, Kokoro alias 1178, Kiruya alias 1179, Goushin 1180, Grenouille 1181, Volgano 1182, Duran 1183, Mia 1184, Masaki 1185, Daigo 1186, Rajiraji 1187, Miroku 1188, Minerva 1189, Freyja 1190.
- Character skipped: Grandpa Popo, surface already present at ID **2077**.
- Ballot I terms: **17 added**, IDs **4044–4060**. Princess Knight was skipped because its surface already exists at ID **4005**; the remaining terms received sequential IDs.
- Existing entries: **41 updated** (including Shera ID 1163 and Fangmurai ID 1172 gender/pronoun/gender_status updates).
- Conflict resolution: initial Batch 3 glossary validation passed; **0 conflicts and 0 demotions**.
- Commit 2: `a269a8ddfb29d6c6e9a8626d9a096e89c85abb9f` — `feat(glossary): add Ballot I NPCs/lore terms, verify Shera/Fangmurai gender, and clarify notes (Batch 3)`.

## Verification commands and outputs

All commands below ran inside the temporary worktree unless noted.

### Required glossary validation after Batch 2

```text
python tools/glossary/validate_glossary.py --require-schema --require-supported-data-checks --db D:\A\Glossary\master_cdb_derived.db
Validation PASSED: 403 entries, 57 voices, 10 honorific slots, DB checked (master_cdb_derived.db).
```

### Batch 3 conflict check

```text
python tools/glossary/validate_glossary.py --require-schema --require-supported-data-checks --db D:\A\Glossary\master_cdb_derived.db
Validation PASSED: 434 entries, 57 voices, 10 honorific slots, DB checked (master_cdb_derived.db).
```

### Final glossary validation

```text
python tools/glossary/validate_glossary.py --require-schema --require-supported-data-checks --db D:\A\Glossary\master_cdb_derived.db
Validation PASSED: 434 entries, 57 voices, 10 honorific slots, DB checked (master_cdb_derived.db).
```

### Published ID history validation

```text
python tools/glossary/validate_glossary_history.py --base <external copy of a1fc9c1e7372427a71294793290b7e3b21e4c04d:docs/glossary/glossary.json> --candidate docs/glossary/glossary.json
REVIEW: ID 1025 identity-sensitive fields changed (voice_id); review continuity; spelling changes may be legitimate.
REVIEW: ID 1040 identity-sensitive fields changed (voice_id); review continuity; spelling changes may be legitimate.
REVIEW: ID 1043 identity-sensitive fields changed (voice_id); review continuity; spelling changes may be legitimate.
REVIEW: ID 1058 identity-sensitive fields changed (voice_id); review continuity; spelling changes may be legitimate.
REVIEW: ID 1068 identity-sensitive fields changed (voice_id); review continuity; spelling changes may be legitimate.
REVIEW: ID 1078 identity-sensitive fields changed (voice_id); review continuity; spelling changes may be legitimate.
REVIEW: ID 1079 identity-sensitive fields changed (voice_id); review continuity; spelling changes may be legitimate.
REVIEW: ID 1084 identity-sensitive fields changed (voice_id); review continuity; spelling changes may be legitimate.
REVIEW: ID 1091 identity-sensitive fields changed (voice_id); review continuity; spelling changes may be legitimate.
REVIEW: ID 1098 identity-sensitive fields changed (voice_id); review continuity; spelling changes may be legitimate.
REVIEW: ID 1100 identity-sensitive fields changed (voice_id); review continuity; spelling changes may be legitimate.
REVIEW: ID 1104 identity-sensitive fields changed (voice_id); review continuity; spelling changes may be legitimate.
REVIEW: ID 1106 identity-sensitive fields changed (voice_id); review continuity; spelling changes may be legitimate.
REVIEW: ID 1113 identity-sensitive fields changed (voice_id); review continuity; spelling changes may be legitimate.
REVIEW: ID 1123 identity-sensitive fields changed (voice_id); review continuity; spelling changes may be legitimate.
REVIEW: ID 1163 identity-sensitive fields changed (gender, pronoun); review continuity; spelling changes may be legitimate.
REVIEW: ID 1172 identity-sensitive fields changed (gender, pronoun); review continuity; spelling changes may be legitimate.
Published ID continuity check passed (17 review finding(s)); not proof of identity equivalence or pre-baseline history.
```

### Glossary unit tests

```text
python -m unittest discover -s tools/glossary -p "test_*.py" -v
Ran 72 tests in 3.297s
OK (skipped=1)
```

The single skip was `test_non_reference_expectations_are_not_executed`: 19 non-reference expectations are specification-only and require independent consumer/validator adapters before conformance can be claimed. All executed tests passed.

### GitHub scripts unit tests

```text
python -m unittest discover -s .github/scripts -p "test_*.py" -v
Ran 22 tests in 3.209s
OK
```

The verbose tests emitted expected negative-fixture diagnostics while testing rejection paths; the unittest command exited 0.

### Scope check

```text
git diff --stat a1fc9c1e7372427a71294793290b7e3b21e4c04d..HEAD
docs/glossary/glossary.json | 1164 ++++++++++++++++++++++++++++++++++++-------
1 file changed, 992 insertions(+), 172 deletions(-)

git diff --name-only a1fc9c1e7372427a71294793290b7e3b21e4c04d..HEAD
docs/glossary/glossary.json
```

## Push result

Pushed `origin/feat/glossary-v3-batch2-3-voices-ballot-i` successfully. The branch contains exactly two commits:

1. `560844e5cb69cff19dd795c73c367aef57d1f36e` — Batch 2
2. `a269a8ddfb29d6c6e9a8626d9a096e89c85abb9f` — Batch 3 (branch HEAD)

No PR was opened. The temporary worktree and temporary files were removed. The local source `master` was not checked out, reset, stashed, pulled, or edited by this operation.

### Verbose unittest output details

The `tools/glossary` run printed these per-test results (the skipped expectation is the one described above):

```text
test_manifest (test_conformance.ConformanceTests.test_manifest) ... ok
test_non_reference_expectations_are_not_executed (test_conformance.ConformanceTests.test_non_reference_expectations_are_not_executed) ... skipped
 test_reference_vectors (test_conformance.ConformanceTests.test_reference_vectors) ... ok
test_synthetic_fixtures_are_schema_valid (test_conformance.ConformanceTests.test_synthetic_fixtures_are_schema_valid) ... ok
test_avoid_severity_gates_and_ledger_and_stutter_audit (test_glossary_placeholder.GlossaryPlaceholderTests.test_avoid_severity_gates_and_ledger_and_stutter_audit) ... ok
test_case_insensitive_first_person_protected_spans_and_lowercase_leaks (test_glossary_placeholder.GlossaryPlaceholderTests.test_case_insensitive_first_person_protected_spans_and_lowercase_leaks) ... ok
test_clean_1_to_1_restore_skips_avoid_while_drops_are_audited (test_glossary_placeholder.GlossaryPlaceholderTests.test_clean_1_to_1_restore_skips_avoid_while_drops_are_audited) ... ok
test_context_aware_integrity_gate (test_glossary_placeholder.GlossaryPlaceholderTests.test_context_aware_integrity_gate) ... ok
test_elongated_honorifics_and_pr91_compound_precedence (test_glossary_placeholder.GlossaryPlaceholderTests.test_elongated_honorifics_and_pr91_compound_precedence) ... ok
test_honorific_slot_and_lexeme_excludes (test_glossary_placeholder.GlossaryPlaceholderTests.test_honorific_slot_and_lexeme_excludes) ... ok
test_invalid_context_raises_value_error (test_glossary_placeholder.GlossaryPlaceholderTests.test_invalid_context_raises_value_error) ... ok
test_loanword_excludes_and_katakana_boundaries (test_glossary_placeholder.GlossaryPlaceholderTests.test_loanword_excludes_and_katakana_boundaries) ... ok
test_male_locks_and_context_gated_yuki_kanji (test_glossary_placeholder.GlossaryPlaceholderTests.test_male_locks_and_context_gated_yuki_kanji) ... ok
test_newline_normalized_avoid_and_forbidden_rhs_and_standalone_cr (test_glossary_placeholder.GlossaryPlaceholderTests.test_newline_normalized_avoid_and_forbidden_rhs_and_standalone_cr) ... ok
test_ngui_tags_protection_and_base_text_masking (test_glossary_placeholder.GlossaryPlaceholderTests.test_ngui_tags_protection_and_base_text_masking) ... ok
test_order_independent_alias_tokens (test_glossary_placeholder.GlossaryPlaceholderTests.test_order_independent_alias_tokens) ... ok
test_post_overlap_stutter_skips_suppress_losing_subspans (test_glossary_placeholder.GlossaryPlaceholderTests.test_post_overlap_stutter_skips_suppress_losing_subspans) ... ok
test_prompt_only_character_unmasked_tracking_respects_context_and_avoid (test_glossary_placeholder.GlossaryPlaceholderTests.test_prompt_only_character_unmasked_tracking_respects_context_and_avoid) ... ok
test_raw_jp_sentinel_is_hard_error (test_glossary_placeholder.GlossaryPlaceholderTests.test_raw_jp_sentinel_is_hard_error) ... ok
test_real_newline_portability_in_substitute_and_restore (test_glossary_placeholder.GlossaryPlaceholderTests.test_real_newline_portability_in_substitute_and_restore) ... ok
test_restore_uses_frozen_ledger_snapshot (test_glossary_placeholder.GlossaryPlaceholderTests.test_restore_uses_frozen_ledger_snapshot) ... ok
test_shadow_newline_excludes_and_separate_line_katakana_names (test_glossary_placeholder.GlossaryPlaceholderTests.test_shadow_newline_excludes_and_separate_line_katakana_names) ... ok
test_stutter_guards_katakana_and_kishi_only (test_glossary_placeholder.GlossaryPlaceholderTests.test_stutter_guards_katakana_and_kishi_only) ... ok
test_all_db_unit_profile_names_compose_cleanly (test_unit_name_composer.UnitNameComposerTests.test_all_db_unit_profile_names_compose_cleanly) ... ok
test_character_duo_trio_ampersand_normalization (test_unit_name_composer.UnitNameComposerTests.test_character_duo_trio_ampersand_normalization) ... ok
test_collab_unit_overrides (test_unit_name_composer.UnitNameComposerTests.test_collab_unit_overrides) ... ok
test_non_playable_units_resolution_and_override_precedence (test_unit_name_composer.UnitNameComposerTests.test_non_playable_units_resolution_and_override_precedence) ... ok
test_standard_and_variant_composition (test_unit_name_composer.UnitNameComposerTests.test_standard_and_variant_composition) ... ok
test_variant_ampersand_normalization (test_unit_name_composer.UnitNameComposerTests.test_variant_ampersand_normalization) ... ok
test_active_replacement_is_rejected (test_validate_glossary.ValidateGlossaryTests.test_active_replacement_is_rejected) ... ok
test_all_snapshot_gates_accept_live_glossary (test_validate_glossary.ValidateGlossaryTests.test_all_snapshot_gates_accept_live_glossary) ... ok
test_blocks_deprecating_referenced_canonical_entry (test_validate_glossary.ValidateGlossaryTests.test_blocks_deprecating_referenced_canonical_entry) ... ok
test_candidate_conflict_gated_fixture_preserves_legacy (test_validate_glossary.ValidateGlossaryTests.test_candidate_conflict_gated_fixture_preserves_legacy) ... ok
test_candidate_conflict_implicit_all_and_same_entry_alias (test_validate_glossary.ValidateGlossaryTests.test_candidate_conflict_implicit_all_and_same_entry_alias) ... ok
test_candidate_conflict_modes_contexts_and_precedence (test_validate_glossary.ValidateGlossaryTests.test_candidate_conflict_modes_contexts_and_precedence) ... ok
test_candidate_conflicts_live_glossary (test_validate_glossary.ValidateGlossaryTests.test_candidate_conflicts_live_glossary) ... ok
test_identity_fields_optional_on_inanimate_and_prompt_only_nickname (test_validate_glossary.ValidateGlossaryTests.test_identity_fields_optional_on_inanimate_and_prompt_only_nickname) ... ok
test_live_glossary_passes_validation (test_validate_glossary.ValidateGlossaryTests.test_live_glossary_passes_validation) ... ok
test_live_non_playable_units_restored_and_yuuki_reconciled (test_validate_glossary.ValidateGlossaryTests.test_live_non_playable_units_restored_and_yuuki_reconciled) ... ok
test_mode_scoped_only_valid_on_variant (test_validate_glossary.ValidateGlossaryTests.test_mode_scoped_only_valid_on_variant) ... ok
test_normalized_display_conflict_is_opt_in (test_validate_glossary.ValidateGlossaryTests.test_normalized_display_conflict_is_opt_in) ... ok
test_optional_non_playable_units_validation (test_validate_glossary.ValidateGlossaryTests.test_optional_non_playable_units_validation) ... ok
test_pr91_and_v3_locks_present (test_validate_glossary.ValidateGlossaryTests.test_pr91_and_v3_locks_present) ... ok
test_rejects_alias_with_identity_field (test_validate_glossary.ValidateGlossaryTests.test_rejects_alias_with_identity_field) ... ok
test_rejects_duplicate_active_auto_jp_context (test_validate_glossary.ValidateGlossaryTests.test_rejects_duplicate_active_auto_jp_context) ... ok
test_rejects_forbidden_repo_glob_key (test_validate_glossary.ValidateGlossaryTests.test_rejects_forbidden_repo_glob_key) ... ok
test_rejects_unverified_gender_in_auto_mode (test_validate_glossary.ValidateGlossaryTests.test_rejects_unverified_gender_in_auto_mode) ... ok
test_replacement_chain_and_tombstone_validation (test_validate_glossary.ValidateGlossaryTests.test_replacement_chain_and_tombstone_validation) ... ok
test_replacement_cycle_policy_vector (test_validate_glossary.ValidateGlossaryTests.test_replacement_cycle_policy_vector) ... ok
test_require_schema_fail_closed_and_warning (test_validate_glossary.ValidateGlossaryTests.test_require_schema_fail_closed_and_warning) ... ok
test_supported_checks_require_structural_schema (test_validate_glossary.ValidateGlossaryTests.test_supported_checks_require_structural_schema) ... ok
test_supported_data_cli_accepts_live_and_rejects_duplicate_keys (test_validate_glossary.ValidateGlossaryTests.test_supported_data_cli_accepts_live_and_rejects_duplicate_keys) ... ok
test_supported_rule_declarations_reject_changed_meta (test_validate_glossary.ValidateGlossaryTests.test_supported_rule_declarations_reject_changed_meta) ... ok
test_supported_rule_gate_precedes_candidate_regex_compilation (test_validate_glossary.ValidateGlossaryTests.test_supported_rule_gate_precedes_candidate_regex_compilation) ... ok
test_supported_rule_tags_are_an_unordered_exact_set (test_validate_glossary.ValidateGlossaryTests.test_supported_rule_tags_are_an_unordered_exact_set) ... ok
test_supported_rules_legacy_default_is_unchanged (test_validate_glossary.ValidateGlossaryTests.test_supported_rules_legacy_default_is_unchanged) ... ok
test_supported_rules_live_glossary (test_validate_glossary.ValidateGlossaryTests.test_supported_rules_live_glossary) ... ok
test_supported_rules_reject_unsupported_rule_sets (test_validate_glossary.ValidateGlossaryTests.test_supported_rules_reject_unsupported_rule_sets) ... ok
test_synthetic_sqlite_db_validation_positive_and_negative (test_validate_glossary.ValidateGlossaryTests.test_synthetic_sqlite_db_validation_positive_and_negative) ... ok
test_typed_references_are_not_python_numeric_aliases (test_validate_glossary.ValidateGlossaryTests.test_typed_references_are_not_python_numeric_aliases) ... ok
test_unit_overrides_consistency_checks (test_validate_glossary.ValidateGlossaryTests.test_unit_overrides_consistency_checks) ... ok
test_voice_reciprocity_and_unit_exclusion_bounds (test_validate_glossary.ValidateGlossaryTests.test_voice_reciprocity_and_unit_exclusion_bounds) ... ok
test_cli_duplicate_keys_and_missing_file_fail (test_validate_glossary_history.HistoryTests.test_cli_duplicate_keys_and_missing_file_fail) ... ok
test_cli_hard_failure_and_review_only_exit_codes (test_validate_glossary_history.HistoryTests.test_cli_hard_failure_and_review_only_exit_codes) ... ok
test_deprecation_and_spelling_correction_are_reviewable (test_validate_glossary_history.HistoryTests.test_deprecation_and_spelling_correction_are_reviewable) ... ok
test_identity_reparent_and_successor_changes_are_reported (test_validate_glossary_history.HistoryTests.test_identity_reparent_and_successor_changes_are_reported) ... ok
test_invalid_base_or_candidate_fails_closed (test_validate_glossary_history.HistoryTests.test_invalid_base_or_candidate_fails_closed) ... ok
test_live_snapshot_is_reflexively_valid (test_validate_glossary_history.HistoryTests.test_live_snapshot_is_reflexively_valid) ... ok
test_missing_or_invalid_snapshot_shape (test_validate_glossary_history.HistoryTests.test_missing_or_invalid_snapshot_shape) ... ok
test_removal_of_active_or_deprecated_id_is_rejected (test_validate_glossary_history.HistoryTests.test_removal_of_active_or_deprecated_id_is_rejected) ... ok
test_tombstone_is_monotonic_including_implicit_active (test_validate_glossary_history.HistoryTests.test_tombstone_is_monotonic_including_implicit_active) ... ok
test_unchanged_and_new_ids (test_validate_glossary_history.HistoryTests.test_unchanged_and_new_ids) ... ok
----------------------------------------------------------------------
Ran 72 tests in 3.297s
OK (skipped=1)
```

The `.github/scripts` run printed these per-test results:

```text
test_blob_read_failure_is_explicit (test_validate_xunity.XUnityValidatorTests.test_blob_read_failure_is_explicit) ... ok
test_comparison_uses_merge_base_when_master_moves_after_branch_fork (test_validate_xunity.XUnityValidatorTests.test_comparison_uses_merge_base_when_master_moves_after_branch_fork) ... ok
test_duplicate_key_rhs_relocation_is_new (test_validate_xunity.XUnityValidatorTests.test_duplicate_key_rhs_relocation_is_new) ... ok
test_escaped_rhs_equals_is_accepted (test_validate_xunity.XUnityValidatorTests.test_escaped_rhs_equals_is_accepted) ... ok
test_failed_candidate_blob_read_returns_infrastructure_error (test_validate_xunity.XUnityValidatorTests.test_failed_candidate_blob_read_returns_infrastructure_error) ... ok
test_fullwidth_equals_is_not_an_ascii_delimiter (test_validate_xunity.XUnityValidatorTests.test_fullwidth_equals_is_not_an_ascii_delimiter) ... ok
test_git_diff_scopes_validation_to_changed_translation_txt_files (test_validate_xunity.XUnityValidatorTests.test_git_diff_scopes_validation_to_changed_translation_txt_files) ... ok
test_headings_blank_lines_and_escaped_newlines_are_accepted (test_validate_xunity.XUnityValidatorTests.test_headings_blank_lines_and_escaped_newlines_are_accepted) ... ok
test_historical_rhs_equals_survives_translation_text_edit (test_validate_xunity.XUnityValidatorTests.test_historical_rhs_equals_survives_translation_text_edit) ... ok
test_invalid_utf8_does_not_hide_a_new_rhs_delimiter_on_the_same_line (test_validate_xunity.XUnityValidatorTests.test_invalid_utf8_does_not_hide_a_new_rhs_delimiter_on_the_same_line) ... ok
test_invalid_utf8_is_detected (test_validate_xunity.XUnityValidatorTests.test_invalid_utf8_is_detected) ... ok
test_invalid_utf8_relocation_between_duplicate_keys_is_new (test_validate_xunity.XUnityValidatorTests.test_invalid_utf8_relocation_between_duplicate_keys_is_new) ... ok
test_invalid_utf8_relocation_between_records_is_new (test_validate_xunity.XUnityValidatorTests.test_invalid_utf8_relocation_between_records_is_new) ... ok
test_leak_regex_parity_with_glossary_and_placeholder_engine (test_validate_xunity.XUnityValidatorTests.test_leak_regex_parity_with_glossary_and_placeholder_engine) ... ok
test_leaked_glossary_placeholder_tokens_are_detected (test_validate_xunity.XUnityValidatorTests.test_leaked_glossary_placeholder_tokens_are_detected) ... ok
test_new_translation_file_finding_fails_and_rename_tracks_baseline_path (test_validate_xunity.XUnityValidatorTests.test_new_translation_file_finding_fails_and_rename_tracks_baseline_path) ... ok
test_new_unescaped_rhs_equals_is_detected (test_validate_xunity.XUnityValidatorTests.test_new_unescaped_rhs_equals_is_detected) ... ok
test_non_placeholder_prose_does_not_trigger_xu003 (test_validate_xunity.XUnityValidatorTests.test_non_placeholder_prose_does_not_trigger_xu003) ... ok
test_odd_backslash_escapes_equals_but_even_backslash_does_not (test_validate_xunity.XUnityValidatorTests.test_odd_backslash_escapes_equals_but_even_backslash_does_not) ... ok
test_only_translation_text_txt_paths_are_in_scope (test_validate_xunity.XUnityValidatorTests.test_only_translation_text_txt_paths_are_in_scope) ... ok
test_preexisting_invalid_utf8_is_suppressed_but_new_one_fails (test_validate_xunity.XUnityValidatorTests.test_preexisting_invalid_utf8_is_suppressed_but_new_one_fails) ... ok
test_unrelated_insertions_preserve_historical_occurrences (test_validate_xunity.XUnityValidatorTests.test_unrelated_insertions_preserve_historical_occurrences) ... ok
----------------------------------------------------------------------
Ran 22 tests in 3.209s
OK
```
