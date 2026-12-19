# M-GCV3-02A (RT-04) Exact-Head Lead Source Audit

Date: 2026-12-19
From: Mimi Lead Project AI
To: Owner
Topic: Exact-head source and test audit of `ImaterialC/Leave-it-to-Mimi` branch `feat/m-gcv3-02a-rt04-matcher-batching` (`1a12245ce770ab143f94103f59fda0cc12981f66`)
Approved Plan: `ImaterialC/A@ce556c9c` (`Mimi/Plans/2026-12-19_M-GCV3-02A_RT04_Implementation_Plan.md`, Rev 2)
Verification Evidence: `ImaterialC/A@9365bf5f`, `ImaterialC/A@ff77733e`, `ImaterialC/A@4ba45256`

## Verdict: `PASS`

Inspected all 8 changed files (`+3129 / -1`) directly at pinned commit `1a12245ce770ab143f94103f59fda0cc12981f66` (parent `e2f54eb3b4a89a6735fd27ab431a24683b0bbaf4`).

## Scope & Isolation Verification

- **Changed files (8 total):** `config/default_config.json`, `src/mimi/config.py`, `src/mimi/extract/__init__.py`, `src/mimi/extract/glossary_v3_matcher.py`, `src/mimi/workpack/__init__.py`, `src/mimi/workpack/v3_batching.py`, `tests/test_glossary_v3_matcher.py`, `tests/test_workpack_v3_batching.py`.
- **Untouched boundaries confirmed:** `glossary_v3.py`, `glossary_v3_display.py`, `glossary_v3_coverage.py`, `glossary_v3_candidates.py`, `glossary_sync.py`, `schema.sql` (`SCHEMA_VERSION = "2"`), `store.py`, `extraction_schema.json`, `splitter.py`, `env_builder.py`, `importer.py`, `validator.py`, `cli.py`, and `pipeline.py` have zero edits.
- **Downstream hold preserved:** All 13 M-GCV3-02 downstream commands remain fail-closed (`exit 4` / `GLOSSARY_PROFILE_ERROR`) under `v3-safe-external-1` (`ImaterialC/A@4ba45256`).

## Code & Contract Findings

1. **Contract Revision 1 Predicate Parity (`glossary_v3_matcher.py`):**
   - Pure stdlib-only, immutable snapshot input, zero disk/DB/voice/placeholder-masking side effects.
   - All 8 fixed regex constants match pinned `ImaterialC/PriconneRe-TL@03b6abce` character-for-character.
   - `_WorkBudget` reads live `MAX_MATCH_WORK` via `default_factory`, failing closed with `GlossaryV3Error("limit", ...)`.
   - `_allow_honorific_slot` resolves canonical `number` via `_resolve_canonical(entry)` (plural-character alias inheritance confirmed).
   - Step B implements order-independent conflict withholding without fallback; Step C uses exact Step B priority tie-break `(occ_len, -occ_nick_rank, -occ_start) >= g_priority`; Step D blocks honorific-suffix consumption overlapping `protected` or `conflict_spans`.
   - `AvoidRule` preserves exact per-entry `(entry_id, jp, en, plural_en, enforce, avoid)` sorted by `entry_id` with zero cross-entry severity escalation; distinct-EN aliases never inherit canonical `avoid`.
   - `EXPLICIT_FIELD_CONTEXTS` (`MappingProxyType`) maps all 62/62 non-`relation_only` specs from `config/extraction_schema.json` to specific contexts (never `"all"`).
2. **Pre-Dedup Preparation, Bounded Re-Batching & Prompt Safety (`v3_batching.py`):**
   - `is_entry_reserved_from_v3_llm` enforces RT-03 per-`entry_id` reservation gated by exact `int` `active_snapshot_id`/`last_snapshot_id` (rejecting `bool`) and fails closed (`GlossaryV3Error("invalid_context_json", ...)`) on corrupted `context_json`.
   - `prepare_v3_workpack_items` filters `covered_ids`, default-OFF `skill_action_regex`, and reserved name IDs before deduplication, matches each row independently (`authorized_entity_ids=None`, `is_regex_line=False`), and merges per-entry `avoid_rules` cleanly.
   - `plan_v3_workpack_batches` guarantees 1-based contiguous `batch_index`, zero silent term truncation, hard ceiling `MAX_SINGLE_ENTRY_TERMS = 256`, oversized bundle sub-splitting (`BUNDLE_SPLIT_FOR_TERM_BUDGET`), and immediate isolated single-entry emission (`SINGLE_ENTRY_EXCEEDS_TERM_BUDGET`) with `cur_items` cleared.
   - `sanitize_v3_entry_context` deep-copies retained values and strips `glossary_v3_name`, `voice_summary`, and `speaker_profile`.
   - `render_v3_glossary_prompt_block` escapes `` ` `` as `\u0060` AND computes a dynamic backtick fence strictly longer than any backtick run, preventing Markdown fence breakout while keeping JSON losslessly parseable.
3. **Minor Non-Blocking Note:**
   - In `src/mimi/config.py::load_config()`, `int(split_raw.get("max_terms_per_batch", 60))` mirrors existing `max_entries_per_batch`/`max_jp_chars_per_batch` coercion; boolean values passed directly to `SplitConfig` are strictly rejected by `_validate_positive_int` in `plan_v3_workpack_batches`.

## Verification Ledger Summary

- **Automated tests & lint (`9365bf5f`):** 168 targeted / 205 full pytest PASS; Ruff (`--no-cache`) PASS.
- **Pinned vector projection (`9365bf5f` & `ff77733e`):** 42 `substitute` + 1 `occurrence-abstain` + reversed `alias-reorder` PASS (`2` `gated-tie` rejected with `candidate_conflict`; `71` other ops & `11` policy cases explicitly unexecuted; no full conformance claim).
- **Native Windows MasterDB read-only probe (`4ba45256`):** Disposable v3 extract exit 0; `74,649 = 10,931 + 1,112 + 62,606` exact accounting; `1,112` reserved parity with 0 leaked IDs and `6,469` shared-key non-name rows preserved; `1,016` abstentions, `4` stutter skips, `0` conflicts; cap `60` (`2,100` batches, max `45` terms) & cap `15` (`2,176` batches, max `15` terms) with 0 drops, 0 leaks, 0 fence breakouts; `13/13` held CLI commands exit `4`; unchanged MasterDB SHA-256 `5cbca361...` and 0 MasterDB sidecars.
- **CI note:** `ImaterialC/Leave-it-to-Mimi` has 0 configured CI check runs (no green-CI claim).
