# Implementation Plan (Rev 3): End-to-End Zero-Token Self-Healing Pipeline, Eliminating All 7 Systemic Ping-Pong & Limbo Defects

**Date:** 2026-12-31  
**Project:** Leave-it-to-Mimi (`D:\Leave-it-to-Mimi`) + PriconneRe-TL (`C:\[Gacha]\PriconneRe-TL`)  
**Baseline:** `Leave-it-to-Mimi @ 9926403f`, `PriconneRe-TL` Glossary v4, `2026-12-30` Overhaul Plan (`menus 6-8` preserved)  
**Status:** Rev 3 — Deep Architectural Revision (Awaiting User Approval)

## Goal Description

A deep forensic audit of `Leave-it-to-Mimi` (`9926403f`), `data/mimi.db` (`200,796` active rows), `D:\Kyouka-Asset-Explorer\master_cdb_derived.db` (`380` tables), `0_MasterDB/` (`409` files), and prior plans (`2026-12-29` Architecture Audit & `2026-12-30` Overhaul Plan) revealed **7 interconnected systemic defects** — not isolated symptoms.

The core architectural failure is that **Mimi delegates deterministic script-fixable work back to the human/AI instead of converging automatically at 0 LLM tokens**, and leaves stale DB states (`DRAFT`, unaligned v4 terms, deadlocked siblings, ghost isolations, unexported `REVIEWED` rows) stranded behind manual CLI commands that aren't run automatically.

### Complete Root-Cause Forensic Matrix (Live Evidence)

