# Mimi Overhaul Wishlist — Radical Token Reduction, Safe Decomposition, Auto-Rescue/Isolation & Wire Cleanup

- **Date:** 2026-12-26 (Rev 2 — Owner Rigor, Error-Isolation & Multi-Pass Planning Additions)
- **Origin:** Owner post-trial audit after cheap-model (Luna Medium) full-backlog stress test (`Leave-it-to-Mimi` `main` @ `e485bd2f`)
- **Core Diagnosis:** Even a cheap model burned excessive quota (~170%) during trial runs because Mimi's current architecture still ships massive amounts of repetitive, decomposable, and boilerplate text to the LLM translator, combined with noisy multi-turn wire overhead and all-or-nothing export failures that return nothing when a tiny subset of entries has errors. Before ever running an expensive production model, Mimi must be re-architected around **zero-leak deterministic decomposition**, **built-in auto-repair & error isolation (never fail-empty)**, and **ultra-lean worker wire traffic**.

---

## Planning Rigor & Risk Classification Matrix

Parts requiring extreme precision, zero leakage, and bulletproof invariants MUST NOT be rushed in a single pass. Every wishlist item carries an explicit **`Planning Tier`** attribute:

| Tier Attribute | Meaning & Mandatory Planning Protocol | Assigned Wishlist Items |
|---|---|---|
| **`[RIGOR: CRITICAL — MULTI-PASS SUPER-MODEL PLANNING]`** | Requires **multiple iterative planning & adversarial critique rounds** by a top-tier reasoning model (plus cross-AI stress-testing against real 380-table MasterDB + XUAT/PriconneBossDescFixup invariants) **before any implementation starts**. Zero tolerance for silent leaks, regex backtracking/mismatches, or empty-return failures. | **#1 Boss Description Structural Decomposition**, **#2 Zero-Leak Regex & Decomposition Safety Contract**, **#4 Compositional Atom Generator**, **#6 Built-in Auto-Repair, Auto-Rescue & Error Isolation (Skip + Retry)** |
| **`[RIGOR: HIGH — MULTI-PASS VERIFIED PLANNING]`** | Requires empirical verification against the full 380-table `master_cdb_derived.db` and at least 2 planning/audit passes before coding. | **#3 Full Shadow & Dimension Fault Deterministic Coverage**, **#5 Whole-DB Automated Pattern & Sub-Clause Miner** |
| **`[RIGOR: STANDARD — TARGETED DESIGN]`** | Bounded protocol/UX improvements with crisp unit/integration invariants; 1 thorough plan + verification pass is sufficient. | **#7 Worker Wire & Prompt Bloat Cleanup** |

---

## 1. Boss Description Structural Decomposition (Zero-Repeat Clauses)
- **Planning Tier:** `[RIGOR: CRITICAL — MULTI-PASS SUPER-MODEL PLANNING]`

### Problem Observed in Live Trial
`unit_enemy_data.comment`, `enemy_comment_override.comment`, and enemy-only `skill_data.description` are currently sent as **monolithic multi-paragraph blocks** to the AI translator.
- Hundreds of bosses repeat identical headers, role tags, passive bullets, HP-threshold enrage bullets, UB/skill effect lines, and nullify-bypass suffixes (`この効果はダメージが無効化された場合でも付与される。`).
- Because each boss description is 400–1,100 bytes, Mimi's 7.5 KB wire window (`WINDOW_MAX_WIRE_BYTES = 7500`) only packs ~5–8 bosses per turn, multiplying multi-turn conversation-history token taxes by 10x–20x.
- Shadow enemy descriptions (`<Unit>の姿をした特殊な魔物` + optional bullets) also leak repeatedly to the AI instead of reusing `<Unit>` + shared bullet clauses.

