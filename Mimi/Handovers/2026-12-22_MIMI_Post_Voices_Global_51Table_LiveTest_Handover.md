# Context Handover — Leave-it-to-Mimi (Post-Hardening, Global MasterDB, 51-Table Expansion & Agent Comment Voices)

- **Date:** 2026-12-22 (WIB)
- **Role:** Lead Project AI for `ImaterialC/Leave-it-to-Mimi`
- **Hard Scope Boundary:** Mimi repository ONLY (`ImaterialC/Leave-it-to-Mimi`). Misora architecture/design belongs strictly to Lead Misora; Kyouka changes belong to Lead Kyouka.

---

## 1. Exact Pinned Repository & Local State

| Repo / Artifact | Branch / Ref | Exact SHA / Version | Notes |
|---|---|---|---|
| `ImaterialC/Leave-it-to-Mimi` | `main` | `8379ff12a29760dab07aa3df077eabd4dc274dd3` | Clean, verified (`367 passed`, `ruff` clean on all touched modules) |
| `ImaterialC/Kyouka-Asset-Explorer-Beta` | `main` | `4081ece72e758370e8eae8b380acaa377563bdbb` | v1.0.133 — Master DB adapter expanded to **51 tables** (12 CDB categories) |
| `ImaterialC/PriconneRe-TL` | `master` | `docs/glossary/glossary.json` @ `9148411362259d188983bf0f9f8f3a8ef168495b` (blob `a10b997a`) | Schema v3 (`v3-safe-external-1`), read-only input for Mimi |

### Local Workstation Paths (Windows, Python 3.12 stdlib-only)
- Mimi repo: `D:\Leave-it-to-Mimi`
- Derived MasterDB (51 tables, read-only): `D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db`
- PriconneRe-TL root: `C:\[Gacha]\PriconneRe-TL`
- Glossary v3: `C:\[Gacha]\PriconneRe-TL\docs\glossary\glossary.json`
- Agent jobs root: `D:\Mimi\jobs`
- Global MasterDB (read-only): `D:\Leave-it-to-Mimi\GlobalMasterData\20230330\redive_en_mask.db`
- Same-era Archive JP DB (read-only): `D:\Leave-it-to-Mimi\GlobalMasterData\20230220\redive_jp_mask10025900_CB36.db`

### Key Invariants & Caveats
- Python 3.12 stdlib-only; `SCHEMA_VERSION = "2"`; keep `config/default_config.json` safety defaults untouched (`glossary_profile = "v2"`, `ops.pilot_verified_modes = []`, `ops.agent_jobs_dir = null`).
- Never use `rm -rf` or `mktemp`; preserve all untracked local files (`local_config.json`, `GlobalMasterData/`, etc.).
- **Local config syntax caveat:** The user's `D:\Leave-it-to-Mimi\local_config.json` snippet had a missing comma after `"ops": { "agent_jobs_dir": "D:/Mimi/jobs" }` before `"global_masterdb": { ... }` (`auto_import_on_sync: true`). Verify valid JSON if `mimi.bat` reports a JSON error.
- **Pre-existing non-blocking repo notes (do NOT touch unless asked):**
  - `src/mimi/xuat/exporter.py` has 10 pre-existing ruff `B023` notices and `tests/test_global_masterdb_import.py` has 3 `F401` notices.
  - Commit `cf538e5c` committed 6 large `.rar` archives (~380 MB) to `Leave-it-to-Mimi` `main`; leave untouched unless requested.

---

## 2. Completed & Verified Milestones (Do Not Redo)

1. **Whole-Repo Audit Hardening & `verify-pilot` Cleanup** (`40fc226e903ffe34cbb5df84102f7d1e3ccb046c`)
   - Fixed P1 dead worker glossary-avoid self-audit (`enforce="error"`), raised `WINDOW_SKILL_MAX_ENTRIES = 14`, added crash-idempotent `pending_batch` recovery in `protocol.py`, sliced-pack glossary filtering, self-contained `PROMPT.txt` (eliminated Turn-0 `README_WORKER.md` read), `unit_id` emission in `manifest.py`, unit-boundary `soft_entry_limit` in `splitter.py`, `auto-collect-apply` exit 5 / `--reconcile-missing`, `mimi export` `skill_state_path` parity, strict missing `--config`, `mimi.bat`/`mimi.ps1` UTF-8 + `-P`, retired dead `verify-pilot` (~800 LOC).
   - Report: `ImaterialC/A` `Mimi/Reports/2026-12-21_MIMI_Audit_Cleanup_Verification_Report.md`
2. **Canonical Global MasterDB Import Pipeline** (`046058ea0022c9a11ff38319e43212657977f2d5`)
   - Lean import-then-swap with Global fallback (`src/mimi/extract/global_masterdb.py`), paired with `20230220` archive JP DB for deterministic semantic revamp drift skipping (`184` revamped rows skipped so future Cygames revamps/6★/UE updates remain `STALE` for AI).
   - Excludes character names (`unit_data`/`unit_profile`/`unit_background`/`*_navi_comment`/`caravan_buddy.name`), `skill_data.description`, `skill_action.*`, and `event_story_detail.title` by default.
   - Global-only full-line XUAT attribution comments (`// (global_master.db_20230330)` ONLY; zero `// (mimi)`/`// (human)`/`// (glossary_v3)`, zero inline `//`).
   - Supports `mimi import-global` and optional `global_masterdb.auto_import_on_sync: true` in `auto-sync`.
   - Live dry-run: `14,731` PK hits + `3,345` sibling propagations (`18,076` entries), `validate_xunity.py` PASS.
   - Report: `ImaterialC/A` `Mimi/Reports/2026-12-21_MIMI_Global_MasterDB_Import_Verification_Report.md`
