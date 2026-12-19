# M-GCV3-02C (RT-06) Core Implementation Report (Revision 3)

- **Date:** 2026-12-19
- **From:** Antigravity (Implementation Agent)
- **To:** Owner / Mimi Lead Project AI / Chores Agent
- **Repo / Branch:** `ImaterialC/Leave-it-to-Mimi` — local branch `feat/m-gcv3-02c-rt06-gate5-rhs-scanner` branched cleanly from `origin/main@ad7151e6203d4c46a6d4530e444564b58e350afc` (uncommitted; untracked `Leave-it-to-Mimi.zip` untouched)
- **Plan Updated:** `Mimi/Plans/2026-12-19_M-GCV3-02C_RT06_Implementation_Plan.md` (Rev 3 addendum added)
- **Pre-Execution Audit:** `Mimi/Reviews/2026-12-19_M-GCV3-02C_RT06_Plan_Rev2_PreExecution_Audit.md` (`ImaterialC/A@21f1e8f`)

---

## 1. Agreed Plan Changes (Rev 2 → Rev 3)

All recommendations from the pre-execution audit (`ImaterialC/A@21f1e8f`) were approved by the owner and implemented:

1. **Lean warning acknowledgement (`Option A`)** replaced `warning_receipts.py` and 129-char CLI receipt flags (`--warning-receipt`, `--warning-receipts-file`, `--review-reason`):
   - Added `src/mimi/workpack/warning_review.py` storing `meta['warning_ack:<entry_id>']` with the exact same 9-field canonical SHA-256 fingerprint (`schema_version=1, profile, contract_revision, entry_id, source_sha256, en_sha256, glossary_sha256, glossary_context, warning_digest`).
   - Owner acknowledges soft-flagged `enforce="warning"` rows via `mimi approve --ack-warnings` (optionally scoped by `--category`, `--entry-id`, `--include-draft`, `--ack-reason`).
   - External AI responses (`import_responses`) always pass `ack_warnings=False` (anti-forgery preserved).
   - Hard errors remain unwaivable. Any drift in JP source, EN text, glossary bytes, context, or warning set invalidates the stored acknowledgement.
   - `delete_warning_ack()` clears obsolete `meta['warning_ack:<entry_id>']` rows whenever `import`, `validate`, or `approve` confirms zero warning hits.
   - Dedicated `WarningAckError(ValueError)` maps to CLI `exit 5` (`WARNING_ACK_ERROR`).
2. **Deferred v3 `indexer.py` matcher/ack plumbing to RT-07:**
   - Kept strict UTF-8 decoding, physical raw-line `scan_raw_xuat_line_rhs()`, and decoded `scan_translation_rhs()` + `validate_rich_tag_nesting()` in `sync_manual_edits()` (hardening `v2` immediately).
   - Deferred v3 `GlossaryV3Matcher` / warning-ack wiring in `sync_manual_edits()` to RT-07 when `sync-edits` is unlocked and shared-key fan-out is refactored.
3. **Bug Fix 1 — Dual-color NGUI gradient tags (`rhs_scanner.py`):**
   - NGUI color-open regex now accepts `[RRGGBB,RRGGBB]` (and 8-digit RGBA variants) used in 69 live `PriconneRe-TL` files (e.g., `Abyss Battle/Abyss Battle.txt:48-49`, `Arena.txt:54`), alongside `[rub:...]...[/rub]`.
4. **Bug Fix 2 — `exporter.py` `pattern_rule` & SQLite chunking:**
   - `validation_json` checks apply only to `literal` and `skill_action_regex` items (never `pattern_rule.entry_ids`).
   - `pattern_rule` validates `scan_raw_xuat_line_rhs(rule_line)`, `scan_translation_rhs(rule.replacement)`, and `validate_rich_tag_nesting(rule.replacement, source_text=None)`.
   - `validation_json` lookup chunks `IN (...)` queries at 500 `entry_id`s per query.
5. **Bug Fix 3 — `auditor.py` memoization & multi-context deduplication:**
   - Added per-call `(key, context) -> OccurrenceMatchResult` dict memo around `GlossaryV3Matcher.match_occurrence()`.
   - Deduplicated per-line v3 avoid findings across multiple DB contexts by `(glossary_entry_id, avoid_literal)`, keeping highest severity (`ERROR` > `WARNING` > `INFO`).
6. **Bug Fix 4 — `cli.py` & `validator.py` correctness:**
   - Under `v3-safe-external-1`, `import`, `validate`, `approve`, and `audit` bypass `load_and_sync_glossary()` and pass `preloaded_v3_snapshot` directly.
   - `cmd == "validate"` preserves `APPROVED` rows (`new_status = "APPROVED"`, `allow_protected = True`), counting newly introduced warnings in `soft_flagged` (`exit 5`) without demoting human work to `DRAFT`.
   - `approve_translations()` reuses `store.upsert_translation(..., commit=False)` for automatic `translation_history` recording.

---

## 2. File-by-File Inventory

