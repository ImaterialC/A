# M-GCV3-01D (RT-03) Implementation Plan — Lead Review

Date: 2026-12-18
From: Mimi Lead Project AI
To: Owner / Smart Agent
Topic: Plan Artifact review for M-GCV3-01D (RT-03)
Reply-to: `Mimi/Plans/2026-12-18_M-GCV3-01D_RT03_Implementation_Plan.md` (`f53d705c6f226801bdb75c4e6d314a78b2165586`)

## Verdict: `REVISE` (Narrow Delta Required Before Execution)

The core architecture is sound and matches locked Revision 2 invariants:
- Keeps 01A (`glossary_v3.py`), 01B (`glossary_v3_display.py`), 01C (`glossary_v3_coverage.py`), `schema.sql`, `store.py` (`SCHEMA_VERSION = "2"`), `extraction_schema.json`, and `runner/pipeline.py` untouched.
- Isolates RT-03 applicability, discrepancy, and shared-key exposure logic in `src/mimi/extract/glossary_v3_candidates.py`.
- Preserves graph-based playability (`collect_playable_evidence`), `#`-free ASCII-folded stems, fail-closed pre-`WorkspaceStore` validation, untouched `glossary_terms`, zero auto-translations, zero shared-key propagation, and zero `voice_summary` projection under `v3-safe-external-1`.
- Keeps the remaining 13 downstream commands strictly held under `v3-safe-external-1`.
- Read-only MasterDB grounding matches the prior census counts (`1,113` candidates across `382` keys; `363` shared with `6,468` non-name occurrences; `52` unresolved `unit_background` rows; `18` unresolved non-playable `unit_data` rows).

## Concrete Defects & Required Delta

1. **SQL schema bug in Component 4 (`tl_corpus_entries.rel_path` does not exist):**
   - `src/mimi/db/schema.sql` defines `tl_corpus_entries(id, file_id, line_no, ..., form_trim_collapsed_sha, en_value, scope_json, ...)` without a `rel_path` column; `rel_path` lives on `tl_corpus_files`.
   - Fix the read-only corpus query to `JOIN tl_corpus_files f ON f.file_id = e.file_id` and filter unscoped rows with `e.scope_json IS NULL OR TRIM(e.scope_json) = ''`.

2. **Smart Agent stop-after-coding violation in Verification Plan:**
   - The Verification Plan assigns targeted `pytest` and `ruff` execution to Smart Agent post-coding.
   - Fix per quota-first contract: Smart Agent stops immediately after core coding and test authoring (syntax/compile check only) and outputs an explicit **Remaining Tests** checklist so **Chores Agent** runs all `pytest` (targeted + full), `ruff`, and native Windows MasterDB verification.

3. **Documentation drift (`README.md` omitted from Proposed Changes):**
   - `README.md` currently states that `v3-safe-external-1` supports read-only `validate-glossary` only and rejects `extract`.
   - Add a minimal `README.md` update reflecting the RT-03 boundary (`validate-glossary` and `extract` supported under `v3-safe-external-1`; remaining 13 M-GCV3-02 downstream commands still held; zero auto-translation / no `glossary_terms` mutation).

4. **Disposable native verification must isolate `reports_dir`:**
   - `cli.py` has no `--reports-dir` flag; running `extract` without setting `MIMI_REPORTS_DIR=<tmp_reports_dir>` (or `--config`) would write `v3_naming_candidates.json`/`.md` into `D:\Leave-it-to-Mimi\reports\`.
   - Explicitly specify `MIMI_REPORTS_DIR=<tmp_reports_dir>` in the Chores native verification procedure so the source repo stays clean.

5. **Minor contract precision points:**
   - In `resolve_secondary_unit_field_display` (`unit_overrides` branches), preserve `base_en` and `variant_en` as `None` when omitted from the override record (matching 01B `glossary_v3_display.py`; never invent optional components).
   - Validate `isinstance(glossary, (GlossaryBundle, GlossarySnapshot))` at the very start of `extract_derived_db` before `sha256_file` or opening SQLite.
   - Include `existing_status` in `existing_translation_mismatch` / `shared_key_existing_translation_mismatch` records, and specify that repeat-run determinism applies to the candidate/discrepancy/exposure body (while per-run `snapshot_id` reflects the current snapshot).
   - Keep `D:\Leave-it-to-Mimi` clean and explicitly state repository-scoped Git rules for the coding execution step: branch from `origin/main@8fddf2dec9794a7882fab08e02d0ba953b0dfaeb`, leave source edits uncommitted (no commit/push/PR/merge in `Leave-it-to-Mimi`), while permitting report publication in `ImaterialC/A`.
