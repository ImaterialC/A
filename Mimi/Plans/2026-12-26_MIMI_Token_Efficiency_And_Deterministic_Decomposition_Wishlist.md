# Mimi Overhaul Wishlist — Radical Token Reduction, Sub-Clause Decomposition & Wire Cleanup

- **Date:** 2026-12-26
- **Origin:** Owner post-trial audit after cheap-model (Luna Medium) full-backlog stress test (`Leave-it-to-Mimi` `main` @ `e485bd2f`)
- **Core Diagnosis:** Even a cheap model burned excessive quota (~170%) during trial runs because Mimi's current architecture still ships massive amounts of repetitive, decomposable, and boilerplate text to the LLM translator, combined with noisy multi-turn wire overhead. Before ever running an expensive production model, Mimi must eliminate repetitive/compositional text in Python first.

---

## 1. Boss Description Structural Decomposition (Zero-Repeat Clauses)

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
3. **Deterministic reassembly:**
   - Reassemble translated/deterministic parts in Python through `format_boss_description_en()` into final `0_MasterDB/Enemies.txt` literals (zero AI formatting burden, 100% uniform phrasing across every boss).

---

## 2. Full Shadow & Dimension Fault (`tdf_battle_effect` + All Enemy Tables) Deterministic Coverage

### Problem Observed in Live Trial
- `Enemies.txt` showed Shadow enemy names scattered and partially un-generated instead of cleanly generated across all enemy tables.
- Dimension Fault (`tdf_battle_effect`) multi-unit Shadow sentences (1–6 characters, `追加される`, `★6になる`, `専用装備が追加される`) and short effect titles (`シャドウN体追加`, `モンスターN体追加`, `シャドウ★6化`, `シャドウ強化`) must never touch an LLM.

### Required Solution
1. **Audit & expand `materialize_v4_shadow_names()` across ALL 17+ enemy tables** (not just the PR 1 subset — ensure Phase 2/3/4 enemy tables such as `labyrinth_enemy_parameter`, `invasion_enemy_parameter`, `mirage_enemy_parameter`, `zodiac_enemy_parameter`, `hunt_enemy_parameter`, `sre_enemy_parameter`, `mre_enemy_parameter`, `acn_enemy_parameter`, `empress_enemy_parameter`, `sekai_enemy_parameter`, `secret_dungeon_enemy_info`, etc., plus all Shadow suffix/variant forms like `MODE`, `＋`, `（...）` are 100% covered at 0 tokens).
2. **Complete Dimension Fault Shadow rules** (1–6 unit chains, fullwidth/halfwidth digits, optional trailing `。`, embedded `\n` line-wrap normalization, and multi-sentence combos).
3. **Clean section grouping in `Enemies.txt`** (optional grouping or ordering audit so generated Shadow names and boss comments are easy for the owner to inspect and verify as deterministically generated).

---

## 3. Compositional / Building-Block Atom Generator (`Talent.txt` & All Combinatorial Tables)

### Problem Observed in Live Trial
- Entries like `【デバッファー】ＨＰアップLv9` in `Talent.txt` are pure Cartesian combinations of common game atoms:
  - `[Role]` (`【デバッファー】`, `【アタッカー】`, `【タンク】`, ...)
  - `+ [Stat]` (`ＨＰ`, `物理攻撃力`, `魔法攻撃力`, `物理防御力`, `魔法防御力`, `クリティカル`, `クリダメ`, `ＴＰチャージ`, `回避`, `命中`, `ＨＰ吸収`, ...)
  - `+ [Modifier/Action]` (`アップ`, `ダウン`, `強化`, `軽減`, `上昇`, `耐性`, `抵抗`, `命中`, ...)
  - `+ [Level/Value]` (`Lv9`, `+10%`, `RANK5`, ...)
- Hardcoding only a tiny list of 14 exact strings in `_STATS` leaves fullwidth/halfwidth variants and unseen combinations leaking into LLM workpacks.

### Required Solution
Replace rigid one-off string lists with a **Compositional Atom Decomposer** (fullwidth/halfwidth normalized) covering:
- `Talent.txt` (`unit_role_mastery_slot_data`, `talent_quest_battle_effect`, `talent_quest_data`, `unit_role_type`, `talent`, `knight_mission_data`)
- `Items.txt` / `Equipment.txt` (Mastery materials, Memory Shards, Pure Shards, Growspheres, Rings, Blueprints, Fragments, Recipes, Rank/Enhance items)
- `Abyss.txt` / `DawnLabyrinth.txt` / `Dimension.txt` (Relic effects, battle effects, mission lines, select signs)
- `Missions.txt` / `Events.txt` / `Raids.txt` / `BattlePass.txt` / `Gacha.txt` / `StoryTitles.txt` / `Minigames.txt` (all numeric/entity-templated missions, titles, and reward lines)

