# PR 5B Pre-Plan Architecture Seed — Deterministic Literal Materialization vs. Runtime XUAT `r:`/`sr:` Regex

**Date:** 2026-12-25  
**Status:** Saved for **PR 5B** (Hold until **PR 5A — BossDesc Formatter** is implemented and merged; do NOT mix into PR 5A!)  
**Source Inputs:**
- PR 5 Rev 3 Combined Plan (Part A empirical census of 345 tables / 202,260 rows): `ImaterialC/A@29cebfee256359052f1c8180b8f2edcbff59bf1b`
- Independent Architectural Critique of Part A (`MIMI_PR5_Rev3_PartA_Architectural_Critique.md`, verified against `bbepis/XUnity.AutoTranslator@bf294dcb`): key findings preserved below.

---

## 1. Core Architectural Shift Locked for PR 5B

**Prefer Architecture B: Python compile-time batch deterministic literal materialization (`Key=Value`, `O(1)` hash lookup in XUAT) for all finite, enumerable MasterDB families — NOT ~130+ runtime XUAT `r:`/`sr:` rules.**

### Why XUAT Runtime Mechanics Favor Compile-Time Materialization
Verified against `XUnity.AutoTranslator` source (`TextTranslationCache.cs`, `RegexSplittingTextParser.cs`, `AutoTranslationPlugin.cs`):
1. **Exact literals (`Key=Value`)** resolve via bounded `O(1)` hash dictionary lookups (4 normalized variants) and short-circuit before regexes ever run.
2. **Standard `r:` regexes** iterate linearly on every dictionary miss (`O(R)`), with a failed-lookup cache that resets past 10,000 entries.
3. **Splitter `sr:` regexes** iterate linearly in reverse order with **NO failed-input cache** around `TryGetTranslationSplitter`, recursively re-entering translation lookup per capture group.
4. **Default recursion ceiling is `MaxTextParserRecursion=1`:** XUAT essentially disables multi-layer nested `sr:` recursion by default. Therefore, a Python-side "2-pass nested `sr:` fixpoint" in `preflight_pattern_rules()` is **unsound** at runtime unless XUAT's recursion setting is explicitly raised and tested.
5. **No runtime table/field scoping in XUAT:** `Z_Shared.txt` regexes match globally across the entire game UI, not just `target_tables`/`target_fields`.

### Clean Boundary for PR 5B
- **Materialize as Exact `Key=Value` Literals in Mimi (`0` AI tokens, `O(1)` in-game):** All finite MasterDB families already enumerable in `master_cdb_derived.db` (Memory/Pure Shards, Equipment Fragments/Blueprints & descriptions, Shadow comments, `<Unit>の絆` emblems, Role Mastery, Story/Event/Dear/Album titles, Missions, `tdf_battle_effect` Shadow sentences, Growspheres/Rings/Pri-gurumi, etc.) via a single-scan batch `MaterializationContext` pass + centralized `V4_DETERMINISTIC_ORIGINS` protection in `global_masterdb.py` so `auto_sync()` has **0 churn** and updates automatically on every new DB patch.
- **Reserve Runtime `r:`/`sr:` Regex Strictly For:** Truly dynamic / non-enumerable runtime UI text and `{0}`/`{1}` runtime placeholders (`template_regex`), keeping `config/pattern_rules.json` small and strictly justified (and evaluating migrating existing finite rules out of `pattern_rules.json` into the materializer).
- **Redesign Backlog Dependency Planning:** Do NOT pass a global "all active untranslated literals" set into `splitter.py` / `status` (would hide pending work whenever filtered by `--unit` / `--category` / `--limit`). Distinguish `known_literal`, `scheduled_dependency` (guaranteed in current dispatch), and `unresolved_dependency` / `deferred` counts explicitly.
- **Preserve Enemy Literal-Only Boundary:** Keep `ENEMY_LITERAL_ONLY_TABLES` hard block intact; materialize Shadow comments (`378 + 4` rows) as exact literals in `0_MasterDB/Enemies.txt`.

---

## 2. Next Step (Only After PR 5A Merges)

Open a fresh Smart Agent `/plan` session pointing to:
- This seed (`Mimi/Reviews/2026-12-25_MIMI_PR5B_PartA_Materialization_Vs_Regex_Audit.md`), and
- Rev 3's empirical 345-table family census (`ImaterialC/A@29cebfee`, Section 2 & 4.2)

to design the lean single-scan `MaterializationContext` batch materializer for **PR 5B**.