### Added (2 files)
- `src/mimi/xuat/rhs_scanner.py`: Pure stdlib leaf module implementing Contract §5 `TL_NOTE_LEAK_RE`, `WRAP_NORMALIZE_RE`, `XU003_LEAK_RE`, `find_first_unescaped_equals`, `scan_raw_xuat_line_rhs`, `scan_translation_rhs`, and source-aware `validate_rich_tag_nesting` (Unity + NGUI incl. dual-color gradients and `[rub:...]`).
- `src/mimi/workpack/warning_review.py`: Lean zero-schema-bump warning acknowledgement ledger (`WarningAckError`, `WarningAvoidHit`, `WarningAck`, `compute_warning_digest`, `compute_warning_fingerprint`, `build_warning_ack`, `load_warning_ack`, `save_warning_ack`, `delete_warning_ack`, `verify_warning_ack`).

### Modified (15 files)
- `src/mimi/xuat/__init__.py`: Re-exported `rhs_scanner` helpers and `ExportValidationError` / `ExportValidationViolation`.
- `src/mimi/workpack/__init__.py`: Re-exported `approve_translations`, `evaluate_v3_avoid_rules`, `V3AvoidEvaluation`, and `warning_review` API.
- `src/mimi/workpack/validator.py`: Extended `ValidationFinding` (`details`) and `ValidationResult` (`soft_flags`, `advisories`, `gate5_status`, `warning_review`, `is_clean_for_promotion`); added `evaluate_v3_avoid_rules()` (strict per-entry `AvoidRule` isolation, asymmetric Contract §5 boundary, per-entry `en`/`plural_en` case override); updated `validate_translation()` with safe `.get()` minimal-`entry` handling, shared RHS/tag-nesting checks, preserved custom `v2` `forbidden_rhs_patterns`, and `v3` `WarningAck` verification; added `approve_translations()` (two-phase preflight + atomic apply reusing `store.upsert_translation`).
- `src/mimi/workpack/importer.py`: Added `entries_soft_flagged`; reused one `GlossaryV3Matcher`; forced `ack_warnings=False`; held unacknowledged soft-flagged rows at `DRAFT` (`all_clean = False`, pack stays `IMPORTED`); cleared stale `warning_ack:*` when clean.
- `src/mimi/workpack/env_builder.py`: Updated `_v3_agents_md_content`, `_v3_parallel_web_ai_guide`, and `_v3_autonomous_agent_prompt` to the RT-06 boundary (4 unlocked offline commands + owner-only `approve --ack-warnings`; 7 RT-07 held commands).
- `src/mimi/runner/pipeline.py`: Added `imp_res.entries_soft_flagged > 0` to pre-export stop gates in `run_full_pipeline` and `run_finish_pipeline`.
- `src/mimi/xuat/seeder.py`: Added `skipped_rhs_guard` and `skipped_tag_nesting` to `SeedResult`; guarded candidates with `scan_translation_rhs`, `scan_raw_xuat_line_rhs`, and `validate_rich_tag_nesting`.
- `src/mimi/xuat/indexer.py`: Enforced strict UTF-8 decoding, physical raw-line `scan_raw_xuat_line_rhs`, and decoded `scan_translation_rhs` + `validate_rich_tag_nesting` (even when `glossary is None`).
- `src/mimi/xuat/exporter.py`: Added `ExportValidationViolation` / `ExportValidationError`; chunked `validation_json` lookup (500/query) for `literal` and `skill_action_regex` items only; strict `parse_json_unique_object` check (`MALFORMED_VALIDATION_JSON`) and unacked `warning_review` check (`UNACKNOWLEDGED_WARNING_REVIEW`); shared RHS/tag-nesting checks on all output lines (`pattern_rule` with `source_text=None`).
- `src/mimi/audit/auditor.py`: Widened `audit_priconnere_tl` to accept `GlossarySnapshot` and `ro_conn`; added physical raw-line + decoded RHS scanning (deduplicated per line/code), source-aware `validate_rich_tag_nesting`, DB-backed `GlossaryContext` lookup, per-call match memoization, per-line `(entry_id, avoid_literal)` dedup keeping highest severity, and `GLOSSARY_V3_SOURCE_REJECTED`.
- `src/mimi/audit/reporter.py`: Added `"XU003_TOKEN_LEAK"` to actionable fix workpacks and dynamic backtick fencing for `.prompt.md`.
- `src/mimi/extract/glossary_sync.py` & `src/mimi/extract/__init__.py`: Extracted and exported reusable `@contextmanager open_workspace_readonly(db_path)`; updated `require_v2_runtime_profile()` message for RT-06 boundary (7 held commands).
- `src/mimi/cli.py`: Updated RT-06 command sets (4 newly unlocked: `import`, `validate`, `approve`, DB-write-free `audit`; 7 held for RT-07: `index-tl`, `seed`, `sync-edits`, `export`, `effective-map`, `run`, `finish`); added `--entry-id`, `--ack-warnings`, `--ack-reason` to `approve`; kept `v2 approve` glossary-file-optional (rejecting `--ack-warnings` under `v2` before opening DB); bypassed `load_and_sync_glossary()` under `v3`; preserved `APPROVED` rows in `validate`; handled `ExportValidationError` and `WarningAckError` with `exit 5`.
- `README.md`: Synced the `v3-safe-external-1` profile section to the RT-06 boundary and 7 RT-07 holds.

