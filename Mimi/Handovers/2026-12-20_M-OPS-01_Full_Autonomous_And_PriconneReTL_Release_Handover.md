# Handover — Leave-it-to-Mimi Full Autonomous Pipeline & PriconneRe-TL Release Plan

- **Date:** 2026-12-20
- **Source Repo:** `D:\Leave-it-to-Mimi` (`ImaterialC/Leave-it-to-Mimi`, base `main` @ `69dbbcf` + local uncommitted hardening changes)
- **Target Release Repo:** `C:\[Gacha]\PriconneRe-TL` (`ImaterialC/PriconneRe-TL`)
- **Upstream DB Repo:** `D:\Kyouka-Asset-Explorer-Beta` (`ImaterialC/Kyouka-Asset-Explorer-Beta`, M-SKILL-01 Slice 0 merged @ `56c68403`, `v1.0.124`)

---

## Copy-Pasteable Handover Block

```text
Resume this session using the context below.

## 1. Overall Goal & Owner Mandate
- Project: Leave-it-to-Mimi (`D:\Leave-it-to-Mimi`, Python 3.12 stdlib-only) -> localizing Princess Connect! Re:Dive directly from Kyouka's derived MasterDB (`D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db`) into `C:\[Gacha]\PriconneRe-TL\src\BepInEx\Translation\en\Text\0_MasterDB\`.
- Owner's explicit end-state goal:
  1. Design a **Plan for Full Autonomous End-to-End Pipeline**: from MasterDB extraction -> autonomous Agent translation -> validation/approval -> **direct apply/release into `PriconneRe-TL`** (replacing/superseding old translations in `PriconneRe-TL` with Mimi-generated translations rather than stopping at `out\xuat\` staging or passively reusing old `SEEDED` lines).
  2. Prepare the **Agent prompt / release execution prompt** for releasing verified Mimi outputs into `PriconneRe-TL`.
  3. Keep M-SKILL-01 (whole-popup skill effects) cleanly tracked as in-progress (do NOT block ordinary full-autonomous planning on it, but make the architecture ready to plug in once Slices 1-3 land).

## 2. Non-Negotiable Owner Preferences & Constraints
- NEVER change interactive Agent `Max packs` default away from `all` (`Enter for all` in `src/mimi/ops/wizard.py:_choose_agent`). The earlier 2-pack run was ONLY an example/pilot; default MUST stay `all`.
- Do NOT overengineer or bloat agent tokens/turns (no `--pretty`, no separate `validate-pack` turn-doubling, no verbose negative word lists in prompts).
- Owner wants Mimi-generated translations to actually replace old translations and land end-to-end in `PriconneRe-TL` (not get stuck in `out\xuat\` or silently skipped because `mimi.bat` option 1 ran `seed` and `split` only packed `UNTRANSLATED,STALE,FLAGGED`).
- Universal Reference Rule: publish substantial plans/reports/handovers to `https://github.com/ImaterialC/A` under `Mimi/` (`d:\A\Mimi\`).
- Preserve existing safety invariants unless owner explicitly authorizes changing them: `SCHEMA_VERSION = "2"`, default `glossary_profile = "v2"` in `config/default_config.json` (active machine uses `local_config.json` with `v3-safe-external-1` and `ops.agent_jobs_dir = "D:/Mimi/jobs"`), glossary-independent undo.