3. **51-Table MasterDB Schema Expansion (All 12 Kyouka CDB Categories)** (`8f27b3d763f929a5eaaafaabb0811fbb4c9b4e32`)
   - Added all 17 newly exposed Kyouka v1.0.133 optional tables (`Talent / Knight`, `Abyss / Deep`, `Caravan`; 51 tables / 87 fields total, `EXPLICIT_FIELD_CONTEXTS` 100% parity).
   - `caravan_buddy` keeps catalog routing (`Caravan.txt`) with `entry_unit_links` populated and `caravan_buddy.name` excluded from Global override.
   - Live 51-table smoke: `94,735` extracted entries (`+20,086`), `0` warnings.
   - Report: `ImaterialC/A` `Mimi/Reports/2026-12-21_MIMI_51Table_Schema_Expansion_Verification_Report.md`
4. **Canonical v3 `character_voices` in Agent Comment Turns (Section 2)** (`8379ff12a29760dab07aa3df077eabd4dc274dd3`)
   - For Agent mode under `v3-safe-external-1`, `manifest.py` resolves canonical v3 `db_ref` IDs (`base_unit_id` / `unit_ids`) + reciprocal `voice_id`/`entity_id` + `exclude_unit_ids` checks on both raw `context_json.unit_id` and `primary_unit_id` (fail-closed: `owners.get(raw) == entry["id"]`).
   - `protocol.py` emits one `["speaker", ...]` line per turn (`name`, `calls_yuuki`, `tone`, `tl_guidance` verbatim) scoped strictly to `unit_comments.description` / `room_unit_comments.description` rows marked `voice=true`.
   - Verified: `367 passed`, `ruff` PASS, live smoke confirmed Priconne Maho (`101001`) gets Kyoto-ben/`Ouji-han` on HomeScreen/GuildHouse while GuP Maho (`139301`) gets zero hints.
   - Plan & Report: `ImaterialC/A` `Mimi/Plans/2026-12-21_MIMI_Character_Voices_Worker_Protocol_V2_Plan.md` (`cd29df43`) and `Mimi/Reports/2026-12-21_MIMI_Agent_Comment_Voices_Verification_Report.md` (`e96612b9`).

---

## 3. Immediate Next Action & Critical Lessons From Session End

### What the User Actually Wants Next
The user wants to run a **real live translation test** on **6 specific characters** and inspect the actual translation output:
1. **Mahiru (base)** — Global MasterDB test (`base_unit_id` `106601` in `glossary.json`; confirm in local DB)
2. **Maho (base)** (`101001`) — Global MasterDB test
3. **Maho (Dream Park)** (`131001`) — post-Global Priconne Maho variant
4. **Maho Nishizumi (GuP)** (`139301`) — homonym negative control (must NOT receive Priconne Maho voice)
5. **Satsuki** (`サツキ`, `base_unit_id` `135901` in `glossary.json`; confirm in local DB) — post-Global character
6. **Yukino** (`ユキノ`, `unit_id` UNVERIFIED — look up locally in `master_cdb_derived.db`) — post-Global character

### Existing Mimi CLI (Already Shipped at `8379ff1`)
Mimi already has the full generation CLI via `mimi.bat`:
- `.\mimi.bat auto-sync`
- `.\mimi.bat auto-start --mode agent --unit <comma-separated-numeric-unit-ids> --max-packs 30`
- `.\mimi.bat auto-collect-apply`

### Critical Guidance for the Next Lead AI (Avoid Repeating Prior Frustration)
- **Listen directly and stay concise.** The previous session frustrated the user by: (a) giving manual PowerShell lookup snippets instead of directly invoking/providing the clean CLI workflow, (b) proposing a new feature build/plan when the user just wanted to run the existing CLI test, and (c) repeatedly trying to edit `PriconneRe-TL/docs/glossary/glossary.json` when the user simply wanted Mimi to query and generate translations by ID.
- **Do NOT propose new plans, refactors, or `glossary.json` edits unless the user explicitly asks.**
- **Factual caveat (mention ONLY if/when relevant in 1 short sentence):** `PriconneRe-TL/docs/glossary/glossary.json` Section 1 (`db_ref.unit_ids` for seasonal variants) has NOT been edited yet, so currently `entry 1108` (`Maho`) only lists `base_unit_id: 101001` (not `131001`). Mimi will still extract, split, dispatch, and translate `131001` normally without touching `glossary.json`; it just won't inject `character_voices` for `131001` until `131001` is listed in `db_ref.unit_ids` upstream.
- Keep all responses sharp, practical, and focused on executing/evaluating the user's requested test or exact next instruction.
