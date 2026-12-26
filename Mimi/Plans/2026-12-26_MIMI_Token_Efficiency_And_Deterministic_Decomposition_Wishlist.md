# Mimi Master Overhaul Wishlist — 5-Class Deterministic Engine, Dedicated Lexicon, Auto-Rescue/Isolation, Audit Fixes & Kyouka Sync

- **Date:** 2026-12-26 (Rev 3 — 5-Class Regex Taxonomy, Mimi Deterministic Lexicon, Post-PR9 GPT/Qwen Audit Consolidation & Kyouka CLI Sync)
- **Origin:** Owner post-trial architectural review (`Leave-it-to-Mimi` `main` @ `e485bd2f`) + Post-PR 9 GPT Audit (`ImaterialC/A@d6254cb3`) + Qwen Audit (`Qwen_markdown_20261226_p08y3l7mf.md`) + Lead Kyouka CLI Contract (`ImaterialC/A@fc7fb6cd`, Kyouka PR #199 `v1.0.144`)
- **Core Goal:** Before running an expensive production LLM, strip every predictable/compositional/repetitive line out of the AI workload using a disciplined **5-Class Deterministic & Regex Architecture + Mimi's own Deterministic Lexicon**, make the pipeline **self-healing (Auto-Repair / Auto-Rescue / Per-Entry Isolation + Retry — never fail empty)**, close confirmed PR 9 stability defects (`F-01`..`F-05`, `H-01`, `A-1`), trim worker wire bloat, and connect Kyouka's headless MasterDB updater.

---

## Planning Rigor & Risk Classification Matrix

Parts requiring extreme precision, zero leakage, and bulletproof invariants MUST NOT be rushed in a single pass. Every item carries an explicit **`Planning Tier`**:

| Tier Attribute | Meaning & Mandatory Planning Protocol | Assigned Items |
|---|---|---|
| **`[RIGOR: CRITICAL — MULTI-PASS SUPER-MODEL PLANNING]`** | Requires **multiple iterative planning & adversarial critique rounds** by a top-tier reasoning model (plus cross-AI stress-testing against the real 380-table MasterDB + XUAT/PriconneBossDescFixup invariants) **before any implementation starts**. Zero tolerance for silent leaks, regex backtracking/mismatches, or empty-return failures. | **#1 Five-Class Deterministic & Regex Architecture + Zero-Leak Safety Contract**, **#2 Mimi Dedicated Deterministic Lexicon (`mimi_lexicon.json`)**, **#3 Boss Description Structural Decomposer (Class 5)**, **#5 Built-in Auto-Repair, Auto-Rescue & Error Isolation (Skip + Retry)** |
| **`[RIGOR: HIGH — MULTI-PASS VERIFIED PLANNING]`** | Requires empirical verification against the full 380-table `master_cdb_derived.db` and at least 2 planning/audit passes before coding. | **#4 Whole-DB Automated Pattern & Sub-Clause Miner**, **#6 Post-PR 9 Stability & Integrity Fixes (`F-01`–`F-05`, `H-01`)** |
| **`[RIGOR: STANDARD — TARGETED DESIGN]`** | Bounded contract/UX/hygiene improvements with crisp unit/integration invariants; 1 thorough plan + verification pass is sufficient. | **#7 Worker Wire & Prompt Bloat Cleanup**, **#8 Kyouka Headless Local MasterDB Auto-Sync (`--update-master-db --json`)**, **#9 Repo Hygiene: Extract 383 MB `GlobalMasterData/` Binaries (`A-1`)** |

---

## 1. Five-Class Deterministic & Regex Architecture + Zero-Leak Safety Contract
- **Planning Tier:** `[RIGOR: CRITICAL — MULTI-PASS SUPER-MODEL PLANNING]`

### Owner's 5-Class Taxonomy (Explicit Separation of Concerns)
Instead of mixing unrelated patterns into one ad-hoc rule list, Mimi's deterministic/regex layer is formally divided into **5 distinct classes**, each with its own strict grammar, emission target (build-time `O(1)` literal vs. runtime `.NET`-verified regex), and leak-proof verification harness:

| Class | Name | Examples | Primary Resolution Mechanism |
|---|---|---|---|
| **Class 1** | **Numbering / Numeric Template** | `プレイヤーLvを(\d+)にしよう`, floors, stages, counts, scores, dates, percentages | Build-time literal materialization for finite MasterDB rows (`O(1)` in domain `.txt`); runtime `r:` strictly for dynamic `{0}`/`{1}` runtime placeholders. Strict singular/plural (`1` vs `2+`) and fullwidth↔halfwidth digit normalization. |
| **Class 2** | **MasterDB-Derivable Entity Patterns** | `<Unit>のシャドウ` across **all 17+ enemy tables**, Memory Shards, Pure Shards, Growspheres, Rings, Equipment Fragments/Blueprints, Quest Area stages, Boss Emblems, Bond Titles | Lookup against Glossary v4 + already-resolved MasterDB base entities. Audit & expand `materialize_v4_shadow_names()` so Shadow names are 100% deterministically generated across Phase 1–4 enemy tables (not scattered/un-generated in `Enemies.txt`). |
| **Class 3** | **Variable / Compositional Atom Patterns** | `Talent.txt` (`【デバッファー】ＨＰアップLv9` = `[Role]` + `[Stat]` + `[Modifier]` + `[Lv]`), Mastery items/descriptions, Relic effects, Attribute/Element upgrades, Select Signs | Compositional parser backed by **Mimi's Dedicated Deterministic Lexicon (#2)** (fullwidth↔halfwidth normalized). Covers arbitrary valid Cartesian combinations without hardcoding tiny 14-item lists; falls back cleanly to LLM if any unknown atom appears. |
| **Class 4** | **Recursive / Multi-Entity Chain Patterns** | Dimension Fault (`tdf_battle_effect`) 1–6 unit Shadow chains (`A、B、Cのシャドウが追加される` / `が★6になる` / `に専用装備が追加される`), multi-sentence chained battle effects, compound effect lists | Recursive/iterative Python parser splitting chains (`、` / `と` / `。` / embedded `\n`), resolving each entity atom via Class 2 + Lexicon, and reassembling natural English (`A, B, and C's Shadows...`) as `O(1)` literals — avoiding XUAT's runtime `sr:` recursion penalty (`MaxTextParserRecursion=1`). |
| **Class 5** | **Structural Monster / Boss Description Decomposer** | `unit_enemy_data.comment`, `enemy_comment_override.comment`, enemy-only `skill_data.description`, Shadow descriptions (`<Unit>の姿をした特殊な魔物` + bullets) | Build-time Python structural splitter + clause deduplication + deterministic reassembly into `0_MasterDB/Enemies.txt` (detailed in **#3**). |

### Mandatory Zero-Leak, Zero-Empty-Return Safety Contract
- **Zero leakage:** Automated proof harness over the real 380-table MasterDB must verify: (a) 0 JP kana/kanji remnants in generated EN, (b) 0 false-positive hits outside declared `table.field` scope, (c) 0 unexpanded placeholders (`$1`, `{0}`, `@`, `[[1]]`), (d) 0 broken Unity/NGUI tags, (e) 100% lossless XUAT codec round-trip, and (f) `.NET` compile + positive/negative test suite for any runtime regex.
- **Zero empty-return failures:** Any single rule or decomposed entry that fails verification is quarantined/isolated individually (falling back to the normal LLM queue or isolated retry ledger) — it must NEVER crash the pipeline or return empty output.

---

## 2. Mimi Dedicated Deterministic Lexicon (`config/mimi_lexicon.json`)
- **Planning Tier:** `[RIGOR: CRITICAL — MULTI-PASS SUPER-MODEL PLANNING]`

### Owner Design Principle
Universal **Glossary v4** (`PriconneRe-TL/docs/glossary/`) governs lore, characters, honorifics, character voices, guilds, places, and story terminology. Mimi should NOT pollute Universal Glossary v4 with mechanical game tokens, nor should Mimi force an AI translator to waste tokens translating fixed combat/UI vocabulary 1-by-1.

### Required Solution
Create a dedicated, versioned, stdlib-loaded **`config/mimi_lexicon.json`** owned exclusively by Mimi for unambiguous, deterministic game vocabulary:
- **Combat & Stat Atoms (with context-aware short vs. long forms):**
  - `物理` → `Physical` | `魔法` → `Magic` | `回復` → `Healing` | `補助` → `Support`
  - `物理攻撃力` → `P.ATK` (skill/compact) / `Physical Attack` (prose)
  - `魔法攻撃力` → `M.ATK` / `Magic Attack`
  - `物理防御力` → `P.DEF` / `Physical Defense`
  - `魔法防御力` → `M.DEF` / `Magic Defense`
  - `ＨＰ`, `ＴＰ`, `クリティカル`, `クリダメ`, `ＴＰチャージ`, `ＴＰ上昇`, `ＴＰ消費軽減`, `回避`, `命中`, `ＨＰ吸収`, `回復量上昇`, `行動速度`, `与ダメージ`, `被ダメージ`
- **Modifiers / Actions / Tiers:** `アップ`/`ダウン`/`強化`/`軽減`/`上昇`/`耐性`/`抵抗`/`無効`/`解除`/`付与`, `小`/`中`/`大`/`特大`, `NORMAL`/`HARD`/`VERY HARD`/`EX`/`SPECIAL`/`MODE1..3`
- **Roles & Elements:** `アタッカー`/`ブレイカー`/`バッファー`/`デバッファー`/`ブースター`/`ヒーラー`/`タンク`/`ジャマー`; `火`/`水`/`風`/`光`/`闇`
- **Canonical Entity/System Atoms & Structural Headers:** `シャドウ` → `Shadow`, `モンスター` → `Monster`, `専用装備` → `Unique Equipment`, `【特殊効果】` → `[Special Effects]`, `【ユニオンバースト】` → `[Union Burst]`, `【スキル１..４】` → `[Skill 1..4]`, `【ＥＸスキル】` → `[EX Skill]`, `【ＳＰスキル】` → `[SP Skill]`, etc.
- **Strict Non-Overlap & Precedence Rule:** Universal Glossary v4 always wins for lore/character/guild/story identities; `mimi_lexicon.json` feeds Classes 1–5 deterministic Python generation (0 AI tokens) and is never dumped wholesale into LLM prompts.

---

## 3. Boss Description Structural Decomposer (Class 5 — Zero-Repeat Clauses)
- **Planning Tier:** `[RIGOR: CRITICAL — MULTI-PASS SUPER-MODEL PLANNING]`

### Problem Observed in Live Trial
Monolithic 400–1,100 byte boss descriptions pack only ~5–8 entries per 7.5 KB wire window and repeat identical passive buffs, HP-enrage lines, nullify-bypass suffixes (`この効果はダメージが無効化された場合でも付与される。`), tags, and Shadow intros across hundreds of bosses.

### Required Solution (Build-Time Python Splitter + Dedup + Reassembly)
Implement the build-time Python equivalent of `MobsRegex.txt` + `ShadowRegex.txt` BEFORE AI dispatch while still emitting clean `O(1)` literals to `0_MasterDB/Enemies.txt` (100% compatible with `PriconneBossDescFixup.dll` Rev 4, zero runtime 85-capture `sr:` lag):
1. Parse and translate structural headers, role/mode tags, separators, and Shadow intros (`<Unit>の姿をした特殊な魔物`) via **#2 Mimi Lexicon + Glossary v4 (0 AI tokens)**.
2. Split remaining boss body into atomic reusable parts: `[Lore]`, `[Bullet Clauses]`, and recurring `[Trailing Boilerplate Suffixes]`.
3. Parameterize boss/unit names and percentages in standard combat bullets (e.g., HP-threshold enrage lines) so identical mechanics across 500 bosses are translated **once** (or generated at **0 tokens**).
4. Deduplicate identical Lore paragraphs and identical mechanic bullets corpus-wide before AI dispatch.
5. Reassemble deterministically through `format_boss_description_en()` into `0_MasterDB/Enemies.txt`. If any single clause of a boss is missing or fails validation, isolate ONLY that boss cleanly rather than leaking half-translated JP or blocking unrelated bosses.

---

## 4. Whole-DB Automated Pattern & Sub-Clause Miner (Machine-Driven Discovery)
- **Planning Tier:** `[RIGOR: HIGH — MULTI-PASS VERIFIED PLANNING]`

Build a 0-token read-only corpus miner (`mimi mine-patterns`) scanning all 345 extracted tables at both **whole-string** and **sub-clause** (`\n`, `・`, `。`, `【...】`) levels:
- Masks known entities & lexicon atoms (`{UNIT}`, `{BOSS}`, `{GUILD}`, `{ITEM}`, `{EQUIP}`, `{AREA}`, `{ROLE}`, `{STAT}`, `{ELEM}`, `{N}`).
- Classifies candidates directly into **Classes 1–5** and ranks them by exact JP characters & AI turns saved, eliminating manual guesswork.

---

## 5. Built-in Auto-Repair, Auto-Rescue & Error Isolation (Skip + Quarantine + Retry)
- **Planning Tier:** `[RIGOR: CRITICAL — MULTI-PASS SUPER-MODEL PLANNING]`

### Problem Observed in Live Trial
37 divergent entries (including 2 cheap-model wire echoes `["tok","Kyaru","F"]`) triggered an all-or-nothing `ExportConflictError` that returned **0 files written** despite **155,530+ valid translations** ready in `mimi.db`.

### Required 3-Stage Resilience Pipeline (Never Fail Empty on Entry-Level Defects)
1. **Stage 1 — Built-in Auto-Repair & Auto-Rescue (0 AI tokens):** Automatic SQLite backup before mutation; sweep wire-echo leaks; safe mechanical normalization; deterministic conflict alignment when canonical authority exists (`APPROVED`/`human` > Glossary v4 reserved > Global MasterDB > deterministic literal > authoritative table rank), never mutating protected rows.
2. **Stage 2 — Per-Entry Error Isolation & Safe Skip (Partial-Success Export & Collect):** Any entry/shared-key/regex that still fails validation, `.NET` verification, or has an unresolvable conflict is **isolated & skipped** (`FLAGGED` + structured reason code + report), while **all valid translations are exported cleanly to `0_MasterDB/`** with explicit counts (`Exported X | Auto-repaired Y | Isolated/Skipped Z`).
3. **Stage 3 — Explicit 1-Command Targeted Retry:** Print and support `mimi retry-isolated` (and launcher shortcut) to pack **ONLY** the isolated/skipped entries with their exact error reason and prior attempt — zero re-translation of valid work.

---

## 6. Post-PR 9 Stability, Cache Integrity & Durability Fixes (GPT Audit `d6254cb3`)
- **Planning Tier:** `[RIGOR: HIGH — MULTI-PASS VERIFIED PLANNING]`

Confirmed findings from `ImaterialC/A@d6254cb3` (`Mimi/Reviews/2026-12-26_Audit_Post_PR9_Stability_Overengineering_GPT.md`) to close cleanly before production:
1. **`F-01` [P1 — Confirmed, Reproduced]:** Scoped Hybrid `--worker b01 --finalize-partial` closes the ENTIRE multi-batch dispatch (`CLOSED` + releases active pointer) while other batches remain uncollected (`auto_flow.py:1071-1107`). **Fix:** Disallow scoped partial-finalize from closing multi-batch/multi-worker dispatches; keep scoped collect strictly separate from run-wide finalize; add 10-batch Hybrid regression test.
2. **`F-03` [P2 — Confirmed, Reproduced]:** Hidden 5th cache `_SKILL_STATE_CACHE` (`health.py:60-69, 238-265`) is NOT bypassed when `inspect_dispatch_health(..., deep=True)`. **Fix:** Thread `deep` into skill-state loading and unify all health caches behind one declarative registry/policy.
3. **`F-02` [P2 — Confirmed, Reproduced]:** Stat-keyed health caches (`_INPUT_HASH_CACHE`, `_CHECKPOINT_CACHE`, `_MANIFEST_CACHE`) can hide same-size/same-mtime mutations. **Fix:** Clearly separate fast cached display status from content-verified `deep=True` integrity checks (never treat fast cached green as a finalize precondition).
4. **`F-05` [P2 — Confirmed Code Gap]:** `protocol.atomic()` and `archiver._atomic_write_bytes()` (incl. PR 8C `UNDO_IN_PROGRESS` write-ahead intent) do not fsync parent directories / undo intent before mutations. **Fix:** Introduce a shared durable replace helper (`write + flush + fsync temp + os.replace + best-effort dir fsync`) for dispatch intent/pointer and `UNDO_IN_PROGRESS` barriers.
5. **`F-04` [P3 — Confirmed, Reproduced]:** `health._loads_strict()` accepts escaped lone surrogates (`\ud800`) rejected by `protocol.decode()`. **Fix:** Share one strict JSON/surrogate decoder policy across `protocol.py` and `health.py`.
6. **`H-01` [Hypothesis]:** Include `extraction_schema.json` SHA-256/revision in `compute_global_import_fingerprint()` (`global_masterdb.py:448-477`) so schema-only updates reliably invalidate Global import cache.

---

## 7. Worker Wire & Prompt Bloat Cleanup
- **Planning Tier:** `[RIGOR: STANDARD — TARGETED DESIGN]`

1. **Stop `["rule", BATCH_RULE]` spam on every `step` turn (`protocol.py`):** Emit `["rule", ...]` ONLY on `worker.py batch` (startup/compaction recovery), **0 rule tokens on `step`**.
2. **Eliminate repeated long paths & run IDs in `PROMPT.txt` / `AGENTS.md` (`agent_job.py`):** Provide a short relative finish helper (`py -3.12 worker.py finish`) instead of repeating full `D:\Mimi\jobs\...\b01` paths and `--dispatch-id ...` flags.
3. **Shrink `["section", ...]` & error IDs on the wire:** Replace long workpack filenames + raw SQL `table`/`field` keys with compact semantic tags (`["sec","quiz_choice"]`), and strip meaningless 12-hex entry hashes from worker stderr (`#3: ...`).
4. **Tune wire window sizing (`WINDOW_MAX_WIRE_BYTES = 7500`):** After removing boss-description bloat and `["rule"]` spam, support larger clean batch windows for short entries to cut turn count and quadratic conversation-history token cost.
5. **Mirror `_detect_wire_echo_leak()` into `protocol.py` (`worker.py step`):** Reject `["tok", ...]`, `["rule", ...]`, `["batch", ...]`, etc. immediately at `step` before saving to `results/`.

---

## 8. Kyouka Headless Local MasterDB Auto-Sync Integration
- **Planning Tier:** `[RIGOR: STANDARD — TARGETED DESIGN]`

- **Confirmed Upstream Contract (`ImaterialC/A@fc7fb6cd`):** Lead Kyouka confirmed `py -3.12 kyouka_asset_explorer.py --update-master-db --json` (`schema_version = 1`, 17-key JSON on `stdout`, logs on `stderr`, exit `0`/`1`/`2`/`130`, `--force`, `--check-only`, `--lock-timeout 30`, zero GUI/UnityPy imports, only `requests` + `cryptography`).
- **Kyouka Implementation Status:** **Kyouka PR #199 (`v1.0.144`, head `c748d067`) is OPEN** and locally verified PASS (101 focused + 1,096 full discovery + live `--update-master-db --check-only --json` PASS). Once merged and pulled locally in `D:\Kyouka-Asset-Explorer-Beta`, Kyouka is callable headlessly from Mimi.
- **Mimi Implementation Plan (Ready):** `Mimi/Plans/2026-12-26_MIMI_Kyouka_Auto_MasterDB_Sync_Plan.md` (`aee9e526`) — opt-in `kyouka_sync` config (`enabled=false` default), `src/mimi/extract/kyouka_sync.py` subprocess adapter (`shell=False`, `cwd=kyouka_root`, skips when active dispatch is open, runs before Mimi opens `master_cdb_derived.db` so Windows `os.replace` never hits a file lock, startup-only in `mimi.bat` + `--no-kyouka-update` / `--force-kyouka-update`).

---

## 9. Repo Hygiene: Extract 382.8 MB Binary Archives from Git (Qwen Audit `A-1`)
- **Planning Tier:** `[RIGOR: STANDARD — TARGETED DESIGN]`

- **Confirmed Finding (`A-1`, High — Engineering):** `GlobalMasterData/` currently commits **~382.8 MB** of RAR/ZIP archives directly into git (`Global_texture.part1..4.rar`, `GlobalRedirectedRes.rar`, `GlobalMasterData.rar`, `Globallipsyncothers.zip`), making clones ~70× larger and severing tarball/AI-audit downloads before reaching `src/`.
- **Fix:** Move binary archives out of git (GitHub Releases / local untracked asset + SHA-256 manifest) so `Leave-it-to-Mimi` stays ~5 MB code-only.

---

## 10. Recommended Execution Sequence
1. **Empirical Baseline (0% AI quota):** Run `git pull origin main && py -3.12 -P -m mimi.ops.rescue --apply` on the trial workspace to inspect exported output in-game and capture `reports/pending_repetitive_census.md`.
2. **Wave A — Quick Structural/Stability Wins (Low Risk, High Immediate Value):**
   - Fix GPT Audit `F-01` (P1 scoped Hybrid partial-finalize), `F-02`/`F-03`/`F-04`/`F-05`, `H-01` (**#6**).
   - Wire Kyouka headless local sync (**#8**, once Kyouka PR #199 merges).
   - Clean worker wire bloat (`["rule"]` step-spam, wire-echo guard in `protocol.py`, compact section/errors) (**#7**).
   - Extract 382.8 MB `GlobalMasterData/` binaries from git (**#9**).
3. **Wave B — `[RIGOR: CRITICAL]` Multi-Pass Super-Model Design & Implementation:**
   - Dedicated multi-pass planning + adversarial dual-AI critique on **#1 (5-Class Engine + Safety Contract)**, **#2 (`mimi_lexicon.json`)**, **#3 (Boss Description Structural Decomposer)**, **#4 (Whole-DB Pattern Miner)**, and **#5 (Auto-Repair / Error Isolation + Retry)** against live 380-table census data BEFORE writing production code.
4. **Production Gate:** Re-measure remaining AI-bound characters, unique clauses, and predicted turn count on the 380-table MasterDB before launching a production-tier translation model.