### Required Solution (Build-Time Python Splitter + Clause Dedup + Reassembly)
Implement the exact equivalent of the owner's `MobsRegex.txt` / `ShadowRegex.txt` structural splitting **inside Mimi's Python pipeline BEFORE AI dispatch**, while still exporting clean `O(1)` literal `Key=Value` entries into `0_MasterDB/Enemies.txt` (preserving `PriconneBossDescFixup.dll` Rev 4 compatibility with zero runtime 85-capture `sr:` lag in-game):
1. **Deterministic structural parsing (0 AI tokens):**
   - Prefix/mode/role tags: `【物理】`, `【魔法】`, `【回復】`, `【補助】`, `【ＭＯＤＥ１】`–`【ＭＯＤＥ３】`, `【特殊効果】`, `【ユニオンバースト】`, `【スキル１】`–`【スキル４】`, `【ＥＸスキル】`, `【ＳＰスキル】`, separator rules (`─────...`), and short combat role descriptors (`前衛`, `中衛`, `物理`, `近接攻撃`, `範囲攻撃`, `全体回復`, `防御力ダウン`, etc.).
   - Shadow comment header: `<Unit>の姿をした特殊な魔物` -> `A peculiar monster bearing a striking resemblance to <Unit>.` (0 AI tokens, using canonical Glossary v4 `<Unit>`).
2. **Clause-level splitting & corpus-wide deduplication:**
   - Split every boss description into: `[Tags]`, `[Lore Paragraph]`, `[Section Headers]`, and `[Bullet Lines (・...)]`.
   - Split recurring trailing boilerplate clauses (e.g., `この効果はダメージが無効化された場合でも付与される。`, `この状態異常はダメージが無効化された場合でも付与される。`) as reusable sub-clauses.
   - Parameterize boss/unit names and numeric percentages inside standard bullets (e.g., `・<Boss>のＨＰが<N>％以下になると、攻撃がさらに激しくなる。` -> `When <Boss>'s HP falls below <N>%, it attacks more ferociously.`) so identical mechanics across 500 bosses are translated **once** (or generated deterministically with **0 AI tokens**).
   - Deduplicate identical Lore paragraphs shared across Normal/Hard/VH/SP/Clan Battle tiers.
3. **Deterministic reassembly with fail-safe fallback:**
   - Reassemble translated/deterministic parts in Python through `format_boss_description_en()` into final `0_MasterDB/Enemies.txt` literals.
   - **Never emit half-translated or JP-leaked blocks:** if any single sub-clause of a boss is still untranslated or fails parity, isolate/hold ONLY that boss cleanly rather than corrupting the block or blocking unrelated bosses.

---

## 2. Zero-Leak, Zero-Empty-Return Regex & Decomposition Safety Contract
- **Planning Tier:** `[RIGOR: CRITICAL — MULTI-PASS SUPER-MODEL PLANNING]`

### Owner Mandate
Regex and decomposition rules must be engineered with extreme mathematical and empirical discipline:
- **Zero leakage:** No false-positive matches on unrelated UI/dialogue text, no partial-match corruption, no JP kana/kanji remnants, no unexpanded placeholders (`$1`, `{0}`, `@`, `[[1]]`), and no broken rich-text/NGUI tags.
- **Zero "error and return nothing" failures:** A bad regex, unmatched edge case, or `.NET` compile glitch must NEVER cause the entire pipeline to abort empty-handed (`escape dan tidak kembali apa apa`).

### Mandatory Design Invariants (To Be Hardened Across Multi-Pass Super-Model Planning)
1. **Strict boundary separation:**
   - **Build-time Python decomposition & literal materialization** (produces exact `O(1)` `Key=Value` literals in domain `.txt` files) is ALWAYS preferred for finite MasterDB catalogs so runtime XUAT cannot suffer catastrophic backtracking or greedy cross-screen leaks.
   - **Runtime XUAT regex (`r:` / `sr:`)** is reserved strictly for genuinely dynamic runtime placeholders (`{0}`, `{1}`, skill popup numbers) or proven non-enumerable patterns—and MUST be strictly anchored (`^...$`), scoped, specificity-ordered, timeout-safe, and verified against `.NET` (`[regex]::new` + sample round-trip + negative-case non-match suite).
