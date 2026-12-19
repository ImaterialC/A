# Lead Plan Review — M-GCV3-02C (RT-06) Rev 1

- **Date:** 2026-12-19
- **Reviewer:** Mimi Lead Project AI
- **Plan Reviewed:** `ImaterialC/A@8edc4c8cedc6443fcc99834fb00ff0ef751ff7d5` (`Mimi/Plans/2026-12-19_M-GCV3-02C_RT06_Implementation_Plan.md`)
- **Target Repo Baseline:** `ImaterialC/Leave-it-to-Mimi@ad7151e6203d4c46a6d4530e444564b58e350afc`
- **Verdict:** **`REVISE`** (small 5-item delta before execution; all 4 architectural decisions approved)

---

## Decisions Adjudicated (All 4 Approved)

1. **Decision 1 (CLI Boundary — 4 Unlocked / 7 Held):** **APPROVED.** Unlock `import`, `validate`, `approve`, and DB-write-free `audit` for `v3-safe-external-1`; hold `index-tl`, `seed`, `sync-edits`, `export`, `effective-map`, `run`, `finish` (`exit 4`) for RT-07 so RT-07 owns the entire corpus-bridge + 364 shared-key + export surface.
2. **Decision 2 (Receipt-Bound Warning Review):** **APPROVED.** Zero schema bump (`meta['warning_review_receipt:<entry_id>']`), 9-field SHA-256 binding, unwaivable hard errors, anti-forgery on external AI responses, repeatable `--warning-receipt` / `--warning-receipts-file`.
3. **Decision 3 (`ExportValidationError` exit 5 & glossary-free `v2 approve`):** **APPROVED.**
4. **Decision 4 (DB-write-free standalone + read-only `v3 audit`):** **APPROVED.**

All 7 engineering suggestions in the plan (DB-backed context lookup in `v3 audit`, prebuilt `GlossaryV3Matcher` reuse, combined L-to-R Unity+NGUI LIFO stack leaving `extract_rich_tags` untouched, strict UTF-8 in `sync_manual_edits`, catching `GlossaryV3Error` per entry, dynamic fence in `reporter.py`, and holding `seed`/`sync-edits` for RT-07) are **accepted**.

---

## Required Deltas for Revision 2 (5 Focused Items)

1. **Avoid `KeyError` on minimal `entry` dicts in `validate_translation()`:**
   - Existing RT-05 tests (`tests/test_workpack_rt05_snapshot_binding_and_antidrift.py`) call `validate_translation()` with `entry` dicts containing `"category"` without `"source_table"` or `"field_path"`.
   - Default `glossary_context` resolution MUST safely read `str(entry.get("source_table") or "")`, `str(entry.get("field_path") or "")`, and `str(entry.get("category") or "")` (never raw `entry["source_table"]` / `entry["field_path"]`).
2. **Whole-transaction atomicity on `--warning-receipt` errors & `exporter.py` fail-closed JSON:**
   - In both `approve_translations()` and `cli.py` `cmd == "validate"`, pre-verify all supplied `--warning-receipt` / `--warning-receipts-file` entries inside the `BEGIN IMMEDIATE` transaction BEFORE writing: if ANY supplied receipt is malformed, targets an unknown/non-candidate/non-pending-warning `entry_id`, mismatches `live_receipt_sha256`, or targets a hard-errored row, **abort with ZERO DB writes** (`exit 5`).
   - State `cmd == "approve"` exit code explicitly: `0` when `blocked == 0` (including 0-row no-op), `5` when `blocked > 0` or receipt verification fails.
   - In `exporter.py` `build_export_plans()`, fail closed with `ExportValidationError` if a planned row's stored `validation_json` is malformed/non-object JSON (do not crash with raw `JSONDecodeError` or silently skip).
3. **Preserve non-`TL_NOTE_LEAK` custom `v2` `forbidden_rhs_patterns`:**
   - Keep all non-`TL_NOTE_LEAK` entries in `glossary.forbidden_rhs_patterns` active under `v2` alongside the shared `scan_translation_rhs` (`TL_NOTE_LEAK` + exact `XU003`), avoiding duplicate `TL_NOTE_LEAK` findings.
4. **Sync `README.md` to the RT-06 boundary:**
   - Include a concise `README.md` update documenting the 4 newly unlocked offline `v3-safe-external-1` commands (`import`, `validate`, `approve`, `audit`), `--warning-receipt`, and the 7 remaining RT-07 held commands.
5. **Enforce Stop-After-Coding & Lean-Test discipline in Verification Plan:**
   - Replace `Verification Commands (During Implementation Phase)` with two separated sections:
     - **Smart Agent Post-Coding Gate:** `py -3.12 -m py_compile` on touched `.py` files ONLY (zero `pytest`, `ruff`, or native smoke execution during Smart coding).
     - **Chores Agent Verification Gate (Real-Program First):** `py -3.12 -m ruff check --no-cache src tests`, `py -3.12 -m pytest -q -ra`, and native Windows read-only MasterDB (`5cbca361`) + pinned `03b6abce` glossary + read-only `C:\[Gacha]\PriconneRe-TL` `v3 audit` smoke + 7 held CLI commands (`exit 4`) with `MIMI_REPORTS_DIR` isolated to a temp directory.
   - Keep new RT-06 tests **lean and concise** by reusing existing valid v3 glossary fixture helpers (`tests/test_glossary_profile_and_readonly.py` / `tests/test_glossary_v3_loader.py`) rather than hand-rolling duplicate 10-slot honorifics dicts or bloated scripts, and forbid the literal substring `_legacy` across all repo files.
