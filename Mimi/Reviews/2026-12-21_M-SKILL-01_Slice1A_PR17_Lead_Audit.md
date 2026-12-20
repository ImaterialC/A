# Lead Exact-Head Audit — M-SKILL-01 Slice 1A (PR #17)

- **Date:** 2026-12-21
- **Reviewer:** Mimi Lead Project AI
- **PR:** `ImaterialC/Leave-it-to-Mimi#17` (`feat/m-skill-01-slice1a` -> `main`)
- **Base -> Head:** `bfb2f7110eef8c5c7faec05551d867419d9bfd46` -> `b2a1b0a8dba17dfd48a0061f85c8ba075c8db5e9` (10 files, `+3,478 / -0`)
- **Verification Evidence Audited:** `ImaterialC/A@b5e529decfd9a370f3ea42ad0460a9fd03574246` (`Mimi/Reports/2026-12-21_M-SKILL-01_Slice1A_Verification.md`)
- **Verdict:** **PASS — HARD GATE SATISFIED, APPROVED FOR SQUASH-MERGE**

---

## 1. Exact-Head 10-File Audit Summary

All 10 files at `b2a1b0a8dba17dfd48a0061f85c8ba075c8db5e9` were inspected directly line-by-line against `ImaterialC/A@2880271b` and Mimi's hard core invariants:

| Area / File | Audit Result | Notes |
|---|---|---|
| `src/mimi/cli.py` (+41) | **PASS** | `cmd == "skill"` dispatched strictly before `WorkspaceStore` opens and independent of `v2`/`v3` glossary locks; `cmd in ("extract", "run")` guarded pre-`WorkspaceStore` via `guard_ordinary_extract_against_extended_skill_db()`; structured exit-`3` handlers for `ExtendedSkillDbExtractGuardError` and `SkillProvenanceError`. |
| `src/mimi/extract/extractor.py` (+2) | **PASS** | `assert_no_extended_skill_columns()` called right after `open_readonly_sqlite`, protecting direct Python callers of `extract_derived_db()`. |
| `src/mimi/extract/readonly.py` (+33) | **PASS** | Existing `load_kyouka_provenance()` untouched; additive `load_full_kyouka_provenance()` surfaces parse diagnostics explicitly. |
| `src/mimi/skill/provenance.py` (+544) | **PASS** | Checks `unavailable_columns` before stale-schema classification (`SPARSE_ANCHOR_UNAVAILABLE` vs `STALE_FIVE_SLOT_DB`); scopes `unmapped_column_census[*].other == []` strictly to `unit_skill_data`; respects optional `unit_skill_data_rf`; treats `.meta.json` as advisory and `cdb_master_provenance.json` as authoritative; `resolve_safe_skill_output_dir()` blocks `PriconneRe-TL`, repo `src/`/`tests/`/`config/`, symlinks, and source DB dirs; atomic `fsync` + `os.replace` writes; per-file `manifest_stamp()`. |
| `src/mimi/skill/assembly.py` (+349) | **PASS** | CR-preserving `decode_skill_action_text()`; verified `apply_skill_text_store_plate_rule()` wired directly into `assemble_skill_popup()`; dual `initial` + `retry` lookup hashes preserved; retry-bail (`※`, `[`) + unsupported brace scanner (`{1+}`, `{foo}`, unmatched `{`/`}`) trigger `HELD`; occurrence-scoped non-aliased capture allocation. |
| `src/mimi/skill/inventory.py` (+873) | **PASS** | Exact `PlayableEvidence.is_playable(..., has_comment=...)` predicate; deterministic `CANONICAL_UNIT_SKILL_SLOTS`; coalesced `rf_paths` with BFS cycle guard; strict numeric `action_1..20` ordering; `depend_action_*` metadata-only; `level_up_disp` kept separate; skill-level numeric fields serialized + hashed in `content_sha256`; corpus-wide dual-form collision index (`initial` & `retry`) with cast-time & param divergence signals; folded playable + full-table census. |
| `src/mimi/skill/reconstruct.py` (+605) | **PASS** | Explicitly labeled `python_re_reference_parity_only` (no `.NET` overclaim); resilient prefix-anchored lookup logging `observed_line_no`/`line_shifted`; constant-folding helper strictly isolated; dual unequal scaling sets (`1001..` / `2001..`); all 4 Akari (Angel) `113701` invariants verified. |
| `src/mimi/skill/cli.py` (+161) & `__init__.py` (+59) | **PASS** | Clean `inventory | preview | verify-refs` subcommands (no `stage` stub); strictly read-only `preview`; consolidated `skill_inventory.json` and `ref_reconstruction.json`. |
| `tests/test_m_skill_01_slice1a.py` (+811) | **PASS** | 9 high-signal offline parametrized invariant tests covering provenance error taxonomy, F-01 pre-`WorkspaceStore` guard, playable comment gating, shuffled columns/duplicates/gaps/depend exclusion, RF coalescing/cycles, plate rule/CR/LF/unsupported braces, dual-form collisions, shifted-line reconstruction, and `--out-dir` protection. |

---

## 2. Hard Gate & Invariants Verification

- **Python 3.12 stdlib-only / `$0` API budget:** PASS (zero third-party runtime imports).
- **`SCHEMA_VERSION = "2"` / `v2` default / glossary-independent `undo`:** PASS (untouched).
- **Zero `_legacy` literal / zero copyrighted JP dumps / zero untracked leaks:** PASS.
- **Exact-head automated & live empirical proof (`b2a1b0a8`):**
  - `ruff check --no-cache src tests`: **PASS**
  - `pytest -q`: **PASS** (`309 passed`)
  - Live `skill inventory` / `skill preview --unit 113701` / `skill verify-refs` against `19d7c6d4...` + `PriconneRe-TL@4f1d8d28`: **PASS** (`12/12` + `4/4` Akari, `0` missing rows, `0` RF cycles, `0` held)
  - Negative safety checks (`.bak` stale DB, F-01 `extract` zero-DB-creation, `--out-dir` inside `PriconneRe-TL`): **PASS** (all exit `3`)
  - `data/mimi.db` untouched (absent); MasterDB SHA-256 unchanged, zero sidecars: **PASS**

### Minor Non-Blocking Observations (No Action Required in Slice 1A)
- `reconstruct.py::summarize_ref_result()` is currently an unused convenience helper (harmless; can be pruned or reused later).
- `generated_at_utc` in `manifest_stamp()` varies across runs while `content_sha256` and lookup hashes remain strictly deterministic.

---

## 3. Next Gate (Mandatory Before Coding Slice 1B)

**Pre-1B Live-Game Popup Trace Gate (Manual):** Capture live PC-client trace (`PriconneTLFixup.dll` `1.7.0.0` + `PriconneSkillTLFixup.dll` `1.3.0.0` + XUAT `5.6.1.0`) confirming:
1. A skill with **exactly 2 visible actions** (`counter <= 2` plate flush: single lookup vs two separate UILabels).
2. Raw `_detailTextList` tuples (presence/position of `スキル効果` header and whether Unity dynamically injects `\n`/`U+3000`).
3. Exact Harmony re-entry behavior in `SkillTranslationPatch.Prefix` (initial vs LF-stripped retry vs both).
4. Record trace + game/plugin versions in `ImaterialC/A` (`Mimi/Reports/`).
