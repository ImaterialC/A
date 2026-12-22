# Batch 1 Canonical Glossary v3 Reconcile Verification

**Status: VERIFIED**

## Changes

- Source repository: `ImaterialC/PriconneRe-TL`
- Base: `02d224adec8900d6fce7840e304c20439d6e0df9`
- Branch: `feat/glossary-v3-batch1-reconcile`
- Pushed commit: `2e3ae909bfe7870a3ceaa24684bf5581439ed42b`
- Modified files: `docs/glossary/glossary.json`, `tools/glossary/test_unit_name_composer.py`, `tools/glossary/test_validate_glossary.py`
- Diff stat: `3 files changed, 999 insertions(+), 27 deletions(-)` (glossary JSON: 1022 lines changed; each assertion file: 2 lines changed)
- No changes to `glossary_placeholder.py` or `test_glossary_placeholder.py`.
- Temporary source worktree was removed after push.

The glossary starts from reference commit `4c47d723c25014b7df3ca2fbd90df7679500b4c2`, with `meta.updated_at` set to `2026-12-22`, Maho unit IDs added, and the 10 requested context-gated notes. Both `427101` assertions now expect `Skull Father (Summer)`.

## Verification

All prescribed gates exited 0:

- Glossary validator: passed; 403 entries, 42 voices, 10 honorific slots; corpus DB checked.
- History validator: passed with 16 review findings (15 voice identity fields and Maho `db_ref`); no hard failure.
- Glossary unittest discovery: 72 tests passed, 1 specification-only skip.
- GitHub script unittest discovery: 22 tests passed.

Exact gate commands and outputs:

```text
$ python tools/glossary/validate_glossary.py --require-schema --require-supported-data-checks --db D:\A\Glossary\master_cdb_derived.db
Validation PASSED: 403 entries, 42 voices, 10 honorific slots, DB checked (master_cdb_derived.db).
EXIT_CODE=0
$ python tools/glossary/validate_glossary_history.py --base C:\Users\Cornelia\AppData\Local\Temp\priconne-batch1-base-glossary.json --candidate docs/glossary/glossary.json
REVIEW: ID 1004 identity-sensitive fields changed (voice_id); review continuity; spelling changes may be legitimate.
REVIEW: ID 1005 identity-sensitive fields changed (voice_id); review continuity; spelling changes may be legitimate.
REVIEW: ID 1006 identity-sensitive fields changed (voice_id); review continuity; spelling changes may be legitimate.
REVIEW: ID 1007 identity-sensitive fields changed (voice_id); review continuity; spelling changes may be legitimate.
REVIEW: ID 1008 identity-sensitive fields changed (voice_id); review continuity; spelling changes may be legitimate.
REVIEW: ID 1009 identity-sensitive fields changed (voice_id); review continuity; spelling changes may be legitimate.
REVIEW: ID 1010 identity-sensitive fields changed (voice_id); review continuity; spelling changes may be legitimate.
REVIEW: ID 1011 identity-sensitive fields changed (voice_id); review continuity; spelling changes may be legitimate.
REVIEW: ID 1014 identity-sensitive fields changed (voice_id); review continuity; spelling changes may be legitimate.
REVIEW: ID 1015 identity-sensitive fields changed (voice_id); review continuity; spelling changes may be legitimate.
REVIEW: ID 1016 identity-sensitive fields changed (voice_id); review continuity; spelling changes may be legitimate.
REVIEW: ID 1017 identity-sensitive fields changed (voice_id); review continuity; spelling changes may be legitimate.
REVIEW: ID 1020 identity-sensitive fields changed (voice_id); review continuity; spelling changes may be legitimate.
REVIEW: ID 1022 identity-sensitive fields changed (voice_id); review continuity; spelling changes may be legitimate.
REVIEW: ID 1023 identity-sensitive fields changed (voice_id); review continuity; spelling changes may be legitimate.
REVIEW: ID 1108 identity-sensitive fields changed (db_ref); review continuity; spelling changes may be legitimate.
Published ID continuity check passed (16 review finding(s)); not proof of identity equivalence or pre-baseline history.
EXIT_CODE=0
$ python -m unittest discover -s tools/glossary -p test_*.py -v
test_manifest (test_conformance.ConformanceTests.test_manifest) ... ok
test_non_reference_expectations_are_not_executed (test_conformance.ConformanceTests.test_non_reference_expectations_are_not_executed) ... skipped '19 non-reference expectations are specification-only; run independent consumer/validator adapters before claiming conformance'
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
Ran 72 tests in 9.922s

OK (skipped=1)
Validation PASSED: 403 entries, 42 voices, 10 honorific slots.
[ERROR] Cannot read supported-data inputs: duplicate JSON key 'schema_version'
[ERROR] Unsupported guardrails.forbidden_rhs_patterns: expected exactly the fixed TL_NOTE_LEAK rule.
Validation FAILED: 1 error(s), 0 warning(s).
Published ID continuity check passed (0 review finding(s)); not proof of identity equivalence or pre-baseline history.
ERROR: could not read history snapshots: duplicate JSON key 'id'
ERROR: could not read history snapshots: [Errno 2] No such file or directory: 'C:\\Users\\Cornelia\\AppData\\Local\\Temp\\tmp21c862im\\candidate.json'
REVIEW: ID 1 identity-sensitive fields changed (en); review continuity; spelling changes may be legitimate.
Published ID continuity check passed (1 review finding(s)); not proof of identity equivalence or pre-baseline history.
ERROR: Published ID 2 removed; retain a tombstone instead.
REVIEW: ID 1 identity-sensitive fields changed (en); review continuity; spelling changes may be legitimate.
EXIT_CODE=0
$ python -m unittest discover -s .github/scripts -p test_*.py -v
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
Ran 22 tests in 4.489s

OK
EXIT_CODE=0
```

## Handoff

### Changes

Three authorized files updated and pushed on the branch above.

### Test Focus

All requested validators and unit test suites passed. One specification-only glossary conformance test was skipped by design.

### Remaining Chores

No requested verification gates remain. No PR was opened or merged.

### Report

This verification report records the exact command transcript and pushed source commit.
