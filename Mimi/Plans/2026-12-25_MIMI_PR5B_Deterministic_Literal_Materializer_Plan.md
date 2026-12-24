# Leave-it-to-Mimi — PR 5B Draft Implementation Plan (Deterministic Literal Materializer vs. Runtime XUAT Regex)

**Date:** 2026-12-25  
**Status** — Draft v3 for approval. The user selected same-dispatch deferral. All measurements below are read-only.
**Target Repo & Base:** `ImaterialC/Leave-it-to-Mimi` `main` @ `5c764ea0d4cfbb7ed20895ea5a40d737297c9c1b` *(includes merged PR 5A BossDesc Rev 4 Formatter, 345/380 tables, 164 pytest passed)*  
**Target Branch:** `feat/deterministic-literal-materializer-p5b`  
**References:**
- Part A Architectural Critique & XUAT Runtime Analysis: `ImaterialC/A@17a1c198caa62165f97cf1036c836f97ea95d136` (`Mimi/Reviews/2026-12-25_MIMI_PR5B_PartA_Materialization_Vs_Regex_Audit.md`)
- Empirical 345-Table Family Census (Rev 3 Sections 2 & 4.2): `ImaterialC/A@29cebfee256359052f1c8180b8f2edcbff59bf1b` (`Mimi/Plans/2026-12-25_MIMI_PR5_ZeroToken_SR_Elimination_And_BossDesc_Formatter_Plan_Rev3.md`)
- XUAT Runtime Mechanics: `bbepis/XUnity.AutoTranslator` (`TextTranslationCache.cs`, `RegexSplittingTextParser.cs`, `AutoTranslationPlugin.cs`)

---

## Local findings and proposed decisions

**Migrate the 53 finite rules and retain the empty registry.** The estimate of 130 includes proposed additions. The current registry contains 49 `r:` and four `sr:` rules. No matches fell outside the targets, overlapped another rule or touched template or skill regex fields. DB data cannot establish coverage of UI strings assembled outside MasterDB. Preserve runtime templates and document any proved dynamic exception by ID.

| Configured rules | Raw matching rows |
|---|---:|
| 49 ordinary regexes | 8,969 |
| `chara_story_episode` | 1,635 |
| `quest_stage_area_num` | 6,286 |
| `bsm_parts_bonus_hp` | 1,092 |
| `bsm_parts_bonus_atk` | 455 |
| Total | 18,437 |

The census searched nonempty decoded fields from the derived DB under the extraction schema, excluding relation-only tables. It found 9,801 distinct JP strings before extraction filters or key normalization. Snapshot 1 of the live workspace contains 132,060 entries and lacks BSM rows. Report matches, actual writes, waiting rows and exported keys separately.

**Keep one current view.** After extraction and any cold bootstrap, build the active context once. Apply v4, Global and finite rules in order. Update the in-memory rows and base index as writes or clears occur. A frozen pre-import index would miss new bases and risk overwriting Global translations. Respect active dispatch locks. After successful collection, resolve derivatives from accepted answers before the next dispatch.

**Guard the whole key group.** All 399 local worker drafts have matching source hashes. Protect them even during Global propagation. Check protected siblings and preserved tables before writes or cleanup. Check the effective export key after newline normalization as well as the stored key. Recompute eligible Mimi-owned derivatives when a base changes even if the derived JP hash stays fixed. Mark only previously generated, unprotected derivatives stale when a required base becomes ambiguous or disappears.

**Use verified name sources.** Global has 112 matching IDs for the 378 full Shadow comments, four for the four name-only comments and 111 for 358 bond emblems. All matching English rows follow the proposed formats. For 1,306 of 1,322 main quest stages, the numbered area title matches the captured base and area ID. Use a trusted area translation only after verifying the prefix and JP match. Leave the 16 whitespace mismatches unresolved unless independently verified.

### Agreed workpack behavior

**Defer a derivative only when the same automatic dispatch includes its unambiguous base.** A dispatch can contain multiple packs. All 1,547 BSM bonuses refer to 17 distinct names across 129 part records. For example, `オムレツに<1>HP+10%` depends on the English name for `オムレツ`.

| What happens to the base | What Mimi does with the bonus |
|---|---|
| A current, trusted English name already exists | Materialize the bonus with the exact `<1>` tag before splitting. |
| The worker receives the base in this dispatch | Omit the bonus from this dispatch only. Keep it pending and count it as deferred. |
| A unit, category, entry or pack limit excludes the base | Keep the bonus eligible under the ordinary filters. |
| Collection accepts a reviewed, technically valid base | Resolve the bonus before the next dispatch. |
| Collection fails, the answer remains a draft, or names disagree | Keep it pending and reconsider it at the next selection. Never infer the name. |

