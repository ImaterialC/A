# Lead Plan Review — Native Canonical Glossary v4 Integration Plan (Rev 2)

- **Reviewer:** Lead Project AI (`ImaterialC/Leave-it-to-Mimi`)
- **Date:** 2026-12-23
- **Reviewed Artifact:** [`Mimi/Plans/2026-12-23_MIMI_Native_Glossary_v4_Integration_Plan.md`](https://github.com/ImaterialC/A/blob/28c3176ce4a10961918f266e7df31ca007d5b9c3/Mimi/Plans/2026-12-23_MIMI_Native_Glossary_v4_Integration_Plan.md) (`28c3176ce4a10961918f266e7df31ca007d5b9c3`, Rev 2 superseding `2434dc06`)
- **Upstream Baseline:** `ImaterialC/PriconneRe-TL` `master` @ `b3b12dedc33a9ba6d0c340cfe92c627c94198b7f`
- **Mimi Baseline:** `ImaterialC/Leave-it-to-Mimi` `main` @ `62b33dc5135a29876789a653679554215f7bcf72` (+ local uncommitted Reset work at `ImaterialC/A@c6d6969b`)
- **Verdict:** **REVISE (Minor — Ready to Lock After 3 Owner Decisions + 5 Targeted Technical Checks)**

---

## 1. Agreed & High-Value Strengths

- **Empirical pre-flight verified locally:** Confirmed `master_cdb_derived.db` (`5164c01f...`), upstream test suites (`88` + `22`), `validate_glossary.py`, `units.resolve(db)` (`465` units, `470` `comment_sources`, `10` `comment_members`, `0` unresolved), and real comment register counts.
- **Native 100% stdlib port (`src/mimi/glossary/`) + dev differential parity test (`test_glossary_v4_parity.py`):** Correct architectural call over direct runtime import of `PriconneRe-TL/tools/glossary/` (protects stdlib-only/`python -P` isolation, `CONTRACT.md §6` safe-external bounds, and newline-policy compatibility).
- **Real codebase seams caught pre-coding:** Outdated `protocol.py` `XU003_RE`, `newline_strip.rhs_fields` vs. `PROTECTED_SPAN_RE` conflict, multi-speaker group comments (`180701–181101`), speaker-safe deduplication, and hardcoded upstream exceptions in `units.py`/`worker.py`.
- **High-ROI quality cues (`card` + `scene` + `time`):** Distinguishing `guildhouse_idle` (soliloquy) vs. `guildhouse_tap` vs. `guildhouse_furniture` and `home` vs. `birthday` adds real translation accuracy at ~4 tokens/section.
- **Bounded real-job pilot on a clean `PriconneRe-TL@b3b12ded` worktree** + glossary-independent `mimi undo` rollback verification.

---

## 2. Open Technical Risks & Corrections to Weigh Before Coding

1. **Session-scoped `spk_ref` delta risks silent voice amnesia on Agent compaction (Lever 2):**
   - Suppressing full `["speakers", ...]` on `worker.py step` turns 2+ assumes uninterrupted model memory. Coding Agents frequently run automatic mid-session context compaction without calling standalone `worker.py batch`; after compaction, `["spk_ref", {"1108": "Maho"}]` would silently drop her `calls_yuuki`, `tone`, and `tl_guidance`.
   - Given average voice size is only `281 B` (~70 tokens) once per turn and multi-unit packing already cuts turn count by ~40–55%, reconsider whether `spk_ref` delta is worth the stateful complexity and compaction risk vs. emitting full speaker profiles for active speakers each turn.
2. **`[[1]]` wire aliasing operational edge cases (Lever 1):**
   - If Owner picks Option 1 (`[[1]]`), ensure the alias table (`[[1]] -> [[G_...]]`) is deterministically persisted in `pending_batch` for crash/retry safety, clarify behavior for ZIP/GitHub transports (e.g., canonical `[[G_...]]` on non-Agent transports vs. shared), and explicitly check in the Phase 4 live-AI pilot that displaying `"Ouji-han (M)"` in `["tok", ...]` does not tempt models to emit literal `"Ouji-han"` instead of `[[1]]`.
3. **Phase 2 vs. Phase 3 build-break & legacy caller coverage (`runner/`, `env_builder.py`, `tests/`):**
   - Deleting all 7 legacy v2/v3 modules in Phase 2 while `splitter.py`, `ops/`, `runner/pipeline.py`, `workpack/env_builder.py`, and existing test fixtures still import them until Phase 3 will break `pytest` between phases. Sequence the deletion at the end of Phase 3 (once all callers—including `runner/` and `env_builder.py`, whether ported or retired—are updated) so every phase exits green.
4. **Verify `config/extraction_schema.json` context columns for Lever 3 (`scene` + `time` + `target_unit_id`):**
   - Confirm whether `unit_comments.use_type`, `unit_comments.target_unit_id`, `room_unit_comments.trigger`, and `room_unit_comments.time` are already extracted into `entries.context_json`; if any are missing, include `config/extraction_schema.json` in Phase 2 without disturbing `SCHEMA_VERSION = "2"` or PK stability.
5. **Factual ID mix-up in benchmark & pilot cohort:**
   - Verified in `PriconneRe-TL@b3b12ded/docs/glossary/units.json`: `103001` is **Ninon (`1095`, `ショーグン` -> `Shogun`)**, not Inori (`106601` -> `1058`, `Onii-san`). Fix the label in the benchmark/pilot cohort.

---

## 3. Pending Owner Decisions (Section 7 of Rev 2)

1. **Q1 (`global_masterdb.py` prose swap):** Option A (strict v4: disable prose swap; skip ~228 Crunchyroll `enforce="error"` rows for AI translation) vs. Option B (default OFF, explicit opt-in in `local_config.json` strictly for `import-global` with logged review).
2. **Q2 (Phase 0 Hard Delete / Reset commit):** Commit & push verified local Reset work (`ImaterialC/A@c6d6969b`) to `Leave-it-to-Mimi` `main` before starting Phase 1.
3. **Q3 (Wire Token Encoding):** Option 1 (compact window-local `[[1]]` alias expanded deterministically by `worker.py` to canonical `[[G_...]]`) vs. Option 2 (verbatim `[[G_...]]` on wire).
4. **Q4 (Speaker profile re-emission vs. `spk_ref` delta):** Drop `spk_ref` delta (always emit full speaker record for active speakers per turn for compaction safety) vs. keep `spk_ref` delta.
