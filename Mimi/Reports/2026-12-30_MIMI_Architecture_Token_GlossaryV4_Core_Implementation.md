# Leave-it-to-Mimi — Core Implementation Report (Contract, Token Efficiency, Live Status & Glossary v4 Adaptation)

- **Date:** 2026-12-30
- **Repository:** `ImaterialC/Leave-it-to-Mimi` (working tree on top of `c90595dd`)
- **Plan Reference:** [2026-12-29_MIMI_Architecture_Overengineering_Token_GlossaryV4_Audit_Plan.md](../Plans/2026-12-29_MIMI_Architecture_Overengineering_Token_GlossaryV4_Audit_Plan.md)
- **Verification Scope:** Quick syntax check (`py -3.12 -m py_compile` across all 13 modified modules: `PY_COMPILE_OK`). Full `pytest`, `ruff`, live `--dry-run`/apply execution of new maintenance CLIs, and A/B simulation are **unverified** and deferred to the Testing & Chores stage per Global Coding & Quota Efficiency Rules.

---

## [HANDOFF: READY FOR TESTING & CHORES]

### Changes
- **`src/mimi/config.py`** (`Lexicon.scoped`): Allow `mimi_lexicon.json` static `"en"` atoms when Glossary v4 has a single active owner with the exact same English spelling (fixes `Disabled 8 contested or missing v4 atoms` for battle roles `4234..4241` that would otherwise break `1,048` deterministic mastery/role rows), while still failing closed on spelling conflicts or ambiguity.
- **`src/mimi/workpack/deterministic_rules.py`**: Added `story_opening` (`オープニング` -> `@ Opening`) and `story_ending` (`エンディング` -> `@ Ending`) for `event_story_detail.title` / `seven_story_data.title`.
- **`src/mimi/workpack/materialize.py`**:
  - `materialize_v4_unit_names()` & `_proofs()`: Propagate verified canonical v4 display names across identical-key sibling `unit_name` rows and tolerate non-`unit_name` siblings that already match the identical English text, resolving the `owner_scope` deadlock (`1,098` playable unit-name rows / `42` missing units in `0_MasterDB/`) and resolving matching `isolation_ledger` `CONFLICT_UNRESOLVABLE` rows.
  - `MaterializationContext.base()`: Added Glossary v4 single-owner canonical fallback for location/guild/area derivatives (`quest_data`, `hatsune_quest`, `shiori_quest`, `stationary_mission_data`, `labyrinth_mission`, `labyrinth_summon_unit`).
  - Added `align_glossary_v4_exact()` (`V4_ALIGNED_ORIGIN = "glossary_v4_aligned"`) for 0-token Ballot J / exact Glossary v4 alignment (protecting `APPROVED` and `human` rows).
- **`src/mimi/workpack/importer.py`**:
  - Separated non-blocking `unc` cautions (`Review ambiguous reference: ...`) into `v4_advisories` (logged to `validation_json` & `review_queue_latest.json`) instead of blocking `DRAFT` (Owner Option A).
  - Checked `glossary.resolved_units` canonical display names before running bare `fix_name()`, and downgraded `fix_name: ambiguous or unknown name` on mixed name fields (seasonal variants, enemies, real-world full names, unlisted NPCs) to advisory instead of blocking `DRAFT` (while keeping `fix_name: review name in context` blocking and surgical auto-fix intact).
- **`src/mimi/glossary/auto_swap.py`**: Added `"automaton"`, `"carbuncle"`, `"demon clan"`, `"elf forest"`, `"pack"`, `"phantom cat"` to `_COMMON_ENGLISH_AVOID_BLOCKLIST` (prevents silent `"Pack" -> "Puck"` corruption in `room_unit_comments` dialogue while preserving safe proper-noun auto-swaps for new Glossary v4 typos).
- **`src/mimi/ops/manifest.py`** (`project_glossary`, `_should_suppress_wire_term`, `project_packet`):
  - Suppressed high-noise `prompt_only` `real_world_given_name` and short non-katakana `<= 2`-char character entries (`える`, `より`, `望`, `純`, `智`, `碧`, `りあ`, `鈴`, `宙`, `善`, `怜`, `栞`, `倭`) from the worker wire outside profile/unit_name/exact-match contexts.
  - Suppressed zero-`avoid` generic `advisory` terms (`monster`, `stamina`, `golem`, `spirit`, `demon`, `zombie`) and provenance `Appears in:` / `>120`-char `notes` from the worker wire (validation gates remain unchanged).
- **`src/mimi/ops/protocol.py`**:
  - Prioritized `["glossary", ...]` by severity (`error` > `warning` > `avoid` > rest) and lowered `WINDOW_MAX_GLOSSARY = 25`.
  - Added periodic full-rule refresh (`RULE_REFRESH_INTERVAL = 8`), delta/compact `["speakers", ...]` (`{"en": ..., "same": True}`) for unchanged consecutive speakers in `_render_window_lines` / `_v2_view` (full profile always emitted on `batch` recovery & every 8th turn), and coalescing of adjacent identical `["sec", ...]` / `["section", ...]` headers.
  - Retained local `_JP_QUIZ_ALLOW_TABLES` (`taq_data`, `asm_data`, `asm_4_choice_data`, `asm_many_answers_data`) alongside `src/mimi/workpack/validator.py`.