**Apply the decision before binding.** [auto_start](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/5c764ea0d4cfbb7ed20895ea5a40d737297c9c1b/src/mimi/ops/auto_flow.py#L603-L627) sets an entry limit, then [verify_generation](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/5c764ea0d4cfbb7ed20895ea5a40d737297c9c1b/src/mimi/ops/manifest.py#L440-L453) separately caps ordinary packs. Pass that cap into [split_workpacks](https://github.com/ImaterialC/Leave-it-to-Mimi/blob/5c764ea0d4cfbb7ed20895ea5a40d737297c9c1b/src/mimi/workpack/splitter.py#L654-L761) for automatic dispatch. Use the final filtered, deduplicated chunks within the quota, including character limits, before creating bindings. For unlimited mode use all selected chunks.

Reuse the finite rules to identify direct dependencies. Keep the base in the selection, preserve linked entries as a group and drop empty chunks. Do not refill from outside the selected quota. Leave ambiguous, cyclic or uncertain cases eligible. Do not change manual splitting, the worker protocol, manifest validation or pending counts.

## 1. Core Architectural Principle (Zero-Overengineering Boundary)

**Materialize finite, enumerable MasterDB families as exact `Key=Value` literals in Mimi (`0` AI tokens, `O(1)` XUAT hash lookup, routed to their proper domain files) instead of bloating `0_MasterDB/Z_Shared.txt` with ~130 runtime `r:`/`sr:` regexes.**

Why this is both simpler and faster in-game:
1. **XUAT runtime cost:** Exact literals resolve in expected `O(1)` hash lookups and short-circuit before regexes run. Standard `r:` rules scan linearly (`O(R)`) on cache misses; `sr:` rules scan linearly in reverse order with **no failed-input cache** and recursively re-enter translation lookup.
2. **XUAT recursion limit:** Default `MaxTextParserRecursion=1` disables nested multi-layer `sr:` chains at runtime.
3. **Table-scope safety:** `Z_Shared.txt` regexes match globally across the entire game UI (ignoring `target_tables`/`target_fields`). Materialized literals apply strictly to exact full Japanese keys and stay inside their authoritative domain files (`Items.txt`, `Equipment.txt`, `Missions.txt`, `Enemies.txt`, `StoryTitles.txt`, `Minigames.txt`, etc.).
4. **Updates.** On a new extraction, generate validated literals for recognized rows with trusted inputs. Missing bases stay pending.

### Explicitly OUT of Scope (Do NOT Overengineer)
- **NO** multi-group `dict_capture_groups` engine or 2-pass nested `sr:` fixpoint in `src/mimi/xuat/patterns.py`.
- **NO** `compute_pattern_translatable_literal_shas()` hiding untranslated work inside `status` / `auto_sync` pending counts.
- **NO** `SCHEMA_VERSION` change (keep `SCHEMA_VERSION = "2"`), and **NO** edits to `config/default_config.json`, `protocol.py`, `worker.py`, `PROMPT.txt`, or `boss_desc.py`.
- **Keep `template_regex` (`{0}`/`{1}` runtime placeholders) 100% intact** — those represent genuine non-enumerable runtime templates.
- **Keep `ENEMY_LITERAL_ONLY_TABLES` hard block 100% intact** — `0_MasterDB/Enemies.txt` stays strictly literal-only (`O(1)`).

---

## 2. Clean 3-Part Architecture

### Part 1 — Single-Scan Batch `MaterializationContext` (`src/mimi/workpack/materialize.py`)
Instead of running a separate full-table `SELECT` per family on every `auto_sync()`:
1. Build one lightweight **`MaterializationContext`** that reads `ACTIVE` entries + translations **once**, indexing:
   - `rows_by_table_field: dict[tuple[str, str], list[dict[str, Any]]]`
   - `by_ksha: dict[str, list[dict[str, Any]]]`
   - `avatar_jp_to_en: dict[str, str]` (unambiguous Glossary v4 playable unit/avatar `JP -> DisplayEN`, shared by Shadow names, Shadow comments, Emblem bonds, Memory Shards, etc.)
   - `known_literal_by_jp: dict[str, str]` (unambiguous `REVIEWED`/`APPROVED` non-drifted literal translations indexed by normalized JP key — used to resolve derived families such as Equipment Fragments/Blueprints, BSM Parts Bonus, Boss Defeat Missions, Story Titles, etc. **without ever guessing untranslated bases**)
   - `preserved_set: set[str]` (`preserved_optional_tables` from active snapshot)
2. Keep existing public APIs (`materialize_v4_unit_names()`, `materialize_v4_shadow_names()`) backward-compatible (accepting an optional prebuilt `ctx` or building one when called standalone).
3. Export a centralized origin taxonomy:
   - `V4_DETERMINISTIC_ORIGIN = "glossary_v4_deterministic"` (Glossary v4 canonical unit names)
   - `V4_SHADOW_DETERMINISTIC_ORIGIN = "glossary_v4_shadow_deterministic"` (Glossary v4 Shadow names, Shadow comments, and `<Unit>の絆` emblems)
   - `MIMI_DETERMINISTIC_LITERAL_ORIGIN = "mimi_deterministic_literal"` (finite MasterDB template families)
   - `V4_AUTHORITATIVE_ORIGINS = frozenset({V4_DETERMINISTIC_ORIGIN, V4_SHADOW_DETERMINISTIC_ORIGIN})`
   - `ALL_DETERMINISTIC_ORIGINS = V4_AUTHORITATIVE_ORIGINS | frozenset({MIMI_DETERMINISTIC_LITERAL_ORIGIN})`

### Part 2 — Clear Precedence & Zero-Churn Protection (`global_masterdb.py`, `materialize.py`, `auto_flow.py`)
Establish one unambiguous precedence hierarchy so `auto_sync()` never oscillates or churns `translation_history`:

1. **`APPROVED` / `origin == "human"`** (never overwritten)
2. **Current `worker_*` translations**, including drafts, remain protected during materialization and Global import.
3. **`V4_AUTHORITATIVE_ORIGINS`** (`glossary_v4_deterministic`, `glossary_v4_shadow_deterministic` — Glossary v4 names, Shadow names, Shadow comments, `<Unit>の絆` emblems):
   - Runs **before** `import_global_masterdb()`.
   - **Protected inside `import_global_masterdb()`** (both per-row and in shared-key divergence checks) whenever `tl_source_sha256 == live_source_sha256`, so Global import never overwrites Glossary v4 Shadow names/comments/emblems.
   - Use exact canonical Global EN wording for Shadow comments (`"A peculiar monster bearing a striking resemblance to <DisplayEN>."` + `"<DisplayEN>'s Shadow"` for the 4 name-only comment rows) and `<Unit>の絆` emblems (`"<DisplayEN> Fan"` — matching pre-2023 Global MasterDB + Glossary v4 spellings; Smart Agent may verify if any edge case exists).
4. **`global_masterdb`** (official Global EN for pre-2023 items, equipment, missions, stories — preserves `// (global_master.db_20230330)` attribution)
5. **`mimi_deterministic_literal`** (finite MasterDB template materializer):
   - Runs **after** `import_global_masterdb()` inside `auto_sync()` (and also at the end of `auto_collect_apply()` after importing worker answers, so newly translated base equipment/boss/event names immediately unlock their derived rows before the next `auto_start`!).
   - Never overwrites `APPROVED`, `human`, up-to-date `worker_*`, `V4_AUTHORITATIVE_ORIGINS`, or up-to-date `global_masterdb` rows (only fills `UNTRANSLATED`, `SEEDED`, `DRAFT`, `STALE`, or older-version/drifted `mimi_deterministic_literal` rows).
   - Shared-key safety: before writing any `ksha` group, verify all candidate values agree and do not diverge from any protected or already-`REVIEWED`/`APPROVED` sibling on that `ksha`; on divergence, skip cleanly and record in stats rather than creating `ExportConflictError`.
   - Export & validation compatibility: verify `ownership.py` (`is_deterministic_only`), `exporter.py` (`_check_item_validation_json`), `cli.py validate`, and `compute_ordinary_mimi_delta()` handle `mimi_deterministic_literal` cleanly with zero spurious flags.

### Part 3 — Declarative Finite Family Catalogue (`src/mimi/workpack/deterministic_rules.py`) + Lean `config/pattern_rules.json`
Keep the template handlers **data-driven and compact** in a small dedicated module (`src/mimi/workpack/deterministic_rules.py`, stdlib-only) rather than scattering ad-hoc regexes across `materialize.py`:

1. **Tier A — Self-Contained & Unit-Anchored Families (0 dependency on AI translation, immediate Day-1 elimination):**
   - **Shadow Comments (`unit_enemy_data.comment`, `V4_SHADOW_DETERMINISTIC_ORIGIN`):** 378 `<Unit>の姿をした特殊な魔物` + 4 `<Unit>のシャドウ` rows (exact literals in `0_MasterDB/Enemies.txt`).
   - **Unit Bond Emblems (`emblem_data.emblem_name`, `V4_SHADOW_DETERMINISTIC_ORIGIN`):** 358 `<Unit>の絆` rows (`"<DisplayEN> Fan"`, avoiding the `skill_data.name` `おにぎりの絆` global regex trap!).
   - **Unit-Derived Items, Quests, Birthdays, Furniture & Shadow Effects (`MIMI_DETERMINISTIC_LITERAL_ORIGIN`):**
     - Memory Shards & Pure Memory Shards + descriptions (`item_data`)
     - Unit Growspheres + descriptions, Dedicated Rings, Tickets (`item_data`)
     - Birthday titles (`birthday_login_bonus_data.name`), Pri-gurumi (`room_item.name`)
     - Ascension quests (`rarity_6_quest_data.quest_name`), Album bond scenes (`album_production_list.title`), Intimacy stories (`dear_story_detail.title`)
     - `tdf_battle_effect.description` 1..4-unit Shadow add / 6★ / UE sentences (resolving all captured unit names directly from `avatar_jp_to_en` -> exact literal sentence, zero runtime `sr:`!)
     - Emblem/unit missions (`emblem_mission_data`, `limited_mission_detail`, etc.)
   - **Pure Numeric / Fixed-Enumeration Families (`MIMI_DETERMINISTIC_LITERAL_ORIGIN`):**
     - Main/Event/Seven/Luna/Knight/BSM/Minigame/Deep/Sanctum/Temple/Arena/Dungeon numeric missions & rewards (with plural-`1` handling — in Python we can trivially emit singular `"1 star"` / `"1 character"` / `"1 Battle Point"` AND plural `"2 stars"` cleanly without needing regex hacks!).
     - Role Mastery (`item_data`, `unit_role_mastery_slot_data.name`, `knight_mission_data.description` including fullwidth `１..９` -> ASCII `1..9`).
     - Story Part/Chapter/Episode, Dated Stories, Anniversary Episodes, Deep Quest 5 realms, Training Quest levels, Numbered Sub-Stories (`asb`/`lsv`/`svd`/`ske`/`bmy`/`nyd`/`mme`), Gacha banners (`([^「」]+)`), Content Release dialogs.
     - Raid damage missions with exact Python integer formatting (`f"{man * 10_000:,}"` / `f"{oku * 100_000_000 + man * 10_000:,}"` — eliminates every naive regex comma bug!).

2. **Tier B — Base-Literal-Derived Families (auto-materialize as soon as base `JP -> EN` exists in `known_literal_by_jp`):**
   - **Equipment Fragments & Blueprints + Descriptions (`equipment_data.{equipment_name, description}`, `item_data.item_name`):** `(.+)（欠片）`, `(.+)の設計図`, `「(.+)」の\n?欠片。`, `「(.+)」の\n?設計図。` using live Global EN convention (`(Fragment)` / `Fragment.` and `Blueprint` / `Blueprint.`).
   - **BSM Parts Bonus (`bsm_parts_bonus.description`, 1,547 rows):** `<PartName>に<1>HP+N%` and `<PartName>に<0>攻撃力+N%` (resolving `<PartName>` from `bsm_parts.name`).
   - **Event/Shiori Quest Stages (`hatsune_quest`, `shiori_quest`, `quest_data`), Story Episode Titles (`story_detail`, `event_story_detail`, `seven_story_data`, `tower_story_detail`), Event Boss Missions & Emblems (`hatsune_stationary_mission_data`, `emblem_data` with `VERY HARD` before `HARD`), Labyrinth Guild Missions & Select Signs, Recipe Descriptions (`item_data`).**
   - **Unresolved base reporting (Honest, Zero-Hiding):** Any Tier-B row whose base literal is not yet translated stays `UNTRANSLATED` (never hidden from `pending`), and the materializer reports a concise `waiting_for_base` counter so operators know how many rows will auto-materialize as soon as their base terms are translated.
   - **Automatic dispatch.** Apply the agreed workpack behavior above in `auto_flow.py` and `splitter.py`. Track `deferred` separately from `waiting_for_base`. A deferred row still counts as pending.

3. **Audit & Trim `config/pattern_rules.json` (Shrink Runtime XUAT Regex Overhead):**
   - Empirically classify all **53 existing rules** in `config/pattern_rules.json`:
     - Migrate finite MasterDB rules into `deterministic_rules.py` so they export as exact `O(1)` literals in their proper domain files instead of scanning globally in `0_MasterDB/Z_Shared.txt`.
     - Keep `config/pattern_rules.json` (and the existing `patterns.py` single-pass engine) intact **strictly** for any rule empirically proven to cover non-enumerable / dynamic runtime UI strings (or keep `rules: []` / minimal allowlist if all 53 are finite MasterDB rows — Smart Agent should verify empirically and document exact justification for every rule kept vs migrated).
   - **Tests.** PR 4B pins 53 rules. PR 4A looks up specific IDs. See the Chores Agent handoff below.

---

## 3. Reporting & Idempotence Invariants

1. **Zero-Churn Warm `auto_sync()`:** Running `auto_sync()` twice on an unchanged DB + glossary + Global DB must report `materialized == 0`, `imported_pk == 0`, and `0` new `translation_history` rows.
2. **Concise Summary Banner & Stats:** Record per-family counts (`matched`, `materialized`, `already_current`, `waiting_for_base`, `skipped_existing_or_protected`, `skipped_conflict`) in `MaterializeResult` so live verification can audit exact AI-backlog reduction transparently.
3. **Strict Safety:**
   - Every materialized EN string must pass technical validation (no empty text, no JP leak, placeholder/tag parity, codec round-trip safe, no inline `//`).
   - Protected `APPROVED` / `human`, up-to-date `worker_*`, and `preserved_optional_tables` rows are never overwritten.
   - Zero mutations to live `data/mimi.db`, `out/xuat`, `reports/`, `C:\[Gacha]\PriconneRe-TL`, `config/default_config.json`, or source DBs during verification.

---

## 4. Verification Gates (Smart Agent Stop-After-Coding -> Chores Agent)

- **Implementation agent after approval:**
  - Branch `feat/deterministic-literal-materializer-p5b` cleanly from `main` @ `5c764ea0d4cfbb7ed20895ea5a40d737297c9c1b`.
  - Empirically audit live `master_cdb_derived.db`, `redive_en_mask.db`, and `config/pattern_rules.json` (53 existing rules); refine/correct this draft plan wherever live data shows a cleaner or safer boundary (without overengineering).
  - Implement PR 5B cleanly (`deterministic_rules.py`, `materialize.py`, `global_masterdb.py`, `auto_flow.py`, `cli.py`, trimmed `config/pattern_rules.json`, plus any minimal touch in `ownership.py`/`exporter.py`/`splitter.py` if genuinely needed).
  - Run `py -3.12 -m py_compile` + read-only disposable live-DB dry-run/measurement (exact total rows materialized on Global+Glossary baseline vs after base-name coverage, per-family breakdown, 0 conflicts, 0 technical validation errors, warm `auto_sync()` 0 churn, and `Z_Shared.txt` runtime regex reduction).
  - Publish `Mimi/Reports/2026-12-25_MIMI_PR5B_Deterministic_Materializer_Implementation.md` to `ImaterialC/A` (noting any plan refinements and exact test updates needed by Chores Agent).
- **Chores Agent:**
  - Update PR 4A `test_plural_one_stays_literal` and `test_dotnet_regex_utf8_stdin` plus PR 4B `test_global_quality_and_rules` and `test_bsm_bonus_rules_require_literal_name_dictionary`. Keep independent regex engine fixtures. In `tests/test_pr5b_deterministic_materializer.py`, cover protected groups, changed bases, idempotence, capped and unlimited dispatch, a base beyond the final pack, unit/category filters, linked entries, empty packs, failed or partial collection, and unchanged pending counts.
  - Run disposable live 380-table workflow inside `tempfile.TemporaryDirectory()` (extract -> materialize -> import-global -> materialize-literals -> warm re-sync 0-churn check -> staged export -> `effective-map` -> PowerShell `.NET` compile on all remaining `pattern_rules.json` + emitted `template_regex` patterns).
  - Run scoped `ruff`, full `pytest` (clean temp overlay preserving local `config/default_config.json`), `git diff --cached --check`, handle source cleanup, commit, push and merge to main only after all checks pass, and publish `Mimi/Reports/2026-12-25_MIMI_PR5B_Deterministic_Materializer_Verification.md` to `ImaterialC/A`.