2. **Pre-emission leak & collision proving harness:**
   - Every deterministic rule / decomposer / runtime regex must pass an automated proof suite over the real 380-table MasterDB checking: (a) 0 JP leakage in generated EN, (b) 0 unintended hits outside its declared `table.field` scope, (c) 0 cross-rule shadowing/conflicts, (d) 100% lossless XUAT codec round-trip, and (e) 0 partial-match truncation.
3. **Graceful per-rule / per-entry fallback (never fail empty):**
   - If a single runtime regex or decomposed entry fails `.NET`/codec/leak verification, quarantine ONLY that rule/entry with an explicit diagnostic and retry path while emitting all verified entries cleanly.

---

## 3. Full Shadow & Dimension Fault (`tdf_battle_effect` + All Enemy Tables) Deterministic Coverage
- **Planning Tier:** `[RIGOR: HIGH — MULTI-PASS VERIFIED PLANNING]`

### Problem Observed in Live Trial
- `Enemies.txt` showed Shadow enemy names scattered and partially un-generated instead of cleanly generated across all enemy tables.
- Dimension Fault (`tdf_battle_effect`) multi-unit Shadow sentences (1–6 characters, `追加される`, `★6になる`, `専用装備が追加される`) and short effect titles (`シャドウN体追加`, `モンスターN体追加`, `シャドウ★6化`, `シャドウ強化`) must never touch an LLM.

### Required Solution
1. **Audit & expand `materialize_v4_shadow_names()` across ALL 17+ enemy tables** (including Phase 2/3/4 enemy tables such as `labyrinth_enemy_parameter`, `invasion_enemy_parameter`, `mirage_enemy_parameter`, `zodiac_enemy_parameter`, `hunt_enemy_parameter`, `sre_enemy_parameter`, `mre_enemy_parameter`, `acn_enemy_parameter`, `empress_enemy_parameter`, `sekai_enemy_parameter`, `secret_dungeon_enemy_info`, etc., plus all Shadow suffix/variant forms like `MODE`, `＋`, `（...）`) for 100% 0-token coverage.
2. **Complete Dimension Fault Shadow rules** (1–6 unit chains, fullwidth/halfwidth digits, optional trailing `。`, embedded `\n` line-wrap normalization, and multi-sentence combos).
3. **Clean section grouping & ordering audit in `Enemies.txt`** so generated Shadow names and boss comments are transparently verifiable.

---

## 4. Compositional / Building-Block Atom Generator (`Talent.txt` & All Combinatorial Tables)
- **Planning Tier:** `[RIGOR: CRITICAL — MULTI-PASS SUPER-MODEL PLANNING]`

### Problem Observed in Live Trial
- Entries like `【デバッファー】ＨＰアップLv9` in `Talent.txt` are pure Cartesian combinations of common game atoms:
  - `[Role]` (`【デバッファー】`, `【アタッカー】`, `【タンク】`, ...)
  - `+ [Stat]` (`ＨＰ`, `物理攻撃力`, `魔法攻撃力`, `物理防御力`, `魔法防御力`, `クリティカル`, `クリダメ`, `ＴＰチャージ`, `回避`, `命中`, `ＨＰ吸収`, ...)
  - `+ [Modifier/Action]` (`アップ`, `ダウン`, `強化`, `軽減`, `上昇`, `耐性`, `抵抗`, `命中`, ...)
  - `+ [Level/Value]` (`Lv9`, `+10%`, `RANK5`, ...)
- Hardcoding only a tiny list of 14 exact strings in `_STATS` leaves fullwidth/halfwidth variants and unseen combinations leaking into LLM workpacks.

