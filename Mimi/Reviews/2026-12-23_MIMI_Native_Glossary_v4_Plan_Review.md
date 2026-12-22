# Lead Plan Review — Native Canonical Glossary v4 Integration Plan (Rev 3 — READY)

- **Reviewer:** Lead Project AI (`ImaterialC/Leave-it-to-Mimi`)
- **Date:** 2026-12-23
- **Approved Artifact (Rev 3):** [`Mimi/Plans/2026-12-23_MIMI_Native_Glossary_v4_Integration_Plan.md`](https://github.com/ImaterialC/A/blob/10737b55a6c39db2fbb3dbd75a073432d32c0a47/Mimi/Plans/2026-12-23_MIMI_Native_Glossary_v4_Integration_Plan.md) (`10737b55a6c39db2fbb3dbd75a073432d32c0a47`, superseding Rev 2 `28c3176c` and Rev 1 `2434dc06`)
- **Upstream Baseline:** `ImaterialC/PriconneRe-TL` `master` @ `b3b12dedc33a9ba6d0c340cfe92c627c94198b7f` (v4 tree @ `52cec857`)
- **Mimi Baseline:** `ImaterialC/Leave-it-to-Mimi` `main` @ `62b33dc5135a29876789a653679554215f7bcf72` (+ Phase 0 Hard Delete / Reset commit)
- **Verdict:** **READY** — No material unresolved architectural risks. Approved to proceed starting with Phase 1 (strictly additive `src/mimi/glossary/`) after Phase 0 clean `main` pre-check.

---

## Rev 3 Sign-Off Verification

All 4 locked owner decisions (Q1–Q4) and all 5 technical review concerns from Rev 2 (`96d860a7`) are cleanly resolved:

1. **Q1 (`global_masterdb.py`):** 100% of approved Global `20230330` categories preserved; logged spelling normalization isolated strictly inside `import-global` with zero prose replacement in `Assignment`, `fix_name`, or worker pipelines.
2. **Q2 (Phase 0 Reset commit):** Clean `main` pre-check gates Phase 1 kickoff. *(Note: `ImaterialC/Leave-it-to-Mimi` remote `main` is still at `62b33dc5` as of this sign-off — verify/push local Reset commit before Phase 1 coding.)*
3. **Q3 (Agent-scoped `[[1]]` wire aliasing):** `packs/`, ZIP, and GitHub stay on canonical `[[G_...]]`; Agent Protocol v2.1 aliases `[[1]]..[[K]]`, persists `aliases` in `pending_batch` (hashed into the 8-hex batch token for crash/retry recovery), expands deterministically to `[[G_...]]` before checkpoints, and gates Phase 4 on literal-name leakage `<= 2%`.
4. **Q4 (Full per-turn `["speakers", ...]`):** `spk_ref` delta dropped; full active speaker profiles emitted on every turn for compaction safety.
5. **Deterministic mechanical normalizer (`worker.py step`):** Cleanly bounded to non-protected segments with critical guardrails — katakana `ー` (`U+30FC`) untouched, `★` adjacent to digits (`★6`/`★3`) excluded, dialogue-only flair skipping tags/already-present flair, and `[[ 1 ]]` trimmed only for active expected slot aliases (never repairing canonical `[[G_...]]`).
6. **Zero mid-migration breakage & schema verified:** Confirmed `config/extraction_schema.json:173-206` already extracts `use_type`, `target_unit_id`, `trigger`, and `time` (`SCHEMA_VERSION = "2"` unchanged). Legacy v2/v3 modules stay intact through Phase 2 and are deleted only at the end of Phase 3 once all callers (`runner/pipeline.py`, `workpack/env_builder.py`, `ops/`, `workpack/`, `skill/`, `audit/`, `xuat/`, `cli.py`) are cut over.
7. **Pilot cohort corrected:** `103001` verified as **Ninon (`1095`)**; `106601` = Inori (`1058`).

---

## Execution Contract Reminder (Phases 1 → 4)

- Execute phase-by-phase (Phase 1 -> verify -> Phase 2 -> verify -> Phase 3 -> verify -> Phase 4 pilot on clean `PriconneRe-TL@b3b12ded` worktree).
- Smart Agent stops after core coding + `py_compile` at each phase boundary and hands off full `pytest`, `ruff`, conformance/parity runs, and live smoke checks to Chores Agent.
- Bulk rollout remains **HOLD** until Phase 4 live-AI translation review, `validate_xunity.py`, and glossary-independent `mimi undo` pass cleanly.
