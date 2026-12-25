# Leave-it-to-Mimi — PR 6B Implementation Report & Chores Handoff

**Date:** 2026-12-25  
**Repo / Branch:** `ImaterialC/Leave-it-to-Mimi` — `feat/skill-clauses-v2-assembly-p6b` (branched from `origin/main` @ `ae18d8fd7aded8ab1f8250f0d4782f83ea865742`)  
**Plan Reference:** [2026-12-25_MIMI_PR6B_Deep_Audit_And_Expanded_Plan.md](https://github.com/ImaterialC/A/blob/fd0952ddabafb7ecf2326f2f92854f63b40ec89d/Mimi/Plans/2026-12-25_MIMI_PR6B_Deep_Audit_And_Expanded_Plan.md)  
**Status:** Core implementation complete; `py_compile` & read-only live audit passed; ready for Chores Agent testing, hygiene, commit, and merge.

---

## 1. Summary of Implemented Changes

### Component 1: Single-Source-of-Truth Pure-Stdlib Assembly Engine & `@1.k` Protocol Front-End
- **`src/mimi/ops/protocol.py`** (standalone stdlib `worker.py` — zero `mimi.*` imports):
  - Added pure-stdlib deterministic `clauses_v2` engine (`SKILL_ASSEMBLY_VERSION = 1`):
    - `format_skill_number()` (`18.0 -> "18"`, `18.5 -> "18.5"`, `1.05 -> "1.05"`).
    - `classify_skill_clause_kind()` — structural header classifier covering all 13 live `action_type`s via `以下の効果が(?:発動する|追加される|もう一度発動する)[。．.]?$` plus bare `action_type in {23, 27, 28}` `(?:場合|時)[：:]?$`, never converting inline `場合、...` effects or `以上の効果` repeat bullets into headers.
    - `inspect_jp_duration()` — full-width→ASCII digit normalization matching only explicit effect-duration spans `(\{0\}|\{\d+\}|\d+(?:\.\d+)?)\s*秒(?:間|の間)` (ignoring `毎秒`, `X秒後`, `X秒ごと`, `残り時間X秒未満/以上`), flagging `"contradiction"` when explicit JP seconds disagree with DB duration.
    - `format_clause_metric_tags()` & `_insert_metric_tags()` — fixed tag order `(duration, radius, range)` inserted before trailing sentence punctuation (`...damage (18s).`, `...field (18s, 300 radius).`, `...enemies (18s, 600 range).`) with idempotency guard; suppresses DB duration suffix on `"dynamic"`, `"matched"`, and `"contradiction"` statuses as well as on `"header"` clauses.
    - `assemble_popup_v2()` — prepends `Cast time: <X>s.` when positive & undisputed, formats headers (no `► `, no datamine tags, trailing `:`, `\n\n` after preceding bullet, single `\n` after `Cast time:`), formats effects (`► ` + metric tags).
    - `sanitize_prior_en()` — strips legacy `Cast time:`, `► `, parenthetical/trailing timers, and enum leaks from `STALE` hints.
  - Updated `_compact_skill_row()` to emit lean `clauses_v2` wire rows (`unit`, `slot`, optional `shared_units`, `name`, `clauses`, optional `hdr`, optional `ph`, optional sanitized `prior_en`) with **ZERO `cast`, ZERO `act`, ZERO `desc`, ZERO `omitted_disputed`** (preserving legacy fallback for old frozen packs).
  - Extended `_parse_block_payload()` for `@<N>.<K>` clause markers: rejects clause-level `@hold <N>.<K>` (enforces group-level `@hold <N>`), rejects duplicate `@<N>.<K>`, and rejects mixing `@<N>` and `@<N>.<K>` for the same parent slot.
  - Added `_merge_skill_clause_replies()` in `_step_agent()` **before** `_validate_slot_map()`: validates exact canonical clause keys `1..M`, per-clause placeholders (preventing cross-clause `{k}` drift), no literal `\n` in block replies, no JP chars / `$1` / `TL Note:` / `XU003` / dummy text, runs scoped `_mechanical_normalize()` per clause, assembles via `assemble_popup_v2()`, and persists both `"en"` and `"clause_en"` atomically into the checkpoint.
  - Updated `check_checkpoint()`, `_resolve_counts()`, and `check_response()` to accept optional `"clause_en"` on `skill_effects` records and fail-closed verify `assemble_popup_v2(...) == en`.
  - Trimmed `SKILL_GUIDE_CORE`, `SKILL_AGENT_RULES`, and `SKILL_BATCH_RULE` for `clauses_v2`.
- **`src/mimi/skill/assembly.py`**: Re-exports the pure-stdlib `clauses_v2` engine from `mimi.ops.protocol` (zero drift, zero circular import).

### Component 2: `metadata.py` Attribution, Ordinal Alignment, `at=35`, & Range Fixes
- **`src/mimi/skill/metadata.py`**:
  - Fixed `slot_by_action_id.get(dep_id, dep_id)` raw `action_id` fallback: maps `aid -> list[slot_index]`, drops external (`4` live) and duplicate-`action_id` ambiguous refs to `None` with diagnostics.
  - Added cycle-guarded `depend_slot` chain routing for `HIDDEN_EMPTY_DESC` metrics with strict type-compatibility guard (`hidden.type == target.type`, target is `VISIBLE` non-header lacking that metric) — preventing 68 cross-type damage/header corruptions in live MasterDB.
  - Suppressed `action_type == 35` mark/seal durations on consume actions (`action_value_4 < 0` or `'消費'` in JP) and permanent `>= 180s` sentinels while keeping timed `at=35` marks (`10s`/`12s`/`18s`) and non-35 `180s` buffs.
  - Tightened `target_range` strictly to `0 < trange < 2160`, `atype not in RADIUS`, and `tcount is not None and tcount > 1`; removed `target_area` enum (`area`) emission.
  - Fixed `extract_skill_group_metadata()` `common_slots` silent loss (iterates slot union, records `slot{N}.missing`), suppressed metric agreement when `action_type` disagrees across shared owners, emitted structured `disputes`, and added ordinal visible-aligned `clauses` (`0..M-1`, eliminating all 42 raw-slot-shift shared-group misalignments) with `jp_duration_contradiction` recording.

### Component 3: Split Identity Fingerprints & Zero-Retranslation Refresh
- **`src/mimi/skill/state.py`**:
  - Bumped `SKILL_METADATA_VERSION = 3`; stored top-level `assembly_version = SKILL_ASSEMBLY_VERSION`.
  - Added per-group `jp_text_sha256`, `facts_sha256`, `assembly_version`, `clauses`, `disputes`, and `assembly_mode` (`"legacy_whole"` vs `"clause_v1"`). Kept `group_content_sha256` compatible with existing `VERIFIED` `"legacy_whole"` records and `// mimi:sk=` bootstrap stamps.
  - Updated `sync_skill_state()`:
    - Existing `VERIFIED` `"legacy_whole"` groups with unchanged `group_content_sha256` pass through untouched (`en_text` & `compiled_rules` unchanged, 0 double `Cast time:` / tags).
    - `VERIFIED` `"clause_v1"` groups with unchanged `jp_text_sha256` and changed `facts_sha256` (or `assembly_version`) deterministically re-assemble via `assemble_popup_v2()`, recompile, collision-check, and batch `.NET` verify — staying `VERIFIED` with **0 LLM calls** (failing closed to `STALE` on any verification error).
  - Updated `bootstrap_from_managed_tree()` and `reset_bad_skill_groups()` to stamp `"legacy_whole"` and clear stale `clause_en`.

### Component 4: `clauses_v2` Projection & End-to-End `clause_en` Persistence
- **`src/mimi/skill/workflow.py`**:
  - `project_skill_item()` emits `clauses` + optional `hdr` + sanitized `prior_en` (omitting `desc`, `cast`, `act`, `omitted_disputed` from wire) and embeds full `assembly_mode: "clause_v1"`, `cast_time`, and `clauses` metadata inside disk-only `compile_meta[gid]`.
  - `build_skill_workpacks()` matches `_match_skill_glossary()` against visible `clauses` (+ `skill_name_jp`), omitting `skill_desc_jp`.
  - `commit_skill_answers(..., clause_answers=None)` verifies `assemble_popup_v2` parity fail-closed and persists `clause_en`, `assembly_mode = "clause_v1"`, `assembly_version = 1` (or `"legacy_whole"` for legacy submissions).
- **`src/mimi/ops/agent_job.py`**: Propagates optional `clause_en` in `observe()` (complete & partial skill replies) and updates `agents_md()` / `prompt()` for `@1.1` / `@1.2` clause replies and group-level `@hold 1`.
- **`src/mimi/ops/collector.py`**: Extracts optional `clause_en` from `ready_skill` / `partial_skill` and passes `clause_answers` into `commit_skill_answers()`.

---

## 2. Read-Only Live Verification Results

- **`py -3.12 -m py_compile`** (all 7 modified modules): **PASS** (`PY_COMPILE_OK`).
- **Read-Only Live Audit** (`D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db` & `D:\Leave-it-to-Mimi\data\skill_effects\state.json` — SHA-256 verified **100% unchanged**):
  - **Live groups:** `1,385` (`5,259` visible clauses, `120` structural conditional headers, `jp_dur_statuses = {'none': 5259}`).
  - **Wire-byte reduction (all 1,385 groups):** `938,462 B` (PR 6A) → **`470,408 B`** (PR 6B `clauses_v2`) = **−49.9% reduction**, **0 forbidden wire leaks** (`cast`/`act`/`desc`/`omitted_disputed` all `0`).
  - **Hidden-action & `depend_slot` diagnostics (2,467 popups):** `external_dep_dropped = 4`, `duplicate_action_id_dep_dropped = 0`, `hidden_routed = 0`, `hidden_cycle_guard = 0`, `hidden_type_mismatch_dropped = 68`, `hidden_unattributable_dropped = 410`.
  - **Shared-owner disputes (157 shared groups):** `group.cast_time = 67`, `clause.duration = 50`, `clause.range = 42`, `clause.const_value = 42`, `slot.missing = 131`, `slot.type = 82`, `slot.duration (action_type_mismatch) = 39`, `slot.range (action_type_mismatch) = 43`.
  - **`legacy_whole` passthrough parity (temp-dir `sync_skill_state()`):** **`1,306 / 1,306` existing `VERIFIED` groups preserved** (`en_mismatch = 0`, `stale_flipped = 0`, zero double `Cast time:`, zero double tags).
  - **Simulated balance-patch 0-retranslation check (with live `.NET` batch verification):** **`3 / 3` `clause_v1` groups** re-assembled (`1.295s→1.545s`, `180s→186s`; `1.46s→1.71s`, `18s→24s`), recompiled, `.NET`-verified, and stayed **`VERIFIED` with 0 LLM calls**.
- **Untouched invariants verified via `git status -sb`:** `SCHEMA_VERSION = "2"`, Glossary v4, `boss_desc.py`, `deterministic_rules.py`, pre-existing dirty `config/default_config.json`, live `data/mimi.db`, `data/skill_effects/state.json`, `out/xuat/`, `reports/`, and `C:\[Gacha]\PriconneRe-TL` all untouched.
- **Unverified (deferred to Chores Agent):** Unit test suite authoring (`tests/test_pr6b_skill_clauses_v2.py`), updating 2 legacy assertions in `tests/test_worker_protocol_v2.py`, scoped `ruff`, full `pytest --ignore=tests/archive`, disposable live-worker smoke test, commit, merge, and push.

---

## 3. Handoff

```
[HANDOFF: READY FOR TESTING & CHORES]
- Changes:
  - src/mimi/ops/protocol.py (SKILL_ASSEMBLY_VERSION, format_skill_number, classify_skill_clause_kind, inspect_jp_duration, format_clause_metric_tags, assemble_popup_v2, sanitize_prior_en, _compact_skill_row clauses_v2, _parse_block_payload @N.K, _merge_skill_clause_replies, _step_agent, check_checkpoint/check_response/_resolve_counts clause_en, lean SKILL_* rules)
  - src/mimi/skill/assembly.py (re-export pure-stdlib clauses_v2 engine from mimi.ops.protocol)
  - src/mimi/skill/metadata.py (_extract_single_popup_facts depend_slot/dup/cycle/type-compat/at35/target_range fixes, extract_skill_group_metadata slot-union + action_type dispute suppression + ordinal visible clauses)
  - src/mimi/skill/state.py (SKILL_METADATA_VERSION=3, jp_text_sha256, facts_sha256, assembly_mode/assembly_version, legacy_whole passthrough, clause_v1 balance-patch 0-retranslation .NET refresh, bootstrap/reset legacy_whole stamping)
  - src/mimi/skill/workflow.py (project_skill_item clauses_v2 + compile_meta assembly spec + sanitized prior_en, desc-free glossary match, commit_skill_answers clause_answers verification & persistence)
  - src/mimi/ops/agent_job.py (observe clause_en propagation, lean @1.k agents_md/prompt)
  - src/mimi/ops/collector.py (ready_skill/partial_skill clause_en extraction -> commit_skill_answers)
- Test Focus:
  - metadata.py: external/duplicate depend_slot -> None, hidden cycle guard & type-compatibility guard, at=35 consume & >=180s suppression vs timed marks & at=10 180s, strict target_range tcount > 1 & no area enum, slot-union missing/action_type disputes, ordinal visible alignment across shifted slots
  - assembly/protocol: format_skill_number, classify_skill_clause_kind (13 action_types + bare at=28 vs inline 場合 & 以上の効果), inspect_jp_duration (毎秒/秒後/残り時間未満 vs X秒間/{0}秒間/contradiction suppression), assemble_popup_v2 tag order/punctuation/idempotency/headers, sanitize_prior_en
  - state.py: legacy_whole passthrough (0 double Cast time/tags), clause_v1 balance-patch refresh (jp_text_sha256 unchanged, facts_sha256 changed -> 0 LLM calls, .NET verified, stays VERIFIED; fails closed to STALE on bad recompile)
  - protocol/agent_job/collector/workflow: @1.1/@1.2 block & JSON replies, reject mixing @1 & @1.1, reject @hold 1.2, per-clause placeholder enforcement, end-to-end clause_en checkpoint -> observe -> collect -> commit_skill_answers -> state.json persistence, standalone worker.py import independence
- Remaining Chores:
  - Author tests/test_pr6b_skill_clauses_v2.py
  - Update 2 legacy assertions in tests/test_worker_protocol_v2.py (SKILL_METADATA_VERSION == 3, SKILL_BATCH_RULE clauses_v2 wording)
  - Run scoped ruff check + full py -3.12 -m pytest --ignore=tests/archive (clean config overlay leaving dirty config/default_config.json untouched)
  - Run disposable live-worker smoke test (publish -> worker.py batch -> _out.txt @1.1/@1.2 -> step -> observe -> collect -> commit -> balance-patch sync) in tempfile.TemporaryDirectory()
  - Verify repo hygiene (stage ONLY PR 6B files, never config/default_config.json or live data/), commit on feat/skill-clauses-v2-assembly-p6b, merge cleanly to main, push origin/main, and publish Mimi/Reports/2026-12-25_MIMI_PR6B_Skill_Assembly_Verification.md to ImaterialC/A
```