### Locked Files Untouched
- Zero edits to `src/mimi/db/schema.sql`, `src/mimi/db/store.py`, `src/mimi/extract/glossary_v3*.py`, `src/mimi/workpack/v3_batching.py`, `src/mimi/workpack/splitter.py`, `src/mimi/workpack/binding.py`, `src/mimi/xuat/ownership.py`, `src/mimi/xuat/archiver.py`, `src/mimi/xuat/simulator.py`, `src/mimi/xuat/codec.py`, `config/*`.
- Note: 5 modified files (`audit/reporter.py`, `extract/__init__.py`, `workpack/__init__.py`, `workpack/validator.py`, `xuat/__init__.py`) report LF/CRLF warning from Git on Windows; no behavior impact.

---

## 3. Verification Status

### Verified in This Session
- `py -3.12 -m py_compile` on all 16 touched/added `.py` files: **exit 0** (174 ms).
- Legacy substring check (`rg -n "_legacy"` across all 14 touched/added `src/` files + `README.md`): **0 matches**.
- `git status -sb` / `git diff --stat`: clean isolation on `feat/m-gcv3-02c-rt06-gate5-rhs-scanner`, zero locked files modified, untracked `Leave-it-to-Mimi.zip` untouched.

### Unverified (Pending Chores Agent Verification Gate)
- **Not run** (stopped after core implementation per Global Coding & Quota Efficiency Rules):
  - `tests/` authoring & updates:
    - `tests/conftest.py` (compact shared v3 glossary helper/fixture).
    - `tests/test_rhs_scanner_and_tag_nesting.py` (12/12 `op="scan"`, 9/9 `tl-note-*`, Unity + NGUI LIFO + dual-color gradient `[RRGGBB,RRGGBB]` + `[rub:...]` + non-nested legacy source parity).
    - `tests/test_workpack_rt06_gate5_and_receipts.py` (Contract §5 `avoid-*`, per-entry `AvoidRule` isolation, minimal `entry` dict, custom `v2` `forbidden_rhs_patterns`, `approve --ack-warnings` + anti-forgery + drift invalidation + stale `meta` cleanup, `APPROVED` preservation in `validate`, 7-site reuse incl. `ExportValidationError` + `pattern_rule` + chunking + strict UTF-8 `sync_manual_edits`, DB-write-free `v3 audit` memo/dedup, 7 held commands `exit 4`).
    - `tests/test_glossary_profile_and_readonly.py` (update held-commands assertion from 11 RT-05 commands to 7 RT-07 held commands; keep `v2 approve` without glossary file green).
  - `py -3.12 -m ruff check --no-cache src tests`
  - `py -3.12 -m pytest -q -ra`
  - Native Windows read-only MasterDB (`5cbca361`) + pinned `03b6abce` glossary + read-only `C:\[Gacha]\PriconneRe-TL` `v3 audit` smoke + 7 held CLI commands (`exit 4`) with disposable temp `workspace_db_path` and `MIMI_REPORTS_DIR`.

---

```
[HANDOFF: READY FOR TESTING & CHORES]
- Changes: Added src/mimi/xuat/rhs_scanner.py & src/mimi/workpack/warning_review.py; updated validator.py, importer.py, env_builder.py, workpack/__init__.py, pipeline.py, seeder.py, indexer.py, exporter.py, xuat/__init__.py, auditor.py, reporter.py, glossary_sync.py, extract/__init__.py, cli.py, README.md (16 .py files py_compile OK; 0 _legacy matches).
- Test Focus: Contract §5 12/12 scan + 9/9 tl-note + avoid-* vectors; dual-color NGUI gradients [RRGGBB,RRGGBB] & [rub:...]; per-entry AvoidRule isolation; approve --ack-warnings + anti-forgery + drift invalidation + stale meta cleanup; APPROVED preservation in validate; ExportValidationError on malformed validation_json / unacked warning_review & pattern_rule safety; DB-write-free v3 audit (standalone & RO DB memo/dedup); 7 RT-07 held commands exit 4; v2 glossary-free approve exit 0.
- Remaining Chores: Author/update the 4 RT-06 test files (tests/conftest.py, test_rhs_scanner_and_tag_nesting.py, test_workpack_rt06_gate5_and_receipts.py, test_glossary_profile_and_readonly.py); run ruff check --no-cache src tests and pytest -q -ra; run native Windows read-only MasterDB + pinned 03b6abce + PriconneRe-TL v3 audit smoke & 7 held commands check; normalize LF/CRLF if desired; commit/PR Leave-it-to-Mimi branch feat/m-gcv3-02c-rt06-gate5-rhs-scanner.
```
