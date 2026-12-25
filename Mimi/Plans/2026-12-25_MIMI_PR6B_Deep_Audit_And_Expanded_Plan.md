# Leave-it-to-Mimi — PR 6B Deep Audit & Expanded Implementation Plan (`clauses_v2`, Split Fingerprints, `metadata.py` Fixes, `@1.k` Block Protocol)

**Date:** 2026-12-25  
**Target Repo & Base:** `ImaterialC/Leave-it-to-Mimi` — branch `feat/skill-clauses-v2-assembly-p6b` from `origin/main` @ `ae18d8fd7aded8ab1f8250f0d4782f83ea865742`  
**Refines:** [2026-12-25_MIMI_PR6B_ScriptOwned_Skill_Assembly_Plan.md](https://github.com/ImaterialC/A/blob/8d5057b69292e92541b502538becc16895ade450/Mimi/Plans/2026-12-25_MIMI_PR6B_ScriptOwned_Skill_Assembly_Plan.md)  
**Status:** Hardened & Expanded Blueprint (Pending Owner Sign-Off on 2 Design Confirmations)  
**Live Profiling Sources (Read-Only):** `D:\Kyouka-Asset-Explorer-Beta\master_cdb_derived.db` (2,487 popups, 2,467 `READY_FOR_1B`, 1,385 canonical groups) & `D:\Leave-it-to-Mimi\data\skill_effects\state.json` (1,306 `VERIFIED`, 78 `PENDING`, 1 `HELD`)

---

## 1. Executive Summary of New Empirical Findings & Architectural Optimizations

Full read-only profiling across all **2,467 playable `READY_FOR_1B` popups / 1,385 skill groups** and end-to-end inspection of `src/mimi/skill/*` and `src/mimi/ops/*` identified **7 P0/high-ROI upgrades and pushbacks** beyond the initial PR 6B blueprint:

| # | Area | Finding from Live DB / Codebase | Architectural Fix / Optimization |
|---|---|---|---|
| **1** | **End-to-End `clause_en` Persistence (P0 Gap)** | `protocol.py:check_checkpoint()` requires `set(bound) \| {"en"}`; `agent_job.py:observe()`, `collector.py`, and `commit_skill_answers()` only pass flat `en_text`. Discarding `clause_en` in `protocol.py` would break 0-retranslation balance-patch refreshes in `state.json`. | Persist optional `clause_en: list[str]` alongside `"en"` across checkpoint → `observe()` → `collector.py` → `commit_skill_answers()` → `state.json`, with fail-closed re-assembly parity verification and 100% legacy backward compatibility. |
| **2** | **Standalone `protocol.py` Constraint (P0 Gap)** | `manifest.py` copies `src/mimi/ops/protocol.py` verbatim as standalone `worker.py` / `helper.py` with **zero `mimi.*` imports**. Worker cannot `from mimi.skill.assembly import assemble_popup_v2`. | Implement pure-stdlib assembly helpers (`assemble_popup_v2`, `classify_skill_clause_kind`, `inspect_jp_duration`, `format_clause_metric_tags`, `sanitize_prior_en`) inside `src/mimi/ops/protocol.py` and **re-export** them in `src/mimi/skill/assembly.py` (single source of truth, zero circular import, zero drift). Store per-clause facts in disk-only `packet["compile_meta"][gid]`. |
| **3** | **Ordinal Visible Alignment (`0..M-1`) vs. `slot_index`** | Across **157 shared groups**, aligning by raw `slot_index` breaks **42 groups** (`vis_slot_mismatch = 42`, `slot_missing_in_member = 131`, `at_mismatch_slots = 82`) due to hidden actions shifting visible slot positions. Aligning `VISIBLE` occurrences by ordinal index `0..M-1` gives **`0 / 157` JP mismatches (100% exact)** and narrows `action_type` disagreements to **exactly 5** (all EX passive `at=90` vs active buff `at=10`). | Key `clause_en` (`list[str]`) and `clauses` metadata by **ordinal visible index** (`1..M` on wire as `@1.1..@1.M`), keeping raw `slot` as provenance only. Also makes `"clause_v1"` immune to hidden-slot insertions in balance patches. |
| **4** | **`HIDDEN_EMPTY_DESC` `depend_slot` Attribution Pushback** | In Priconne `skill_data`, `depend_action_id` is **target inheritance**, NOT metric ownership. Across all 98 `hidden → visible` metric chains: all 24 same-`action_type` targets **already** own their metric, while the 74 cross-`action_type` links point hidden debuffs/DoTs (`at=10, 9`) onto visible damage (`at=1`, e.g., Yui `1002022`) or conditional headers (`at=23`, e.g., Io `1018022`, `1040011`). Blind `depend_slot` routing would corrupt **30+ skills**. | Fix `slot_by_action_id` (no raw `dep_id` fallback on 4 external refs; reject duplicate `action_id` ambiguity; cycle guard) **AND** require strict type-compatibility (`hidden.type == target.type`, target is `VISIBLE` non-header, target lacks metric) before routing hidden metrics (0 false corruptions on live DB). |
| **5** | **`action_type == 35` Consume & `180s` Sentinel** | `at=35` has **40+ consume actions** (`action_value_4 < 0` or `'消費'` in JP, e.g., `火遁の印を１個消費する`, `CHAINを全て消費する`) carrying `duration = 180`/`10`, plus **153 permanent-battle `180s` marks** (already omitted by design per `state.py:1371`), vs **15 timed marks** (`10s`/`12s`/`18s`). Meanwhile `at=10` `180s` buffs render `180s` in 134/138 clean `VERIFIED` entries. | Suppress `duration` on `at=35` when `action_value_4 < 0`, `'消費'` in JP, or `duration >= 180`; emit timed `at=35` durations (`10s`, `12s`, `18s`) and non-35 `180s` buffs cleanly. |
| **6** | **Conditional Header Classifier Across 13 `action_type`s** | **127** live header clauses use `以下の効果が(発動する\|追加される\|もう一度発動する)` across **13 `action_type`s** (`28, 23, 45, 1, 27, 53, 10, 35, 8, 75, 14, 22, 7`), plus **2** bare `at=28` `の場合` headers. **298** inline `場合、...` clauses and `以上の効果がもう一度発動する` are bullets, NOT headers. **0** visible clauses are multi-line. | Classify `"header"` iff `jp` ends with `以下の効果が(?:発動する\|追加される\|もう一度発動する)[。．.]?$` OR (`action_type in {23, 27, 28}` and `jp` ends with `(?:場合\|時)[：:]?$`). Emit compact `hdr: [1-based indices]` on wire so translator uses heading grammar. |
| **7** | **JP `秒` Guard + `desc` Omission (`-53.2%` Wire Bytes)** | **139 / 149** live `秒` clauses are `毎秒` ("per second") and **9 / 149** are battle-clock conditions (`残り時間30秒未満`/`以上`) — naive `"秒" in jp` would suppress 139 valid timers and trigger false contradictions. On wire bytes across all 1,385 groups: PR 6A = **940,516 B**, `clauses_v2 + desc` = **791,889 B (−15.8%)**, `clauses_v2 - desc` = **440,110 B (−53.2%)**. Live `VERIFIED` inspection (Gold Ship `1410001`, Yuki `100801`) proves `desc` also causes prose targeting/pull hallucinations. | Normalize full-width `０-９．` → ASCII and match ONLY explicit effect-duration spans `(\{0\}\|\{\d+\}\|\d+(?:\.\d+)?)\s*秒(?:間\|の間)`. Recommend omitting `desc` from wire & `_match_skill_glossary()` by default (53.2% reduction + cleaner clause fidelity). |

---

## 2. Detailed Component Design

### Component 1 — `src/mimi/skill/metadata.py`
1. **Safe `depend_slot` Resolution & Cycle Guard:**
   - Map `action_id -> list[slot_index]` instead of last-wins dict comprehension.
   - Return `None` (never raw `dep_id`) when `dep_id` is external (`4` live occurrences) or ambiguous (`len > 1`), recording diagnostic counters.
   - Walk `depend_slot` chains with a `visited` set cycle guard.
   - Route `HIDDEN_EMPTY_DESC` metrics ONLY when chain resolves to a `VISIBLE` non-header slot with `hidden.type == target.type` and target lacks that metric.
2. **`action_type == 35` & `target_range` Hardening:**
   - For `at == 35`: suppress `duration` when `action_value_4 < 0`, `'消費'` in JP, or `duration >= 180`.
   - For `target_range`: require `0 < trange < _FULL_BATTLEFIELD_RANGE (2160)`, `atype not in RADIUS`, and `tcount is not None and tcount > 1` (confirming with owner whether to add the 1-skill Misaki `1050003` exception `tcount is None and "範囲" in decoded_desc`). Never emit `target_area` enum (`area`) in tags or wire.
3. **Dual Outputs in `extract_skill_group_metadata(members)`:**
   - **`actions` (slot-aligned, fixed):** iterate union of all member slots (fixing `common_slots` silent loss); record missing slots in `omitted_disputed`; suppress metric agreement whenever `action_type` disagrees across members; expose structured `disputes: list[dict]`.
   - **`clauses` (ordinal visible-aligned, new):** align visible occurrences `0..M-1` across all members; enforce `action_type` agreement before intersecting `(duration, radius, range, const_value)`; classify `kind` (`"header"` | `"effect"`) and `jp_dur_status`; record per-clause `disputed` fields and fold into `omitted_disputed`.

### Component 2 — Pure-Stdlib Deterministic Assembly (`src/mimi/ops/protocol.py`, re-exported by `src/mimi/skill/assembly.py`)
- `SKILL_ASSEMBLY_VERSION = 1`
- `format_skill_number(val)`: `18.0 -> "18"`, `18.5 -> "18.5"`, `1.05 -> "1.05"`.
- `classify_skill_clause_kind(jp, action_type) -> "header" | "effect"`.
- `inspect_jp_duration(jp, db_duration) -> {"status": "none"|"dynamic"|"matched"|"contradiction", ...}`.
- `format_clause_metric_tags(clause_meta)`: fixed order `(duration, radius, range)` -> `"(18s, 300 radius)"` / `"(18s, 600 range)"` / `"(18s)"`. Inserted before trailing sentence punctuation (`...damage (18s).`), with idempotency guard against duplicate tags.
- `assemble_popup_v2(cast_time, clauses_meta, clause_en_list) -> str`:
  - Prepends `Cast time: <X>s.` when positive & undisputed.
  - Headers: no `► `, no datamine tags, normalized trailing `:`, `\n\n` after preceding bullet, single `\n` after `Cast time:`.
  - Effects: strip accidental `► ` / `Cast time:`, inject metric tags before trailing `.`, prefix `► `.
- `sanitize_prior_en(prior_en: str) -> str`: strips legacy `Cast time: ...`, leading `► `, and legacy metric/enum fragments so `STALE` hints never re-anchor old hallucinations.

### Component 3 — Split Identity Fingerprints & Zero-Retranslation Refresh (`src/mimi/skill/state.py`)
- Bump `SKILL_METADATA_VERSION = 3`.
- Add per-group fields: `jp_text_sha256`, `facts_sha256`, `assembly_version`, `assembly_mode` (`"legacy_whole"` | `"clause_v1"`), `clauses`, and optional `clause_en: list[str]`. Keep `group_content_sha256` compatible with existing `VERIFIED` `"legacy_whole"` records and `// mimi:sk=` bootstrap stamps.
- **`sync_skill_state()` transitions:**
  - `VERIFIED` + `"legacy_whole"` + unchanged `group_content_sha256` → passthrough untouched (0 double `Cast time:`, 0 double tags).
  - `VERIFIED` + `"clause_v1"` + unchanged `jp_text_sha256` + changed `facts_sha256` (or `assembly_version`) → deterministic `assemble_popup_v2` → recompile → collision check → batch `.NET` verify → stay `VERIFIED` (**0 LLM calls**; fail closed to `STALE` if verification fails).
  - `VERIFIED` + changed `jp_text_sha256` → `STALE` with `prior_en = prev_en`.
  - `bootstrap_from_managed_tree()` → marks restored skills `assembly_mode = "legacy_whole"`.

### Component 4 — Workpack Projection & End-to-End `clause_en` Persistence (`workflow.py`, `agent_job.py`, `collector.py`)
- `workflow.py:project_skill_item()`: emits `clauses` + optional `hdr` + sanitized `prior_en` (zero `cast`, zero `act`, zero `omitted_disputed`, zero `desc` by default); embeds full `assembly_mode: "clause_v1"`, `cast_time`, and `clauses` metadata inside disk-only `compile_meta[gid]`.
- `workflow.py:commit_skill_answers(..., clause_answers=None)`: verifies `assemble_popup_v2` parity and persists `clause_en`, `assembly_mode = "clause_v1"`, `assembly_version = 1` (or `"legacy_whole"` for legacy replies).
- `agent_job.py:observe()` & `collector.py:collect()`: propagate optional `clause_en` cleanly without breaking legacy whole-popup checkpoints/responses.
- `agent_job.py:agents_md()` & `prompt()`: update `skill_effects` instructions for `@1.1` / `@1.2` clause format and group-level `@hold 1`.

### Component 5 — Thin `@1.k` Block Front-End (`src/mimi/ops/protocol.py`)
- `_compact_skill_row()`: lean `clauses_v2` wire row (zero `cast`/`act`/`omitted_disputed`/`desc`) with legacy fallback when `"clauses"` is absent.
- `_parse_block_payload()`: accept `@<N>.<K>`, reject `@hold <N>.<K>`, reject duplicate `@<N>.<K>`, reject mixing `@<N>` and `@<N>.<K>` for the same parent slot.
- `_step_agent()` pre-validation merge (before `_validate_slot_map()`): validate exact canonical clause keys `1..M`, per-clause placeholders (preventing cross-clause `{k}` drift), no JP chars / literal `\n` / `TL Note:`, run scoped `_mechanical_normalize()` per clause, run `assemble_popup_v2()` into `raw_t[str(slot)]`, persist `clause_en` + `en` atomically after existing `.NET` verification & collapse checks.
- `check_checkpoint()` & `check_response()`: accept optional `clause_en` and re-verify `assemble_popup_v2` parity fail-closed.
- Trim `SKILL_BATCH_RULE`, `SKILL_GUIDE_CORE`, `SKILL_AGENT_RULES` for `clauses_v2`.

---

## 3. Open Design Confirmations for Owner

1. **Omit `desc` (`skill_desc_jp`) from `clauses_v2` wire & `_match_skill_glossary()` by default?** *(Recommended: Yes — saves **53.2%** wire bytes vs 15.8% and stops prose targeting/pull hallucinations seen in Gold Ship `1410001`.)*
2. **`target_range` filter when `tcount is None` (0 in DB):** Strictly enforce `tcount is not None and tcount > 1` (recommended per P0 contract; drops only 1 visible skill: Misaki `1050003` `100 range` and blocks hidden knockback `1228001`), OR allow `(tcount is None and "範囲" in decoded_desc)` to retain Misaki's `100 range`?
3. **Metric Tag Style & `180s` Policy:** Confirm compact parenthetical suffix before trailing period — e.g. `...damage (18s).`, `...field (18s, 300 radius).`, `...enemies (18s, 600 range).` — keeping `180s` on non-35 buffs (`at=10`, matching 134/138 clean `VERIFIED` entries) while suppressing `at=35` mark/seal `180s` & consume durations.
4. **Keep `name` (`skill_name_jp`) on wire?** *(Recommended: Yes — only 5.6% of wire bytes and helpful theme context without prose-leak risk.)*

---

## 4. Verification & Handoff Split

- **Smart Agent Stop-Gate:** Core code across `src/mimi/skill/{metadata,assembly,state,workflow}.py` and `src/mimi/ops/{protocol,agent_job,collector}.py` → single `py -3.12 -m py_compile` → read-only live audit against `master_cdb_derived.db` + `data/skill_effects/state.json` (exact wire reduction %, hidden-action stats, shared-owner disputes, `legacy_whole` passthrough parity, simulated balance-patch 0-retranslation check) → publish `Mimi/Reports/2026-12-25_MIMI_PR6B_Skill_Assembly_Implementation.md`.
- **Chores Agent:** Author `tests/test_pr6b_skill_clauses_v2.py`, update 2 intentional assertions in `tests/test_worker_protocol_v2.py` (`SKILL_METADATA_VERSION == 3`, `SKILL_BATCH_RULE`), run scoped `ruff` + full `pytest --ignore=tests/archive` (clean config overlay) + disposable live-worker smoke test, commit on `feat/skill-clauses-v2-assembly-p6b`, merge to `main`, and publish verification report.