Any entry composed purely of verified atomic dictionaries + known DB entities + numbers is generated deterministically in Python at **0 AI tokens**.

---

## 4. Whole-DB Automated Pattern & Placeholder Miner (Machine-Driven, Not Manual Guessing)

### Owner Requirement
Stop relying on the human owner to spot repetitive patterns manually from memory. Mimi has direct read-only access to the full 380-table `master_cdb_derived.db` and `data/mimi.db`.

### Required Solution
Build a **0-token DB Pattern & Sub-Clause Miner** (`mimi mine-patterns` / integrated into audit) that scans the **entire** extracted corpus (both whole strings AND split sub-clauses/sentences):
1. Masks all known entities with typed placeholders: `{UNIT}`, `{BOSS}`, `{GUILD}`, `{ITEM}`, `{EQUIP}`, `{AREA}`, `{ROLE}`, `{STAT}`, `{N}`.
2. Mines:
   - Whole-string templates with >= 3 unique instances.
   - Multi-line/multi-sentence sub-clauses (delimited by `\n`, `・`, `。`, `【...】`) with >= 3 occurrences across entries.
   - High-frequency prefixes, suffixes, and parenthetical modifiers (`（...）`, `【...】`).
3. Ranks every discovered template by **exact JP character & estimated token savings**, outputting an actionable report so Mimi's deterministic rules can be expanded systematically until only genuinely creative prose/dialogue remains for the LLM.

---

## 5. Worker Wire & Prompt Bloat Audit (Eliminate Wasted Tokens per Turn)

### Verified Findings from `src/mimi/ops/protocol.py` & `agent_job.py`
1. **Long paths & run IDs in `PROMPT.txt` / `AGENTS.md`:**
   - Paths like `D:\Mimi\jobs\20261225T222535Z_2c71c5964c4c\b01` and `--dispatch-id 20261225T222535Z_2c71c5964c4c` appear multiple times. Once `cwd` is inside the job folder, relative commands (`py -3.12 worker.py finish`) avoid repeating long paths/IDs.
2. **`["rule", BATCH_RULE]` (~120 tokens) is accidentally printed on EVERY `step` turn!**
   - `_render_window_lines()` unconditionally appends `["rule", ...]`, and `_step_agent()` calls `_render_batch_view()` -> `_render_window_lines()`. That re-injects ~120 tokens of rules into conversation history on **every single batch**, multiplying quadratically across turns. Fix: emit `["rule", ...]` ONLY on `worker.py batch` (startup/post-compaction recovery), **0 tokens on `step`**.
3. **Noisy `["section", ...]` & error IDs on the wire:**
   - `["section","minigames_quiz_Minigames_Quiz_p01",{"ctx":"ui","table":"asm_4_choice_data","field":"choice_1"}]` leaks long internal workpack filenames and raw SQL table names the translator doesn't need. Replace with ultra-compact context tags (`["sec","quiz_choice"]`).
   - Validation errors print meaningless 12-hex entry hashes (`item #3 (9f43bf5a9a95): ...`) that the AI never uses — drop hashes from worker stderr (`#3: ...`).
4. **Undersized 7.5 KB wire window (`WINDOW_MAX_WIRE_BYTES = 7500`) causing excessive turn-count tax:**
   - Small windows force 2 tool calls (`write _out.txt` + `run worker.py step`) per tiny batch, magnifying the quadratic conversation-history input token bill in Coding Agents. After removing boss-description bloat and `["rule"]` spam, tune window sizing (or add configurable larger batch windows for clean short strings) to drastically cut turn count.
5. **Hard Wire-Echo & Shared-Key Guards (Shipped in PR #34 @ `e485bd2f`, keep enforced):**
   - Reject JSONL wire arrays echoed as translations (`["tok", ...]`, `["rule", ...]`, etc.) at both `worker.py step` (protocol.py) and Gate 4 (`validator.py`) — note: mirror `_detect_wire_echo_leak` into `protocol.py` too so bad cheap-model echoes are caught immediately at `step` before saving checkpoints!
   - Never dispatch literal entries whose `key_collapsed_sha` is already translated in another table (`splitter.py`).

---

## 6. Execution Strategy (Zero Quota Waste Until Proven Lean)
1. Run `py -3.12 -P -m mimi.ops.rescue --apply` on the existing trial workspace to inspect the trial output in-game and generate the first live pattern census (`reports/pending_repetitive_census.md`).
2. Inspect the live census + full MasterDB pattern miner output.
3. Implement Wishlist Items #1–#5 (Boss Description Python clause splitter/dedup, full Shadow table materialization, Compositional Atom Engine for Talent/Items/Missions, whole-DB pattern miner, and wire/rule/window token cleanup).
4. Re-measure total remaining AI-bound characters & turn count on the 380-table MasterDB **before** spending quota on a high-end production model.