- **`src/mimi/ops/dashboard.py`**:
  - Fixed permanent offline lock on `TimeoutError` (raised timeout to `45s`/`90s`, keep live mode & button enabled on timeout/HTTP 503/transient errors, require 3 consecutive failures for offline state, keep `"Reconnect & Check"` clickable, default `Auto-refresh (30s)` ON for active dispatches, removed stale `"coming in Slice 2B"` text).
- **`src/mimi/ops/health.py`**:
  - Unified `_loads_strict` onto `protocol.decode()`.
  - Added non-blocking `/api/health` lock acquire (`timeout=2.0s`) serving `last_report` with `"refresh_in_progress": true, "cached": true` (or HTTP `503` if cold/deep) so concurrent DB/collect work never hangs browser fetches.
- **`src/mimi/ops/auto_flow.py`**, **`src/mimi/db/store.py`**, **`src/mimi/cli.py`**:
  - Removed `"DRAFT"` from `AUTO_ORDINARY_STATUSES` (stops infinite `DRAFT` re-dispatch token burn).
  - Triggered `materialize_literals()` on incremental `auto_collect_apply` commits (not only on `should_close`).
  - Added `_refresh_launcher_summary()` (<100ms read-only) for launcher loop redraws instead of full `auto_sync()` on every menu click, fixed duplicate `Open isolations` banner line, and surfaced `Drafts` count clearly.
  - Added `reconcile_drafts()`, `align_glossary_v4()`, `prune_old_workpack_generations()` and wired CLI subcommands `reconcile-drafts`, `align-glossary-v4`, and `prune-db`.
- **`.gitignore` & Git index**: Added `/workspace/` and `reports/glossary_v4/review_queue_latest.json` to `.gitignore` and untracked them via `git rm -r --cached` (local files preserved on disk).

### Test Focus
1. **Existing suite compatibility:** Run full `pytest` + `ruff` — especially verify `test_slice3_five_class_safety_and_lexicon.py`, `test_glossary_v4_core.py`, `test_pr6a_worker_protocol.py`, `test_pr7b_live_health.py`, `test_pr8a/8b/8c_audit_hardening.py`, `test_pr9_full_backlog_dispatch.py`, `test_slice2b_worker_wire_retry.py`, and `test_cross_slice_e2e_lifecycle.py` (check if any test asserts `AUTO_ORDINARY_STATUSES` includes `"DRAFT"`, asserts exact `["speakers", ...]` payload on consecutive turns, or asserts `fix_name: ambiguous or unknown name` sets `DRAFT`).
2. **New regression tests to add:**
   - `mimi_lexicon.json` scoped against expanded Glossary v4 (`4234..4241` roles -> `0` atoms disabled, `mastery_*` / `role_sign` stay active; conflicting v4 spelling still fails closed).
   - `materialize_v4_unit_names()` with sibling `event_navi_comment` / `gacha_pickup` / `story_data` rows sharing `key_collapsed_sha` (no `owner_scope` deadlock; `APPROVED`/`human` conflicts still rejected).
   - `auto_swap.py` blocking `"Pack" -> "Puck"` on `room_unit_comments` (`context="dialogue"`), while auto-swapping safe new proper-noun typos (`Pempokorin`, `Lust Dragon`, `Metamorph Monarch`, `Mini-Gryphon`, `Antibeast`).
   - `manifest.py` `_should_suppress_wire_term()` suppressing `える`/`より`/`望`/`純`/`魔物`/`スタミナ` on prose/UI packs while preserving them in profile/exact contexts and preserving all 7-gate validation.
   - `importer.py` Opsi A (`unc` -> `v4_advisories` + `REVIEWED`; `fix_name` seasonal variant pass; `fix_name: review name in context` still blocks to `DRAFT`).
   - `dashboard.py` & `health.py`: `TimeoutError` / HTTP `503` recovery without disabling controls; busy `inspect_lock` returning cached `last_report` with `refresh_in_progress=True`.
   - `protocol.py`: speaker delta on consecutive turns, full speaker & rule refresh every 8 turns and on `batch` recovery, adjacent `["sec", ...]` coalescing, and `_JP_QUIZ_ALLOW_TABLES` pass.
   - `reconcile-drafts`, `align-glossary-v4`, and `prune-db` (`--dry-run` and apply, protecting `APPROVED`/`human` and active/open generations).
3. **Live operational verification (after tests pass):**
   - `py -3.12 -P -m mimi --json validate-glossary`
   - `py -3.12 -P -m mimi --json reconcile-drafts --dry-run` -> apply
   - `py -3.12 -P -m mimi --json align-glossary-v4 --dry-run` -> apply
   - `py -3.12 -P -m mimi --json prune-db --dry-run` -> `--vacuum`
   - Export & verify `0` missing playable unit names in `0_MasterDB/` and responsive Live Dashboard during `auto-collect-apply`.

### Remaining Chores
- Run `pytest` and `ruff check`, fix any test expectation mismatches (e.g., if existing tests assert old `DRAFT` re-dispatch or non-delta speaker expectations), and author the new regression tests above.
- Update `docs/USAGE_GUIDE.md` / `docs/PIPEWORK.md` / `docs/ledger/SYSTEM_LEDGER.md` to document `reconcile-drafts`, `align-glossary-v4`, `prune-db`, and the updated Glossary v4 wire/lexicon behavior.
- Commit all verified changes in `ImaterialC/Leave-it-to-Mimi` (including the `.gitignore` / untracked `workspace/` cleanup).