| # | Systemic Defect | Exact Code Location & Live Proof | Real Impact on Live DB (`200,796` active rows) |
| :--- | :--- | :--- | :--- |
| **1** | **Manual CLI Maintenance Silos Never Run Automatically** | Commit `9926403f` added `reconcile-drafts`, `align-glossary-v4`, and `prune-db` as standalone CLI commands and verified them only with `--dry-run`. None of them are called by `auto_sync()` or `auto_collect_apply()`, nor exposed in `run_launcher()`. | **`5,206` `DRAFT`** rows (incl. Pecorine Princess Shadow & 27 missing monsters), **`996`** unaligned v4 terms, **`1,634`** literals waiting for a base, **`50` `STALE`** rows (`hatsune_stationary_mission_data`, `story_detail`), and a **`534 MB`** DB (`119,509` stale `workpack_items`) stayed unapplied. |
| **2** | **Host-Side Script Auto-Fix Missing & `fix_name()` Over-Blocking** | `auto_swap.py` runs only in worker/Global-import paths—never in `importer.py` or `reconcile_drafts()`. Even when Gate 5 (`evaluate_v4_avoid_rules`) already proves exact JP+EN `avoid` spans (`Big Brother`->`Onii-chan`, `Geo-Gehenna`->`Gio Gehenna`, `Geo-Niflhel`->`Gio Nivlhel`), Mimi traps them in `DRAFT` instead of replacing by script. Meanwhile `Assignment.fix_name()` rejects alias/punctuation matches (`ネフィ=ネラ` / `Nephi=Nela` -> `Nephi Nela`) and blocks `enforce='advisory'` `real_world_given_name` rows (`Shifuna`, `Rinto`, `Narumu`, `Sumire`). Style note `Self-reference drop` also blocks export. | **100% (`19/19`)** of post-reconcile `DRAFT` rows are deterministically fixable/advisory at **0 LLM tokens** (`5` avoid swaps + `2` canonical `avatar_name` + `11` `enforce='advisory'` names + `1` self-ref style note). Total: **`5,206 / 5,206` `DRAFT` -> `0` `DRAFT`**. |
| **3** | **41 Playable Units (`119` Rows) + `48` `REVIEW` Isolations Still Deadlocked** | `materialize_v4_unit_names()` (`materialize.py:610-645`) skips sibling `worker_*` rows (`event_navi_comment.character_name`, `gacha_pickup.name`) carrying non-canonical spellings (`"Hiyori (New Year's)"`, `"Kuuka (Oedo)"`, `"Aoi (Transfer Student)"`), causing `_proofs()` (`materialize.py:506`) to emit `owner_conflict` and leave `unit_data`/`unit_profile`/`unit_background` `UNTRANSLATED`. `align_glossary_v4_exact()` also omits those fields and doesn't align `resolved_units` display names. | **`41` playable units (`119` rows)** stuck `UNTRANSLATED` + **`48` `REVIEW`** `v4_reserved_name_conflict` isolations stuck unresolved forever. |
| **4** | **12/12 Open/Reserved Isolations Are Mimi False Positives + Ghost-Isolation Bug** | (a) `STRUCTURAL_PROTECTED_RE` (`placeholder.py:60`) includes standalone `\|%3D`, rejecting **11** perfect worker translations converting `＝`->`=` (`taq_data` ×5, `asm_4_choice_data` ×4, `ネフィ=ネラ` ×2).<br>(b) `contains_japanese()` (`text_utils.py:117`) rejects `・` (U+30FB) inside Latin voice-actor initials **`M・A・O`** as `JP_LEAK` (**1** `music_content.detail`).<br>(c) `auto_flow.py:761,852` passes `AUTO_ORDINARY_STATUSES + ["REVIEWED", "APPROVED"]` when `_retry` is set—**omitting `"DRAFT"`**—so 3 `OPEN` isolations (`status='DRAFT'`) are selected (`eligible=12`) then silently dropped (`entries=9`), creating **permanent ghost isolations** (`Open Isolations: 3`).<br>(d) `retry_isolated.py` lacks Stage-0 re-validation of `prior_attempt_excerpt`, forcing wasted AI retries even for already-perfect stored translations. | **All `12/12`** current open/reserved isolations (`9` `RESERVED` + `3` `OPEN`) needed **zero** re-prompting; 3 were permanently un-retryable ghosts. |
| **5** | **Agent Workspace Inaccessibility & Option 5 Launcher Trap** | `local_config.json` sets `"agent_jobs_dir": "D:/Mimi/jobs"` (originally for CLI `codex --cd`), which lies outside Antigravity IDE workspaces (`D:\Leave-it-to-Mimi`), triggering `Blocked — workspace inaccessible` immediately on paste. Option 5 (`run_launcher`) also hardcodes `mode="agent"`, throws raw errors if an active job exists, and prints a raw Python `dict`. | Operator cannot execute isolated agent jobs from Antigravity IDE and cannot choose ZIP/GitHub/Hybrid from Option 5. |
| **6** | **Status & Export-Drift Blind Spots + Menu Collision Risk** | (a) `store.py:331-343` (`mimi status`) lumps `DRAFT` into `categories[].translated` (showing `Enemies: 45660/45660` when 406 rows aren't exported).<br>(b) `auto_sync()` mutates `mimi.db` (`Global Import`, `materialize_*`) without indicating that `0_MasterDB/` is stale relative to `mimi.db`.<br>(c) Prior plan `2026-12-30` reserves launcher menus **`6, 7, 8`** for Overhaul (`Glossary`, `Skill Effect`, `Skill Desc`), so adding a manual `6. Reconcile Drafts` menu would collide and perpetuate manual chores. | Operator sees "100% translated" while in-game monsters & names are missing; manual maintenance causes ping-pong. |
| **7** | **MasterDB vs Client-UI Scope Audit (Verified Across All 380 Tables)** | Full scan of all `380` tables in `D:\Kyouka-Asset-Explorer\master_cdb_derived.db` vs `345` in `extraction_schema.json`: **0** monster/enemy or Data-Link tables are missing from Mimi (`35` excluded tables are event/birthday `*_drama_script` cutscenes, `taq_*` word banks, `voice_group`, `skip_monster_data`, and `*_enhance_rate` duplicates). Data Link strings are Unity client UI Prefabs, outside MasterDB. | Confirmed 0 missing monster tables in MasterDB; 2 Data Link strings belong in `PriconneRe-TL/src/BepInEx/Translation/en/Text/Data Link.txt`. |

---

### Architectural Solution: Self-Healing 5-Stage Zero-Token Convergence Pipeline

Instead of forcing manual CLI commands (`reconcile-drafts`, `align-glossary-v4`, `materialize-names`, `retry-isolated`), Mimi will execute an idempotent, lock-safe **Zero-Token Convergence Pass (`converge_zero_token()`)** automatically inside **`auto_sync()`** (when no active dispatch exists) and right before export inside **`auto_collect_apply()`** (Option 2):

1. **Stage 1 — Script Glossary Auto-Fix & Draft Reconcile:** Context-proven Gate 5 `avoid` span replacement (`auto_fix_v4_avoid_en`), canonical `avatar_name` alias/punctuation fix (`fix_name`), Latin-surrounded middot normalization (`M・A・O` -> `M·A·O`), non-blocking advisories (`unc`, unknown name, `enforce='advisory'` names, `Self-reference drop`), promote clean `DRAFT` -> `REVIEWED`.
2. **Stage 2 — Canonical Glossary v4 + Resolved-Units Sibling Alignment:** Align exact Glossary v4 fields (`996+` rows) AND align non-`APPROVED`/non-`human` literal name siblings (`event_navi_comment.character_name`, `gacha_pickup.name`, etc.) to canonical `resolved_units` display names.
3. **Stage 3 — Materialize Canonical v4 Unit Names & Shadows:** Unlocks all `41` deadlocked playable units (`119` rows) and resolves all `48` `REVIEW` `v4_reserved_name_conflict` isolations.
4. **Stage 4 — Materialize Deterministic Literals:** Unlocks waiting fragments/blueprints, boss missions, story titles, and quests.
5. **Stage 5 — Stage-0 Isolation Self-Healing:** Re-validates `OPEN` isolations against live `DRAFT` or stored non-truncated `prior_attempt_excerpt` under fixed host rules (`%3D`, `M・A・O`, script auto-fix), auto-promoting passing rows to `REVIEWED` and marking cases `RESOLVED` at **0 LLM tokens**.

---

## Proposed Changes

1. **`src/mimi/glossary/placeholder.py`**: Remove standalone `|%3D` from `STRUCTURAL_PROTECTED_RE` while keeping `%3D` protected inside `<color%3D...>`, `[size%3D...]`, `[url%3D...]`; preserve `PROTECTED_SPAN_RE` for exact-mode parity.
2. **`src/mimi/workpack/validator.py`**: Add `normalize_latin_middot_en()` (`(?<=[A-Za-z])・(?=[A-Za-z])` -> `·`) and `auto_fix_v4_avoid_en()` (right-to-left non-overlapping span replacement outside protected tags, logged in `validation_json["auto_fixes"]`).
3. **`src/mimi/glossary/assignment.py`**: Respect `enforce='advisory'` in `fix_name()` (no blocking flag) and allow deterministic canonical replacement for `avatar_name` `enforce='error'` entries matching `aliases_jp` or punctuation variants (`ネフィ=ネラ` / `Nephi=Nela` -> `Nephi Nela`).
4. **`src/mimi/workpack/importer.py`**: Treat `Self-reference drop` as non-blocking advisory; run `normalize_latin_middot_en()` + `auto_fix_v4_avoid_en()` before Gate 5 validation with audit logging and safe fallback.
5. **`src/mimi/workpack/materialize.py`**: Allow `V4_DETERMINISTIC_ORIGIN` to authoritatively align non-`APPROVED`/non-`human` literal-name siblings (`event_navi_comment.character_name`, `gacha_pickup.name`, etc.) sharing a uniquely resolved canonical v4 unit key, breaking the 41-unit deadlock and resolving all 48 `REVIEW` isolations; expand `_ALIGN_EXACT_FIELDS`.
6. **`src/mimi/ops/retry_isolated.py`**: Add Stage-0 deterministic recovery of `OPEN` isolations (re-validating live `DRAFT` / non-truncated `prior_attempt_excerpt` at 0 LLM tokens before dispatching).
7. **`src/mimi/ops/auto_flow.py`**:
   - Fix ghost-isolation bug by including `"DRAFT"` in `_retry` statuses (lines 761 & 852).
   - Add `converge_zero_token()` and wire it into `auto_sync()` (when no active dispatch) and `auto_collect_apply()` (before export).
   - Keep launcher menus `[0-5]` clean (preserving `6–8` for the Dec 30 Overhaul Plan), add honest **`Unexported`** drift notice to `_print_banner()`, upgrade Option 5 with active-job check, Stage-0 zero-token recovery, worker mode picker (`Agent/GitHub/ZIP/Hybrid`), clean summary output, and out-of-workspace `agent_jobs_dir` warning.
8. **`src/mimi/db/store.py`**: Add per-category `exported_ready`, `draft`, and `untranslated` columns to `WorkspaceStore.status_summary()`.
9. **`local_config.json` & `docs/USAGE_GUIDE.md`**: Set `ops.agent_jobs_dir` to `"D:/Leave-it-to-Mimi/workspace/agent_jobs"` and document the automatic 5-stage convergence flow.
10. **One-Shot Live Cleanup (Execution Phase)**: Close stuck job `20261230T194143Z_681d40b1b99b`, run convergence (`5,206` drafts -> `0`, `41` units -> `0`, `48` `REVIEW` + `12` `OPEN`/`RESERVED` isolations -> `0`), run `prune-db --vacuum`, run `export --apply`, and add the 2 missing client-UI Data Link strings to `PriconneRe-TL/src/BepInEx/Translation/en/Text/Data Link.txt`.

## Verification Plan

- Add `tests/test_zero_token_convergence_and_isolation_fixes.py` covering all 7 defects and run full `ruff check` + `pytest` suite (`518+` tests green).
- Verify live `mimi status` (`DRAFT == 0`, `Enemies.draft == 0`), Pecorine (Princess)'s Shadow + all 27 missing monsters present in `0_MasterDB/Enemies.txt`, `Open Isolations: 0`, launcher `[0-5]` compatibility + Option 5 mode picker + `workspace/agent_jobs`, and `validate_xunity.py --git-head` on `Data Link.txt`.