## 3. Verified Current Codebase & Disk State (2026-12-20)
- `D:\Leave-it-to-Mimi` (`main` @ `69dbbcf` + local uncommitted changes across 10 files, `ruff` 0 errors, `test_m_ops_01_dispatch_collect.py` 15/15 passing; full suite 291/291 passed prior to reverting `wizard.py` default back to `all`):
  - `src/mimi/ops/protocol.py`:
    - Added `AGENT_RULES` (eliminates `README_WORKER.md` vs `PROMPT.txt` `binding_sha256` schema contradiction).
    - Fixed `NGUI` regex for dual-color gradients `[RRGGBB,RRGGBB]` / `[RRGGBBAA,RRGGBBAA]`.
    - Added `JP_CHAR` (exact match to `text_utils.JAPANESE_CHAR_RE`), `detect_dummy_translation()`, and `detect_batch_collapse()` (blocks JP leaks, dummy probes like `Simple English` / `Test line` / `Translated: ...`, unjustified identical-line repetition `Part\nPart\nPart`, and mass-duplicate batch collapse; false-positive-safe for genuine repeated JP lines and non-JP `'～♪'`).
    - Adaptive newline rule (`jp_nl == 0 -> en_nl == 0`; `jp_nl > 0 -> en_nl <= jp_nl + 1`, forbids `\n\n\n`).
    - Multi-item error diagnostics (up to 5 items with `item[idx] (<12-char entry_id>): <reason>`).
    - Lean `next`/`next-pack` stdout projection (omits empty `placeholders`/`tags`/`avoid`/`glossary` and redundant `matched_surfaces:[jp]` without altering frozen pack hashes; saves ~13.4% bytes/tokens).
    - O(1) `.worker.counts.json` cache via `os.scandir()` `(name, st_size, st_mtime_ns)` fingerprint (fixes O(N^2) rescan bottleneck; auto-rescans on mismatch/reopen/final).
    - Added `--file <path>` to `save-pack` and `save` with protected-path guard.
  - `src/mimi/ops/manifest.py`: Uses `AGENT_RULES` for `mode == "agent"`.
  - `src/mimi/ops/agent_job.py`: Concise `prompt()` (~20% leaner), bans scripts/loops/dummy text, documents `--file` and stderr `entry_id` repair.
  - `src/mimi/ops/wizard.py`: Reverted back to `Enter for all` on `_choose_agent()` (`Max packs [Enter for all, or number]`).
  - `src/mimi/extract/text_utils.py`, `src/mimi/workpack/validator.py`, `src/mimi/workpack/importer.py`: Synced dual-color `NGUI_TAG_RE`, added `SUSPECT_DUMMY_TRANSLATION` and pack-level `SUSPECT_DUPLICATE_COLLAPSE` defense-in-depth.
  - `tests/conftest.py`, `tests/test_m_ops_01_dispatch_collect.py`, `tests/test_workpack_rt05_snapshot_binding_and_antidrift.py`, `docs/USAGE_GUIDE.md`: Isolated pytest from machine-local `local_config.json` (stops pytest from leaking synthetic folders into `D:\Mimi\jobs\`), added hardening regression tests.
- Current live workspace on disk (`D:\Leave-it-to-Mimi`):
  - Fresh `data/mimi.db` exists from the owner's 2-unit trial (`extract -> index-tl -> seed -> split`), with 8 `APPROVED` rows (Akari `100601` & Akino `103201`: `unit_background.unit_name` + `unit_profile.self_text`), `31,627` `SEEDED` rows from `PriconneRe-TL`.
  - `D:\Mimi\jobs\` currently contains ONLY the clean 2-pack Akari/Akino trial folder (all 11 prior poisoned/leaked folders were deleted cleanly).
  - `D:\Leave-it-to-Mimi\out\xuat\0_MasterDB\` has the 3 staged files from that trial (`Units/Akari_100601.txt`, `Units/Akino_103201.txt`, `Z_Shared.txt`).
  - `C:\[Gacha]\PriconneRe-TL` is UNTOUCHED (no `--apply` run yet).
- Kyouka / M-SKILL-01 status:
  - Kyouka Slice 0 (`PR #179`, `56c68403`, `v1.0.124`, +46 skill columns) is merged in Kyouka, BUT `D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db` on disk is STILL the old 5-slot build (`2026-12-19T20:46:13Z`, SHA-256 `5cbca361`, `skill_data=15`, `skill_action=17`, `unit_skill_data=15`).
  - Mimi M-SKILL-01 Slices 1-3 (`mimi skill` whole-popup compiler, skill worker `job_type`, `SkillEffects/` export) are still in progress / not yet merged in `Leave-it-to-Mimi`.

## 4. Real Gaps & Friction Discovered During Live End-to-End Trial (Must Address in Full-Autonomous Plan)
1. **Unintended `SEEDED` bypass vs Full Replacement Goal:** `mimi.bat` option 1 (`run --backend prepare`) always runs `seed`, marking ~31.6k entries `SEEDED` and `split` defaults to `UNTRANSLATED,STALE,FLAGGED` (skipping `SEEDED`). Furthermore, `export` defaults to `--min-status REVIEWED` (excluding `SEEDED`). For full Mimi-generated replacement of `PriconneRe-TL`, the pipeline needs an explicit clean mode (e.g., no-seed fresh translation OR `split --status UNTRANSLATED,SEEDED`) plus safe duplicate retirement (`--retire-duplicates`) when applying to `PriconneRe-TL`.
2. **`export --category Character` Filter Bug:** In `src/mimi/xuat/ownership.py`, unit-consolidated entries have their `file_meta` / `item.category` rewritten from `Character` to `Units` (or `Shared` in `Z_Shared.txt`). As a result, `mimi export --stage --category Character` matches 0 files (`files_planned: 0`) even when `Character` rows are `APPROVED`! Must fix category filtering in `exporter.py` / `ownership.py` so source categories match properly.
3. **Manual Multi-Step Friction Between `collect` -> `approve` -> `export --apply`:** Currently `collect` always lands `DRAFT`, `mimi.bat` has no one-step review/approve flow, `export --apply` refuses partial `--category`/`--unit` filters, and `pilot_verified_modes` in `default_config.json` is `[]` (requiring `--allow-unverified`).
4. **Global Rule Interference in Worker Sessions:** In the live 2-pack trial, the worker agent produced clean translations (4/4 genuine, 0 junk scripts) but printed a `[HANDOFF: READY FOR TESTING & CHORES]` block referencing `ImaterialC/A` because global Antigravity rules fired inside the worker session. Agent prompts for release/autonomous work should stay cleanly scoped.
5. **Uncommitted Local Hardening Diff:** The 10-file hardening diff in `D:\Leave-it-to-Mimi` still needs final full `pytest` + commit/PR before (or alongside) the next milestone.

## 5. Immediate Next Steps for Receiving AI
1. **Commit/Verify Baseline (if requested by owner):** Confirm full `pytest -q -ra` passes on the reverted `wizard.py` + 10-file hardening diff in `D:\Leave-it-to-Mimi`.
2. **Draft the Full Autonomous End-to-End Plan (publish to `ImaterialC/A` under `Mimi/Plans/`):**
   - Cover the complete autonomous lifecycle: DB extraction (with Kyouka `v1.0.124` rebuild check) -> full-replacement workpack generation (not passively skipping `PriconneRe-TL` lines when owner wants full Mimi generation) -> autonomous Agent translation loop (respecting `Enter = all` default, zero token bloat, anti-sabotage guardrails) -> automated 7-Gate validation & deterministic approval policy -> `effective-map` verification -> direct `--apply` + safe duplicate retirement + reversible undo journal into `C:\[Gacha]\PriconneRe-TL`.
   - Fix the `export --category Character` -> `Units`/`Shared` mismatch bug.
   - Define the clean plug-in seam for M-SKILL-01 Slices 1-3 (still being built separately) so skill effects slot in without redesigning the autonomous release pipeline.
3. **Draft the Agent Prompt for Release into `PriconneRe-TL`:**
   - Provide a concise, zero-fluff, battle-tested execution prompt for the Agent performing end-to-end translation/collection/verification and staged-to-live release into `C:\[Gacha]\PriconneRe-TL` (including strict pre-apply checks, backup/undo verification, zero-secret/zero-corruption guarantees, and clear stop conditions).

## 6. Key References in `ImaterialC/A`
- Hardening Plan (Rev 3): `Mimi/Plans/2026-12-20_M-OPS-01_Agent_Worker_Failure_Diagnosis_And_Hardening_Plan.md`
- Hardening & Cold Reset Report: `Mimi/Reports/2026-12-20_M-OPS-01_Agent_Hardening_And_Cold_Reset_Report.md`
- M-SKILL-01 Plan & Peer Review Synthesis: `Mimi/Plans/2026-12-20_M-SKILL-01_Implementation_Plan.md`, `Mimi/Reviews/2026-12-20_M-SKILL-01_Peer_Review_Synthesis.md`
- Kyouka Slice 0 Merge Report: `Kyouka-Asset-Explorer-Beta/Reports/2026-12-20_M-SKILL-01_Slice_0_Merge_Report.md`
```
