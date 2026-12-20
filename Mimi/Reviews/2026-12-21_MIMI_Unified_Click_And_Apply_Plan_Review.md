# Lead Plan Review — Unified Click-and-Apply Implementation Plan (Rev 2)

- **Date:** 2026-12-21
- **Reviewer:** Lead Project AI
- **Target Plan:** `Mimi/Plans/2026-12-21_MIMI_Unified_Click_And_Apply_Implementation_Plan.md` (`ImaterialC/A@2c313f92d726d2bbed70d9ab76b650dddccee8fa`)
- **Baseline:** `ImaterialC/Leave-it-to-Mimi` `main` @ `769e0fff8c037bff474923d51a99e8777c376ca9`
- **Verdict:** **`READY`**

## Audit Summary

Rev 2 cleanly incorporates every owner simplification and resolves all previously flagged technical risks without overengineering:

1. **Zero Unmanaged File Inspection / Retirement:** Auto-sync and auto-apply never run `index_priconnere_tl()` or `seed`, never scan or modify files outside `0_MasterDB/` (`retire_duplicates="none"`, `skip_unmanaged_scan=True`), and queue legacy `SEEDED` rows as unprocessed Mimi delta.
2. **Unified Ordinary + Skill Effects UX & Per-Character Files:** `mimi.bat` Option `1` asks only Worker Mode (`Agent` / `ZIP` / `GitHub`), dispatches one unified run with homogeneous typed packs (`pack_type: "ordinary"` | `"skill_effects"` — good pushback avoiding mixed JSON schemas), and writes ordinary literals + compiled `r:"^...$"=` skill rules into the same `0_MasterDB/Units/<Unit>.txt` and `0_MasterDB/Z_Shared.txt` (eliminating separate `SkillEffects/` orphan complexity).
3. **Balance-Patch-Safe Cold-Reset Bootstrap:** Bootstrapping strictly from `0_MasterDB/` using `// mimi:sk=<group_id>:<sha16>` comment stamps cleanly restores unchanged Mimi work while still detecting hidden DB parameter changes (`STALE` with `prior_en`).
4. **Anti-Wandering & Zero-Token-Waste Worker Controls:** Strict `MODE: TRANSLATION ONLY` fence (< 180 words), job-folder script-hygiene guard (`_check_job_hygiene`), `compile_meta` stripped from `next-pack` stdout, and built-in self-audit inside `worker.py save-pack` / `check_bundle.py` (including glossary hard `avoid` and `.NET` skill regex verification).
5. **Zero-Drift Partial Recovery & Single-Threaded CLI Progress:** Partial Agent recovery closes the dispatch immediately after apply so `verify_pending()` never hits `linked target drift`; `src/mimi/progress.py` is 100% single-threaded stderr-only (zero daemon threads, `--json`-safe).
6. **Hard Invariants Preserved:** Python 3.12 stdlib-only, `SCHEMA_VERSION = "2"`, `config/default_config.json` defaults unchanged, Slice 1B `verify-pilot` pins intact, and glossary-independent LIFO `mimi undo` / `undo --recover` preserved.

## Execution Notes

- Proceed with **Phase 1** first (stop after coding + `py_compile`, then route lint/pytest/real-DB verification to Chores Agent) before advancing to **Phase 2**.
