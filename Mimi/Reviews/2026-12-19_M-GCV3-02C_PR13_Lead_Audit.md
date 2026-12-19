# Lead Exact-Head Audit — M-GCV3-02C (RT-06) / PR #13

- **Date:** 2026-12-20
- **Auditor:** Mimi Lead Project AI
- **Target PR:** `ImaterialC/Leave-it-to-Mimi#13` (`feat/m-gcv3-02c-rt06-gate5-rhs-scanner` -> `main`)
- **Base SHA:** `ad7151e6203d4c46a6d4530e444564b58e350afc`
- **Audited Head SHA:** `6f1d19c80d760f91be87f29e622c19b8c359ca73` (Tree `3888ced7ffd9b4eb38685510b2b2874c1f2b5366`)
- **Verification Evidence:**
  - Startup circular-import fix, Ruff `--no-cache` (exit 0), full pytest (`260 passed`, 0 skipped), native Windows read-only MasterDB (`5cbca361`) + pinned `03b6abce` glossary (`86e14702`) + live read-only `PriconneRe-TL` `v3 audit` smoke (1,818 files / 220,235 entries), and 7 RT-07 held CLI commands (`exit 4`): `ImaterialC/A@02d31edf` (`Mimi/Reports/2026-12-19_M-GCV3-02C_RT06_Verification_And_Publish_R2.md`)
- **Verdict:** **PASS — APPROVED FOR SQUASH-MERGE**

---

## 1. Exact-Head Diff & Boundary Verification

Inspected all 21 files (`18` modified, `3` added; `+2,270 / -355`) directly from `ImaterialC/Leave-it-to-Mimi@6f1d19c80d760f91be87f29e622c19b8c359ca73`:

- **Locked boundaries intact:** `schema.sql` (`SCHEMA_VERSION = "2"`), `store.py`, M-GCV3-01A..01D & RT-04 modules (`glossary_v3*.py`, `v3_batching.py`), `splitter.py`, `binding.py`, `ownership.py`, `archiver.py`, `simulator.py`, `codec.py`, `config/*`, and untracked local `Leave-it-to-Mimi.zip` are 100% untouched.
- **Zero external runtime dependencies:** Stdlib-only Python 3.12 (`rhs_scanner.py`, `warning_review.py`, and all modified modules).
- **Startup circular import resolved:** Eager `.exporter` re-export removed from `src/mimi/xuat/__init__.py`; callers import `ExportValidationError` / `ExportValidationViolation` directly from `mimi.xuat.exporter` matching `ExportConflictError`.
- **CI honesty:** `ImaterialC/Leave-it-to-Mimi` has `0` configured check runs; approval relies strictly on verified local exact-head execution evidence + this direct source audit.

## 2. Invariant-by-Invariant Source Audit

| Invariant / Requirement | Audited Source | Result |
| --- | --- | --- |
| Contract §5 exact `TL_NOTE_LEAK` & default-Unicode `XU003` + raw RHS line scanning (`12/12` scan + `9/9` tl-note vectors) | `src/mimi/xuat/rhs_scanner.py` | **PASS** — odd-backslash `=` parser, default Python Unicode semantics (no `IGNORECASE`/`ASCII` on `XU003`), wrap-normalized `TL_NOTE_LEAK`. |
| Source-aware `P2` rich-text tag nesting incl. live-corpus dual-color NGUI gradients `[RRGGBB,RRGGBB]` & `[rub:...]` | `src/mimi/xuat/rhs_scanner.py` | **PASS** — combined L-to-R Unity + NGUI LIFO stack, void `<quad>`, closing-tag attributes rejected, non-nested legacy source parity; live `PriconneRe-TL` audit confirmed 90 real `UNBALANCED_TAGS` across 220,235 entries without gradient false-positive explosion. |
| Full `v3` Gate 5 per-entry `AvoidRule` isolation (zero cross-entry severity escalation) & minimal `entry` dict safety | `src/mimi/workpack/validator.py` | **PASS** — reads only `mt.avoid_rules` deduplicated by `rule.entry_id`, asymmetric Contract §5 boundary + `en`/`plural_en` case override, safe `.get()` on minimal `entry` dicts, custom `v2` `forbidden_rhs_patterns` preserved. |
| Lean zero-schema-bump warning acknowledgement (`meta['warning_ack:<entry_id>']`, anti-forgery, drift invalidation, stale cleanup) | `src/mimi/workpack/warning_review.py`, `validator.py`, `importer.py`, `cli.py` | **PASS** — 9-field canonical SHA-256 fingerprint, `ack_warnings=False` forced in `import_responses`, unwaivable hard errors, `WarningAckError` (`exit 5`) on corrupted/forged `meta` records, `delete_warning_ack` cleanup when warnings clear. |
| Shared reuse across `import`, `validate`, `approve`, `audit`, `seed`, `sync-edits`, `export` | `importer.py`, `validator.py`, `auditor.py`, `reporter.py`, `seeder.py`, `indexer.py`, `exporter.py`, `pipeline.py` | **PASS** — `ExportValidationError` (`exit 5`) with 500-row chunked SQLite queries and `pattern_rule` safety; strict UTF-8 in `sync_manual_edits`; `APPROVED` preserved in `validate`; DB-write-free `v3 audit` with RO DB context lookup, per-call memo, and multi-context dedup. |
| Exact RT-06 CLI unlock/hold boundary (4 unlocked / 7 held) & DB-write-free `v3 audit` | `src/mimi/cli.py`, `glossary_sync.py`, `env_builder.py`, `README.md` | **PASS** — `import`, `validate`, `approve`, and DB-write-free `audit` unlocked (pre-`WorkspaceStore` read-only checks; `v3` bypasses `load_and_sync_glossary()`; `v2 approve` remains glossary-file-optional); all 7 RT-07 commands exit `4` (`GLOSSARY_PROFILE_ERROR`) with zero DB creation. |

## 3. Non-Blocking Follow-Up Note (For RT-07 Housekeeping)

- `src/mimi/extract/__init__.py` and `src/mimi/workpack/__init__.py` trimmed prior package-level re-exports (`glossary_v3_candidates`, `glossary_v3_matcher`, `binding`, `v3_batching`, `WorkspaceSnapshotInfo`, etc.). All internal modules and all 260 tests import from submodules directly so there is zero runtime or regression impact; optionally restore those top-level convenience re-exports if desired during RT-07.
