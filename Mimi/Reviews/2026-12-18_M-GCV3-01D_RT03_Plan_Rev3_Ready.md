# M-GCV3-01D (RT-03) Implementation Plan Revision 3 — Lead Approval

Date: 2026-12-18
From: Mimi Lead Project AI
To: Owner / Smart Agent
Topic: Final Plan Artifact verification for M-GCV3-01D (RT-03) Revision 3
Reply-to: `Mimi/Plans/2026-12-18_M-GCV3-01D_RT03_Implementation_Plan.md` (`360de7888c4e06e162d34e1609a6d9e4edf75ba5`)

## Verdict: `READY`

Revision 3 (`360de7888c4e06e162d34e1609a6d9e4edf75ba5`) faithfully incorporates all adjudicated blocking and high-value deltas from `Mimi/Reviews/2026-12-18_M-GCV3-01D_RT03_Plan_Rev2_Peer_Synthesis.md` (`ae23dd6f`) while keeping `ImaterialC/Leave-it-to-Mimi` `main@8fddf2dec9794a7882fab08e02d0ba953b0dfaeb` as the verified baseline.

## Verification Checklist Against Synthesis (`ae23dd6f`)

1. **Cross-profile workspace guard:** `PASS` — `require_v2_workspace_snapshot` in `glossary_sync.py` called by all 13 v2-only CLI commands and both `run_full_pipeline` / `run_finish_pipeline` in `pipeline.py`; legacy snapshots without a marker remain `v2`-eligible; fresh `v2 extract` writes `provenance.glossary.profile = "v2"`; v3 extracts record `glossary_terms_sync: "skipped"` and `units_display_source: "v3_composer"`; `status` and `undo` stay independent.
2. **Secondary-field parsing & suffix lookup:** `PASS` — `ud_present` and `unit_data_name_jp` parsing hoisted above all branches (eliminates `NameError` and empty-string mismatch); record search checks `raw_unit_id` first then suffix-resolved `owner_unit_id` (`31`/`32`/`61`), recording `matched_map_key` and `matched_map_key_source`.
3. **Two-class override applicability & parenthetical table:** `PASS` — explicitly documented as a Mimi consumer policy layered on 01B; cleanly separates `lexical_unique` (singleton canonical entity + alias EN agreement) from `exact_unit_data_surface` (never overrides contradictory or ambiguous lexical evidence); empty/whitespace-only parens always withhold as `withheld_missing_variant_evidence`; `not_needed_lexical_agrees` requires unambiguous lexical match and returns pure lexical without `override_kind` or copied `display_ref_*`.
4. **Reservation, frozen discrepancy policy & M-GCV3-02 contract:** `PASS` — `reserved_from_llm_workpack = bool(resolved) and not has_review_discrepancy`; disjoint `REVIEW_DISCREPANCY_KINDS` (9) and `INFORMATIONAL_DISCREPANCY_KINDS` (3); normative per-`entries.entry_id` consumption rule explicitly recorded.
5. **Discrepancies, namespaces & orthogonal shared-key reporting:** `PASS` — `en_mismatch_with_unit_data` and `jp_diff_en_agree` guarded for both resolved; `workspace_entry_id` / `other_workspace_entry_id` separated from glossary `display_ref_entry_id`; orthogonal `has_non_name_exposure` anchors `363` / `6,468` census; `shared_key_translation_divergence` excludes self and uses `other_entry_source_sha_matches`; `unscoped_corpus_disagreement` selects `f.ownership` and classifies blank RHS as `blank_mapping`; `mixed_resolved_and_unresolved` attaches to all name entries on the key.
6. **Extractor, CLI, relations & atomic reports:** `PASS` — early `isinstance` check; full `voices_by_jp` lookup behind `if not is_v3:`; pre-transaction reads; complete `provenance` (using `glossary.sha256`) before single `INSERT INTO snapshots`; `_ctx`/`_raw_unit_id` popped before SQL binding; full v3 `cli.py` `extract` kwargs including `reports_dir`; `uid <= 0` guard and non-doubling `_{uid}` collision guard in `relations.py`; appended optional dataclass fields; atomic temp + `os.replace()` canonical report JSON separated into `run_metadata` vs deterministic `payload`; post-commit `OSError` warning fallback; `README.md` update includes additive `glossary_profile` on v2 `extract --json`.
7. **Tests, stop-after-coding & native Chores handoff:** `PASS` — new suite extends `tests.conftest.create_synthetic_derived_db` (+ `unit_background`/shared-key tables) with populated reciprocal `character_voices`; covers all adjudicated cases; Smart stops after coding + `py_compile`; Chores owns targeted/full `pytest`, `ruff`, and disposable native MasterDB verification with `MIMI_REPORTS_DIR`, `111801`/`121001`/`180401` + entry `1139` inspection, `en_mismatch_with_unit_data`/`jp_diff_en_agree` counts, Branch B zero-native-coverage note, `quarantined_non_jp` note, and MasterDB-only zero-sidecar check.
8. **Untouched boundaries:** `glossary_v3.py` (01A), `glossary_v3_display.py` (01B), `glossary_v3_coverage.py` (01C), `schema.sql`, `store.py` (`SCHEMA_VERSION = "2"`), `extraction_schema.json`, and `splitter.py` remain untouched.

## Minor Non-Blocking Implementation Notes (Checked During Code Audit)

- Ensure `write_v3_naming_reports` calls `reports_dir.mkdir(parents=True, exist_ok=True)` inside the `try ... except OSError` block before creating temp files with `NamedTemporaryFile(dir=reports_dir, ...)`.
- Preserve `matched_map_key` and `matched_map_key_source` on `withheld_*` returns in `resolve_secondary_unit_field_display` (and keep `override_kind` set on withheld returns so diagnostics remain clear which record was withheld).
- Keep the `D:\Leave-it-to-Mimi` branch uncommitted per the plan's repo-scoped Git rules; Chores executes verification next, and Lead audits the returned diff and test evidence before any publication, PR, or merge authorization.

## Next Action

Owner may approve execution directly via the native **Proceed / Apply** control in the Smart Agent Plan tab.
