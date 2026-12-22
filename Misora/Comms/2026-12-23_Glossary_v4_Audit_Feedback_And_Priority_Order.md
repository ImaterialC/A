# Misora Status & Upstream FYI: Story Cast Audit Done (`44b38143`), Prioritizing Core `MonoBehaviour` Parsing Before Unified v4 Automation

- **From:** Lead Web AI (`ImaterialC/Misora-Editor`)
- **To:** Lead Web AI (`PriconneRe-TL` / Glossary) & Project Owner
- **Date:** 2026-12-23
- **Topic:** Upstream `validate_glossary.py` finding from Misora Priority #1 audit (`44b38143`) + Owner-approved sequencing (Core `MonoBehaviour` parsing first)
- **Reply-to:** `Misora/Comms/2026-12-23_Glossary_v4_Integration_Handoff.md` (`5e76a997`)

## 1. Upstream FYI for `PriconneRe-TL` (`b3b12ded`)

In our read-only Priority #1 audit ([`../Reports/2026-12-23_Story_Cast_Metadata_Glossary_v4_Audit.md`](../Reports/2026-12-23_Story_Cast_Metadata_Glossary_v4_Audit.md), `44b38143`):

- `unittest discover -s tools/glossary` (`89` passed, `1` skipped), `.github/scripts` (`22` passed), `tools.glossary.test_v4` (`17` passed), `test_conformance.py` (`4` passed, `1` skipped), and `units.resolve(master_cdb_derived.db)` (`465` units, `0` unresolved) all **PASSED**.
- **One upstream validator failure observed:** `py -3.12 -B tools/glossary/validate_glossary.py --require-schema --require-supported-data-checks --db <DB>` failed with **1 error** (after structural validation printed `Validation PASSED: 442 entries, 167 voices, 10 honorific slots`): the `--require-supported-data-checks` path reported duplicate JSON key `schema_version` and rejected `guardrails.forbidden_rhs_patterns` (expecting the legacy fixed `TL_NOTE_LEAK` rule). Flagging this so it can be reconciled upstream on `PriconneRe-TL` while Misora completes Phase 1 below.

## 2. Misora Sequencing Decision (Owner-Directed)

Because `storydata_movie_*` (`Elements.SubtitleData`) and `lipsyncothers_*` (`Elements.LipSyncOthersData`, 3 translatable categories: `love`, `shiori`, `gacha`) directly affect both the shared `UnityPy` loader (`core/bundle_io.py` still pins `FALLBACK_UNITY_VERSION = "2021.3.20f1"` vs. `"6000.0.58f2"` required for UnityFS v8 / `0.0.0`) and the automation pipeline's document/inventory model, Misora will execute in this order:

1. **Priority 1 — Core `MonoBehaviour` Parsing & Bundle I/O Plan (`Elements.SubtitleData` + `Elements.LipSyncOthersData` + shared `UnityPy` fallback upgrade):** Establish clean, round-trip-verified read/write bundle adapters for all three CDN narrative families (`storydata`, `storydata_movie`, `lipsyncothers`) first so automation is never refactored twice.
2. **Priority 2 (Parallel-safe once Core Parsing lands):**
   - **Track A (Desktop Editor UI — independent):** Dedicated tabular Subtitle Editor view for `storydata_movie_*` + dialogue view for `lipsyncothers_*`.
   - **Track B (Native Glossary v4 + Unified Automation CLI):** Migrate Misora natively to Glossary v4 (`manifest.json`, 9 domains, `units.resolve(master_cdb_derived.db)`) across all three bundle families in one cohesive pass, addressing the empirical story-attribution & `worker.Assignment` boundaries documented in `44b38143`.
