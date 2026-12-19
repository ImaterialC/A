# M-GCV3-02C (RT-06) Implementation Plan — Full `v3-safe-external-1` Gate 5 Enforcement, Receipt-Bound Warning Review, Shared RHS/Tag-Nesting Validation & Safe CLI Unlock Boundary

- **Date:** 2026-12-19
- **From:** Antigravity (Plan Mode)
- **To:** Mimi Lead Project AI / Owner
- **Target Repo Baseline:** `ImaterialC/Leave-it-to-Mimi` `main@ad7151e6203d4c46a6d4530e444564b58e350afc` (verified identical tree to PR #12 head `14bff7de6bbda366dca0a9ef22c1c1db7766f678`)
- **Upstream Contract Pin (Read-Only):** `ImaterialC/PriconneRe-TL@03b6abce8c8ccef1a77d24e8d2c662d9525fcb7b` (`docs/glossary/CONTRACT.md` rev 1 §2–§7, `docs/glossary/glossary.json`, `docs/glossary/conformance_vectors.json`, `tools/glossary/glossary_placeholder.py`, `.github/scripts/validate_xunity.py`)
- **Prior Records:**
  - `Mimi/Reviews/2026-12-19_M-GCV3-02B_PR12_Lead_Audit.md` (`ImaterialC/A@44425a2b`)
  - `Mimi/Comms/2026-12-19_M-GCV3-02B_RT05_Integration_Checkpoint.md` (`ImaterialC/A@b94be8d0`)
  - `Mimi/Reviews/2026-12-19_M-GCV3-02A_RT04_Plan_Review.md` (RT-04 → RT-06 `AvoidRule` handoff)
  - `Mimi/20261219_sandbox/README.md` (`P2` tag nesting & Gate 5 audit recommendations)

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

## User Review Required

> [!IMPORTANT]
> **Decision 1 — Exact RT-06 vs. RT-07 CLI Profile Unlock Boundary (4 Unlocked / 7 Held)**
>
> | Group | Commands | `v3-safe-external-1` RT-06 State | Rationale |
> |---|---|---|---|
> | **Prior RT-01..RT-05** | `validate-glossary`, `extract`, `split`, `env-init`, `status`, `undo` | **Enabled** (unchanged) | Pre-existing read-only / extraction / workpack / recovery surface. |
> | **RT-06 Unlock (4)** | **`import`**, **`validate`**, **`approve`**, **`audit`** | **UNLOCKED in RT-06** | Zero writes to `PriconneRe-TL/Text/`. Completes the full offline v3 verify → review/receipt → approve → read-only audit loop. `import`/`validate`/`approve` enforce pre-`WorkspaceStore` read-only snapshot + `glossary.sha256` checks (zero DB creation/mutation on error); `audit` is **completely DB-write-free**. |
> | **RT-07 Hold (7)** | **`index-tl`**, **`seed`**, **`sync-edits`**, **`export`**, **`effective-map`**, **`run`**, **`finish`** | **HELD (`exit 4`) for RT-07** | `export`, `effective-map`, `run`, `finish` directly require RT-07 (`P1 #6` crash recovery, `P1 #9` staged-delete/simulator parity, `P1 #10` 364 shared-key safety). **`seed`** and **`sync-edits`** also intersect `P1 #10` (writing to `entries` shared with RT-03's 1,111–1,112 reserved name rows and 364 overlapping keys; `sync-edits` also requires `0_MasterDB/` managed files from `export`). **`index-tl`** only feeds `seed`/`sync-edits`/`export` and Gate 7 warnings; holding it keeps the entire corpus-bridge/export surface cleanly owned by RT-07. *(Note: `seeder.py`, `indexer.py`, `exporter.py`, and `pipeline.py` ARE upgraded at the library level in RT-06 so v2 gets immediate RHS/tag-nesting protection and RT-07 inherits tested modules.)* |
>
> *Optional alternative:* If you specifically want Gate 7 (`UNMANAGED_DUPLICATE_PRESENT`) warnings active during offline `v3` `import`/`validate` before RT-07, `index-tl` is read-only on `PriconneRe-TL/Text/` and glossary-independent — it could be moved into the RT-06 unlock set with minimal risk. **Recommendation:** Keep the clean 4-unlock / 7-hold boundary so RT-06 owns validation/review/approval/audit and RT-07 owns the entire corpus-bridge + export surface.

> [!IMPORTANT]
> **Decision 2 — Receipt-Bound Warning Review Semantics & CLI Interface (Zero Schema Bump)**
> - **Status split:** Hard errors (`enforce="error"`, `TL_NOTE_LEAK`, `XU003`, `TAG_NESTING_ERROR`, `SOURCE_DRIFT`, etc.) set `ok=False`, `gate5_status="hard_reject"`, `translations.status="FLAGGED"`, and can **never** be waived by a receipt. Unacknowledged `enforce="warning"` hits set `ok=True`, `gate5_status="soft_flag"`, `soft_flags=[...]`, hold imported/revalidated rows at **`DRAFT`** (never auto-promoted to `REVIEWED`, even under `--promote-clean`), keep `workpacks.status="IMPORTED"` (not `VALIDATED`), block `approve` / `sync-edits` / `export` / `run` / `finish`, and emit the exact 64-hex `receipt_sha256` needed for acknowledgement. `enforce="advisory"` emits into `advisories` only (`gate5_status="pass"`, never blocks). `enforce="none"` emits nothing.
> - **Receipt storage:** Stored in `meta['warning_review_receipt:<entry_id>']` (preserving `SCHEMA_VERSION = "2"`), cryptographically bound via SHA-256 over `(receipt_schema_version=1, profile, contract_revision, entry_id, source_sha256, en_sha256, glossary_sha256, glossary_context, warning_digest)`.
> - **Anti-forgery & CLI ergonomics:** External AI response JSON files cannot supply or create receipts. Humans acknowledge specific reviewed entries via repeatable `--warning-receipt ENTRY_ID=RECEIPT_SHA256` or `--warning-receipts-file <path.json>` (plus optional `--review-reason`) on `validate`, `approve`, and `sync-edits`. Mimi recomputes the live `receipt_sha256` and **fails closed** on any hash mismatch or if any hard error exists on that entry.

> [!WARNING]
> **Decision 3 — Fail-Closed `ExportValidationError` in `export` & Glossary-Free `v2 approve` Preservation**
> - **`export` (`build_export_plans`):** Raises a new `ExportValidationError` (CLI exit `5`, mirroring `ExportConflictError`) if **any** planned `literal`, `skill_action_regex`, or `pattern_rule` output fails shared `TL_NOTE_LEAK` / `XU003` / `P2` tag nesting or carries an unacknowledged v3 `warning_review.required == True` in `validation_json` — rather than silently skipping lines (which could trigger unintended orphan pruning).
> - **`v2 approve` compatibility:** Existing regression test `tests/test_glossary_profile_and_readonly.py:1120` verifies that `v2` `approve` succeeds without a `glossary.json` file on disk. Under `v2`, `approve` will remain glossary-file-optional while **unconditionally** enforcing `SOURCE_DRIFT`, Gate 2 XUAT codec round-trip, placeholder/tag parity, `P2` tag nesting, and shared raw RHS scanning (`TL_NOTE_LEAK` + exact `XU003`). Under `v3-safe-external-1`, `approve` **requires** the pinned `GlossarySnapshot` + matching v3 workspace snapshot and runs full Gate 1–7 + `AvoidRule` + receipt-bound warning checks.

> [!NOTE]
> **Decision 4 — DB-Write-Free Standalone & Read-Only `v3` `audit`**
> - Under `v3-safe-external-1`, `cli.py` `cmd == "audit"` **never** constructs a writable `WorkspaceStore`:
>   - If `workspace_db_path` does **not** exist, `v3` `audit` creates **zero** DB files and audits `PriconneRe-TL/Text/` standalone using conservative `context="all"`.
>   - If `workspace_db_path` **does** exist, `v3` `audit` runs `require_workspace_snapshot_profile_readonly(...)` (failing closed `exit 4` with zero byte mutation on `v2` DB, corrupt provenance, or mismatched `glossary.sha256`) and reads `entries`/`translations` through a strictly read-only SQLite connection (`mode=ro&immutable=1` / `mode=ro`, `PRAGMA query_only=ON`, `PRAGMA trusted_schema=OFF`) to supply DB coverage and exact per-key DB `GlossaryContext`s.

---

## Opinions, Criticisms & Engineering Suggestions

1. **Criticism of naive `context="all"` in `v3` `audit` (Contract §3.1 trap):**
   Per `CONTRACT.md` §3 step 1 (*"Invocation `all` is not a wildcard for entries with narrower contexts"*), passing `context="all"` blindly to `GlossaryV3Matcher` skips any glossary entry whose `contexts` is narrower (e.g., `["dialogue"]` or `["ui"]`). By looking up active DB rows by `key_collapsed_sha` via a read-only SQLite connection whenever `mimi.db` exists, `audit` evaluates each DB-backed key under its exact `resolve_v3_entry_context(...)` context(s) and falls back to `"all"` only for unmanaged corpus lines not present in `mimi.db`.
2. **Criticism of per-call `GlossaryV3Matcher` instantiation (performance trap):**
   `validate_translation` is called in tight loops (`import`, `validate`, `approve`, `sync-edits`, `audit`). Re-building `GlossaryV3Matcher(snapshot)` inside every call would re-index all 403+ glossary entries thousands of times. Passing an optional prebuilt `matcher: GlossaryV3Matcher | None = None` (asserting `matcher.snapshot is glossary`, matching `v3_batching.py:394`) keeps `validate_translation` pure/stateless while making batch runs O(1) setup.
3. **Criticism of `extract_rich_tags()` ordering & `auditor.py` naive count check:**
   `text_utils.extract_rich_tags()` runs `UNITY_TAG_RE.finditer()` then `NGUI_TAG_RE.finditer()`, losing relative left-to-right order between Unity and NGUI tags; `auditor.py` checks only `len(opens) != len(closes)` for 4 Unity tags. `rhs_scanner.validate_rich_tag_nesting()` uses a single combined left-to-right tokenizer with a unified LIFO stack while leaving `extract_rich_tags()` untouched so existing `entries.tags_json` values remain 100% compatible.
4. **Criticism of `sync_manual_edits` lossy UTF-8 decoding (`P1 #12` spillover):**
   `src/mimi/xuat/indexer.py:377` still decodes edited managed files with `errors="replace"`, which could silently turn malformed bytes into U+FFFD `` and promote them to `APPROVED`/`human`. Switching `sync_manual_edits` to strict `raw_bytes.decode("utf-8-sig")` (blocking the file on `UnicodeDecodeError`) is a surgical 5-line safety win inside a file RT-06 already modifies.
5. **Criticism of `GlossaryV3Error` propagation inside `validate_translation` / `audit`:**
   If an unmanaged file in `PriconneRe-TL/Text/` contains raw `[[G_` in a JP key or exceeds `MAX_INPUT_CHARS` (32,768), `GlossaryV3Matcher.match_occurrence` raises `GlossaryV3Error`. Letting that bubble uncaught would crash a full-tree `audit` or batch `validate` before reporting other defects. Catching `GlossaryV3Error` inside Gate 5 / `audit` and emitting a hard-reject `ERROR` finding (`GLOSSARY_V3_<CODE>`) fails closed per entry without aborting diagnostics.
6. **Suggestion for `reporter.py` fence hygiene:**
   `emit_audit_fix_workpacks()` currently wraps finding JSON in a static ```` ```json ```` fence (`reporter.py:128`). Escaping backticks and using a dynamic fence (matching RT-04 `render_v3_glossary_prompt_block`) prevents hostile corpus strings containing ```` ``` ```` from breaking out of generated `.prompt.md` files.
7. **Why `seed` and `sync-edits` MUST wait for RT-07 (do not rush):**
   Sandbox evidence measured **364 of 382** reserved name keys overlapping **6,470** eligible non-name rows. Both `seed` (writing `SEEDED` across matching `key_collapsed_sha` without checking `reserved_from_llm_workpack`) and `sync-edits` (propagating `APPROVED`/`human` to every active row sharing `key_collapsed_sha`) directly collide with RT-07's shared-key / deterministic-name resolution policy. Upgrading their shared RHS + tag-nesting + v3 validation code now while holding their v3 CLI dispatch until RT-07 avoids premature data corruption.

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
        Receipt["WarningReviewReceipt\nmeta['warning_review_receipt:<entry_id>']\nSHA-256(profile, rev, entry_id, source_sha,\nen_sha, glossary_sha, context, warning_digest)"]
        Matcher --> AvoidEval --> Tiers
        Tiers -->|"warning"| Receipt
    end

    subgraph Consumers["All 7 Reuse Sites"]
        C1["import (v3 UNLOCKED)\nsoft_flag -> DRAFT + pack IMPORTED\n(external JSON cannot forge receipts)"]
        C2["validate (v3 UNLOCKED)\n--warning-receipt / --warning-receipts-file\nrevalidates & invalidates drifted receipts"]
        C3["approve (v3 UNLOCKED)\nfull Gate 1-7 + receipt check on v3;\nglossary-free RHS/tag/drift guard on v2"]
        C4["audit (v3 UNLOCKED, DB-write-free)\nraw-line + decoded RHS, tag nesting,\nv3 AvoidRule with RO DB context lookup"]
        C5["seed (v3 HELD -> RT-07)\nshared RHS + tag nesting guard on v2/lib"]
        C6["sync-edits (v3 HELD -> RT-07)\nstrict UTF-8, raw-line RHS, tag nesting,\nv3 AvoidRule + receipt check on lib"]
        C7["export (v3 HELD -> RT-07)\nExportValidationError (exit 5) on RHS,\ntag nesting, or unacked warning_review"]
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
     - Runs `XU003_LEAK_RE.finditer(raw_rhs)` verbatim (guarantees 12/12 exact parity with `conformance_vectors.json` `op="scan"`, including `xu003-literal-wrap == 0`, `xu003-kelvin == 0`, `xu003-unicode-digit == 1`, `xu003-unicode-boundary == 1`, `xu003-escaped-equals == 1`).
     - Runs `TL_NOTE_LEAK_RE.finditer(WRAP_NORMALIZE_RE.sub(" ", raw_rhs))` (guarantees 9/9 exact parity with `tl-note-*`).
3. **Decoded/Verifier RHS Scanner (`scan_translation_rhs`):**
   - `scan_translation_rhs(en_text: str, *, raw_rhs: str | None = None) -> TranslationRhsScanResult`:
     - Computes `norm_en = WRAP_NORMALIZE_RE.sub(" ", en_text)`.
     - Collects `tl_note_matches` on `norm_en` (and on wrap-normalized `raw_rhs` if supplied, deduplicated).
     - Collects `xu003_matches` on `en_text`, `norm_en`, and optional `raw_rhs` (deduplicated by matched token & span context).
     - Exposes `has_tl_note`, `has_xu003`, `has_any`.
4. **Source-Aware `P2` Rich-Text Tag Nesting Validator (`validate_rich_tag_nesting`):**
   - Single combined left-to-right regex tokenizing Unity and NGUI tags in exact character order:
     - Unity tags: `</?(color|b|i|size|material|quad|rub)((?:=|%3D)[^<>]+)?>` (case-insensitive).
       - `<quad...>` is self-contained/void (pushed nowhere, never fails stack).
       - Closing tag with attributes (e.g., `</color=#FF0000>`, `</size=20>`) is **immediately invalid** (`Closing tag '</color=...>' must not have attributes`).
       - Opening paired tags push `("unity", name.lower())`; closing paired tags pop matching `("unity", name.lower())`.
     - NGUI tags:
       - `[RRGGBB]` / `[RRGGBBAA]` (6 or 8 hex digits) pushes `("ngui", "color")`; `[-]` pops `("ngui", "color")`.
       - `[b]`, `[i]`, `[u]`, `[s]`, `[sub]`, `[sup]`, `[c]` push `("ngui", name)`; `[/b]`..`[/c]` pop `("ngui", name)`.
       - `[rub:...]`, `[url=...]`, `[size=...]` push `("ngui", kind)`; `[/rub]`, `[/url]`, `[/size]` pop `("ngui", kind)`.
   - **Source-aware rule:**
     - Helper `_check_lifo_nesting(text) -> tuple[bool, str, tuple[tuple[str, str, str], ...]]` returns `(ok, error_detail, ordered_signature)` where each signature item is `(family, name, "open"|"close"|"void")`.
     - If `source_text is None`: return `(en_ok, en_err)`.
     - Run `_check_lifo_nesting(source_text)`:
       - **Case A (source is LIFO well-nested — standard case):** Require `en_ok is True` (rejects `</b>Text<b>`, `<b><i>Text</b></i>`, `[-]Text[FF0000]`, `[/b]Text[b]`, unclosed `<color=...>`, while **allowing** legitimate reordering of independent well-nested spans like `<color=#00FF00>{1}</color> ... <color=#FF0000>{0}</color>` and clean `<i><b>...</b></i>`).
       - **Case B (source itself is non-nested, e.g. quirky DB string `[FF0000]Title` with no `[-]`):** Accept `en_text` iff `en_ok is True` OR `en_sig == src_sig` (exact same open/close tag sequence as source); reject inverted/mutated sequences with `TAG_NESTING_ERROR`.

#### [MODIFY] [xuat/\_\_init\_\_.py](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/ad7151e6203d4c46a6d4530e444564b58e350afc/src/mimi/xuat/__init__.py)
- Re-export `TL_NOTE_LEAK_RE`, `XU003_LEAK_RE`, `WRAP_NORMALIZE_RE`, `scan_raw_xuat_line_rhs`, `scan_translation_rhs`, `validate_rich_tag_nesting`, `ExportValidationError`.

---

### Component 2: Zero-Schema-Bump Receipt-Bound Warning Review Ledger

#### [NEW] [warning_receipts.py](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/ad7151e6203d4c46a6d4530e444564b58e350afc/src/mimi/workpack/warning_receipts.py) *(new file)*

Reuses `canonical_json_bytes`, `compute_binding_sha256`, `is_sha256_hex`, and `parse_json_unique_object` from `src/mimi/workpack/binding.py` (zero duplication, `SCHEMA_VERSION = "2"` untouched):

```python
WARNING_RECEIPT_SCHEMA_VERSION = 1
WARNING_RECEIPT_META_PREFIX = "warning_review_receipt:"
MAX_RECEIPTS_FILE_BYTES = 4 * 1024 * 1024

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

Key functions & invariants:
1. `compute_warning_digest(hits: Sequence[WarningAvoidHit]) -> str`: sorts `hits` deterministically by `(glossary_entry_id, avoid_literal, en_span[0], en_span[1], matched_text)` and hashes `canonical_json_bytes(...)`.
2. `compute_warning_receipt_sha256(*, profile, contract_revision, entry_id, source_sha256, en_sha256, glossary_sha256, glossary_context, warning_digest) -> str`: hashes the exact 9-field binding object.
3. `load_warning_review_receipt(conn, entry_id) -> WarningReviewReceipt | None`: reads `meta['warning_review_receipt:<entry_id>']`, parses with `parse_json_unique_object`, validates exact types (rejects `bool` as `int`, invalid 64-hex hashes, mismatched `entry_id`, or `receipt_sha256 != recomputed_sha256`), failing closed on corrupted stored records.
4. `save_warning_review_receipt(conn, receipt)`: upserts `meta['warning_review_receipt:<entry_id>']` inside an active `BEGIN IMMEDIATE` transaction (replacing an older invalidated receipt for that `entry_id` only after live verification succeeds).
5. `verify_warning_review_receipt(receipt, **live_fields) -> bool`: verifies `receipt_schema_version == 1`, exact match of `receipt_sha256` AND all 8 bound live fields.
6. `parse_cli_warning_receipts(inline_specs, receipts_file, *, default_reviewer="human", default_reason="Reviewed via CLI") -> dict[str, tuple[str, str, str]]`:
   - Parses repeatable `--warning-receipt ENTRY_ID=RECEIPT_SHA256` (strict `=` split, exact 64-hex validation, rejects duplicate `entry_id` with conflicting hash).
   - Parses optional `--warning-receipts-file <path.json>` (max 4 MiB, strict UTF-8, unique JSON keys, list of `{entry_id, receipt_sha256, reason?, reviewer?}` objects).
   - Returns `{entry_id: (receipt_sha256, reviewer, reason)}`.

---

### Component 3: Full `v3-safe-external-1` Gate 5, `P2` Tag Nesting & Safe Approval Engine

#### [MODIFY] [validator.py](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/ad7151e6203d4c46a6d4530e444564b58e350afc/src/mimi/workpack/validator.py)

1. **Dataclass Extensions (100% v2 backwards-compatible):**
   - `ValidationFinding`: add optional `details: dict[str, Any] | None = None`; include `"details"` in `to_dict()` only when `self.details is not None`.
   - `ValidationResult`: add `soft_flags: list[ValidationFinding] = field(default_factory=list)`, `advisories: list[ValidationFinding] = field(default_factory=list)`, `gate5_status: str = "pass"`, `warning_review: dict[str, Any] | None = None`, and:
     ```python
     @property
     def is_clean_for_promotion(self) -> bool:
         return self.ok and not self.soft_flags
     ```
     `to_dict()` emits `ok`, `gate5_status`, `errors`, `warnings`, `soft_flags`, `advisories`, and `warning_review`.
2. **Exact Contract §5 Per-Entry `AvoidRule` Evaluator (Shared with `auditor.py`):**
   ```python
   def _compile_v3_avoid_pattern(literal: str, *, en: str, plural_en: str) -> tuple[re.Pattern[str], bool]:
       pat_ci = re.compile(
           rf"(?<![A-Za-z0-9'\u2019]){re.escape(literal)}(?![A-Za-z0-9])",
           re.IGNORECASE,
       )
       if (en and pat_ci.search(en)) or (plural_en and pat_ci.search(plural_en)):
           return (
               re.compile(rf"(?<![A-Za-z0-9'\u2019]){re.escape(literal)}(?![A-Za-z0-9])", 0),
               True,
           )
       return pat_ci, False
   ```
   - `evaluate_v3_avoid_rules(en_text: str, match_result: OccurrenceMatchResult) -> V3AvoidEvaluation`:
     - Normalizes `norm_en = WRAP_NORMALIZE_RE.sub(" ", en_text)` (read-only inspection copy).
     - Builds a source-span map from `match_result.span_matches` + `match_result.stutter_skips` keyed by `(source_entry_id, resolved_term_id)` for rich diagnostics.
     - Collects all `AvoidRule` objects across `match_result.matched_terms`, deduplicated by `rule.entry_id` and iterated in `sorted(rules_by_id.keys())` order. **Never** reads `term.enforce` or `term.avoid`.
     - Skips `rule.enforce == "none"`.
     - For each non-empty `bad` in `rule.avoid`: compiles `_compile_v3_avoid_pattern(bad, en=rule.en, plural_en=rule.plural_en)`, searches `norm_en`, and classifies:
       - `rule.enforce == "error"` → `error_findings` (`code="GLOSSARY_FORBIDDEN_SPELLING"`, `severity="ERROR"`)
       - `rule.enforce == "warning"` → `warning_findings` (`code="GLOSSARY_FORBIDDEN_SPELLING"`, `severity="WARNING"`) + `warning_hits` (`WarningAvoidHit`)
       - `rule.enforce == "advisory"` → `advisory_findings` (`code="GLOSSARY_AVOID_ADVISORY"`, `severity="ADVISORY"`)
     - Every finding's `details` carries `glossary_entry_id`, `enforce`, `jp`, `recommended_en`, `avoid_literal`, `matched_text`, `en_span`, `source_spans`, `case_sensitive`.
3. **Updated `validate_translation(...)` Signature & Pipeline:**
   - Additive optional kwargs (100% backwards-compatible):
     - `matcher: GlossaryV3Matcher | None = None` (asserts `matcher.snapshot is glossary` if provided)
     - `glossary_context: GlossaryContext | None = None` (defaults to `resolve_v3_entry_context(source_table, field_path, category)`)
     - `warning_receipt: WarningReviewReceipt | None = None` (optional pre-loaded receipt; if `None` and `store is not None`, loads `meta['warning_review_receipt:<entry_id>']` automatically)
     - `accept_receipt_sha256: str | None = None` (optional newly-supplied operator receipt SHA-256 to check against `live_receipt_sha256` without mutating DB inside pure `validate_translation`; callers persist via `save_warning_review_receipt` only when `vres.ok` and matched!)
   - **Gate 2:** Captures escaped `ev` when codec round-trip succeeds (passed as `raw_rhs=ev` to Gate 5 RHS scan).
   - **Gate 3:** After existing `PLACEHOLDER_MISMATCH` and `TAG_MISMATCH` multiset checks, runs `validate_rich_tag_nesting(cleaned_en, source_text=jp)` for **both `v2` and `v3`** → appends `ValidationFinding(3, "TAG_NESTING_ERROR", "ERROR", detail)` on failure.
   - **Gate 5 (Shared RHS Scan for BOTH `v2` and `v3`):**
     - Calls `scan_translation_rhs(cleaned_en, raw_rhs=escaped_rhs)` → emits `TL_NOTE_LEAK` (`ERROR`) and/or `XU003_TOKEN_LEAK` (`ERROR`) uniformly in both `v2` and `v3`. (In `v2`, avoids duplicating `TL_NOTE_LEAK` if `glossary.forbidden_rhs_patterns` also contains `TL_NOTE_LEAK`.)
   - **Gate 5 (`v3` `AvoidRule` + Receipt-Bound Warning Review):**
     - Runs `active_matcher.match_occurrence(jp, context=occ_context, authorized_entity_ids=None, is_regex_line=False)`. Catches `GlossaryV3Error` → emits `ValidationFinding(5, f"GLOSSARY_V3_{exc.code.upper()}", "ERROR", str(exc))`.
     - Runs `evaluate_v3_avoid_rules(cleaned_en, match_res)`:
       - Appends `error_findings` to `errors`, `warning_findings` to `warnings`, `advisory_findings` to `advisories`.
       - If `warning_hits` is non-empty:
         - Computes `warning_digest` and `live_receipt_sha256`.
         - Checks stored `warning_receipt` (or `store` lookup) and/or `accept_receipt_sha256`.
         - If a valid receipt matches `live_receipt_sha256` **AND** `errors` is empty (hard errors are NEVER waivable!):
           - `warning_review = {"required": False, "acknowledged": True, "receipt_sha256": live_receipt_sha256, "warning_digest": warning_digest, "glossary_sha256": glossary.sha256, "glossary_context": occ_context, "warning_count": len(warning_hits)}`.
         - Else:
           - Appends `warning_findings` to `soft_flags`.
           - `warning_review = {"required": True, "acknowledged": False, "receipt_sha256": live_receipt_sha256, "warning_digest": warning_digest, "glossary_sha256": glossary.sha256, "glossary_context": occ_context, "warning_count": len(warning_hits)}`.
       - Computes `gate5_status`: `"hard_reject"` if any Gate 5 error, else `"soft_flag"` if `soft_flags`, else `"pass"`.
4. **New `approve_translations(...)` Function (Replaces Blind SQL in `cli.py`):**
   - Signature:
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
   - Inside a single `BEGIN IMMEDIATE` transaction:
     - Selects all candidate `ACTIVE` rows with `t.status IN ('REVIEWED'[, 'DRAFT'])` (+ optional `category` filter).
     - For each candidate:
       - Always checks `SOURCE_DRIFT` (`t.source_sha256 != e.source_sha256`), Gate 2 XUAT codec round-trip, placeholder/tag parity, `P2` `validate_rich_tag_nesting`, and shared `scan_translation_rhs` (`TL_NOTE_LEAK` + exact `XU003`) — **even when `glossary is None` (`v2` glossary-free CLI compatibility)**.
       - When `isinstance(glossary, GlossarySnapshot)`: runs full `validate_translation(...)` with prebuilt `GlossaryV3Matcher`.
         - If `accept_warning_receipts` supplies an entry for `entry_id`:
           - Rejects if the entry has any hard error (`not vres.ok`) or has no `warning_review` or `supplied_sha != live_receipt_sha256` (fail-closed!).
           - On exact match with zero hard errors: persists `WarningReviewReceipt` via `save_warning_review_receipt` and clears `soft_flags` for this row!
         - Blocks approval if `not vres.ok` or `vres.soft_flags` remains non-empty (records exact `entry_id`, `reasons`, and `required_receipt_sha256` in `blocked_details`).
       - Promotes clean rows (`UPDATE translations SET status = 'APPROVED', validation_json = ..., updated_at = ?` — preserving existing `origin` and `origin_ref`, recording `translation_history` on status transition).
     - Also validates that no orphan/unknown `entry_id` in `accept_warning_receipts` silently mismatched (reports explicit error / fails closed if a supplied receipt did not match any pending warning!).
     - Returns `{"approved": int, "blocked": int, "receipts_recorded": int, "blocked_details": [...]}`.

---

### Component 4: Importer, Pipeline & Workspace Env Updates

#### [MODIFY] [importer.py](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/ad7151e6203d4c46a6d4530e444564b58e350afc/src/mimi/workpack/importer.py)
- Add `entries_soft_flagged: int = 0` to `ImportResult` and `ImportResult.to_dict()`.
- Instantiate ONE `v3_matcher = GlossaryV3Matcher(glossary) if is_v3 else None` per `import_responses()` call and pass `matcher=v3_matcher` to `validate_translation(...)`.
- Ensure external response files can **never** pass `accept_receipt_sha256` (always `None`).
- Exact Gate 5 status routing in Phase 3:
  ```python
  if not vres.ok:
      status = "FLAGGED"
      entries_flagged += 1
      all_clean = False
  elif vres.soft_flags:
      status = "DRAFT"  # Soft-flagged candidate: NEVER auto-promoted to REVIEWED
      entries_soft_flagged += 1
      all_clean = False
  else:
      status = "REVIEWED" if promote_clean else "DRAFT"
      entries_passed += 1
  ```
- Because `all_clean = False` on `vres.soft_flags`, `workpacks.status` stays `"IMPORTED"` (never `"VALIDATED"`) until warnings are resolved or acknowledged via receipt!

#### [MODIFY] [pipeline.py](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/ad7151e6203d4c46a6d4530e444564b58e350afc/src/mimi/runner/pipeline.py)
- Keep `require_v2_runtime_profile` and `require_v2_workspace_snapshot` (both `run` and `finish` remain HELD for RT-07).
- Add `or imp_res.entries_soft_flagged > 0` to the pre-export stop checks in `run_full_pipeline` and `run_finish_pipeline` (defense-in-depth for RT-07).

#### [MODIFY] [env\_builder.py](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/ad7151e6203d4c46a6d4530e444564b58e350afc/src/mimi/workpack/env_builder.py)
- Update `_v3_agents_md_content`, `_v3_parallel_web_ai_guide`, and `_v3_autonomous_agent_prompt` to accurately reflect the RT-06 boundary:
  - Unlocked offline `v3-safe-external-1` commands: `import`, `validate`, `approve`, `audit` (plus `validate-glossary`, `extract`, `split`, `env-init`, `status`, `undo`).
  - Held RT-07 commands (`exit 4`): `index-tl`, `seed`, `sync-edits`, `export`, `effective-map`, `run`, `finish`.

#### [MODIFY] [workpack/\_\_init\_\_.py](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/ad7151e6203d4c46a6d4530e444564b58e350afc/src/mimi/workpack/__init__.py)
- Re-export `approve_translations`, `evaluate_v3_avoid_rules`, `WarningAvoidHit`, `WarningReviewReceipt`, `compute_warning_digest`, `compute_warning_receipt_sha256`, `load_warning_review_receipt`, `save_warning_review_receipt`, `verify_warning_review_receipt`.

---

### Component 5: Shared Reuse in `seed`, `sync-edits`, `audit`, and `export`

#### [MODIFY] [seeder.py](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/ad7151e6203d4c46a6d4530e444564b58e350afc/src/mimi/xuat/seeder.py)
- Add additive fields `skipped_rhs_guard: int = 0` and `skipped_tag_nesting: int = 0` to `SeedResult` (`to_dict()` updated cleanly; existing counters preserved).
- Before seeding any candidate `(decoded_jp, en_val)`:
  1. Run `scan_translation_rhs(en_val)` → if `has_any`, increment `skipped_hazard` & `skipped_rhs_guard` and skip.
  2. Verify `escape_xuat_field(decoded_jp, is_key=True)` & `escape_xuat_field(en_val, is_key=False)` + `scan_raw_xuat_line_rhs(f"{ek}={ev}")` → on `XuatCodecError` or `has_any`, increment `skipped_hazard` & `skipped_rhs_guard` and skip.
  3. Run `validate_rich_tag_nesting(en_val, source_text=decoded_jp)` → if not ok, increment `skipped_placeholder_mismatch` & `skipped_tag_nesting` and skip.

#### [MODIFY] [indexer.py](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/ad7151e6203d4c46a6d4530e444564b58e350afc/src/mimi/xuat/indexer.py)
- Widen `sync_manual_edits` signature:
  - `glossary: GlossaryBundle | GlossarySnapshot | None = None`
  - `accept_warning_receipts: Mapping[str, tuple[str, str, str]] | None = None`
- Replace lossy `raw_bytes.decode("utf-8-sig", errors="replace")` (line 377) with strict `raw_bytes.decode("utf-8-sig")`; on `UnicodeDecodeError`, block the file (`file_blocked = True`) with an explicit UTF-8 error instead of introducing U+FFFD corruption.
- For **every** physical line in modified managed files (including unknown/added literal lines and regex lines):
  - Run `scan_raw_xuat_line_rhs(raw_line)`: on `TL_NOTE_LEAK` or `XU003`, set `file_blocked = True` and append explicit line error to `file_errors`.
- For every modified DB candidate:
  - When `glossary` & `val_config` are supplied: run `validate_translation(...)` (reusing one `GlossaryV3Matcher` if `GlossarySnapshot`); block file on `not vres.ok` OR unacknowledged `vres.soft_flags` (reporting exact `receipt_sha256`!). If a matching receipt was supplied via `accept_warning_receipts` and `vres.ok` is True, persist it via `save_warning_review_receipt` inside the transaction.
  - When `glossary is None` (library callers): STILL run `scan_translation_rhs(dec_val, raw_rhs=raw_val)` and `validate_rich_tag_nesting(dec_val, source_text=candidate["decoded_jp"])`, blocking the file on any failure.

#### [MODIFY] [auditor.py](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/ad7151e6203d4c46a6d4530e444564b58e350afc/src/mimi/audit/auditor.py) & [reporter.py](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/ad7151e6203d4c46a6d4530e444564b58e350afc/src/mimi/audit/reporter.py)
- Widen `audit_priconnere_tl` to accept `glossary: GlossaryBundle | GlossarySnapshot` and optional `ro_conn: sqlite3.Connection | None = None` (so `v3` `audit` runs 100% DB-write-free).
- On every physical line with an unescaped `=` (literal entries, regex lines, and malformed lines with multiple `=`):
  - Run `scan_raw_xuat_line_rhs(raw_line)` → emit `AuditFinding("ERROR", "XU003_TOKEN_LEAK", ...)` and/or `AuditFinding("ERROR", "TL_NOTE_LEAK", ...)`.
- On every decoded literal entry `(key, val)`:
  - Run `scan_translation_rhs(val)` (deduplicated against raw-line findings on the same line/code) so wrap-split `TL\nNote:` and `\nG_F_1901` are also caught.
  - Replace naive `len(opens) != len(closes)` with shared `validate_rich_tag_nesting(val, source_text=key)` → emits `AuditFinding("ERROR", "UNBALANCED_TAGS", ...)`.
  - When `isinstance(glossary, GlossarySnapshot)`:
    - Prebuild one `GlossaryV3Matcher(glossary)` once for the entire audit.
    - If `db_conn` (`store.conn` or `ro_conn`) is available, pre-load a map `{key_collapsed_sha: tuple[GlossaryContext, ...]}` from active `entries` (`source_table`, `field_path`, `category` → `resolve_v3_entry_context`). For each audited entry, match under its DB-resolved contexts (or `("all",)` when the key is not in `mimi.db`).
    - Evaluate per-entry `AvoidRule`s via `evaluate_v3_avoid_rules(val, match_res)` (deduplicating across contexts by `(glossary_entry_id, avoid_literal, enforce)`):
      - `error` → `AuditFinding("ERROR", "GLOSSARY_VIOLATION", ...)`
      - `warning` → `AuditFinding("WARNING", "GLOSSARY_VIOLATION", ...)`
      - `advisory` → `AuditFinding("INFO", "GLOSSARY_VIOLATION", ...)`
      - `none` → skip
    - Catch `GlossaryV3Error` → `AuditFinding("ERROR", "GLOSSARY_V3_SOURCE_REJECTED", ...)`.
- In `reporter.py`:
  - Add `"XU003_TOKEN_LEAK"` to `emit_audit_fix_workpacks` actionable categories.
  - Use backtick-escaped dynamic Markdown fencing in `emit_audit_fix_workpacks` `.prompt.md` output.

#### [MODIFY] [exporter.py](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/ad7151e6203d4c46a6d4530e444564b58e350afc/src/mimi/xuat/exporter.py)
- Add `ExportValidationViolation` dataclass and `ExportValidationError(RuntimeError)` (carrying `violations: list[ExportValidationViolation]`, mirroring `ExportConflictError`).
- In `build_export_plans(...)` (leaving `ownership.py` 100% untouched!):
  1. Batch-read `validation_json` for all `entry_ids` referenced by `ownership_plan.items_by_file` from `translations`; flag any row whose parsed `validation_json.get("warning_review", {}).get("required") is True` and `acknowledged is not True` as `UNACKNOWLEDGED_WARNING_REVIEW`.
  2. For every planned `literal`, `skill_action_regex`, and `pattern_rule` line:
     - Run `scan_translation_rhs(item.en_text)` + `scan_raw_xuat_line_rhs(emitted_line)` → collect `TL_NOTE_LEAK` / `XU003_TOKEN_LEAK` violations.
     - Run `validate_rich_tag_nesting(item.en_text, source_text=item.decoded_jp if item.kind != "pattern_rule" else None)` → collect `TAG_NESTING_ERROR` violations.
  3. If any violations exist, raise `ExportValidationError(violations)` **before** any staging or apply disk write happens.

---

### Component 6: Read-Only Workspace Helper & Exact RT-06 CLI Dispatch Boundary

#### [MODIFY] [glossary\_sync.py](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/ad7151e6203d4c46a6d4530e444564b58e350afc/src/mimi/extract/glossary_sync.py) & [extract/\_\_init\_\_.py](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/ad7151e6203d4c46a6d4530e444564b58e350afc/src/mimi/extract/__init__.py)
- Extract reusable `@contextmanager def open_workspace_readonly(db_path: Path) -> Iterator[sqlite3.Connection]` using `mode=ro&immutable=1` (closed DBs) or `mode=ro` (active `-wal`/`-journal`) + `PRAGMA query_only = ON;` + `PRAGMA trusted_schema = OFF;`, shared by `inspect_workspace_snapshot_readonly` and DB-write-free `v3` `audit`.
- Update `require_v2_runtime_profile()` error message for the RT-06 boundary (10 usable commands; 7 remaining commands held pending RT-07).

#### [MODIFY] [cli.py](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/ad7151e6203d4c46a6d4530e444564b58e350afc/src/mimi/cli.py)
- Update explicit command classification sets:
  ```python
  _DUAL_PROFILE_OFFLINE_COMMANDS = frozenset({"split", "env-init", "import", "validate", "approve", "audit"})
  _V3_HELD_RT07_GLOSSARY_COMMANDS = frozenset({"sync-edits", "run", "finish"})
  _V3_HELD_RT07_NO_GLOSSARY_COMMANDS = frozenset({"index-tl", "seed", "export", "effective-map"})
  _GLOSSARY_INDEPENDENT_PROFILE_CHECKED_COMMANDS = frozenset({"status"})
  _RECOVERY_COMMANDS = frozenset({"undo"})
  ```
- Pre-`WorkspaceStore` read-only checks for `_DUAL_PROFILE_OFFLINE_COMMANDS`:
  - **`v3` `env-init`** (unchanged): requires existing extracted `v3` workspace matching `glossary.sha256`; returns before `WorkspaceStore` (DB-write-free).
  - **`v3` `audit`** (NEW, DB-write-free): if `workspace_db_path.is_file()`, runs `require_workspace_snapshot_profile_readonly(..., expected_profile=GLOSSARY_PROFILE_V3, expected_glossary_sha256=preloaded_v3_snapshot.sha256, require_snapshot=True)` and passes `ro_conn` from `open_workspace_readonly(cfg.workspace_db_path)` to `audit_priconnere_tl`; if `workspace_db_path` does not exist, runs `audit_priconnere_tl(..., store=None, ro_conn=None)` with **zero** DB creation! Never opens `WorkspaceStore`.
  - **`v3` `split`, `import`, `validate`, `approve`**: require existing extracted `v3` workspace matching `glossary.sha256` via `require_workspace_snapshot_profile_readonly(...)` BEFORE `WorkspaceStore` (zero DB creation/mutation on error!).
  - **`v2` `approve`**: skips loading `glossary.json` (preserving `test_glossary_profile_and_readonly.py:1120`), checks non-v3 workspace snapshot read-only if file exists, and delegates to `approve_translations(...)` with `glossary=None`.
- Add CLI arguments to `validate`, `approve`, and `sync-edits`:
  - `--warning-receipt ENTRY_ID=RECEIPT_SHA256` (`action="append"`, repeatable)
  - `--warning-receipts-file <path.json>` (`type=Path`, optional)
  - `--review-reason <text>` (`type=str`, default `"Reviewed via CLI"`)
- Update `cmd == "validate"` state-transition table:
  - Preserves `APPROVED` (no demotion/crash, `allow_overwrite_protected=True`), preserves `STALE` on `SOURCE_DRIFT`, never overwrites `translations.source_sha256`.
  - Reuses one `GlossaryV3Matcher` when `v3`.
  - Persists any exact-matching supplied warning receipt when `vres.ok` is True; fails closed (`exit 5`) if a supplied receipt mismatches or targets a hard-errored row.
  - Routes unacknowledged `vres.soft_flags` to `DRAFT` (never `REVIEWED`), increments `soft_flagged`, emits `pending_warning_receipts`, and returns `exit 5` if `flagged > 0 or soft_flagged > 0`.
- Update `cmd == "import"` for `v3`: passes `preloaded_v3_snapshot` directly to `import_responses(...)` (never calls `load_and_sync_glossary` for `v3`!).
- Handle `ExportValidationError` in `cli.main()` exception handler → emits `{"error": "EXPORT_VALIDATION_ERROR", "message": ..., "violations": [...]}` and returns exit code **`5`**.

---

## Verification Plan

### Automated Tests (Offline, Synthetic, Zero Network / Zero External Runtime Deps)

1. **[NEW] `tests/test_rhs_scanner_and_tag_nesting.py`**
   - **12/12 upstream Contract §5 `op="scan"` vectors** (copied as synthetic test inputs from pinned `conformance_vectors.json` `03b6abce`): `xu003-token`, `xu003-prefix`, `xu003-unknown`, `xu003-unicode-digit`, `xu003-left`, `xu003-short`, `xu003-unicode-boundary`, `xu003-kelvin`, `xu003-literal-wrap` (0 on raw line, 1 on verifier scan!), `xu003-comment`, `xu003-lhs`, `xu003-escaped-equals`.
   - **9/9 upstream `tl-note-*` vectors**: `normal`, `joined`, `tab`, `nbsp`, `unicode-left` (`éTL Note:` = pass), `underscore` (`_TL Note:` = pass), `wide-colon` (`TL Note：` = pass), `wrap` (`TL\nNote:` = reject), `cr` (`TL\rNote:` = reject).
   - **`P2` rich-text tag nesting suite:**
     - Rejects `</b>Text<b>`, `<b><i>Text</b></i>`, `[-]Text[FF0000]`, `[/b]Text[b]`, `<b>[i]Text</b>[/i]`, `</color=#FF0000>`, unclosed `<color=#FF0000>Text`.
     - Accepts valid nested `<b><i>Text</i></b>`, flipped valid `<i><b>Text</b></i>`, `<quad material=1 size=20>Text`, reordered independent spans `<color=#00FF00>{1}</color> and <color=#FF0000>{0}</color>`, and source-matched non-nested legacy source `[FF0000]Title` → `[FF0000]Title` (while rejecting `[FF0000]Title` → `Title[-]`).
2. **[NEW] `tests/test_workpack_rt06_gate5_and_receipts.py`**
   - **Contract §5 `avoid-*` conformance vectors:** `avoid-error` (`hard_reject`, 0 advisories), `avoid-warning` (`soft_flag`, 1 warning), `avoid-advisory` (`pass`, 1 advisory, 0 soft_flags), `avoid-none` (`pass`, 0 hits), `avoid-escape` (`a.b` literal dot vs `axb`), `avoid-literal`, `avoid-boundaries` (`xMage 'Mage ’Mage`), `avoid-right-apostrophe` (`Mage's`), `avoid-case-sensitive` (`Magic` vs `magic`, plus `plural_en` `Knights` vs `knights`), wrap-normalized avoid across `\n` / `\\n` / `\r\n`, and stuttered surface avoid enforcement.
   - **RT-04 → RT-06 per-entry `AvoidRule` isolation (zero cross-escalation):**
     - Canonical `enforce="error"` + same-EN alias `enforce="advisory"` (and opposite direction: canonical `advisory` + alias `error`, plus canonical `warning` + alias `none`): verify each entry's avoid literals trigger **only** their own tier and **never** inherit the sibling's severity.
     - Verify unauthorized `context_gated` abstentions and equal-priority conflicts do **not** trigger Gate 5 avoid findings.
     - Verify `GlossaryV3Error` (raw `[[G_` in JP source or >32K chars) fails closed as Gate 5 `ERROR` without crashing.
   - **Receipt-bound warning review lifecycle & invalidation:**
     - `import --promote-clean` holds `warning` soft-flag at `DRAFT` and `workpacks.status="IMPORTED"`; external AI response JSON cannot forge/inject a receipt.
     - `approve --include-draft` blocks unacknowledged `warning` soft-flag with `rc == 5` and returns required `receipt_sha256`.
     - `validate --warning-receipt <eid>=<sha>` and `approve --include-draft --warning-receipt <eid>=<sha>` accept exact matching receipt, persist `meta['warning_review_receipt:<eid>']`, clear `soft_flags`, and promote cleanly (`rc == 0`).
     - Automatic invalidation on any change to: (a) JP `source_sha256`, (b) `en_text`, (c) `glossary.sha256`, (d) `glossary_context`, or (e) `warning_digest`.
     - Receipt **cannot** waive `enforce="error"`, `TL_NOTE_LEAK`, `XU003_TOKEN_LEAK`, or `TAG_NESTING_ERROR`; mismatched `receipt_sha256` fails closed (`rc == 5`).
   - **Consistent 7-site reuse matrix (`import`, `validate`, `seed`, `sync-edits`, `approve`, `audit`, `export`):**
     - Dedicated test verifying `TL_NOTE_LEAK`, exact default-Unicode `XU003` (including `G_F_１９０１`, `[[g_`, negative `G_K_1901`), and `</b>Text<b>` tag nesting are caught consistently across all 7 pipelines (including `ExportValidationError` exit `5` in `export` before any disk write, strict UTF-8 rejection in `sync-edits`, and `v3` `audit` DB-backed context + per-entry `AvoidRule` + standalone zero-DB-creation + byte-identical existing `mimi.db`).
   - **CLI profile unlock/hold boundary:**
     - End-to-end `v3-safe-external-1` CLI flow: `extract` → `split` → `env-init` → `import` → `validate` → `approve` → `audit` (all `rc == 0` when clean / receipt-acknowledged).
     - Absent workspace check: `import`, `validate`, `approve` return `rc == 4` with zero DB creation; `audit` returns `rc == 0` with zero DB creation; `audit` on `v2` DB or mismatched `glossary.sha256` returns `rc == 4` with identical SHA-256 bytes on `mimi.db`.
     - All **7 RT-07 held commands** (`index-tl`, `seed`, `sync-edits`, `export --dry-run`, `effective-map`, `run --backend prepare`, `finish`) return `rc == 4` (`GLOSSARY_PROFILE_ERROR`) with zero DB creation/mutation.
3. **[MODIFY] `tests/test_glossary_profile_and_readonly.py`**
   - Update `test_blocked_v3_commands_reject_before_workspace_creation` from the 11 RT-05 held commands to the 7 RT-07 held commands, keeping `test_glossary_profile_and_readonly.py:1120` (`v2 approve` without glossary file) green.

### Verification Commands (During Implementation Phase)

```powershell
# 1. Lint (from D:\Leave-it-to-Mimi)
ruff check --no-cache src tests

# 2. Full automated test suite
py -3.12 -m pytest -q -ra

# 3. Native Windows read-only MasterDB & PriconneRe-TL smoke (disposable temp workspace only)
# - Verify v3 extract -> split -> env-init -> import -> validate -> approve -> audit (DB SHA-256 unchanged after audit & env-init)
# - Verify all 7 RT-07 held commands return exit 4 with zero DB creation on absent workspace
```

### Manual Verification (Post-Implementation Review)

- Confirm `git diff --stat` confirms zero edits to `schema.sql`, `store.py`, `glossary_v3*.py`, `v3_batching.py`, `splitter.py`, `binding.py`, `ownership.py`, `archiver.py`, `simulator.py`, `codec.py`, `config/*`.
- Inspect generated `audit_report.md` and `audit_report.json` under `v3-safe-external-1` against a disposable copy of `PriconneRe-TL/Text/` to confirm clear `XU003_TOKEN_LEAK`, `TL_NOTE_LEAK`, `UNBALANCED_TAGS`, and per-tier `GLOSSARY_VIOLATION` reporting.
