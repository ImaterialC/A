# M-GCV3-02C (RT-06) Implementation Plan (Revision 2) — Full `v3-safe-external-1` Gate 5 Enforcement, Receipt-Bound Warning Review, Shared RHS/Tag-Nesting Validation & Safe CLI Unlock Boundary

- **Date:** 2026-12-19
- **From:** Antigravity (Plan Mode)
- **To:** Mimi Lead Project AI / Owner
- **Reply-to:** `ImaterialC/A@0948dde4` (`Mimi/Reviews/2026-12-19_M-GCV3-02C_RT06_Plan_Review.md`)
- **Target Repo Baseline:** `ImaterialC/Leave-it-to-Mimi` `main@ad7151e6203d4c46a6d4530e444564b58e350afc` (identical tree to PR #12 head `14bff7de6bbda366dca0a9ef22c1c1db7766f678`)
- **Upstream Contract Pin (Read-Only):** `ImaterialC/PriconneRe-TL@03b6abce8c8ccef1a77d24e8d2c662d9525fcb7b` (`docs/glossary/CONTRACT.md` rev 1 §2–§7, `docs/glossary/glossary.json`, `docs/glossary/conformance_vectors.json`, `tools/glossary/glossary_placeholder.py`, `.github/scripts/validate_xunity.py`)
- **Prior Records:**
  - `Mimi/Reviews/2026-12-19_M-GCV3-02B_PR12_Lead_Audit.md` (`ImaterialC/A@44425a2b`)
  - `Mimi/Comms/2026-12-19_M-GCV3-02B_RT05_Integration_Checkpoint.md` (`ImaterialC/A@b94be8d0`)
  - `Mimi/Reviews/2026-12-19_M-GCV3-02A_RT04_Plan_Review.md` (RT-04 → RT-06 `AvoidRule` handoff)
  - `Mimi/20261219_sandbox/README.md` (`P2` tag nesting & Gate 5 audit recommendations)

---

## Revision 3 Adjudication Addendum (Approved Pre-Execution Simplifications & Bug Fixes)

Following pre-execution audit (`Mimi/Reviews/2026-12-19_M-GCV3-02C_RT06_Plan_Rev2_PreExecution_Audit.md`, `ImaterialC/A@21f1e8f`), the owner approved implementing all recommended simplifications and codebase/corpus-verified bug fixes:

1. **Lean Warning Acknowledgement (`Option A`, replaces `warning_receipts.py` / 129-char CLI receipt flags):**
   - Replaced `src/mimi/workpack/warning_receipts.py` and `--warning-receipt` / `--warning-receipts-file` / `--review-reason` (across `validate`, `approve`, `sync-edits`) with `src/mimi/workpack/warning_review.py` and `meta['warning_ack:<entry_id>']`.
   - Preserves the exact drift-detecting SHA-256 fingerprint over `(schema_version=1, profile, contract_revision, entry_id, source_sha256, en_sha256, glossary_sha256, glossary_context, warning_digest)`, anti-forgery on external AI responses (`ack_warnings=False` in `import_responses()`), unwaivable hard errors, and automatic invalidation on JP/EN/glossary/context/warning-set drift.
   - Owner acknowledges soft-flagged `enforce="warning"` rows via `mimi approve --ack-warnings` (optionally scoped by `--category`, `--entry-id`, `--include-draft`, and `--ack-reason`).
   - Added `delete_warning_ack()` cleanup whenever `import`, `validate`, or `approve` confirms a v3 row has zero warning hits (preventing stale `meta` accumulation).
   - Dedicated `WarningAckError(ValueError)` caught in `cli.main()` → `{"error": "WARNING_ACK_ERROR", ...}`, `exit 5`.
2. **Deferred v3 `indexer.py` Plumbing to RT-07:**
   - `sync_manual_edits()` in `src/mimi/xuat/indexer.py` now enforces strict UTF-8 decoding, physical raw-line `scan_raw_xuat_line_rhs()` (`XU003` + `TL_NOTE_LEAK`), and decoded `scan_translation_rhs()` + `validate_rich_tag_nesting()` even when `glossary is None`.
   - v3 `GlossaryV3Matcher` / warning-ack wiring inside `sync_manual_edits()` is intentionally deferred to RT-07 (when `sync-edits` is unlocked and shared-key fan-out is refactored).
3. **Bug Fix 1 — Live-Corpus Dual-Color NGUI Gradient Tags (`rhs_scanner.py`):**
   - Extended NGUI color-open token matching to support dual-color gradient tags `[RRGGBB,RRGGBB]` (and 8-digit RGBA variants) verified across 69 live `PriconneRe-TL` files (e.g. `Abyss Battle/Abyss Battle.txt:48-49`, `Arena.txt:54`), alongside `[rub:...]...[/rub]`.
4. **Bug Fix 2 — `exporter.py` `pattern_rule` & Chunked SQLite Queries:**
   - `validation_json` checks apply only to `literal` and `skill_action_regex` items (never `pattern_rule.entry_ids`, which reference covered untranslated rows).
   - `pattern_rule` runs `scan_raw_xuat_line_rhs(rule_line)`, `scan_translation_rhs(rule.replacement)`, and `validate_rich_tag_nesting(rule.replacement, source_text=None)` (never passing regex LHS as `source_text`).
   - `validation_json` lookup chunks `IN (...)` queries at 500 `entry_id`s per query to stay below SQLite's bind-parameter limit on full exports.
5. **Bug Fix 3 — `auditor.py` Multi-Context Dedup & Per-Call Match Memo:**
   - Added a per-call `(key, context) -> OccurrenceMatchResult` dict memo inside `audit_priconnere_tl()`.
   - Deduplicated per-line v3 avoid findings across multiple DB contexts by `(glossary_entry_id, avoid_literal)`, retaining highest severity (`ERROR` > `WARNING` > `INFO`).
6. **Bug Fix 4 — `cli.py` `APPROVED` Preservation, `load_and_sync_glossary` Bypass & History Reuse:**
   - Under `v3-safe-external-1`, `import`, `validate`, `approve`, and `audit` pass `preloaded_v3_snapshot` directly without calling `load_and_sync_glossary()`.
   - In `cmd == "validate"`, `APPROVED` rows are preserved (`new_status = "APPROVED"`, `allow_protected = True`) and newly flagged warnings count in `soft_flagged` (`exit 5`) without demoting human work to `DRAFT`.
   - `approve_translations()` reuses `store.upsert_translation(..., commit=False)` to log `translation_history` automatically rather than duplicating raw SQL.

---

## Revision 2 Adjudication Summary (Deltas 1–5 from `ImaterialC/A@0948dde4`)

All 4 architectural decisions and all 7 engineering suggestions from Rev 1 (`ImaterialC/A@8edc4c8c`) are locked as approved. All 5 review deltas are incorporated below, with two targeted refinements:

1. **Delta 1 — Minimal `entry` dicts in `validate_translation()`:** Default context resolution and receipt lookup strictly use `.get()` (`str(entry.get("source_table") or "")`, `str(entry.get("field_path") or "")`, `str(entry.get("category") or "")`, and `str(entry.get("entry_id") or "")`, skipping `meta` lookup when `entry_id` is empty) — zero `KeyError` risk on minimal RT-05/unit-test dicts.
2. **Delta 2 — Whole-transaction receipt atomicity, explicit `approve` exit codes & fail-closed `exporter.py` JSON:**
   - Added dedicated `WarningReceiptError(ValueError)` caught by `cli.main()` → `{"error": "WARNING_RECEIPT_ERROR", "message": ...}`, **`exit 5`** (never falls through to generic `exit 1`).
   - CLI receipt parsing (`--warning-receipt` / `--warning-receipts-file`) executes **before** opening `WorkspaceStore` (zero DB creation/mutation on malformed CLI flags), and rejects supplied receipts under `v2` profile (`WarningReceiptError`, `exit 5`).
   - Inside `BEGIN IMMEDIATE` in `approve_translations()`, `cli.py` `cmd == "validate"`, and `sync_manual_edits()`, a **two-phase preflight** verifies all candidates and all supplied receipts before any DB write; any unknown/non-candidate/non-pending-warning `entry_id`, `live_receipt_sha256` mismatch, hard-errored target, or corrupted stored receipt raises `WarningReceiptError` → full rollback (**zero DB writes**, **`exit 5`**).
   - Explicit `cmd == "approve"` exit code: **`0`** when `blocked == 0` (including 0-row no-op), **`5`** when `blocked > 0` or receipt verification fails.
   - In `exporter.py` `build_export_plans()`, malformed/non-object/duplicate-key `validation_json` (or malformed `warning_review` types) records `ExportValidationViolation(code="MALFORMED_VALIDATION_JSON", ...)` and raises `ExportValidationError` (**`exit 5`**, zero disk writes).
3. **Delta 3 — Preserve custom `v2` `forbidden_rhs_patterns`:** Under `v2` Gate 5, run shared `scan_translation_rhs` (`TL_NOTE_LEAK` + exact `XU003`) **and** evaluate every rule in `glossary.forbidden_rhs_patterns` against both `cleaned_en` and `norm_en`, deduplicating `(5, rule_id)` only when already emitted (and preferring `fpat.reason` for `TL_NOTE_LEAK` when defined in the v2 glossary).
4. **Delta 4 — Sync `README.md` to RT-06 boundary:** Added concise `[MODIFY] README.md` documenting the 4 newly unlocked offline `v3-safe-external-1` commands (`import`, `validate`, `approve` + `--warning-receipt`, DB-write-free `audit`) and the 7 remaining RT-07 held commands.
5. **Delta 5 — Stop-After-Coding & Lean-Test discipline:** Split Verification Plan into **Smart Agent Post-Coding Gate** (`py -3.12 -m py_compile` on touched `.py` files only) vs. **Chores Agent Verification Gate** (Ruff, full pytest, native Windows read-only MasterDB + pinned `03b6abce` glossary + read-only `C:\[Gacha]\PriconneRe-TL` `v3 audit` + 7 held commands with temp `MIMI_REPORTS_DIR`, plus zero forbidden-substring check). *Refinement on test fixture reuse:* Because `pyproject.toml` sets `pythonpath = ["src"]` (not `tests`), cross-importing from another `test_*.py` module is fragile under standalone pytest runs; instead, add one compact shared `v3_glossary_factory` helper in `tests/conftest.py` so RT-06 tests inject it cleanly with zero duplicated 10-slot honorific boilerplate.

---

## Goal Description

Implement **M-GCV3-02C (RT-06)** for `ImaterialC/Leave-it-to-Mimi`, completing the full offline `v3-safe-external-1` validation, review, approval, and read-only corpus-audit lifecycle while hardening both `v2` and `v3` paths with a single shared raw XUnity RHS guardrail scanner and source-aware `P2` rich-text tag nesting validator:

1. **Full `v3-safe-external-1` Gate 5 Enforcement & Receipt-Bound Warning Review (`validator.py`, `warning_receipts.py`, `importer.py`, `cli.py`):**
   - Evaluate RT-04's per-entry `AvoidRule(entry_id, jp, en, plural_en, enforce, avoid)` records independently via `GlossaryV3Matcher` — **never** reading flattened prompt-summary fields (`MatchedTerm.enforce` / `MatchedTerm.avoid`), guaranteeing zero cross-entry severity escalation across same-EN aliases and canonical entries.
   - Enforce exact Contract §5 asymmetric avoid boundaries `(?<![A-Za-z0-9'\u2019])LITERAL(?![A-Za-z0-9])` on wrap-normalized English text (`\\n|\r\n|\r|\n` → `" "`), with per-entry `en`/`plural_en` case-sensitivity override (`re.IGNORECASE` unless the same ignore-case regex matches `rule.en` or `rule.plural_en`, in which case it compiles case-sensitively).
   - Implement exact 4-tier semantics: `error` → `hard_reject` (Gate 5 `ERROR`, unwaivable), `warning` → `soft_flag` + avoid warning (reviewable candidate held at `DRAFT` until acknowledged by a cryptographically bound local receipt), `advisory` → non-blocking `advisories` only (`pass`), `none` → skip.
   - Add zero-schema-bump (`SCHEMA_VERSION = "2"`) **receipt-bound warning review** persisted in `meta['warning_review_receipt:<entry_id>']`, binding `(profile, contract_revision, entry_id, source_sha256, en_sha256, glossary_sha256, glossary_context, warning_digest)` via 64-hex `receipt_sha256`. Any drift in JP source, EN text, glossary bytes, context, or warning set automatically invalidates the receipt (fail-closed). External AI response files can **never** inject or auto-acknowledge receipts.
2. **Shared Raw XUnity RHS Scanning & `P2` Rich-Text Tag Nesting (`xuat/rhs_scanner.py` reused across all 7 pipelines):**
   - Create a single pure stdlib leaf module `src/mimi/xuat/rhs_scanner.py` implementing:
     - Exact Contract §5 `TL_NOTE_LEAK` (`\bTL\s*Note\s*:`, `re.IGNORECASE`, default Python Unicode semantics, literal ASCII `:`, wrap-normalized).
     - Exact Contract §5 `XU003` (`\[\[[Gg]_[^\]]*\]\]|\[\[[Gg]_|(?<![A-Za-z0-9_])[Gg]_[A-Za-z]+_\d{4,}(?::[A-Za-z0-9_]+)?(?![A-Za-z0-9_])`, default Python Unicode semantics, **no** `re.IGNORECASE`, **no** `re.ASCII`).
     - Both `scan_raw_xuat_line_rhs(raw_line)` (12/12 upstream `conformance_vectors.json` `op="scan"` parity: skips blank/`#`/`//`, slices after first odd-backslash-unescaped `=`) and `scan_translation_rhs(en_text, raw_rhs=...)` (Contract §5 verifier sequence: raw + wrap-normalized + optional raw RHS).
     - Source-aware `P2` rich-text tag nesting validator `validate_rich_tag_nesting(en_text, source_text=...)` scanning Unity + NGUI tags in true left-to-right character order on a strict LIFO stack (catching `</b>Text<b>`, `<b><i>Text</b></i>`, `[-]Text[FF0000]`, `[/b]Text[b]`, and closing-tag attributes like `</color=#FF0000>`, treating `<quad ...>` as void, preserving legitimate independent tag/placeholder reordering, and falling back to exact ordered tag-sequence parity when the JP source itself is non-nested).
   - Reuse these exact functions consistently across all 7 requested operations: **`import`**, **`validate`**, **`seed`**, **`sync-edits`**, **`approve`**, **`audit`**, and **`export`**.
3. **Exact Safe CLI Profile Unlock Boundary (RT-06 vs RT-07):**
   - Unlock **`import`**, **`validate`**, **`approve`**, and DB-write-free **`audit`** for `v3-safe-external-1` (4 commands newly unlocked; total 10 usable commands with `validate-glossary`, `extract`, `split`, `env-init`, `status`, `undo`).
   - Keep the remaining **7 corpus-bridge / export / pipeline commands** strictly **HELD (`exit 4`, `GLOSSARY_PROFILE_ERROR`)** for **RT-07**: **`index-tl`**, **`seed`**, **`sync-edits`**, **`export`**, **`effective-map`**, **`run`**, and **`finish`**.

---

## Locked Design Decisions (Approved in `ImaterialC/A@0948dde4`)

> [!IMPORTANT]
> **Approved Decision 1 — Exact RT-06 vs. RT-07 CLI Profile Unlock Boundary (4 Unlocked / 7 Held)**
>
> | Group | Commands | `v3-safe-external-1` RT-06 State | Rationale |
> |---|---|---|---|
> | **Prior RT-01..RT-05** | `validate-glossary`, `extract`, `split`, `env-init`, `status`, `undo` | **Enabled** (unchanged) | Pre-existing read-only / extraction / workpack / recovery surface. |
> | **RT-06 Unlock (4)** | **`import`**, **`validate`**, **`approve`**, **`audit`** | **UNLOCKED in RT-06** | Zero writes to `PriconneRe-TL/Text/`. Completes the full offline v3 verify → review/receipt → approve → read-only audit loop. `import`/`validate`/`approve` enforce pre-`WorkspaceStore` read-only snapshot + `glossary.sha256` checks (zero DB creation/mutation on error); `audit` is **completely DB-write-free**. |
> | **RT-07 Hold (7)** | **`index-tl`**, **`seed`**, **`sync-edits`**, **`export`**, **`effective-map`**, **`run`**, **`finish`** | **HELD (`exit 4`) for RT-07** | `export`, `effective-map`, `run`, `finish` require RT-07 (`P1 #6` crash recovery, `P1 #9` staged-delete/simulator parity, `P1 #10` 364 shared-key safety). `seed` and `sync-edits` intersect `P1 #10` (RT-03's 1,111–1,112 reserved name rows and 364 overlapping keys; `sync-edits` also requires `0_MasterDB/` exports). `index-tl` feeds the RT-07 corpus-bridge surface. (`seeder.py`, `indexer.py`, `exporter.py`, and `pipeline.py` are upgraded at the library level in RT-06.) |

> [!IMPORTANT]
> **Approved Decision 2 — Receipt-Bound Warning Review Semantics & Whole-Transaction Atomicity (Zero Schema Bump)**
> - **Status split:** Hard errors (`enforce="error"`, `TL_NOTE_LEAK`, `XU003`, `TAG_NESTING_ERROR`, `SOURCE_DRIFT`, etc.) set `ok=False`, `gate5_status="hard_reject"`, `translations.status="FLAGGED"`, and are **unwaivable**. Unacknowledged `enforce="warning"` hits set `ok=True`, `gate5_status="soft_flag"`, `soft_flags=[...]`, hold imported/revalidated rows at **`DRAFT`** (never auto-promoted to `REVIEWED`, even under `--promote-clean`), keep `workpacks.status="IMPORTED"` (not `VALIDATED`), block `approve` / `sync-edits` / `export` / `run` / `finish`, and emit the exact 64-hex `receipt_sha256`. `enforce="advisory"` emits into `advisories` only (`gate5_status="pass"`, non-blocking). `enforce="none"` emits nothing.
> - **Receipt storage:** Stored in `meta['warning_review_receipt:<entry_id>']` (`SCHEMA_VERSION = "2"` unchanged), bound via 64-hex SHA-256 over `(receipt_schema_version=1, profile, contract_revision, entry_id, source_sha256, en_sha256, glossary_sha256, glossary_context, warning_digest)`.
> - **Anti-forgery & zero-partial-write atomicity:** External AI response JSON files cannot supply or create receipts. Humans acknowledge specific entries via `--warning-receipt ENTRY_ID=RECEIPT_SHA256` or `--warning-receipts-file <path.json>` (plus optional `--review-reason`) on `validate`, `approve`, and `sync-edits`. Receipts are parsed before `WorkspaceStore` creation, rejected under `v2` profile, and pre-verified across all candidates inside `BEGIN IMMEDIATE` before any DB write; any mismatch, unknown/non-pending `entry_id`, hard-errored target, or corrupted stored receipt raises `WarningReceiptError` (**zero DB writes**, CLI **`exit 5`**).

> [!IMPORTANT]
> **Approved Decision 3 — Fail-Closed `ExportValidationError` & Glossary-Free `v2 approve`**
> - **`export` (`build_export_plans`):** Raises `ExportValidationError` (CLI **`exit 5`**) if **any** planned `literal`, `skill_action_regex`, or `pattern_rule` output fails shared `TL_NOTE_LEAK` / `XU003` / `P2` tag nesting, carries an unacknowledged v3 `warning_review.required == True`, or has malformed/non-object `validation_json` — never silently skipping lines or crashing with raw `JSONDecodeError`.
> - **`v2 approve` compatibility:** Remains glossary-file-optional (preserving `tests/test_glossary_profile_and_readonly.py:1120`) while unconditionally enforcing `SOURCE_DRIFT`, Gate 2 XUAT codec round-trip, placeholder/tag parity, `P2` tag nesting, and shared raw RHS scanning (`TL_NOTE_LEAK` + exact `XU003`). Under `v3-safe-external-1`, `approve` requires the pinned `GlossarySnapshot` + matching v3 workspace snapshot and runs full Gate 1–7 + `AvoidRule` + receipt-bound warning checks. Exit code: **`0`** when `blocked == 0` (including 0-row no-op), **`5`** when `blocked > 0` or receipt verification fails.

> [!IMPORTANT]
> **Approved Decision 4 — DB-Write-Free Standalone & Read-Only `v3 audit`**
> - Under `v3-safe-external-1`, `cli.py` `cmd == "audit"` **never** constructs a writable `WorkspaceStore`:
>   - If `workspace_db_path` does **not** exist, `v3` `audit` creates **zero** DB files and audits `PriconneRe-TL/Text/` standalone using conservative `context="all"`.
>   - If `workspace_db_path` **does** exist, `v3` `audit` runs `require_workspace_snapshot_profile_readonly(...)` (failing closed `exit 4` with zero byte mutation on `v2` DB, corrupt provenance, or mismatched `glossary.sha256`) and reads `entries`/`translations` via `open_workspace_readonly(...)` (`mode=ro&immutable=1` / `mode=ro`, `PRAGMA query_only=ON`, `PRAGMA trusted_schema=OFF`) to supply DB coverage and exact per-key DB `GlossaryContext`s.

---

## Architecture Overview

```mermaid
flowchart TD
    subgraph Leaf["Pure Shared Leaf Module: src/mimi/xuat/rhs_scanner.py"]
        RawScan["scan_raw_xuat_line_rhs(raw_line)\n- skips blank, #, //\n- slices after 1st unescaped '='\n- exact default-Unicode XU003 (12/12 scan vectors)\n- wrap-normalized TL_NOTE_LEAK (9/9 tl-note vectors)"]
        ValScan["scan_translation_rhs(en_text, raw_rhs=None)\n- scans raw en_text + wrap-normalized en_text + raw_rhs\n- catches \\nG_F_1901 & TL\\nNote: & unicode digits"]
        TagNest["validate_rich_tag_nesting(en_text, source_text=None)\n- combined left-to-right Unity + NGUI tokenizer\n- strict LIFO stack when source is well-nested/absent\n- exact open/close sequence fallback if source non-nested\n- preserves independent tag & placeholder reordering"]
    end

    subgraph Gate5["Gate 5 & Receipt Ledger: validator.py + warning_receipts.py"]
        Matcher["RT-04 GlossaryV3Matcher (unchanged)\nmatch_occurrence(jp, context, auth=None)"]
        AvoidEval["evaluate_v3_avoid_rules(en_text, match_res)\n- per-entry AvoidRule isolation (sorted entry_id)\n- NEVER reads flattened MatchedTerm.enforce/avoid\n- Contract §5 boundary + per-entry en/plural_en case check"]
        Tiers["4-Tier Enforcement:\n- error -> hard_reject (ERROR, unwaivable)\n- warning -> soft_flag + WARNING (receipt-bound)\n- advisory -> ADVISORY (pass, non-blocking)\n- none -> skip"]
        Receipt["WarningReviewReceipt + WarningReceiptError (exit 5)\nmeta['warning_review_receipt:<entry_id>']\nTwo-phase preflight inside BEGIN IMMEDIATE:\nANY receipt error -> rollback (ZERO DB writes)"]
        Matcher --> AvoidEval --> Tiers
        Tiers -->|"warning"| Receipt
    end

    subgraph Consumers["All 7 Reuse Sites"]
        C1["import (v3 UNLOCKED)\nsoft_flag -> DRAFT + pack IMPORTED\n(external JSON cannot forge receipts)"]
        C2["validate (v3 UNLOCKED)\n--warning-receipt / --warning-receipts-file\nzero-write abort on receipt error"]
        C3["approve (v3 UNLOCKED)\nexit 0 if blocked==0, exit 5 if blocked>0 or receipt err;\nfull Gate 1-7 on v3; glossary-free RHS/tag/drift on v2"]
        C4["audit (v3 UNLOCKED, DB-write-free)\nraw-line + decoded RHS, tag nesting,\nv3 AvoidRule with RO DB context lookup"]
        C5["seed (v3 HELD -> RT-07)\nshared RHS + tag nesting guard on v2/lib"]
        C6["sync-edits (v3 HELD -> RT-07)\nstrict UTF-8, raw-line RHS, tag nesting,\nv3 AvoidRule + two-phase receipt preflight on lib"]
        C7["export (v3 HELD -> RT-07)\nExportValidationError (exit 5) on RHS, tag nesting,\nunacked warning_review, or malformed validation_json"]
    end

    Leaf --> Gate5
    Gate5 --> C1 & C2 & C3 & C4 & C6
    Leaf --> C5 & C7
```

---

## Proposed Changes

### Unchanged Files (Hard Isolation Boundary — Zero Modifications in RT-06)

- `src/mimi/db/schema.sql` (`SCHEMA_VERSION = "2"` unchanged)
- `src/mimi/db/store.py` (untouched; uses existing `meta`, `translations.validation_json`, `ProtectedTranslationError`)
- `src/mimi/extract/glossary_v3.py`, `glossary_v3_display.py`, `glossary_v3_coverage.py`, `glossary_v3_candidates.py`, `glossary_v3_matcher.py` (RT-01..RT-04 locked; `AvoidRule` and `GlossaryV3Matcher` consumed directly)
- `src/mimi/workpack/v3_batching.py`, `src/mimi/workpack/splitter.py`, `src/mimi/workpack/binding.py` (RT-04/RT-05 locked; `binding.py` helpers reused via import)
- `src/mimi/xuat/ownership.py`, `src/mimi/xuat/archiver.py`, `src/mimi/xuat/simulator.py`, `src/mimi/xuat/codec.py`, `src/mimi/xuat/patterns.py`, `src/mimi/xuat/lookup_forms.py` (RT-07 owns shared-key `ownership.py`, crash-recoverable `archiver.py`, and staged-delete `simulator.py`)
- `config/*`

---

### Component 1: Shared Raw XUnity RHS Scanner & `P2` Rich-Text Tag Nesting Validator

#### [NEW] [rhs_scanner.py](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/ad7151e6203d4c46a6d4530e444564b58e350afc/src/mimi/xuat/rhs_scanner.py) *(new file)*

Pure stdlib leaf module (zero DB / zero `workpack` imports — eliminates circular dependencies across `workpack/`, `xuat/`, and `audit/`):

1. **Contract §5 Exact Regexes:**
   ```python
   # Contract §5: Python Unicode word/space semantics, re.IGNORECASE, literal ASCII colon.
   TL_NOTE_LEAK_RE = re.compile(r"\bTL\s*Note\s*:", re.IGNORECASE)

   # Contract §4/§5 wrap normalization (inspection copy only; never rewrites stored text).
   WRAP_NORMALIZE_RE = re.compile(r"\\n|\r\n|\r|\n")

   # Contract §5 exact XU003 leak scanner: default Python Unicode semantics, NO IGNORECASE, NO ASCII.
   XU003_LEAK_RE = re.compile(
       r"\[\[[Gg]_[^\]]*\]\]|\[\[[Gg]_|"
       r"(?<![A-Za-z0-9_])[Gg]_[A-Za-z]+_\d{4,}(?::[A-Za-z0-9_]+)?(?![A-Za-z0-9_])"
   )
   ```
2. **Exact Raw XUnity Line RHS Scanner (`scan_raw_xuat_line_rhs`):**
   - Exact odd-backslash `_is_escaped(text, idx)` parity with pinned `.github/scripts/validate_xunity.py:314-329`.
   - `find_first_unescaped_equals(line: str) -> int`: returns `-1` if blank or `line.lstrip()` starts with `#` or `//`, else index of first unescaped ASCII `=`.
   - `scan_raw_xuat_line_rhs(raw_line: str) -> RawRhsScanResult`:
     - If `eq_idx == -1`: returns empty `RawRhsScanResult(is_mapping=False, raw_rhs="", xu003_matches=(), tl_note_matches=())`.
     - Slices `raw_rhs = raw_line[eq_idx + 1:]`.
     - Runs `XU003_LEAK_RE.finditer(raw_rhs)` verbatim (12/12 `conformance_vectors.json` `op="scan"` parity).
     - Runs `TL_NOTE_LEAK_RE.finditer(WRAP_NORMALIZE_RE.sub(" ", raw_rhs))` (9/9 `tl-note-*` parity).
3. **Decoded/Verifier RHS Scanner (`scan_translation_rhs`):**
   - `scan_translation_rhs(en_text: str, *, raw_rhs: str | None = None) -> TranslationRhsScanResult`:
     - Computes `norm_en = WRAP_NORMALIZE_RE.sub(" ", en_text)`.
     - Collects `tl_note_matches` on `norm_en` (and wrap-normalized `raw_rhs` if supplied, deduplicated).
     - Collects `xu003_matches` on `en_text`, `norm_en`, and optional `raw_rhs` (deduplicated).
     - Exposes `has_tl_note`, `has_xu003`, `has_any`.
4. **Source-Aware `P2` Rich-Text Tag Nesting Validator (`validate_rich_tag_nesting`):**
   - Single combined left-to-right regex tokenizing Unity and NGUI tags in exact character order:
     - Unity tags: `</?(color|b|i|size|material|quad|rub)((?:=|%3D)[^<>]+)?>` (case-insensitive); `<quad...>` is void; closing tags with attributes (`</color=#FF0000>`) are rejected immediately; paired tags push/pop `("unity", name.lower())`.
     - NGUI tags: `[RRGGBB]`/`[RRGGBBAA]` ↔ `[-]` (`("ngui", "color")`); `[b|i|u|s|sub|sup|c]` ↔ `[/...]`; `[rub:...]`/`[url=...]`/`[size=...]` ↔ `[/rub]`/`[/url]`/`[/size]`.
   - **Source-aware rule:**
     - If `source_text is None`: require strict LIFO nesting on `en_text`.
     - If `source_text` is LIFO well-nested (standard case): require strict LIFO nesting on `en_text` (rejects `</b>Text<b>`, `<b><i>Text</b></i>`, `[-]Text[FF0000]`, `[/b]Text[b]`, `<b>[i]Text</b>[/i]`, unclosed `<color=...>`; allows reordered independent well-nested spans `<color=#00FF00>{1}</color> ... <color=#FF0000>{0}</color>` and valid `<i><b>...</b></i>`).
     - If `source_text` itself is non-nested (e.g. quirky DB string `[FF0000]Title` with no `[-]`): accept `en_text` iff `en_ok is True` OR `en_sig == src_sig` (exact open/close tag sequence preserved).

#### [MODIFY] [xuat/\_\_init\_\_.py](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/ad7151e6203d4c46a6d4530e444564b58e350afc/src/mimi/xuat/__init__.py)
- Re-export `TL_NOTE_LEAK_RE`, `XU003_LEAK_RE`, `WRAP_NORMALIZE_RE`, `scan_raw_xuat_line_rhs`, `scan_translation_rhs`, `validate_rich_tag_nesting`, `ExportValidationError`, `ExportValidationViolation`.

---

### Component 2: Zero-Schema-Bump Receipt-Bound Warning Review Ledger

#### [NEW] [warning_receipts.py](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/ad7151e6203d4c46a6d4530e444564b58e350afc/src/mimi/workpack/warning_receipts.py) *(new file)*

Reuses `canonical_json_bytes`, `compute_binding_sha256`, `is_sha256_hex`, and `parse_json_unique_object` from `src/mimi/workpack/binding.py` (`SCHEMA_VERSION = "2"` untouched):

```python
WARNING_RECEIPT_SCHEMA_VERSION = 1
WARNING_RECEIPT_META_PREFIX = "warning_review_receipt:"
MAX_RECEIPTS_FILE_BYTES = 4 * 1024 * 1024


class WarningReceiptError(ValueError):
    """Raised when a supplied or stored warning review receipt is malformed, mismatched, or invalid."""


@dataclass(frozen=True, slots=True)
class WarningAvoidHit:
    glossary_entry_id: int
    avoid_literal: str
    recommended_en: str
    matched_text: str
    en_span: tuple[int, int]

    def to_canonical_dict(self) -> dict[str, Any]:
        return {
            "glossary_entry_id": self.glossary_entry_id,
            "avoid_literal": self.avoid_literal,
            "enforce": "warning",
            "recommended_en": self.recommended_en,
            "matched_text": self.matched_text,
            "en_span": [self.en_span[0], self.en_span[1]],
        }


@dataclass(frozen=True, slots=True)
class WarningReviewReceipt:
    receipt_schema_version: int
    receipt_sha256: str
    profile: str
    contract_revision: int
    entry_id: str
    source_sha256: str
    en_sha256: str
    glossary_sha256: str
    glossary_context: str
    warning_digest: str
    warnings: tuple[dict[str, Any], ...]
    reviewer: str
    reason: str
    reviewed_at: str
```

Key functions & fail-closed invariants:
1. `compute_warning_digest(hits: Sequence[WarningAvoidHit]) -> str`: sorts deterministically by `(glossary_entry_id, avoid_literal, en_span[0], en_span[1], matched_text)` and hashes `canonical_json_bytes(...)`.
2. `compute_warning_receipt_sha256(*, profile, contract_revision, entry_id, source_sha256, en_sha256, glossary_sha256, glossary_context, warning_digest) -> str`: hashes the exact 9-field binding object.
3. `load_warning_review_receipt(conn, entry_id) -> WarningReviewReceipt | None`: reads `meta['warning_review_receipt:<entry_id>']`; parses with `parse_json_unique_object`; validates exact field types (rejecting `bool` as `int`, invalid 64-hex hashes, mismatched `entry_id`, or `receipt_sha256 != recomputed_sha256`); raises `WarningReceiptError` on corrupted stored records.
4. `save_warning_review_receipt(conn, receipt)`: upserts `meta['warning_review_receipt:<entry_id>']` inside an active `BEGIN IMMEDIATE` transaction only after live verification succeeds.
5. `verify_warning_review_receipt(receipt, **live_fields) -> bool`: verifies `receipt_schema_version == 1`, exact match of `receipt_sha256` AND all 8 bound live fields.
6. `parse_cli_warning_receipts(inline_specs, receipts_file, *, default_reviewer="human", default_reason="Reviewed via CLI") -> dict[str, tuple[str, str, str]]`:
   - Raises `WarningReceiptError` on malformed `ENTRY_ID=SHA256`, non-64-hex hash, duplicate `entry_id` with conflicting hash, missing/oversized (>4 MiB)/invalid-UTF-8/duplicate-key `--warning-receipts-file`, or invalid item schema.
   - Executed in `cli.main()` **before** constructing `WorkspaceStore`.

---

### Component 3: Full `v3-safe-external-1` Gate 5, `P2` Tag Nesting & Safe Approval Engine

#### [MODIFY] [validator.py](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/ad7151e6203d4c46a6d4530e444564b58e350afc/src/mimi/workpack/validator.py)

1. **Dataclass Extensions (100% v2 backwards-compatible):**
   - `ValidationFinding`: add optional `details: dict[str, Any] | None = None`; include `"details"` in `to_dict()` only when not `None`.
   - `ValidationResult`: add `soft_flags`, `advisories`, `gate5_status = "pass"`, `warning_review = None`, and `@property def is_clean_for_promotion(self) -> bool: return self.ok and not self.soft_flags`.
2. **Exact Contract §5 Per-Entry `AvoidRule` Evaluator (Shared with `auditor.py`):**
   - `_compile_v3_avoid_pattern(literal, *, en, plural_en) -> tuple[re.Pattern[str], bool]`: asymmetric boundary `(?<![A-Za-z0-9'\u2019])LITERAL(?![A-Za-z0-9])`, `re.IGNORECASE` unless ignore-case matches `en` or `plural_en`, then case-sensitive (`flags=0`).
   - `evaluate_v3_avoid_rules(en_text, match_result) -> V3AvoidEvaluation`:
     - Inspects `norm_en = WRAP_NORMALIZE_RE.sub(" ", en_text)`.
     - Deduplicates `AvoidRule`s by `rule.entry_id` in sorted order across `match_result.matched_terms`; **never** reads flattened `MatchedTerm.enforce` / `MatchedTerm.avoid`.
     - Skips `rule.enforce == "none"`; maps `error` → `error_findings`, `warning` → `warning_findings` + `warning_hits`, `advisory` → `advisory_findings`.
     - Populates `details` (`glossary_entry_id`, `enforce`, `jp`, `recommended_en`, `avoid_literal`, `matched_text`, `en_span`, `source_spans`, `case_sensitive`).
3. **Updated `validate_translation(...)` (Minimal `entry` Dict Safe + Preserves Custom `v2` Patterns):**
   - Additive optional kwargs: `matcher: GlossaryV3Matcher | None = None`, `glossary_context: GlossaryContext | None = None`, `warning_receipt: WarningReviewReceipt | None = None`, `accept_receipt_sha256: str | None = None`.
   - **Minimal `entry` dict safety (Delta 1):**
     ```python
     entry_id = str(entry.get("entry_id") or "")
     source_table = str(entry.get("source_table") or "")
     field_path = str(entry.get("field_path") or "")
     category = str(entry.get("category") or "")
     occ_context = (
         glossary_context
         if glossary_context is not None
         else resolve_v3_entry_context(source_table, field_path, category)
     )
     ```
     Skip `load_warning_review_receipt(store.conn, entry_id)` when `not entry_id`.
   - **Gate 2:** Captures escaped `ev` (`raw_rhs`) on successful round-trip.
   - **Gate 3 (Both `v2` & `v3`):** Runs `validate_rich_tag_nesting(cleaned_en, source_text=jp)` → `ValidationFinding(3, "TAG_NESTING_ERROR", "ERROR", detail)`.
   - **Gate 5 (`v2` — Delta 3 custom pattern preservation):**
     - Runs shared `rhs_res = scan_translation_rhs(cleaned_en, raw_rhs=escaped_rhs)`:
       - Emits `TL_NOTE_LEAK` (`ERROR`, using custom `fpat.reason` if defined in `glossary.forbidden_rhs_patterns`, else default reason) and/or `XU003_TOKEN_LEAK` (`ERROR`).
     - Evaluates every `fpat` in `glossary.forbidden_rhs_patterns` against both `cleaned_en` and `norm_en`; skips appending only if `(5, fpat.rule_id)` was already emitted above — preserving 100% of custom non-`TL_NOTE_LEAK` `v2` patterns with zero duplicate `TL_NOTE_LEAK` entries.
     - Existing `v2` `GlossaryEntry` avoid loop remains intact.
   - **Gate 5 (`v3`):**
     - Runs shared `scan_translation_rhs(cleaned_en, raw_rhs=escaped_rhs)` (`TL_NOTE_LEAK` + exact `XU003`).
     - Runs `active_matcher.match_occurrence(jp, context=occ_context, authorized_entity_ids=None, is_regex_line=False)` (catching `GlossaryV3Error` as Gate 5 `ERROR` `GLOSSARY_V3_<CODE>`).
     - Runs `evaluate_v3_avoid_rules(cleaned_en, match_res)`.
     - On non-empty `warning_hits`, computes `warning_digest` & `live_receipt_sha256`; checks stored receipt (failing closed via `WarningReceiptError` if stored receipt is corrupted) and/or `accept_receipt_sha256`. Hard errors (`errors` non-empty) can **never** be waived; unacknowledged warnings append to `soft_flags` with `warning_review["required"] = True`.
     - Computes `gate5_status`: `"hard_reject"` if any Gate 5 error, else `"soft_flag"` if `soft_flags`, else `"pass"`.
4. **New `approve_translations(...)` Function (Two-Phase Preflight, Zero Partial Writes on Receipt Error):**
   ```python
   def approve_translations(
       *,
       store: WorkspaceStore,
       categories: list[str] | None = None,
       include_draft: bool = False,
       glossary: GlossaryBundle | GlossarySnapshot | None = None,
       val_config: ValidationConfig | None = None,
       accept_warning_receipts: Mapping[str, tuple[str, str, str]] | None = None,
   ) -> dict[str, Any]:
   ```
   - Rejects non-empty `accept_warning_receipts` when `not isinstance(glossary, GlossarySnapshot)` with `WarningReceiptError` (**zero DB writes**).
   - Inside a single `BEGIN IMMEDIATE` transaction:
     - **Phase 1 (Read-Only Preflight over ALL candidates):**
       - Evaluates every candidate row (`SOURCE_DRIFT`, Gate 2 codec, placeholder/tag parity, `P2` tag nesting, shared `scan_translation_rhs`; plus full `validate_translation` with prebuilt `GlossaryV3Matcher` when `GlossarySnapshot`).
       - Verifies every entry in `accept_warning_receipts`: if any supplied `entry_id` is not among candidates, has no pending `warning_review`, has any hard error (`not vres.ok`), or mismatches `live_receipt_sha256` → **raises `WarningReceiptError`** (transaction rolls back: **zero DB writes**!).
       - Separates clean promotable rows, newly verified `WarningReviewReceipt` objects to persist, and blocked rows (`blocked_details` with `entry_id`, `reasons`, and `required_receipt_sha256`).
     - **Phase 2 (Atomic Apply):**
       - Persists verified `WarningReviewReceipt`s via `save_warning_review_receipt`, records `translation_history`, and updates clean rows to `status = 'APPROVED'` (preserving `origin` and `origin_ref`).
   - Returns `{"approved": int, "blocked": int, "receipts_recorded": int, "blocked_details": [...]}`.

---

### Component 4: Importer, Pipeline & Workspace Env Updates

#### [MODIFY] [importer.py](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/ad7151e6203d4c46a6d4530e444564b58e350afc/src/mimi/workpack/importer.py)
- Add `entries_soft_flagged: int = 0` to `ImportResult` and `ImportResult.to_dict()`.
- Reuse one `GlossaryV3Matcher(glossary)` per `import_responses()` call when `is_v3`.
- External response files never pass `accept_receipt_sha256` (`None`).
- Route `vres.soft_flags` (when `vres.ok` is True) to `status = "DRAFT"` (never `REVIEWED`, even with `promote_clean=True`), increment `entries_soft_flagged`, set `all_clean = False` (so `workpacks.status` stays `"IMPORTED"`).

#### [MODIFY] [pipeline.py](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/ad7151e6203d4c46a6d4530e444564b58e350afc/src/mimi/runner/pipeline.py)
- Keep `require_v2_runtime_profile` / `require_v2_workspace_snapshot` (held for RT-07).
- Add `or imp_res.entries_soft_flagged > 0` to pre-export stop checks in `run_full_pipeline` and `run_finish_pipeline`.

#### [MODIFY] [env\_builder.py](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/ad7151e6203d4c46a6d4530e444564b58e350afc/src/mimi/workpack/env_builder.py)
- Update `_v3_agents_md_content`, `_v3_parallel_web_ai_guide`, and `_v3_autonomous_agent_prompt` for the RT-06 boundary (4 newly unlocked offline commands; 7 RT-07 held commands).

#### [MODIFY] [workpack/\_\_init\_\_.py](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/ad7151e6203d4c46a6d4530e444564b58e350afc/src/mimi/workpack/__init__.py)
- Re-export `approve_translations`, `evaluate_v3_avoid_rules`, `WarningAvoidHit`, `WarningReviewReceipt`, `WarningReceiptError`, `compute_warning_digest`, `compute_warning_receipt_sha256`, `load_warning_review_receipt`, `save_warning_review_receipt`, `verify_warning_review_receipt`, `parse_cli_warning_receipts`.

---

### Component 5: Shared Reuse in `seed`, `sync-edits`, `audit`, and `export`

#### [MODIFY] [seeder.py](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/ad7151e6203d4c46a6d4530e444564b58e350afc/src/mimi/xuat/seeder.py)
- Add additive `skipped_rhs_guard: int = 0` and `skipped_tag_nesting: int = 0` to `SeedResult`.
- Before seeding any candidate `(decoded_jp, en_val)`: run `scan_translation_rhs(en_val)`, `escape_xuat_field` + `scan_raw_xuat_line_rhs(f"{ek}={ev}")`, and `validate_rich_tag_nesting(en_val, source_text=decoded_jp)`.

#### [MODIFY] [indexer.py](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/ad7151e6203d4c46a6d4530e444564b58e350afc/src/mimi/xuat/indexer.py)
- Widen `sync_manual_edits` to accept `glossary: GlossaryBundle | GlossarySnapshot | None = None` and `accept_warning_receipts: Mapping[str, tuple[str, str, str]] | None = None` (rejecting non-empty receipts when `not isinstance(glossary, GlossarySnapshot)` via `WarningReceiptError`).
- Strict UTF-8 decoding (`raw_bytes.decode("utf-8-sig")`; block file on `UnicodeDecodeError`).
- Scan **every** physical line in modified managed files with `scan_raw_xuat_line_rhs(raw_line)`.
- Run `scan_translation_rhs` + `validate_rich_tag_nesting` even when `glossary is None`.
- When `glossary` is `GlossarySnapshot`: prebuild one `GlossaryV3Matcher`, pre-verify all supplied `accept_warning_receipts` across staged updates before writing (raising `WarningReceiptError` with zero DB writes on any mismatch/orphan/hard-errored receipt!), block files on `not vres.ok` or unacknowledged `vres.soft_flags`, and persist verified receipts inside the `BEGIN IMMEDIATE` transaction.

#### [MODIFY] [auditor.py](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/ad7151e6203d4c46a6d4530e444564b58e350afc/src/mimi/audit/auditor.py) & [reporter.py](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/ad7151e6203d4c46a6d4530e444564b58e350afc/src/mimi/audit/reporter.py)
- Widen `audit_priconnere_tl` to accept `glossary: GlossaryBundle | GlossarySnapshot` and optional `ro_conn: sqlite3.Connection | None = None`.
- Run `scan_raw_xuat_line_rhs(raw_line)` on every physical mapping line (`entry`, `regex`, and malformed lines containing `=`) + `scan_translation_rhs(val)` on decoded entries (deduplicated per line/code) → emits `XU003_TOKEN_LEAK` and `TL_NOTE_LEAK` (`ERROR`).
- Replace naive `len(opens) != len(closes)` with `validate_rich_tag_nesting(val, source_text=key)` → emits `UNBALANCED_TAGS` (`ERROR`).
- When `isinstance(glossary, GlossarySnapshot)`: prebuild one `GlossaryV3Matcher`, resolve DB-backed contexts per `key_collapsed_sha` from `store.conn` or `ro_conn` (else `("all",)`), evaluate `evaluate_v3_avoid_rules` (`error` → `ERROR`, `warning` → `WARNING`, `advisory` → `INFO`, `none` → skip), and catch `GlossaryV3Error` as `GLOSSARY_V3_SOURCE_REJECTED` (`ERROR`).
- In `reporter.py`: add `"XU003_TOKEN_LEAK"` to `emit_audit_fix_workpacks` actionable categories and use backtick-escaped dynamic Markdown fencing for `.prompt.md`.

#### [MODIFY] [exporter.py](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/ad7151e6203d4c46a6d4530e444564b58e350afc/src/mimi/xuat/exporter.py)
- Add `ExportValidationViolation` dataclass and `ExportValidationError(RuntimeError)`.
- In `build_export_plans(...)` (leaving `ownership.py` untouched!):
  1. Batch-read `validation_json` for all planned `entry_ids`:
     - Parse strictly with `parse_json_unique_object` (allowing `""` / `"{}"` as empty; failing closed with `MALFORMED_VALIDATION_JSON` on invalid JSON, duplicate keys, non-object JSON, or malformed `warning_review` structure/types).
     - Flag `warning_review.required is True and warning_review.acknowledged is not True` as `UNACKNOWLEDGED_WARNING_REVIEW`.
  2. For every planned `literal`, `skill_action_regex`, and `pattern_rule` line: run `scan_translation_rhs`, `scan_raw_xuat_line_rhs`, and `validate_rich_tag_nesting`.
  3. Raise `ExportValidationError(violations)` **before** writing any staged or applied file.

---

### Component 6: Read-Only Workspace Helper, Exact RT-06 CLI Dispatch & `README.md` Sync

#### [MODIFY] [glossary\_sync.py](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/ad7151e6203d4c46a6d4530e444564b58e350afc/src/mimi/extract/glossary_sync.py) & [extract/\_\_init\_\_.py](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/ad7151e6203d4c46a6d4530e444564b58e350afc/src/mimi/extract/__init__.py)
- Extract reusable `@contextmanager def open_workspace_readonly(db_path: Path)` (`mode=ro&immutable=1` on closed DBs or `mode=ro` with active `-wal`/`-journal`, `PRAGMA query_only=ON`, `PRAGMA trusted_schema=OFF`), shared by `inspect_workspace_snapshot_readonly` and DB-write-free `v3` `audit`.
- Update `require_v2_runtime_profile()` error message for the RT-06 boundary (7 held commands pending RT-07).

#### [MODIFY] [cli.py](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/ad7151e6203d4c46a6d4530e444564b58e350afc/src/mimi/cli.py)
- Command classification sets:
  ```python
  _DUAL_PROFILE_OFFLINE_COMMANDS = frozenset({"split", "env-init", "import", "validate", "approve", "audit"})
  _V3_HELD_RT07_GLOSSARY_COMMANDS = frozenset({"sync-edits", "run", "finish"})
  _V3_HELD_RT07_NO_GLOSSARY_COMMANDS = frozenset({"index-tl", "seed", "export", "effective-map"})
  _GLOSSARY_INDEPENDENT_PROFILE_CHECKED_COMMANDS = frozenset({"status"})
  _RECOVERY_COMMANDS = frozenset({"undo"})
  ```
- Parse `--warning-receipt`, `--warning-receipts-file`, `--review-reason` (added to `validate`, `approve`, `sync-edits`) **before** opening `WorkspaceStore` (failing closed with `WarningReceiptError` → `exit 5` and zero DB creation/mutation on bad flags or when supplied under `v2`).
- Pre-`WorkspaceStore` read-only checks:
  - `v3` `env-init`: unchanged (DB-write-free).
  - `v3` `audit`: completely DB-write-free (standalone zero-DB-creation when `workspace_db_path` absent; read-only snapshot check + `open_workspace_readonly` when present).
  - `v3` `split`, `import`, `validate`, `approve`: require existing extracted `v3` workspace matching `glossary.sha256` via `require_workspace_snapshot_profile_readonly(...)` before `WorkspaceStore`.
  - `v2` `approve`: glossary-file-optional (`glossary=None` passed to `approve_translations`), non-v3 workspace check if file exists.
- **`cmd == "validate"` two-phase transaction:**
  - Inside `BEGIN IMMEDIATE`, pre-evaluates all selected rows (reusing one `GlossaryV3Matcher` when `v3`), validates all supplied `--warning-receipt`s before writing (raising `WarningReceiptError` with zero DB writes on any mismatch/orphan/non-pending/hard-errored receipt!), then persists verified receipts and upserts all rows (preserving `APPROVED` & `STALE` and `tl_source_sha256`, routing unacknowledged `soft_flags` to `DRAFT`).
  - Emits `checked`, `passed`, `soft_flagged`, `flagged`, `advisories`, `receipts_recorded`, `pending_warning_receipts`; returns `0` iff `flagged == 0 and soft_flagged == 0`, else `5`.
- **`cmd == "approve"` exit code:** Calls `approve_translations(...)`, emits result payload, returns **`0`** when `res["blocked"] == 0` (including 0-row no-op), **`5`** when `res["blocked"] > 0` (and **`5`** on `WarningReceiptError`).
- **`cli.main()` exception handlers:** Catch `ExportValidationError` → `exit 5` (`EXPORT_VALIDATION_ERROR`) and `WarningReceiptError` → `exit 5` (`WARNING_RECEIPT_ERROR`).

#### [MODIFY] [README.md](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/ad7151e6203d4c46a6d4530e444564b58e350afc/README.md)
- Concise sync of the `v3-safe-external-1` profile section (around lines 65–66) documenting the RT-06 boundary: read-only `validate-glossary`, `extract`, snapshot-bound `split`, DB-write-free `env-init`, `import`, `validate`, `approve` (including receipt-bound `--warning-receipt` / `--warning-receipts-file`), and DB-write-free `audit` (plus `status` / `undo`), while the remaining 7 commands (`index-tl`, `seed`, `sync-edits`, `export`, `effective-map`, `run`, `finish`) remain held (`exit 4`) pending RT-07.

---

## Verification Plan

### Lean Test Architecture

- **[MODIFY] `tests/conftest.py`**: Add a compact shared v3 glossary helper/fixture (`make_v3_glossary_dict` + `write_v3_glossary` / `v3_glossary_factory`) so RT-06 tests stay lean and never duplicate 10-slot honorific dicts (working cleanly under `pyproject.toml`'s `pythonpath = ["src"]`).
- **[NEW] `tests/test_rhs_scanner_and_tag_nesting.py`**:
  - All **12/12** upstream Contract §5 `op="scan"` vectors (`xu003-token`..`xu003-escaped-equals`, incl. `xu003-literal-wrap` = 0 raw / 1 verifier, `xu003-kelvin` = 0, `xu003-unicode-digit` = 1).
  - All **9/9** upstream `tl-note-*` vectors (`normal`, `joined`, `tab`, `nbsp`, `unicode-left`, `underscore`, `wide-colon`, `wrap`, `cr`).
  - Source-aware `P2` rich-text tag nesting suite (Unity + NGUI LIFO failures `</b>Text<b>`, `<b><i>Text</b></i>`, `[-]Text[FF0000]`, `[/b]Text[b]`, `</color=#FF0000>`, unclosed `<color=...>`; valid `<quad>`, reordered independent spans + placeholders, and non-nested legacy source parity).
- **[NEW] `tests/test_workpack_rt06_gate5_and_receipts.py`** (lean, reusing `conftest` v3 glossary factory):
  - Contract §5 `avoid-*` vectors (`error`/`warning`/`advisory`/`none`, literal escape, asymmetric boundaries, right apostrophe, `en` & `plural_en` case-sensitivity, wrap-normalized & stuttered avoids).
  - Per-entry `AvoidRule` isolation across same-EN alias & canonical entry with opposite severities (zero cross-escalation), unauthorized `context_gated` abstentions, runtime conflicts, `GlossaryV3Error` fail-closed handling, minimal `entry` dict without `source_table`/`field_path`, and custom non-`TL_NOTE_LEAK` `v2` `forbidden_rhs_patterns`.
  - Receipt-bound warning review lifecycle: `import --promote-clean` holds `warning` at `DRAFT` + `IMPORTED`; AI response cannot forge receipts; `approve`/`validate` `--warning-receipt` exact match persists & promotes; whole-transaction zero-write abort (`exit 5`) on malformed, orphan, mismatched, v2-profile, corrupted-stored, or hard-error receipts; automatic invalidation on JP/EN/glossary/context/warning-set drift.
  - 7-site reuse matrix (`import`, `validate`, `seed`, `sync-edits`, `approve`, `audit`, `export`) covering `TL_NOTE_LEAK`, exact `XU003`, `P2` tag nesting, `ExportValidationError` (including malformed `validation_json` and unacked `warning_review`), strict UTF-8 in `sync-edits`, and DB-write-free `v3 audit` (standalone zero-DB-creation + read-only byte-identical `mimi.db` + DB-backed contexts).
  - End-to-end `v3` CLI flow (`extract` → `split` → `env-init` → `import` → `validate` → `approve` → `audit`), absent-workspace non-creation checks, and 7 RT-07 held commands (`exit 4`).
- **[MODIFY] `tests/test_glossary_profile_and_readonly.py`**:
  - Update `test_blocked_v3_commands_reject_before_workspace_creation` from the 11 RT-05 commands to the 7 RT-07 held commands; keep `v2 approve` without glossary file (`line 1120`) green.

---

### Gate A — Smart Agent Post-Coding Gate (Stop-After-Coding)

During core implementation, the Smart Agent runs **only** a single syntax compilation check on touched `.py` files, publishes one concise handoff report to `ImaterialC/A`, and **stops** (no `pytest`, no `ruff`, no native MasterDB smoke):

```powershell
# Run from D:\Leave-it-to-Mimi on touched .py files ONLY
py -3.12 -m py_compile src/mimi/xuat/rhs_scanner.py src/mimi/workpack/warning_receipts.py src/mimi/workpack/validator.py src/mimi/workpack/importer.py src/mimi/workpack/env_builder.py src/mimi/workpack/__init__.py src/mimi/xuat/seeder.py src/mimi/xuat/indexer.py src/mimi/xuat/exporter.py src/mimi/xuat/__init__.py src/mimi/audit/auditor.py src/mimi/audit/reporter.py src/mimi/extract/glossary_sync.py src/mimi/extract/__init__.py src/mimi/runner/pipeline.py src/mimi/cli.py tests/conftest.py tests/test_rhs_scanner_and_tag_nesting.py tests/test_workpack_rt06_gate5_and_receipts.py tests/test_glossary_profile_and_readonly.py
```

---

### Gate B — Chores Agent Verification Gate (Real-Program First)

Executed by the Chores Agent after Smart Agent handoff:

1. **Static Lint & Full Offline Pytest:**
   ```powershell
   py -3.12 -m ruff check --no-cache src tests
   py -3.12 -m pytest -q -ra
   ```
2. **Hygiene & Locked-Boundary Check:**
   - Verify `git diff --stat` confirms zero edits to `schema.sql`, `store.py`, `glossary_v3*.py`, `v3_batching.py`, `splitter.py`, `binding.py`, `ownership.py`, `archiver.py`, `simulator.py`, `codec.py`, `config/*`.
   - Verify zero occurrences of the forbidden legacy-naming substring across all tracked/touched repository files.
3. **Native Windows Read-Only Smoke (Disposable Temp Workspace & Temp `MIMI_REPORTS_DIR`):**
   - Inputs (strictly read-only): MasterDB `5cbca361`, pinned `03b6abce` glossary (`86e14702`), and read-only `C:\[Gacha]\PriconneRe-TL`.
   - Isolate `MIMI_REPORTS_DIR` and `workspace_db_path` inside a disposable temp directory.
   - Verify:
     - `v3` `extract` → `split` → `env-init` → `import` → `validate` → `approve` → `audit` (confirming identical `mimi.db` SHA-256 before/after `env-init` and `audit`, and clean `audit_report.json`/`audit_report.md` output).
     - Standalone `v3 audit` against an absent `workspace_db_path` returns `rc == 0` with zero DB creation.
     - All **7 RT-07 held commands** (`index-tl`, `seed`, `sync-edits`, `export --dry-run`, `effective-map`, `run --backend prepare`, `finish`) return `exit 4` (`GLOSSARY_PROFILE_ERROR`) with zero DB creation on absent workspace.
