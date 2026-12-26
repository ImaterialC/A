# Mimi Overhaul Implementation Plan — Draft v1 (Token Efficiency, Deterministic Decomposition, Auto-Repair & Kyouka Local Sync)

- **Date:** 2026-12-26
- **Status:** Draft v1 (Lead AI Blueprint — ready for Owner Review & Smart Agent empirical refinement on Wave B/C)
- **Baseline Repo:** `ImaterialC/Leave-it-to-Mimi` (`main` @ `e485bd2fd2308bcefab6e7683829c9efc77d3935` + PR #35 in flight)
- **Upstream References:**
  - Wishlist: `Mimi/Plans/2026-12-26_MIMI_Token_Efficiency_And_Deterministic_Decomposition_Wishlist.md`
  - Kyouka Local Sync Plan: `Mimi/Plans/2026-12-26_MIMI_Kyouka_Auto_MasterDB_Sync_Plan.md`
  - Post-PR 9 GPT Audit: `ImaterialC/A@d6254cb3`
  - Prior Proven Patterns: PR 5B (`deterministic_rules.py`, >20,725 zero-token literals), PR 6B (`clauses_v2`, `-49.9%` wire size & 0% metric hallucinations), PR #34 (`rescue.py`, `WIRE_ECHO_LEAK`, shared-key split skip)

---

## 1. Executive Summary & Architectural Principles

Mimi's 345-table corpus is feature-complete for extraction, routing, Global MasterDB import, and multi-lane dispatch, but live multi-thousand-entry production runs revealed **three major sources of avoidable token burn and operator friction**:

1. **Repetitive MasterDB boilerplate still entering AI workpacks:** Beyond PR 5B's initial deterministic rules, thousands of pending rows across gameplay/endgame/minigame tables (`tdf_*`, `bsm_*`, `talent_*`, `abyss_*`, `caravan_*`, `mission_*`, `item_*`, `ex_equipment_*`, `quest_*`) follow compositional patterns built from a small finite vocabulary of game mechanics/stats/elements.
2. **Boss descriptions (`unit_enemy_data.comment`, `enemy_comment_override.comment`, enemy-only `skill_data.description`) translated as monolithic blocks:** Hundreds of bosses repeat identical headers (`【特殊効果】`, `【ユニオンバースト】`, `【スキル１】..【スキル４】`), role tags (`【物理】`/`【魔法】`), and standard mechanic bullets (`・スタン無効`, `・飛行状態を無視する`, etc.)—wasting tokens and inviting formatting drift.
3. **Wire bloat & all-or-nothing batch retries:** `worker.py step` repeats `["rule", ...]` on every turn, lacks an early `WIRE_ECHO_LEAK` guard before saving checkpoints, and forces full-batch retries when 1–2 slots out of 60 fail validation. Meanwhile, updating `master_cdb_derived.db` still requires manually launching Kyouka before `mimi.bat`.

### Non-Negotiable Guardrails (Anti-Overengineering)
- **Python 3.12 stdlib-only runtime**; `src/mimi/ops/protocol.py` MUST retain zero `mimi.*` imports.
- **`SCHEMA_VERSION = "2"` preserved** (no destructive SQLite migration; use existing `meta` table or versioned JSON sidecars if auxiliary state is needed).
- **`0_MasterDB/` stays O(1) literal-first:** All deterministic literal expansions and Boss Description reassemblies emit **exact `Key=Value` literals** (ZERO new runtime XUAT `r:`/`sr:` rules; strict `PriconneBossDescFixup.dll Rev 4` literal-only `Enemies.txt` contract).
- **Strict precedence & zero-oscillation:**
  `APPROVED / human` > active `worker_*` > `V4_AUTHORITATIVE_ORIGINS` > `global_masterdb` > `mimi_deterministic_literal`.
- **Portable `config/default_config.json` defaults** preserved (`derived_db_path = ""`, `priconne_tl_root = ""`, `ops.pilot_verified_modes = []`, `ops.agent_jobs_dir = null`, `kyouka_auto_sync.enabled = false`).
- **Empirical-first rule creation:** Every new deterministic rule or lexicon entry in Wave B MUST be justified by a live read-only census (`mimi rescue --census`) against `data/mimi.db` showing real pending row savings and zero false-positive collisions.

---

## 2. Sequenced Delivery Waves (PR Roadmap)

| Wave | PR | Scope | Execution Tier | Local Agent Quota |
|---|---|---|---|---|
| **Wave A1** | **PR #35** *(in flight)* | Post-PR 9 GPT audit fixes (`F-01`..`F-05`, `H-01`) | Tier 1 (Lead Remote MCP + GitHub CI) | **0%** |
| **Wave A2** | **PR #36** | Kyouka Headless Local MasterDB Auto-Sync (`kyouka_sync.py`) | Tier 1 (Lead Remote MCP + GitHub CI) | **0%** |
| **Wave A3** | **PR #37** | Worker Protocol Wire Cleanup (`rule` suppression on `step` + worker-side `WIRE_ECHO_LEAK` guard) | Tier 3 (Chores 1-pass) or Local Patch | **Minimal** |
| **Wave B1** | **PR 10** | **5-Class Deterministic Engine + Mimi Lexicon (`config/mimi_lexicon.json`)** | Tier 4 (Smart Plan-Refine -> Code) + Tier 3 Verify | **Focused** |
| **Wave B2** | **PR 11** | **Boss Description Clause Decomposer & Cross-Boss Deduplicator (Literal-Only `Enemies.txt`)** | Tier 4 (Smart Plan-Refine -> Code) + Tier 3 Verify | **Focused** |
| **Wave C** | **PR 12** | **Autonomous Error Isolation, Slot-Level Targeted Retry & Auto-Repair Loop** | Tier 4 (Smart Plan-Refine -> Code) + Tier 3 Verify | **Focused** |

---

## 3. Detailed Technical Design by Wave

### Wave A2 — Kyouka Headless Local MasterDB Auto-Sync (PR #36)
**Goal:** Allow `mimi.bat` (`auto-sync`) and `mimi sync-kyouka` to automatically invoke a locally configured Kyouka executable/CLI to rebuild `master_cdb_derived.db` whenever the user opts in, without leaving Mimi or touching network/game files unexpectedly.

- **Config (`src/mimi/config.py`, `config/default_config.json`):**
  ```json
  "kyouka_auto_sync": {
    "enabled": false,
    "kyouka_cmd": [],
    "working_dir": "",
    "timeout_seconds": 300,
    "min_interval_seconds": 3600,
    "fail_open": true
  }
  ```
  - `enabled` defaults to `false` in `default_config.json` (100% safe for CI & clean installs; opt-in via `local_config.json`).
  - Strict validation: `kyouka_cmd` must be a non-empty `list[str]` when `enabled=true`; reject shell metacharacters / always run `subprocess.run(..., shell=False)`.
- **New Module (`src/mimi/extract/kyouka_sync.py`):**
  - `maybe_sync_kyouka_masterdb(cfg, *, force=False, progress=None) -> KyoukaSyncResult`:
    1. **Active-dispatch guard:** If `manifest.get_pointer(cfg).get("active")` is `True`, skip Kyouka invocation immediately with a warning so in-flight dispatches never suffer mid-run snapshot drift.
    2. **Cooldown & mtime check:** Skip if `derived_db_path` exists and was refreshed within `min_interval_seconds` (unless `force=True`).
    3. **Snapshot safety:** Record pre-run `(sha256, mtime_ns)` of `derived_db_path` and `cdb_master_provenance.json`. Invoke `subprocess.run(kyouka_cmd, cwd=working_dir, timeout=timeout_seconds, capture_output=True, text=True, encoding="utf-8", errors="replace")`.
    4. **Post-run verification:** Validate output `derived_db_path` with `validate_sqlite_file()` + `inspect_kyouka_provenance()` (fail-closed on corrupt output; honor `fail_open=true` only when `derived_db_path` remains valid and untouched on transient launcher failure).
- **Wiring (`src/mimi/ops/auto_flow.py`, `src/mimi/cli.py`):**
  - `auto_sync()` calls `maybe_sync_kyouka_masterdb()` before computing `db_sha` when `cfg.kyouka_auto_sync.enabled` is `True`.
  - Add explicit CLI command `mimi sync-kyouka [--force]` for on-demand refresh.
- **Tests (`tests/test_kyouka_auto_sync.py`):** Disabled-by-default no-op, active-dispatch skip, cooldown skip, successful fake-CLI update, non-zero exit with `fail_open=True` vs `fail_open=False`, corrupt post-run DB rejection.

---

### Wave A3 — Worker Protocol Wire Cleanup & Early Wire-Echo Guard (PR #37)
**Goal:** Eliminate redundant per-turn prompt tokens in `worker.py` (`src/mimi/ops/protocol.py`) and catch wire-echo leaks immediately at `step` time instead of waiting until `auto-collect-apply`.

1. **Stop Repeating `["rule", ...]` on Steady-State `step` Turns:**
   - Currently `_render_window_lines()` emits `["rule", BATCH_RULE]` / `["rule", SKILL_BATCH_RULE]` on **every** window, including `step`'s returned next batch (~100–130 tokens repeated on every single turn × hundreds of turns).
   - Change `_render_window_lines(..., include_rule: bool = True)`:
     - `worker.py batch` (initial fetch AND post-compaction recovery): `include_rule=True` (always re-anchors rules after compaction!).
     - `worker.py step` (steady-state continuation): `include_rule=False` (unless `ptype` switches between `ordinary` and `skill_effects` on the next window, in which case emit `["rule", ...]` once for the new mode!).
   - Keep `["ok", {"next_printed": true, ...}]` intact.
2. **Worker-Side `WIRE_ECHO_LEAK` Guard (`check_answer()` & `check_skill_answer()`):**
   - Mirror `validator.py`'s `WIRE_ECHO_LEAK` check (`^[\s]*\[\s*(?:\d+|"batch"|"section"|"glossary"|"tok"|"rule"|"speakers"|"ok"|"status")\s*,`) directly inside `protocol.py` (stdlib-only) so any Agent accidentally pasting raw JSONL wire lines into `_out.txt` is rejected immediately on `worker.py step` (exit 5) before a corrupt checkpoint ever lands in `results/`.
3. **Update Affected Tests (`tests/test_worker_protocol_v2.py`):**
   - Update `test_fresh_worker_rule_and_hold_progress` to assert `rule` appears on `batch` and on `ptype` transition, and is omitted on same-type `step` continuations.
   - Add regression test confirming `worker.py step` rejects wire-echo payloads (`[1,"..."]`, `["section",...]`).

---

### Wave B1 — 5-Class Deterministic Rule Engine + Reusable Mimi Lexicon (PR 10)
**Goal:** Maximize zero-token `O(1)` literal coverage across the remaining pending 345-table corpus using a clean, structured, auditable rule engine rather than an ad-hoc flat list of regexes.

#### Architecture (`src/mimi/workpack/deterministic_rules.py` + `config/mimi_lexicon.json`)
Organize deterministic materialization into **5 explicit rule classes** evaluated in strict priority order:

| Class | Name | Inputs Allowed | Examples | Risk |
|---|---|---|---|---|
| **Class 1** | Static Boilerplate | Exact JP string match (table/field-scoped) | Fixed UI/status/unlock boilerplate, repeated minigame labels | Zero |
| **Class 2** | Parametric Numeric / Rank / Level | Digits (`0-9`, `０-９`), ranks, waves, stages, multipliers | `Lv.{N}`, `RANK {N}`, `WAVE {N}`, `EX{N}`, `スコア{N}以上達成`, `{N}回クリア` | Zero |
| **Class 3** | Glossary-Entity Compositional | Glossary v4 canonical names (`avatar_jp_to_en`, guilds, places) | Shadow names/comments, Dimension Fault (1–6 units), Memory Shards, Unit Emblems, Character Story titles | Low (v4-bound) |
| **Class 4** | **Mimi Lexicon Compositional** | Curated `config/mimi_lexicon.json` (stats, elements, ailments, roles, combat modifiers) | `tdf_battle_effect`, `talent_*` / Princess Knight nodes, `abyss_*` buffs, `bsm_*` bonuses, `caravan_dish` sub-effects, `ex_equipment` stat lines | Low (whitelist-only) |
| **Class 5** | Existing-Literal Base Propagation | Already `REVIEWED`/`APPROVED` base literals in `mimi.db` (`known_literal_by_jp`) | Equipment fragments/blueprints, `+`/`++` derived items/skills, mission targets referencing translated quests/items | Low (`waiting_for_base` honest counter) |

#### `config/mimi_lexicon.json` Design (Lean & Audited)
- Single small JSON file (~150–300 verified entries max, loaded once inside `MaterializationContext`):
  - `stats`: `物理攻撃力 -> Physical Attack`, `魔法攻撃力 -> Magic Attack`, `物理防御力 -> Physical Defense`, `魔法防御力 -> Magic Defense`, `物理クリティカル -> Physical Critical`, `魔法クリティカル -> Magic Critical`, `HP吸収 -> HP Drain`, `TP上昇 -> TP Boost`, `TP消費軽減 -> TP Retain`, `回復量上昇 -> Recovery Boost`, `回避 -> Dodge`, `命中 -> Accuracy`, etc.
  - `elements`: `火属性 -> Fire`, `水属性 -> Water`, `風属性 -> Wind`, `光属性 -> Light`, `闇属性 -> Dark` (aligned with Glossary v4 & PriconneRe-TL).
  - `roles_and_targets`: `味方全体 -> all allies`, `敵全体 -> all enemies`, `前衛 -> Front`, `中衛 -> Middle`, `後衛 -> Back`, etc.
  - `ailments_and_statuses`: aligned 100% with `SKILL_GUIDE_CORE` (`誘惑 -> Charm`, `暗闇 -> Blind`, `呪い -> Curse`, `呪詛 -> Hex`, `火傷 -> Burn`, `毒 -> Poison`, `猛毒 -> Venom`, `スタン -> Stun`, `束縛 -> Bind`, `石化 -> Petrify`, `凍結 -> Freeze`, `混乱 -> Confuse`, `スロウ -> Slow`).
- **Validation Gate:** Every lexicon entry MUST be validated against Glossary v4 `avoid` terms (`enforce="error"`) at load/test time so Mimi Lexicon can NEVER contradict Glossary v4.

#### Smart Agent Pre-Coding Step (Required Before Adding Rules)
1. Run `py -3.12 -m mimi rescue --census` (or extended table/field skeleton census) read-only on live `data/mimi.db` to extract the **top 30 pending skeleton families** with exact entry counts.
2. Only implement Class 1–5 rules that eliminate **>= 25 pending rows each** (or close a complete table cleanly) with **0% technical validation errors** and **0 shared-key conflicts**.
3. Report exact before/after pending counts and zero-churn warm `auto_sync()` proof.

---

### Wave B2 — Boss Description Structural Decomposer & Cross-Boss Deduplication (PR 11)
**Goal:** Apply the proven PR 6B `clauses_v2` paradigm to `unit_enemy_data.comment`, `enemy_comment_override.comment`, and enemy-only `skill_data.description` while keeping `0_MasterDB/Enemies.txt` **100% literal `Key=Value` (`PriconneBossDescFixup Rev 4`)**.

#### Problem & Opportunity
- Live `data/mimi.db` contains thousands of pending enemy/boss descriptions (`unit_enemy_data.comment` + `enemy_comment_override.comment` + enemy `skill_data.description`).
- Structurally, every JP boss description decomposes into:
  1. **Role prefix (optional):** `【物理】`, `【魔法】`, `【支援】`, `【回復】`, `【妨害】`, `【防御】` -> deterministic `Class 4` mapping (`[Physical]`, `[Magic]`, `[Support]`, `[Healer]`, `[Obstruction]`, `[Defense]`).
  2. **Lore / intro block:** 1–3 sentences unique to that boss (often shared across Normal/Hard/Very Hard/SP/EX tiers of the same boss!).
  3. **Section headers:** `【特殊効果】`, `【ユニオンバースト】`, `【スキル１】..【スキル５】`, `【スキル{0}】`, `【通常攻撃】`, `【モード１】..【モード３】`, `【マルチターゲット】`, `【部位】` -> **100% Python-translated (0 AI tokens)**.
  4. **Mechanic bullets (`・...`):** Many bullets repeat verbatim across dozens/hundreds of bosses (e.g., ailment immunities, flight-ignore, break-gauge rules, TP-drain rules, multi-target damage transfer).

#### Lean Design (Zero Schema Bump, Zero XUAT Regex)
1. **New Pure Module (`src/mimi/xuat/boss_clauses.py`):**
   - `decompose_jp_boss_desc(jp_text: str) -> BossDescAST | None`:
     - Parses only clean, unambiguous JP boss blocks containing standard `【...】` headers and/or `・` bullets.
     - Returns `None` (graceful fallback to existing whole-entry translation!) for non-standard/exotic layouts so edge cases never break.
   - **Deterministic Clause Resolver:**
     - Resolves Role Tags & Standard Headers via static table (`0` AI tokens).
     - Resolves known standard mechanic bullets via **Class 4 Mimi Lexicon** + **verified Boss Clause Memory** (`data/boss_clauses/cache.json` — keyed by `sha256(normalized_jp_clause)`, populated automatically from already `REVIEWED`/`APPROVED` Global & worker boss descriptions whose AST aligns 1:1 with JP!).
   - **Cross-Boss Novel Clause Deduplication & Reassembly:**
     - Any boss description whose **100% of clauses** resolve deterministically (or from verified Boss Clause Memory) is **materialized immediately with 0 AI tokens** (`origin="mimi_boss_clause_assembled"`), passed through `format_boss_description_en()` + `validate_translation()`, and written to `translations` as `REVIEWED`!
     - For partially resolved boss descriptions:
       - Option A *(Recommended — Minimal & Zero Protocol Risk)*: During `split_workpacks`, attach pre-resolved header/clause hints (`boss_clauses_en`) OR emit a dedicated compact `boss_clauses` pack only for the unique unresolved JP clauses across the pending boss queue; once collected and verified into `data/boss_clauses/cache.json`, a deterministic assembly pass immediately materializes every unblocked boss description as a complete literal `Key=Value` in `mimi.db`!
       - **Smart Agent Plan-Refine Checkpoint:** Measure on live `data/mimi.db` exactly how many unique clauses exist across all pending boss descriptions vs total raw JP chars (expected **55–75% JP token reduction**), and verify whether Option A (dedup clause queue -> deterministic literal assembly) cleanly preserves pronoun/subject continuity for boss lore vs mechanic bullets (recommendation: keep boss lore blocks intact per-boss if multi-sentence, deduplicate mechanic bullets & headers globally).
2. **Invariants:**
   - Every assembled boss description runs through `format_boss_description_en()` + `validate_translation()` (strict placeholder/tag/JP-leak/glossary parity) and obeys `expand_enemy_skill_slot_placeholders()` (`【スキル{0}】` -> `１..４`).
   - `0_MasterDB/Enemies.txt` remains **100% literal `Key=Value`** (`PriconneBossDescFixup Rev 4`).

---

### Wave C — Autonomous Error Isolation, Targeted Retry & Auto-Repair (PR 12)
**Goal:** Stop wasting full-batch output tokens when 1–2 entries fail validation in a 60-entry window, and turn recurring post-collection conflicts into 1-pass deterministic repairs.

1. **Per-Slot Error Isolation & Targeted Retry in `worker.py step` (`src/mimi/ops/protocol.py`):**
   - **Current Bottleneck:** In a 60-entry window (`_out.txt`), if slot `#47` fails validation (e.g., missing `{0}`, stray `[[Word]]`, or Glossary `avoid` hit), `step` rejects all 60 entries (`exit 5`, 0 checkpoints written). Even with editable `_out.txt`, weaker/compacted Agents frequently rewrite all 60 slots or panic-hold valid slots.
   - **Proposed Mechanism (Safe Two-Phase Retry without Breaking Atomic Checkpoints):**
     - When `step` validates a batch of `N` slots and **some slots pass (`>= 1`) while a minority fail (`<= 25%` or `<= 10` slots)** — AND there are **no systemic errors** (no batch token mismatch, no `detect_batch_collapse`, no missing/duplicate slot indices, no parse error):
       - **Commit every passing slot's checkpoint atomically to `results/` right away!**
       - Record the failing slot(s) and return exit code `5` (or structured `["partial", {"saved": K, "failed": F, "retry_batch": "<new_8hex>"}]` + compact lines ONLY for the `F` failing slots with exact error reasons!).
       - Wait — **critical compatibility check for Smart Agent:** Should partial-commit return `exit 0` with `["partial", ...]` + next mini-batch of ONLY the failing slots, OR `exit 5` without deleting `_out.txt`?
       - **Lead Recommendation:** Keep `_out.txt` auto-delete strictly on clean full success; on partial-commit, commit the `K` valid checkpoints to `results/` so the **next** natural turn window automatically shrinks to ONLY the `F` remaining failing slots (or keeps them pinned at the front of the active window), emit `["partial", {"saved": K, "failed": F, "errors": [...]}]` + the fresh mini-batch lines of those `F` slots, and unlink `_out.txt` (or let the Agent overwrite `_out.txt` with just `1..F`!). That eliminates 100% of re-translating the `K` already-valid entries while keeping `results/` 100% atomic and resumable!
     - **Hard Safety Stop:** Never partial-commit if `detect_batch_collapse` fires, if `> 25%` of slots fail (indicates systemic prompt confusion), or if JSON/block syntax failed to parse.
2. **Host-Side Safe Auto-Repair (`src/mimi/ops/protocol.py` & `src/mimi/ops/rescue.py`):**
   - Audit actual `FLAGGED` and rejected entries from live `data/mimi.db` / `reports/glossary_v4/review_queue_latest.json`.
   - Promote ONLY provably lossless mechanical repairs into `_mechanical_normalize()` (with existing parity rollback guard):
     - Strip accidental double-brackets around plain unmasked English words ONLY when source JP has zero glossary tokens (`expected_tokens == []`) and inner text matches plain ASCII prose (e.g., `[[Landosol]]` -> `Landosol`)? **Caution:** Weigh carefully during Smart Agent Plan review — rejecting `[[Word]]` may be safer than auto-stripping if it masks a dropped real token, so only auto-strip when `expected_tokens` is empty OR keep strict reject with targeted 1-slot retry!
     - Standardize `mimi rescue` integration: surface a concise actionable hint in `auto_collect_apply` whenever `ExportConflictError` or `FLAGGED` entries occur (`Run '.\mimi.bat rescue --apply' or inspect ...`).
3. **Observability (`ops/health.py` & `ops/dashboard.py`):**
   - Optionally expose `partial_retries` / `wire_kb` efficiency stats in the health banner without adding disk writes or breaking `HEALTH_SCHEMA_VERSION = 1`.

---

## 4. Verification & Acceptance Gates

Every PR in this overhaul must pass:
1. `python -m compileall -q src`
2. `python -m pytest -q --tb=short` (Windows Python 3.12 CI + local disposable real-DB smoke for Wave B/C)
3. `python -m ruff check --no-cache tests src/mimi/cli.py src/mimi/config.py src/mimi/glossary src/mimi/ops src/mimi/skill src/mimi/workpack`
4. **Domain-Specific Quantitative Gates:**
   - **PR #36 (Kyouka Auto-Sync):** Default config `enabled=false`; active dispatch blocks Kyouka run; corrupt output fails closed.
   - **PR #37 (Wire Cleanup):** `step` steady-state output omits `["rule", ...]`; wire-echo payload rejected at `worker.py step` exit `5`.
   - **PR 10 (5-Class + Lexicon):** Measurable live pending reduction reported per class; `0` Glossary v4 `avoid` conflicts in `mimi_lexicon.json`; `0` shared-key conflicts; warm `auto_sync()` `0` churn; `validate_xunity.py` PASS.
   - **PR 11 (Boss Decomposer):** Measurable live Boss JP-token reduction (`>= 45%` target); `0_MasterDB/Enemies.txt` 100% literal-only (`0` regexes); `format_boss_description_en()` idempotence 100%; `mimi audit-boss-coverage` PASS.
   - **PR 12 (Error Isolation & Targeted Retry):** Live worker smoke confirms 59/60 valid slots commit and only 1 failing slot retries; systemic failure (`>25%` or collapse) writes `0` checkpoints.

---

## 5. Open Questions for Owner / Smart Agent Refinement (Before Wave B Coding)

1. **Wave B2 (Boss Decomposer) Scope:** Should Boss Lore paragraphs (1–3 narrative sentences) remain whole per-boss while Headers + Role Tags + Mechanic Bullets (`・...`) are deduplicated globally, or should identical multi-tier Boss Lore paragraphs (Normal/Hard/VH/SP) also deduplicate by exact SHA-256? *(Lead recommendation: deduplicate both exact Lore paragraphs and individual Mechanic Bullets by exact JP SHA-256, keeping multi-sentence lore unsplit so prose flow never breaks.)*
2. **Wave C (Partial-Commit Retry) Exit Semantics:** When 58/60 slots pass and 2 fail, should `worker.py step` save the 58 valid checkpoints and immediately print a fresh 2-slot mini-batch with `exit 0` (so autonomous Agents continue seamlessly without confusion) or `exit 5`? *(Lead recommendation: `exit 0` with `["partial", {"saved": 58, "retry": 2, "errors": [...]}]` + the 2-slot retry batch printed immediately, reserving `exit 5` for systemic/parse/zero-progress failures — to be stress-tested in Smart Agent Plan review.)*
3. **Wave A3 (`protocol.py`) Timing:** Land right after PR #36 (via 1-pass Chores Agent) or bundle cleanly with Wave C (`PR 12`) if you prefer touching `protocol.py` only once? *(Lead recommendation: land A3 early so every Wave B/C live test already benefits from lower wire tokens and early `WIRE_ECHO_LEAK` rejection.)*