### Required Solution
Replace rigid one-off string lists with a **verified Compositional Atom Decomposer** (fullwidth/halfwidth normalized, strictly grammar-constrained so it never hallucinates or mis-assembles non-compositional prose) covering:
- `Talent.txt` (`unit_role_mastery_slot_data`, `talent_quest_battle_effect`, `talent_quest_data`, `unit_role_type`, `talent`, `knight_mission_data`)
- `Items.txt` / `Equipment.txt` (Mastery materials, Memory Shards, Pure Shards, Growspheres, Rings, Blueprints, Fragments, Recipes, Rank/Enhance items)
- `Abyss.txt` / `DawnLabyrinth.txt` / `Dimension.txt` (Relic effects, battle effects, mission lines, select signs)
- `Missions.txt` / `Events.txt` / `Raids.txt` / `BattlePass.txt` / `Gacha.txt` / `StoryTitles.txt` / `Minigames.txt` (all numeric/entity-templated missions, titles, and reward lines)

Any entry provably composed of verified atomic dictionaries + known DB entities + numbers is generated deterministically in Python at **0 AI tokens**; any partial/unknown atom falls back cleanly to the LLM queue without leaking half-translated text.

---

## 5. Whole-DB Automated Pattern & Sub-Clause Miner (Machine-Driven, Not Manual Guessing)
- **Planning Tier:** `[RIGOR: HIGH — MULTI-PASS VERIFIED PLANNING]`

### Owner Requirement
Stop relying on the human owner to spot repetitive patterns manually from memory. Mimi has direct read-only access to the full 380-table `master_cdb_derived.db` and `data/mimi.db`.

### Required Solution
Build a **0-token DB Pattern & Sub-Clause Miner** (`mimi mine-patterns` / integrated into audit) that scans the **entire** extracted corpus (both whole strings AND split sub-clauses/sentences):
1. Masks all known entities with typed placeholders: `{UNIT}`, `{BOSS}`, `{GUILD}`, `{ITEM}`, `{EQUIP}`, `{AREA}`, `{ROLE}`, `{STAT}`, `{N}`.
2. Mines:
   - Whole-string templates with >= 3 unique instances.
   - Multi-line/multi-sentence sub-clauses (delimited by `\n`, `・`, `。`, `【...】`) with >= 3 occurrences across entries.
   - High-frequency prefixes, suffixes, and parenthetical modifiers (`（...）`, `【...】`).
3. Ranks every discovered template by **exact JP character & estimated token savings**, outputting an actionable report so deterministic rules can be expanded systematically until only genuinely creative prose/dialogue remains for the LLM.

---

## 6. Built-in Auto-Repair, Auto-Rescue & Error Isolation (Skip + Quarantine + Retry Command)
- **Planning Tier:** `[RIGOR: CRITICAL — MULTI-PASS SUPER-MODEL PLANNING]`

### Problem Observed in Live Trial
During `mimi.bat` Option 2 (`Collect & Apply`), **37 divergent entries** (including 2 cheap-model wire-echo bugs `["tok","Kyaru","F"]`) caused `ExportConflictError` to **hard-abort the entire export**, returning **0 files written** despite **155,530+ valid translations** sitting ready in `mimi.db`. Similarly, any single corrupted checkpoint, malformed validation JSON, or single bad entry in a collect/export run risks blocking the entire wave with nothing usable returned.

### Required Architecture: Never Fail Empty — Repair, Isolate, Ship Good Work, Queue Retry
Replace brittle all-or-nothing aborts on recoverable entry-level errors with a strict **3-Stage Resilience Pipeline** (while still keeping fatal DB corruption/disk-safety guards intact):
1. **Stage 1 — Built-in Auto-Repair & Auto-Rescue (Deterministic, 0 AI tokens):**
   - Automatically sanitize/repair provably safe mechanical defects at both worker-step and collect/export boundaries (e.g., reject/strip wire-echo garbage `["tok", ...]`, normalize safe punctuation/tags, auto-resolve shared-key conflicts when a clear canonical authority exists — `APPROVED`/`human` > Glossary v4 reserved > Global MasterDB > deterministic literal > authoritative table rank — with automatic pre-mutation SQLite snapshot/backup and full audit log).
2. **Stage 2 — Per-Entry Error Isolation & Safe Skip (Partial-Success Export & Collect):**
   - Whenever an entry or shared-key group STILL cannot be deterministically repaired (e.g., genuine unresolvable conflict, JP leak, unbalanced tag, placeholder mismatch, failed `.NET` regex compile, or corrupt checkpoint):
     - **Quarantine & isolate ONLY that entry/key/pack** into an explicit durable quarantine ledger (`status = FLAGGED` + structured reason code + report).
     - **Skip ONLY the isolated items** and proceed to export/apply all remaining valid translations cleanly into `0_MasterDB/` so the user ALWAYS gets working output instead of an empty abort.
     - Clearly report exact counts in the terminal & dashboard: `Exported X valid entries | Auto-repaired Y | Isolated/Skipped Z (actionable retry ready)`.
3. **Stage 3 — Explicit Retry Command & Targeted Repair Dispatch:**
   - Automatically print and support a 1-command targeted retry workflow (e.g. `mimi retry-isolated` / launcher menu shortcut) that mints a minimal repair pack containing **ONLY** the isolated/skipped entries with their exact error reason and prior attempt, so zero already-valid entries are ever re-translated.

---

## 7. Worker Wire & Prompt Bloat Cleanup (Eliminate Wasted Tokens per Turn)
- **Planning Tier:** `[RIGOR: STANDARD — TARGETED DESIGN]`

### Verified Findings from `src/mimi/ops/protocol.py` & `agent_job.py`
1. **Long paths & run IDs in `PROMPT.txt` / `AGENTS.md`:**
   - Paths like `D:\Mimi\jobs\20261225T222535Z_2c71c5964c4c\b01` and `--dispatch-id ...` appear multiple times. Once `cwd` is inside the job folder, relative commands (`py -3.12 worker.py finish`) avoid repeating long paths/IDs.
2. **`["rule", BATCH_RULE]` (~120 tokens) is accidentally printed on EVERY `step` turn:**
   - `_render_window_lines()` unconditionally appends `["rule", ...]`, and `_step_agent()` calls `_render_batch_view()` -> `_render_window_lines()`. Fix: emit `["rule", ...]` ONLY on `worker.py batch` (startup/post-compaction recovery), **0 tokens on `step`**.
3. **Noisy `["section", ...]` & error IDs on the wire:**
   - Replace long workpack filenames and raw SQL `table`/`field` names with ultra-compact context tags (`["sec","quiz_choice"]`).
   - Drop meaningless 12-hex entry hashes (`item #3 (9f43bf5a9a95): ...`) from worker stderr (`#3: ...`).
4. **Undersized 7.5 KB wire window (`WINDOW_MAX_WIRE_BYTES = 7500`) causing excessive turn-count tax:**
   - Tune window sizing (and add configurable larger batch windows for clean short strings) after removing boss-description bloat and `["rule"]` spam to drastically cut multi-turn conversation-history billing.
5. **Mirror wire-echo guard directly into `protocol.py` (`worker.py step`):**
   - Catch `["tok", ...]`, `["rule", ...]`, `["batch", ...]`, etc. immediately at `worker.py step` (not only at host Gate 4 `validator.py`) so bad cheap-model echoes are rejected on the spot before ever reaching `results/`.

---

## 8. Execution & Multi-Pass Planning Strategy (Zero Quota Waste Until Proven Lean)
1. **Empirical Baseline First (0% AI quota):** Run `py -3.12 -P -m mimi.ops.rescue --apply` on the current trial workspace to inspect the trial output in-game and capture `reports/pending_repetitive_census.md`.
2. **Multi-Pass Super-Model Design Phase (for all `[RIGOR: CRITICAL]` items #1, #2, #4, #6):**
   - Run dedicated multi-pass planning & adversarial dual-AI critique (Lead AI + Smart Agent + independent Web AI review) on the exact MasterDB census data BEFORE coding.
   - Do not start implementation of any `[RIGOR: CRITICAL]` subsystem until its anti-leak proof harness, fallback/isolation semantics, and `.NET`/XUAT invariants pass multi-pass review.
3. **Phased Delivery & Measurement:**
   - Re-measure total remaining AI-bound characters, unique clauses, and estimated turn count on the 380-table MasterDB **before** spending quota on a production model.
